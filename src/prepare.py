"""Merge the raw PUCSL exports into one clean daily dataset."""
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"

# clean name -> raw source columns that are added together
GROUPS = {
    "solar": ["Solar", "Rooftop Solar (Est.)", "Solar (Estimated)"],
    "mini_hydro": ["Mini Hydro (Telemetered)", "Mini Hydro (Estimated)"],
    "biomass": ["Biomass and Waste Heat"],
    "wind": ["Wind"],
    "major_hydro": ["Major Hydro"],
    "coal": ["Coal"],
    "thermal_oil": ["Oil (IPP)", "Oil (CEB)"],
    "battery": ["BESS"],
}


def load_year(path):
    df = pd.read_csv(path, na_values=["Data N/A"])
    df.columns = [c.replace(" (Energy in GWh/day)", "") for c in df.columns]
    return df.rename(columns={df.columns[0]: "date"})


def main():
    files = sorted(RAW.glob("pucsl_daily_*.csv"))
    raw = pd.concat([load_year(f) for f in files], ignore_index=True)
    raw["date"] = pd.to_datetime(raw["date"])
    raw = raw.sort_values("date").reset_index(drop=True)
    assert not raw["date"].duplicated().any(), "duplicate dates"
    assert (raw["date"].diff().dropna() == pd.Timedelta(days=1)).all(), "missing dates"

    clean = pd.DataFrame({"date": raw["date"]})
    for name, cols in GROUPS.items():
        present = [c for c in cols if c in raw.columns]
        # battery did not exist in 2025, so a missing value means zero output
        min_count = 0 if name == "battery" else 1
        clean[name] = raw[present].sum(axis=1, min_count=min_count).round(2)
    assert not clean.isna().any().any(), "unexpected missing values"

    weather = RAW / "weather_daily.csv"
    if weather.exists():
        clean = clean.merge(pd.read_csv(weather, parse_dates=["date"]),
                            on="date", how="left")

    out = ROOT / "data" / "processed" / "daily_generation.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    clean.to_csv(out, index=False)
    print(f"{len(clean)} rows, {clean.shape[1]} columns -> {out}")


if __name__ == "__main__":
    main()
