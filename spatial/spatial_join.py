from pyspark.sql import functions as F

from sedona_session import get_sedona
from load_data import load_pings, load_stores
from catchments import build_catchments

SNOWFLAKE_BASELINE = {
    "S001": (231, 5),
    "S002": (269, 8),
    "S003": (98, 4),
    "S004": (43, 1),
    "S005": (167, 4),
    "S006": (82, 3),
    "S007": (96, 3),
    "S008": (94, 3),
}


def join_pings_to_stores(pings, catchments):
    p = pings.alias("p")
    c = catchments.alias("c")
    joined = p.join(c, F.expr("ST_Contains(c.catchment_geom, p.ping_geom)"))
    return joined.select(
        F.col("c.store_id"),
        F.col("c.store_name"),
        F.col("p.device_id"),
        F.col("p.ping_ts"),
        F.col("p.latitude"),
        F.col("p.longitude"),
    )


def store_footfall(store_pings):
    return (
        store_pings
        .groupBy("store_id", "store_name")
        .agg(
            F.count("*").alias("ping_count"),
            F.countDistinct("device_id").alias("unique_devices"),
        )
        .orderBy("store_id")
    )


if __name__ == "__main__":
    sedona = get_sedona()
    pings = load_pings(sedona)
    catchments = build_catchments(load_stores(sedona))

    store_pings = join_pings_to_stores(pings, catchments)
    footfall = store_footfall(store_pings)

    baseline = sedona.createDataFrame(
        [(sid, sf_pings, sf_devices) for sid, (sf_pings, sf_devices) in SNOWFLAKE_BASELINE.items()],
        ["store_id", "sf_pings", "sf_devices"],
    )
    compare = (
        footfall.join(baseline, "store_id", "full")
        .withColumn("ping_diff", F.col("ping_count") - F.col("sf_pings"))
        .withColumn("device_diff", F.col("unique_devices") - F.col("sf_devices"))
        .orderBy("store_id")
    )
    compare.show(truncate=False)

    print("Total store-ping matches:", store_pings.count())
    store_pings.explain()

    sedona.stop()