from pathlib import Path

from pyspark.sql import functions as F

from sedona_session import get_sedona

PROJECT_ROOT = Path(__file__).resolve().parent.parent
PINGS_PATH = str(PROJECT_ROOT / "data" / "raw_pings.parquet")
STORES_PATH = str(PROJECT_ROOT / "data" / "stores.csv")


def load_pings(sedona, path=PINGS_PATH):
    pings = sedona.read.parquet(path)
    return (
        pings
        .withColumn("ping_ts", F.to_timestamp("Timestamp"))
        .withColumn("ping_geom", F.expr("ST_Point(Long, Lat)"))
        .select(
            F.col("DeviceID").alias("device_id"),
            "ping_ts",
            F.col("Lat").alias("latitude"),
            F.col("Long").alias("longitude"),
            "ping_geom",
        )
    )


def load_stores(sedona):
    stores = (
        sedona.read
        .option("header", True)
        .option("inferSchema", True)
        .csv(STORES_PATH)
    )
    stores = stores.toDF(*[c.lower() for c in stores.columns])
    return stores.withColumn("store_geom", F.expr("ST_Point(longitude, latitude)"))


if __name__ == "__main__":
    sedona = get_sedona()
    pings = load_pings(sedona)
    stores = load_stores(sedona)

    print("Pings:", pings.count())
    print("Pings with bad timestamp:", pings.filter(F.col("ping_ts").isNull()).count())
    print("Stores:", stores.count())

    pings.printSchema()
    pings.show(3, truncate=False)
    stores.select(
        "store_id",
        "store_name",
        F.expr("ST_AsText(store_geom)").alias("store_wkt"),
    ).show(truncate=False)

    sedona.stop()