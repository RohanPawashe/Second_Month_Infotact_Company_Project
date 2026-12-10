from pyspark.sql import functions as F

from sedona_session import get_sedona

LAT_MIN, LAT_MAX = 18.458, 18.577
LON_MIN, LON_MAX = 73.799, 73.916
DAY_START = "2026-11-15 00:00:00"


def make_synthetic_pings(sedona, n_points, n_devices=5000, seed=42):
    return (
        sedona.range(n_points)
        .withColumn("device_id", F.concat(F.lit("D"), (F.col("id") % n_devices).cast("string")))
        .withColumn("latitude", F.lit(LAT_MIN) + F.rand(seed) * (LAT_MAX - LAT_MIN))
        .withColumn("longitude", F.lit(LON_MIN) + F.rand(seed + 1) * (LON_MAX - LON_MIN))
                .withColumn("ping_ts", F.timestamp_seconds(F.unix_timestamp(F.lit(DAY_START)) + (F.rand(seed + 2) * 86400).cast("long")))
        .withColumn("ping_geom", F.expr("ST_Point(longitude, latitude)"))
        .drop("id")
    )


if __name__ == "__main__":
    sedona = get_sedona("geopulse-spatial-audit")
    pings = make_synthetic_pings(sedona, 1_000_000)
    print("Synthetic pings:", pings.count())
    pings.show(5, truncate=False)
    sedona.stop()