from datetime import timedelta
from pathlib import Path

import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
STORES_PATH = PROJECT_ROOT / "data" / "stores.csv"
OUTPUT_PATH = PROJECT_ROOT / "data" / "commute_pings.parquet"

N_DEVICES = 500
DAYS = pd.date_range("2026-12-07", periods=5, freq="D")
PINGS_PER_DAY = 40
LAT_MIN, LAT_MAX = 18.458, 18.577
LON_MIN, LON_MAX = 73.799, 73.916
SEED = 42

HOUR_WEIGHTS = np.array([
    0.3, 0.3, 0.3, 0.3, 0.3, 0.5,
    1.0, 6.0, 6.0, 6.0, 1.0, 1.0,
    3.0, 3.0, 3.0, 1.0, 1.0, 6.0,
    6.0, 6.0, 1.0, 1.0, 0.5, 0.3,
])
HOUR_PROBS = HOUR_WEIGHTS / HOUR_WEIGHTS.sum()

NEAR_STORE_PROB = {"rush": 0.5, "lunch": 0.3, "other": 0.0}
NEAR_STORE_MAX_M = 450
METERS_PER_DEG_LAT = 111_320


def daypart(hour):
    if 7 <= hour <= 9 or 17 <= hour <= 19:
        return "rush"
    if 12 <= hour <= 14:
        return "lunch"
    return "other"


def point_near(rng, lat, lon, max_m):
    dist = max_m * np.sqrt(rng.random())
    angle = rng.random() * 2 * np.pi
    dlat = dist * np.cos(angle) / METERS_PER_DEG_LAT
    dlon = dist * np.sin(angle) / (METERS_PER_DEG_LAT * np.cos(np.radians(lat)))
    return lat + dlat, lon + dlon


def generate():
    rng = np.random.default_rng(SEED)
    stores = pd.read_csv(STORES_PATH)
    store_coords = stores[["LATITUDE", "LONGITUDE"]].to_numpy()

    rows = []
    for d in range(N_DEVICES):
        device_id = f"DEV_{d:04d}"
        morning_store, evening_store = rng.choice(len(store_coords), size=2, replace=False)

        for day in DAYS:
            n_pings = rng.poisson(PINGS_PER_DAY)
            hours = rng.choice(24, size=n_pings, p=HOUR_PROBS)

            for hour in hours:
                ts = day + timedelta(hours=int(hour), seconds=int(rng.integers(0, 3600)))
                part = daypart(hour)
                if rng.random() < NEAR_STORE_PROB[part]:
                    store = morning_store if hour < 12 else evening_store
                    lat, lon = point_near(rng, *store_coords[store], NEAR_STORE_MAX_M)
                else:
                    lat = rng.uniform(LAT_MIN, LAT_MAX)
                    lon = rng.uniform(LON_MIN, LON_MAX)

                rows.append((device_id, round(lat, 6), round(lon, 6), ts.strftime("%Y-%m-%dT%H:%M:%S")))

    return pd.DataFrame(rows, columns=["DeviceID", "Lat", "Long", "Timestamp"])


if __name__ == "__main__":
    pings = generate()
    pings.to_parquet(OUTPUT_PATH, index=False)

    hours = pd.to_datetime(pings["Timestamp"]).dt.hour
    print("Rows written:", len(pings))
    print("Devices:", pings["DeviceID"].nunique())
    print("From:", pings["Timestamp"].min(), " To:", pings["Timestamp"].max())
    print("Pings per hour:")
    print(hours.value_counts().sort_index().to_string())