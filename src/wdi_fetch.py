"""Bangun panel World Bank WDI untuk studi data nyata (perlu internet di komputer Bapak).

Rancangan (semua dapat diubah di INDICATORS):
  entitas  : negara (agregat regional dibuang)
  periode  : tahun t = start..end (tahun fitur)
  c1..c5   : indikator WDI pada tahun t
  target   : pertumbuhan PDB per kapita (%) pada tahun t+1  -> tahun-target 2020 memuat guncangan COVID-19
Pemakaian :
  python -m src.wdi_fetch --start 2000 --end 2022 --out data/wdi_panel.csv
Setelah itu:
  python -m src.real_cli --csv data/wdi_panel.csv --out results/real_wdi --cost-cols c3 --shift-time 2019
"""
from __future__ import annotations
import argparse, json, time
from datetime import date
import numpy as np
import pandas as pd

API = "https://api.worldbank.org/v2"
INDICATORS = {  # nama kolom -> (kode WDI, transformasi)
    "c1": ("NY.GDP.PCAP.PP.KD", "log"),   # PDB per kapita PPP (konstan), log
    "c2": ("SP.DYN.LE00.IN", None),       # angka harapan hidup
    "c3": ("SL.UEM.TOTL.ZS", None),       # pengangguran (% angkatan kerja): kriteria COST
    "c4": ("NE.TRD.GNFS.ZS", None),       # perdagangan (% PDB)
    "c5": ("IT.NET.USER.ZS", None),       # pengguna internet (% populasi)
}
TARGET = ("NY.GDP.PCAP.KD.ZG", None)      # pertumbuhan PDB per kapita (%)


def _get(url, params, retries=4):
    import requests
    for k in range(retries):
        try:
            r = requests.get(url, params=params, timeout=60)
            r.raise_for_status()
            return r.json()
        except Exception:
            if k == retries - 1:
                raise
            time.sleep(2 * (k + 1))


def fetch_indicator(code, start, end):
    rows, page = [], 1
    while True:
        js = _get(f"{API}/country/all/indicator/{code}",
                  {"format": "json", "per_page": 20000, "date": f"{start}:{end}", "page": page})
        meta, data = js[0], js[1] or []
        rows += [{"iso3": d["countryiso3code"], "country": d["country"]["value"], "year": int(d["date"]),
                  "value": d["value"]} for d in data if d.get("countryiso3code")]
        if page >= int(meta.get("pages", 1)):
            break
        page += 1
    return pd.DataFrame(rows)


def fetch_countries():
    js = _get(f"{API}/country", {"format": "json", "per_page": 500})
    return pd.DataFrame([{"iso3": c["id"], "name": c["name"], "region": c["region"]["value"],
                          "income": c["incomeLevel"]["value"]} for c in js[1]])


def build_panel(raw, countries, start, end, min_years_frac=0.9):
    """raw: {kolom -> DataFrame(iso3,year,value)} untuk c1..c5 dan 'target'."""
    keep = set(countries[countries.region != "Aggregates"].iso3)
    wide = None
    for col, df in raw.items():
        d = df[df.iso3.isin(keep)][["iso3", "year", "value"]].rename(columns={"value": col})
        wide = d if wide is None else wide.merge(d, on=["iso3", "year"], how="outer")
    wide = wide.sort_values(["iso3", "year"])
    # target tahun t+1 diletakkan pada baris tahun t
    tgt = wide[["iso3", "year", "target"]].copy()
    tgt["year"] = tgt["year"] - 1
    wide = wide.drop(columns="target").merge(tgt, on=["iso3", "year"], how="left")
    wide = wide[(wide.year >= start) & (wide.year <= end)]
    for col, (_, tr) in INDICATORS.items():
        if tr == "log":
            wide[col] = np.log(wide[col].where(wide[col] > 0))
    feats = list(INDICATORS)
    wide = wide.dropna(subset=feats + ["target"])
    n_years = end - start + 1
    cnt = wide.groupby("iso3").year.nunique()
    ok = cnt[cnt >= min_years_frac * n_years].index
    wide = wide[wide.iso3.isin(ok)]
    iso_ids = {iso: i for i, iso in enumerate(sorted(wide.iso3.unique()))}
    out = pd.DataFrame({"entity_id": wide.iso3.map(iso_ids), "time": wide.year, **{c: wide[c] for c in feats},
                        "target_score": wide.target, "iso3": wide.iso3})
    return out.sort_values(["time", "entity_id"]).reset_index(drop=True)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--start", type=int, default=2000); p.add_argument("--end", type=int, default=2022)
    p.add_argument("--out", default="data/wdi_panel.csv")
    p.add_argument("--min-years-frac", type=float, default=0.9)
    a = p.parse_args()
    countries = fetch_countries()
    raw = {col: fetch_indicator(code, a.start, a.end + 1) for col, (code, _) in INDICATORS.items()}
    raw["target"] = fetch_indicator(TARGET[0], a.start, a.end + 1)
    panel = build_panel(raw, countries, a.start, a.end, a.min_years_frac)
    panel.to_csv(a.out, index=False)
    card = {"source": "World Bank WDI (API v2)", "retrieved": date.today().isoformat(),
            "indicators": {k: v[0] for k, v in INDICATORS.items()}, "target": TARGET[0],
            "target_definition": "pertumbuhan PDB per kapita tahun t+1 pada baris tahun t",
            "cost_criteria": ["c3"], "years": [a.start, a.end], "rows": int(len(panel)),
            "entities": int(panel.iso3.nunique()), "min_years_frac": a.min_years_frac}
    with open(a.out.replace(".csv", "_datacard.json"), "w") as f:
        json.dump(card, f, indent=2)
    print(json.dumps(card, indent=2))


if __name__ == "__main__":
    main()
