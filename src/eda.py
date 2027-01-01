"""Exploratory plots saved to reports/figures."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
FIG = ROOT / "reports" / "figures"
FIG.mkdir(parents=True, exist_ok=True)
df = pd.read_csv(ROOT / "data" / "processed" / "daily_generation.csv",
                 parse_dates=["date"])


def save(name):
    plt.tight_layout()
    plt.savefig(FIG / name, dpi=150)
    plt.close()


df.plot(x="date", y="thermal_oil", figsize=(10, 3.5), legend=False,
        title="Daily thermal oil generation (GWh)")
save("oil_over_time.png")

df.groupby(df["date"].dt.day_name())["thermal_oil"].mean().reindex(
    ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
).plot.bar(figsize=(7, 3.5), title="Mean oil generation by weekday (GWh)")
save("oil_by_weekday.png")

monthly = df.set_index("date")[["major_hydro", "coal", "thermal_oil", "solar"]].resample("MS").mean()
monthly.plot(figsize=(10, 3.5), title="Monthly mean daily generation (GWh)")
save("monthly_mix.png")
