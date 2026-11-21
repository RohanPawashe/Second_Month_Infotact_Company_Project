import pytest
from pyspark.sql import SparkSession
from src.spatial_join import get_urban_zones_df, assign_zones
from src.elt_modeling import compute_commuter_trajectories, build_zone_summary


@pytest.fixture(scope="session")
def spark():
    session = (
        SparkSession.builder.master("local[1]")
        .appName("geopulse-elt-tests")
        .config("spark.sql.shuffle.partitions", "2")
        .getOrCreate()
    )
    session.sparkContext.setLogLevel("ERROR")
    yield session
    session.stop()


def test_spatial_join_zone_classification(spark):
    sample_pings = [
        ("DEV_001", 18.5000, 73.8200, "2026-11-18T08:00:00"),  # Kothrud_KarveNagar (Z01)
        ("DEV_001", 18.5020, 73.8220, "2026-11-18T08:05:00"),  # Kothrud_KarveNagar (Z01)
        ("DEV_002", 19.0000, 74.0000, "2026-11-18T08:00:00"),  # Unclassified_Suburb (Z99)
    ]
    pings_df = spark.createDataFrame(
        sample_pings, ["DeviceID", "Lat", "Long", "Timestamp"]
    )
    zones_df = get_urban_zones_df(spark)

    result_df = assign_zones(pings_df, zones_df)
    rows = {row["DeviceID"] + "_" + row["Timestamp"]: row["zone_id"] for row in result_df.collect()}

    assert rows["DEV_001_2026-11-18T08:00:00"] == "Z01"
    assert rows["DEV_002_2026-11-18T08:00:00"] == "Z99"


def test_elt_trajectories_and_zone_summary(spark):
    sample_pings = [
        ("DEV_001", 18.5000, 73.8200, "2026-11-18T08:00:00"),
        ("DEV_001", 18.5050, 73.8250, "2026-11-18T08:06:00"),
    ]
    pings_df = spark.createDataFrame(
        sample_pings, ["DeviceID", "Lat", "Long", "Timestamp"]
    )
    zoned_df = assign_zones(pings_df, get_urban_zones_df(spark))
    trajectories_df = compute_commuter_trajectories(zoned_df)

    traj_rows = trajectories_df.orderBy("Timestamp").collect()
    assert traj_rows[0]["step_distance_km"] == 0.0
    assert traj_rows[1]["step_distance_km"] > 0.0
    assert traj_rows[1]["speed_kmh"] > 0.0

    summary_df = build_zone_summary(trajectories_df)
    summary_rows = summary_df.collect()
    assert len(summary_rows) == 1
    assert summary_rows[0]["zone_id"] == "Z01"
    assert summary_rows[0]["total_pings"] == 2
    assert summary_rows[0]["unique_commuters"] == 1