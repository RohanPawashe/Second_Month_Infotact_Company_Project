import argparse
import logging
from pyspark.sql import SparkSession, DataFrame
from pyspark.sql import functions as F
from pyspark.sql.window import Window

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
)
logger = logging.getLogger("spatial_cannibalization")


def build_spark_session(app_name: str = "SpatialCannibalizationPipeline") -> SparkSession:
    """Create a SparkSession configured for spatial analytics."""
    return (
        SparkSession.builder.appName(app_name)
        .config("spark.sql.adaptive.enabled", "true")
        .config("spark.sql.shuffle.partitions", "200")
        .getOrCreate()
    )


def load_inputs(
    spark: SparkSession, events_path: str, stores_path: str, event_date: str
) -> tuple[DataFrame, DataFrame]:
    """Load event and store master datasets filtered to the target EVENT_DATE."""
    events_df = (
        spark.read.parquet(events_path)
        .filter(F.col("EVENT_DATE") == F.lit(event_date))
        .select(
            F.col("EVENT_DATE"),
            F.col("STORE_ID").cast("string"),
            F.col("H3_INDEX_RES8").cast("string"),
            F.col("ORDERS").cast("double"),
            F.col("GROSS_REVENUE").cast("double"),
            F.col("UNIQUE_CUSTOMERS").cast("long"),
        )
    )

    stores_df = (
        spark.read.parquet(stores_path)
        .select(
            F.col("STORE_ID").cast("string"),
            F.col("BRAND_NAME").cast("string"),
            F.col("IS_SISTER_BRAND").cast("boolean"),
            F.col("ACTIVE_FLAG").cast("boolean"),
            F.col("H3_INDEX_RES8").cast("string"),
        )
        .filter(F.col("ACTIVE_FLAG") == F.lit(True))
    )

    return events_df, stores_df


def compute_h3_cell_metrics(events_df: DataFrame, stores_df: DataFrame) -> DataFrame:
    """Aggregate demand per (EVENT_DATE, H3_INDEX_RES8, STORE_ID) and enrich with store metadata."""
    cell_demand = (
        events_df.groupBy("EVENT_DATE", "H3_INDEX_RES8", "STORE_ID")
        .agg(
            F.sum("ORDERS").alias("CELL_ORDERS"),
            F.sum("GROSS_REVENUE").alias("CELL_REVENUE"),
            F.sum("UNIQUE_CUSTOMERS").alias("CELL_CUSTOMERS"),
        )
        .join(
            stores_df.select("STORE_ID", "BRAND_NAME", "IS_SISTER_BRAND").dropDuplicates(["STORE_ID"]),
            on="STORE_ID",
            how="left",
        )
    )
    return cell_demand


def compute_cannibalization_pairs(cell_demand: DataFrame) -> DataFrame:
    """
    Self-join stores sharing the same (EVENT_DATE, H3_INDEX_RES8) to measure
    overlap and cannibalization impact from sister or competing stores.
    """
    focal = cell_demand.alias("f")
    peer = cell_demand.alias("p")

    cell_totals = (
        cell_demand.groupBy("EVENT_DATE", "H3_INDEX_RES8")
        .agg(
            F.sum("CELL_ORDERS").alias("TOTAL_CELL_ORDERS"),
            F.sum("CELL_REVENUE").alias("TOTAL_CELL_REVENUE"),
        )
        .alias("t")
    )

    pairs_df = (
        focal.join(
            peer,
            on=(
                (F.col("f.EVENT_DATE") == F.col("p.EVENT_DATE"))
                & (F.col("f.H3_INDEX_RES8") == F.col("p.H3_INDEX_RES8"))
                & (F.col("f.STORE_ID") != F.col("p.STORE_ID"))
            ),
            how="inner",
        )
        .join(
            cell_totals,
            on=(
                (F.col("f.EVENT_DATE") == F.col("t.EVENT_DATE"))
                & (F.col("f.H3_INDEX_RES8") == F.col("t.H3_INDEX_RES8"))
            ),
            how="inner",
        )
        .select(
            F.col("f.EVENT_DATE").alias("EVENT_DATE"),
            F.col("f.H3_INDEX_RES8").alias("H3_INDEX_RES8"),
            F.col("f.STORE_ID").alias("STORE_ID"),
            F.col("f.BRAND_NAME").alias("STORE_BRAND"),
            F.col("p.STORE_ID").alias("COMPETITOR_OR_SISTER_STORE_ID"),
            F.col("p.BRAND_NAME").alias("PEER_BRAND"),
            F.when(F.col("p.IS_SISTER_BRAND") == F.lit(True), F.lit("SISTER_STORE"))
            .otherwise(F.lit("COMPETITOR_STORE"))
            .alias("PEER_RELATIONSHIP"),
            F.col("f.CELL_ORDERS").alias("FOCAL_ORDERS"),
            F.col("p.CELL_ORDERS").alias("PEER_ORDERS"),
            F.col("f.CELL_REVENUE").alias("FOCAL_REVENUE"),
            F.col("p.CELL_REVENUE").alias("PEER_REVENUE"),
            F.col("t.TOTAL_CELL_ORDERS").alias("TOTAL_CELL_ORDERS"),
            F.col("t.TOTAL_CELL_REVENUE").alias("TOTAL_CELL_REVENUE"),
            F.round(
                F.when(
                    F.col("t.TOTAL_CELL_REVENUE") > 0,
                    F.col("p.CELL_REVENUE") / F.col("t.TOTAL_CELL_REVENUE"),
                ).otherwise(F.lit(0.0)),
                4,
            ).alias("PEER_REVENUE_SHARE"),
            F.round(
                F.when(
                    (F.col("f.CELL_REVENUE") + F.col("p.CELL_REVENUE")) > 0,
                    F.least(F.col("f.CELL_REVENUE"), F.col("p.CELL_REVENUE"))
                    / F.greatest(F.col("f.CELL_REVENUE"), F.col("p.CELL_REVENUE")),
                ).otherwise(F.lit(0.0)),
                4,
            ).alias("CANNIBALIZATION_INTENSITY_INDEX"),
        )
    )

    rank_window = Window.partitionBy("EVENT_DATE", "H3_INDEX_RES8", "STORE_ID").orderBy(
        F.desc("PEER_REVENUE_SHARE"),
        F.asc("COMPETITOR_OR_SISTER_STORE_ID"),
    )

    return pairs_df.withColumn("PEER_RANK_IN_CELL", F.row_number().over(rank_window))


def write_output(result_df: DataFrame, output_path: str, event_date: str) -> None:
    """Write partitioned parquet output idempotently for the target EVENT_DATE."""
    logger.info(
        "Writing spatial cannibalization output for EVENT_DATE=%s to %s",
        event_date,
        output_path,
    )
    (
        result_df.withColumn("EVENT_DATE", F.to_date(F.col("EVENT_DATE")))
        .write.mode("overwrite")
        .partitionBy("EVENT_DATE")
        .parquet(output_path)
    )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run PySpark spatial cannibalization job.")
    parser.add_argument("--events-path", required=True, help="Path to input events parquet dataset.")
    parser.add_argument("--stores-path", required=True, help="Path to input stores master parquet dataset.")
    parser.add_argument("--output-path", required=True, help="Path to write spatial cannibalization output.")
    parser.add_argument("--event-date", required=True, help="Target event date (YYYY-MM-DD).")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    spark = build_spark_session()
    try:
        events_df, stores_df = load_inputs(
            spark, args.events_path, args.stores_path, args.event_date
        )
        cell_demand = compute_h3_cell_metrics(events_df, stores_df)
        result_df = compute_cannibalization_pairs(cell_demand)
        write_output(result_df, args.output_path, args.event_date)
        logger.info("Completed spatial cannibalization job for %s", args.event_date)
    finally:
        spark.stop()


if __name__ == "__main__":
    main()