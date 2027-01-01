"""Download daily rainfall for hydro catchment areas from Open-Meteo."""
import json
from pathlib import Path
from urllib.request import urlopen

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SITES = {
    "nuwara_eliya": (6.97, 80.77),  # upper Mahaweli / Kelani
    "ratnapura": (6.68, 80.40),     # Kalu / Walawe
    "kandy": (7.29, 80.63),         # Mahaweli
}
URL = ("https://archive-api.open-meteo.com/v1/archive?latitude={}&longitude={}"
       "&start_date=2025-01-01&end_date=2026-12-28"
       "&daily=precipitation_sum&timezone=Asia%2FColombo")

columns = []
for name, (lat, lon) in SITES.items():
    with urlopen(URL.format(lat, lon), timeout=60) as response:
        daily = json.load(response)["daily"]
    columns.append(pd.Series(daily["precipitation_sum"],
                             index=pd.to_datetime(daily["time"]),
                             name=f"rain_{name}"))

out = ROOT / "data" / "raw" / "weather_daily.csv"
pd.concat(columns, axis=1).rename_axis("date").to_csv(out)
print("Saved", out)
