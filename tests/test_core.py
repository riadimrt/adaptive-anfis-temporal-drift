import os, sys, tempfile, unittest
import numpy as np
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from src.config import ExperimentConfig
from src.data import generate_synthetic, MinMaxScaler
from src.drift import PageHinkley
from src.engine import run_stream
from src.models import ANFISCore
from src import stats

F = ["c1", "c2", "c3", "c4", "c5"]
SMALL = dict(population_size=8, generations=5, n_entities=60, n_periods=10)


class Tests(unittest.TestCase):
    def test_page_hinkley(self):
        ph = PageHinkley(); self.assertFalse(any(ph.update(0.01) for _ in range(8)))
        ph = PageHinkley(); [ph.update(0.01) for _ in range(3)]; self.assertTrue(ph.update(0.09))
        ph = PageHinkley(); fired = [ph.update(0.01 * 1.15 ** k) for k in range(12)]; self.assertTrue(any(fired))

    def test_exact_permutation_and_holm(self):
        self.assertAlmostEqual(stats.exact_signflip_p([1, 1, 1]), 0.25)
        self.assertAlmostEqual(stats.exact_signflip_p(np.ones(10)), 2 / 1024)
        adj = stats.holm([0.01, 0.04, 0.03])
        self.assertTrue(np.allclose(adj, [0.03, 0.06, 0.06]))

    def test_design_matches_loop(self):
        from itertools import product
        rng = np.random.default_rng(0); X = rng.uniform(0, 1, (30, 5)); g = rng.normal(0, 1, 20)
        c = ANFISCore(); cen, sig = c._decode(g)
        mu = np.exp(-0.5 * ((X[:, :, None] - cen[None]) / sig[None]) ** 2)
        fire = np.stack([np.prod([mu[:, j, m] for j, m in enumerate(r)], axis=0) for r in product(range(2), repeat=5)], 1)
        nf = fire / (fire.sum(1, keepdims=True) + 1e-10)
        aug = np.column_stack([np.ones(30), X])
        ref = np.concatenate([nf[:, r:r + 1] * aug for r in range(32)], axis=1)
        self.assertLess(np.abs(ref - c._design(X, g)).max(), 1e-12)

    def test_cost_scaler(self):
        X = np.array([[0, 0], [5, 10], [10, 20.0]])
        Z = MinMaxScaler(cost_idx=(1,)).fit(X).transform(np.array([[5, 5.0]]))
        self.assertAlmostEqual(Z[0, 0], 0.5); self.assertAlmostEqual(Z[0, 1], 0.75)

    def test_no_future_leakage(self):
        cfg = ExperimentConfig(**SMALL, scenarios=["sudden_shift"])
        df = generate_synthetic(60, 10, 5, "sudden_shift", 3)
        a = pd.DataFrame(run_stream(df, F, "target_score", cfg, 3))
        df2 = df.copy(); df2.loc[df2.time == 9, "target_score"] = 1 - df2.loc[df2.time == 9, "target_score"]
        b = pd.DataFrame(run_stream(df2, F, "target_score", cfg, 3))
        keys = ["time", "model", "metric"]
        m = a[a.time < 9].merge(b[b.time < 9], on=keys)
        m = m[~m.metric.isin(["fit_seconds", "predict_seconds"])]
        self.assertTrue(np.allclose(m.value_x, m.value_y), "metrik periode < T berubah ketika target masa depan diubah")

    def test_determinism(self):
        cfg = ExperimentConfig(**SMALL, scenarios=["gradual_drift"])
        df = generate_synthetic(60, 10, 5, "gradual_drift", 5)
        f = lambda: pd.DataFrame(run_stream(df, F, "target_score", cfg, 5))
        a, b = f(), f()
        a, b = [x[~x.metric.isin(["fit_seconds", "predict_seconds"])].reset_index(drop=True) for x in (a, b)]
        self.assertTrue(np.allclose(a.value, b.value))

    def test_policies_run(self):
        df = generate_synthetic(60, 10, 5, "sudden_shift", 5)
        for pol in ("always_cold", "always_warm", "detector"):
            cfg = ExperimentConfig(**SMALL, adapt_policy=pol, fitness_mode="legacy" if pol == "always_cold" else "manuscript")
            r = pd.DataFrame(run_stream(df, F, "target_score", cfg, 5))
            trig = r[r.metric == "ga_triggered"].value
            if pol != "detector":
                self.assertTrue((trig == 1).all())
            else:
                self.assertTrue(0 < trig.sum() < len(trig))

    def test_wdi_panel_mock(self):
        from src.wdi_fetch import build_panel, INDICATORS
        rng = np.random.default_rng(1)
        isos = ["AAA", "BBB", "CCC", "XXX"]
        countries = pd.DataFrame({"iso3": isos, "name": isos, "region": ["Asia", "Asia", "Europe", "Aggregates"], "income": ["H"] * 4})
        mk = lambda: pd.DataFrame([{"iso3": i, "year": y, "value": float(rng.uniform(1, 50))} for i in isos for y in range(2000, 2024)])
        raw = {c: mk() for c in INDICATORS}; raw["target"] = mk()
        raw["c5"] = raw["c5"][~((raw["c5"].iso3 == "CCC") & (raw["c5"].year < 2015))]  # CCC kurang data -> dibuang
        p = build_panel(raw, countries, 2000, 2022)
        self.assertEqual(set(p.iso3), {"AAA", "BBB"})
        self.assertEqual(p.time.min(), 2000); self.assertEqual(p.time.max(), 2022)
        # target baris tahun t = nilai tahun t+1
        t = raw["target"]; row = p[(p.iso3 == "AAA") & (p.time == 2010)].iloc[0]
        self.assertAlmostEqual(row.target_score, t[(t.iso3 == "AAA") & (t.year == 2011)].value.iloc[0])

    def test_real_cli_end_to_end(self):
        from src.real_cli import run_real
        df = generate_synthetic(40, 10, 5, "sudden_shift", 9)
        df = df[["entity_id", "time"] + F + ["target_score"]].copy()
        df["c3"] = df["c3"] * 50 + 3              # skala bukan [0,1]
        df["target_score"] = df["target_score"] * 7 - 2
        df = df.drop(df.sample(15, random_state=0).index)
        df.loc[df.sample(5, random_state=1).index, "c2"] = np.nan
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, "x.csv"); df.to_csv(p, index=False)
            cfg = ExperimentConfig(population_size=8, generations=4, top_k=8)
            info = run_real(p, os.path.join(d, "o") if os.makedirs(os.path.join(d, "o")) is None else d, cfg,
                            ga_repeats=2, cost_cols=["c3"], shift_time=5)
            agg = pd.read_csv(os.path.join(d, "o", "real_aggregate.csv"))
            self.assertIn("Persistence", set(agg.model)); self.assertIn("Adaptive GA-ANFIS", set(agg.model))
            self.assertTrue(os.path.exists(os.path.join(d, "o", "real_comparisons.csv")))
            self.assertTrue(os.path.exists(os.path.join(d, "o", "real_recovery.csv")))


if __name__ == "__main__":
    unittest.main(verbosity=2)
