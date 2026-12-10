import argparse, json
from .config import ExperimentConfig
from .experiments import run_experiment

PRESETS = {
    "demo": dict(n_entities=150, n_periods=10, repetitions=3, population_size=12, generations=10),
    "research": dict(n_entities=300, n_periods=20, repetitions=10, population_size=30, generations=40),
    "legacy_v1": dict(n_entities=500, n_periods=20, repetitions=10, population_size=40, generations=80,
                      adapt_policy="always_cold", fitness_mode="legacy"),
}

def main():
    p = argparse.ArgumentParser(description="Eksperimen sintetik Adaptive GA-ANFIS (v2)")
    p.add_argument("--preset", choices=list(PRESETS), default="demo")
    p.add_argument("--out", default="results/latest")
    p.add_argument("--policy", choices=["always_cold", "always_warm", "detector"])
    p.add_argument("--fitness", choices=["legacy", "error_only", "error_rank", "manuscript"])
    p.add_argument("--reps", type=int); p.add_argument("--entities", type=int); p.add_argument("--periods", type=int)
    p.add_argument("--population", type=int); p.add_argument("--generations", type=int)
    p.add_argument("--scenarios", nargs="+")
    a = p.parse_args()
    kw = dict(PRESETS[a.preset])
    for k, v in (("adapt_policy", a.policy), ("fitness_mode", a.fitness), ("repetitions", a.reps),
                 ("n_entities", a.entities), ("n_periods", a.periods), ("population_size", a.population),
                 ("generations", a.generations), ("scenarios", a.scenarios)):
        if v is not None:
            kw[k] = v
    cfg = ExperimentConfig(**kw)
    res = run_experiment(cfg, output_dir=a.out, progress=lambda p_, m: print(f"{p_:.0%} {m}", flush=True))
    print(json.dumps({"out": a.out, "config": cfg.to_dict()}, indent=2))

if __name__ == "__main__":
    main()
