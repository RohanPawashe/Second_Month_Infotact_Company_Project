import json
import os
from pyspark.sql import SparkSession

def get_spark_session(config_path="configs/cluster_config.json", local_mode=True):
    """Initializes a configured SparkSession for local or distributed execution."""
    with open(config_path, "r") as f:
        config = json.load(f)

    builder = SparkSession.builder.appName(config["cluster_name"])

    if local_mode:
        builder = builder.master("local[*]")

    for key, value in config.get("spark_conf", {}).items():
        builder = builder.config(key, value)

    # Cloud storage connector settings (GCS / S3 compatible)
    builder = builder.config(
        "spark.hadoop.fs.gs.impl",
        "com.google.cloud.hadoop.fs.gcs.GoogleHadoopFileSystem",
    )

    spark = builder.getOrCreate()
    spark.sparkContext.setLogLevel("WARN")
    return spark


def load_raw_pings(spark, input_path="output/raw_pings.parquet"):
    """Reads raw Parquet commuter pings into a Spark DataFrame."""
    if not input_path.startswith(("gs://", "s3a://")) and not os.path.exists(input_path):
        raise FileNotFoundError(f"Input dataset not found at: {input_path}")
    return spark.read.parquet(input_path)


if __name__ == "__main__":
    spark = get_spark_session(local_mode=True)
    df = load_raw_pings(spark)
    print(f"Loaded {df.count()} rows into Spark DataFrame.")
    df.printSchema()
    df.show(5, truncate=False)
    spark.stop()