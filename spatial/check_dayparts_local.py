from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parent.parent
RAW_PATH = PROJECT_ROOT / "data" / "commute_pings.parquet"
STORE_PINGS_DIR = PROJECT_ROOT / "data" / "commute_store_pings"

PEAK_HOURS = [7, 8, 9, 17, 18, 19]


def daypart(hour):
    if 7 <= hour <= 9:
        return "Morning Rush"
    if 12 <= hour <= 14:
        return "Lunch Peak"
    if 17 <= hour <= 19:
        return "Evening Rush"
    return "Off-Peak"


def has_spike(row):
    off_peak_per_hour = row["Off-Peak"] / 15
    return (row["Morning Rush"] / 3 >= 2 * off_peak_per_hour
            and row["Evening Rush"] / 3 >= 2 * off_peak_per_hour)


def result(ok):
    return "PASS" if ok else "FAIL"


if __name__ == "__main__":
    raw = pd.read_parquet(RAW_PATH)
    store_pings = pd.read_parquet(STORE_PINGS_DIR)

    raw["hour"] = pd.to_datetime(raw["Timestamp"]).dt.hour
    ts = pd.to_datetime(store_pings["ping_ts"])
    store_pings["date"] = ts.dt.date
    store_pings["daypart"] = ts.dt.hour.map(daypart)

    print("1. Row counts:", len(raw), "raw,", len(store_pings), "store pings")

    key = ["store_id", "device_id", "ping_ts", "latitude", "longitude"]
    dups = int(store_pings.duplicated(key).sum())
    print("2. Duplicates:", dups, result(dups == 0))

    top6 = sorted(raw["hour"].value_counts().head(6).index)
    print("3. Busiest hours:", top6, result(top6 == PEAK_HOURS))

    by_store = pd.crosstab(store_pings["store_id"], store_pings["daypart"])
    by_store["result"] = by_store.apply(has_spike, axis=1).map(result)
    print("4. Spike per store:")
    print(by_store.to_string())

    by_day = pd.crosstab(store_pings["date"], store_pings["daypart"])
    by_day["result"] = by_day.apply(has_spike, axis=1).map(result)
    print("5. Spike per day:")
    print(by_day.to_string())