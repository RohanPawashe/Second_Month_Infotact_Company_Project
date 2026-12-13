from pyspark.sql import functions as F

from sedona_session import get_sedona
from load_data import PROJECT_ROOT, load_pings, load_stores
from catchments import build_catchments, CATCHMENT_RADIUS_M
from spatial_join import join_pings_to_stores

COMMUTE_PINGS_PATH = str(PROJECT_ROOT / "data" / "commute_pings.parquet")
OUTPUT_DIR = str(PROJECT_ROOT / "data" / "commute_store_pings")


def add_daypart(df):
    hour = F.hour("ping_ts")
    return df.withColumn(
        "daypart",
        F.when(hour.between(7, 9), "Morning Rush")
        .when(hour.between(12, 14), "Lunch Peak")
        .when(hour.between(17, 19), "Evening Rush")
        .otherwise("Off-Peak"),
    )


if __name__ == "__main__":
    sedona = get_sedona()
    pings = load_pings(sedona, COMMUTE_PINGS_PATH)
    catchments = build_catchments(load_stores(sedona))

    store_pings = join_pings_to_stores(pings, catchments)

    print("Raw pings:", pings.count())
    print("Store pings:", store_pings.count())

    (
        add_daypart(store_pings)
        .groupBy("store_id")
        .pivot("daypart", ["Morning Rush", "Lunch Peak", "Evening Rush", "Off-Peak"])
        .count()
        .orderBy("store_id")
        .show()
    )

    (
        store_pings
        .withColumn("ping_ts", F.date_format("ping_ts", "yyyy-MM-dd HH:mm:ss"))
        .withColumn("catchment_radius_m", F.lit(CATCHMENT_RADIUS_M))
        .coalesce(1)
        .write.mode("overwrite")
        .parquet(OUTPUT_DIR)
    )

    check = sedona.read.parquet(OUTPUT_DIR)
    print("Rows written:", check.count())
    check.orderBy("store_id", "ping_ts").show(5, truncate=False)

    sedona.stop()