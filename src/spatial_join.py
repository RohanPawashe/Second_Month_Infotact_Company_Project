from pyspark.sql import functions as F
from pyspark.sql.types import StructType, StructField, StringType, DoubleType
from src.spark_session import get_spark_session, load_raw_pings


def get_urban_zones_df(spark):
    """Creates a reference Spark DataFrame of urban bounding-box zones."""
    schema = StructType([
        StructField("zone_id", StringType(), False),
        StructField("zone_name", StringType(), False),
        StructField("min_lat", DoubleType(), False),
        StructField("max_lat", DoubleType(), False),
        StructField("min_long", DoubleType(), False),
        StructField("max_long", DoubleType(), False),
    ])

    zones_data = [
        ("Z01", "Kothrud_KarveNagar", 18.4850, 18.5150, 73.8050, 73.8350),
        ("Z02", "Shivajinagar_Deccan", 18.5150, 18.5400, 73.8350, 73.8600),
        ("Z03", "Hinjawadi_IT_Park", 18.5750, 18.6100, 73.7150, 73.7550),
        ("Z04", "Magarpatta_Hadapsar", 18.4950, 18.5300, 73.9150, 73.9500),
    ]
    return spark.createDataFrame(zones_data, schema=schema)


def assign_zones(pings_df, zones_df):
    """Performs a broadcast spatial join to classify GPS pings into urban zones."""
    joined_df = pings_df.join(
        F.broadcast(zones_df),
        on=(
            (pings_df["Lat"] >= zones_df["min_lat"])
            & (pings_df["Lat"] < zones_df["max_lat"])
            & (pings_df["Long"] >= zones_df["min_long"])
            & (pings_df["Long"] < zones_df["max_long"])
        ),
        how="left",
    )

    return (
        joined_df
        .withColumn("zone_id", F.coalesce(F.col("zone_id"), F.lit("Z99")))
        .withColumn("zone_name", F.coalesce(F.col("zone_name"), F.lit("Unclassified_Suburb")))
        .drop("min_lat", "max_lat", "min_long", "max_long")
    )


if __name__ == "__main__":
    spark = get_spark_session(local_mode=True)
    raw_df = load_raw_pings(spark)
    zones_df = get_urban_zones_df(spark)

    enriched_df = assign_zones(raw_df, zones_df)
    print("Zone distribution across 20,000 pings:")
    enriched_df.groupBy("zone_id", "zone_name").count().orderBy(F.desc("count")).show(truncate=False)

    enriched_df.write.mode("overwrite").parquet("output/zoned_pings.parquet")
    print("Saved enriched dataset to output/zoned_pings.parquet")
    spark.stop()