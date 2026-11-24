from pyspark.sql import functions as F

from sedona_session import get_sedona
from load_data import PROJECT_ROOT, load_pings, load_stores
from catchments import build_catchments, CATCHMENT_RADIUS_M
from spatial_join import join_pings_to_stores

OUTPUT_DIR = str(PROJECT_ROOT / "data" / "store_pings")


if __name__ == "__main__":
    sedona = get_sedona()
    pings = load_pings(sedona)
    catchments = build_catchments(load_stores(sedona))

    store_pings = (
        join_pings_to_stores(pings, catchments)
        .withColumn("ping_ts", F.date_format("ping_ts", "yyyy-MM-dd HH:mm:ss"))
        .withColumn("catchment_radius_m", F.lit(CATCHMENT_RADIUS_M))
    )

    store_pings.coalesce(1).write.mode("overwrite").parquet(OUTPUT_DIR)

    check = sedona.read.parquet(OUTPUT_DIR)
    print("Rows written:", check.count())
    check.printSchema()
    check.orderBy("store_id", "ping_ts").show(5, truncate=False)

    sedona.stop()