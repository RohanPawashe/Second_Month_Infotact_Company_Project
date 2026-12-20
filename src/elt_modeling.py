import os
from pyspark.sql import functions as F
from pyspark.sql.window import Window
from src.spark_session import get_spark_session


def compute_commuter_trajectories(zoned_df):
    """Calculates step-by-step distance, time delta, and speed per device using Window functions."""
    df = zoned_df.withColumn("event_ts", F.to_timestamp("Timestamp"))

    device_window = Window.partitionBy("DeviceID").orderBy("event_ts")

    df = (
        df.withColumn("prev_lat", F.lag("Lat").over(device_window))
        .withColumn("prev_long", F.lag("Long").over(device_window))
        .withColumn("prev_ts", F.lag("event_ts").over(device_window))
        .withColumn("prev_zone_name", F.lag("zone_name").over(device_window))
    )

    # Haversine distance in kilometers (Earth radius = 6371.0 km)
    lat1 = F.radians(F.col("prev_lat"))
    lat2 = F.radians(F.col("Lat"))
    dlat = F.radians(F.col("Lat") - F.col("prev_lat"))
    dlong = F.radians(F.col("Long") - F.col("prev_long"))

    a = (
        F.pow(F.sin(dlat / 2), 2)
        + F.cos(lat1) * F.cos(lat2) * F.pow(F.sin(dlong / 2), 2)
    )
    distance_km = 2 * F.lit(6371.0) * F.asin(F.sqrt(a))

    df = df.withColumn(
        "step_distance_km",
        F.when(F.col("prev_lat").isNotNull(), F.round(distance_km, 4)).otherwise(0.0),
    ).withColumn(
        "time_diff_sec",
        F.when(
            F.col("prev_ts").isNotNull(),
            F.unix_timestamp("event_ts") - F.unix_timestamp("prev_ts"),
        ).otherwise(0),
    )

    df = df.withColumn(
        "speed_kmh",
        F.when(
            F.col("time_diff_sec") > 0,
            F.round((F.col("step_distance_km") / (F.col("time_diff_sec") / 3600.0)), 2),
        ).otherwise(0.0),
    )

    return df


def build_zone_summary(trajectories_df):
    """Aggregates commuter activity, total distance, and average speed by urban zone."""
    return (
        trajectories_df.groupBy("zone_id", "zone_name")
        .agg(
            F.count("*").alias("total_pings"),
            F.countDistinct("DeviceID").alias("unique_commuters"),
            F.round(F.sum("step_distance_km"), 2).alias("total_distance_km"),
            F.round(F.avg("speed_kmh"), 2).alias("avg_speed_kmh"),
        )
        .orderBy(F.desc("total_pings"))
    )


if __name__ == "__main__":
    input_path = "output/zoned_pings.parquet"
    if not os.path.exists(input_path):
        raise FileNotFoundError(
            f"{input_path} not found. Run 'python -m src.spatial_join' first."
        )

    spark = get_spark_session(local_mode=True)
    zoned_df = spark.read.parquet(input_path)

    trajectories_df = compute_commuter_trajectories(zoned_df)
    zone_summary_df = build_zone_summary(trajectories_df)

    print("Zone-level Mobility Summary:")
    zone_summary_df.show(truncate=False)

    trajectories_df.write.mode("overwrite").parquet("output/silver_trajectories.parquet")
    zone_summary_df.write.mode("overwrite").parquet("output/gold_zone_summary.parquet")
    print("Saved Silver and Gold ELT tables to output/.")
    spark.stop()