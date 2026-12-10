import json
import time
from urllib.request import urlopen

from pyspark.sql import functions as F
from sedona.spark import SedonaContext

from sedona_session import SEDONA_PACKAGES
from load_data import load_pings, load_stores
from catchments import build_catchments, CATCHMENT_RADIUS_M

LAT_MIN, LAT_MAX = 18.458, 18.577
LON_MIN, LON_MAX = 73.799, 73.916
DAY_START = "2026-11-15 00:00:00"
EDGE_BAND_M = 5
BOUNDARY_TOLERANCE_M = 3
DRIVER_MEMORY = "2g"
AUDIT_SIZES = [1_000_000, 2_000_000, 5_000_000]
REAL_EXPECTED_HITS = 1076
MB = 1024 * 1024

RESULT_COLUMNS = [
    "run", "pings", "polygon_hits", "circle_hits", "max_hit_m", "min_miss_m",
    "wrong_pairs", "seconds", "heap_peak_mb", "spill_mb",
]


def get_audit_session():
    spark = (
        SedonaContext.builder()
        .appName("geopulse-spatial-audit")
        .master("local[*]")
        .config("spark.jars.packages", SEDONA_PACKAGES)
        .config("spark.driver.memory", DRIVER_MEMORY)
        .config("spark.sql.shuffle.partitions", "8")
        .getOrCreate()
    )
    sedona = SedonaContext.create(spark)
    sedona.sparkContext.setLogLevel("WARN")
    return sedona


def make_synthetic_pings(sedona, n_points, n_devices=5000, seed=42):
    return (
        sedona.range(n_points)
        .withColumn("device_id", F.concat(F.lit("D"), (F.col("id") % n_devices).cast("string")))
        .withColumn("latitude", F.lit(LAT_MIN) + F.rand(seed) * (LAT_MAX - LAT_MIN))
        .withColumn("longitude", F.lit(LON_MIN) + F.rand(seed + 1) * (LON_MAX - LON_MIN))
        .withColumn("ping_ts", F.timestamp_seconds(F.unix_timestamp(F.lit(DAY_START)) + (F.rand(seed + 2) * 86400).cast("long")))
        .withColumn("ping_geom", F.expr("ST_Point(longitude, latitude)"))
        .withColumnRenamed("id", "ping_id")
    )


def audit_catchments(catchments):
    return catchments.select(
        "store_id",
        F.expr("ST_GeometryType(catchment_geom)").alias("geom_type"),
        F.expr("ST_IsValid(catchment_geom)").alias("is_valid"),
        F.expr("ST_Contains(catchment_geom, store_geom)").alias("contains_store"),
    )


def sedona_join(pings, catchments):
    p = pings.alias("p")
    c = catchments.alias("c")
    return (
        p.join(c, F.expr("ST_Contains(c.catchment_geom, p.ping_geom)"))
        .select("c.store_id", "p.ping_id")
    )


def join_strategy(pings, catchments):
    plan = sedona_join(pings, catchments)._jdf.queryExecution().executedPlan().toString()
    return [line.strip() for line in plan.splitlines() if "Join" in line]


def correctness_audit(pings, catchments, radius_m=CATCHMENT_RADIUS_M):
    p = pings.alias("p")
    c = catchments.alias("c")

    polygon_hits = sedona_join(pings, catchments).withColumn("in_polygon", F.lit(True))

    near_pairs = (
        p.crossJoin(F.broadcast(c))
        .select(
            F.col("c.store_id"),
            F.col("p.ping_id"),
            F.expr("ST_DistanceSpheroid(p.ping_geom, c.store_geom)").alias("dist_m"),
        )
        .filter(F.col("dist_m") <= radius_m + EDGE_BAND_M)
    )

    return (
        polygon_hits.join(near_pairs, ["store_id", "ping_id"], "full")
        .fillna(False, subset=["in_polygon"])
        .withColumn("in_circle", F.coalesce(F.col("dist_m") <= radius_m, F.lit(False)))
    )


def heap_pools(sedona):
    jvm = sedona.sparkContext._jvm
    pools = jvm.java.lang.management.ManagementFactory.getMemoryPoolMXBeans()
    return [pool for pool in pools if pool.getType().toString() == "Heap memory"]


def reset_heap_peak(sedona):
    sedona.sparkContext._jvm.java.lang.System.gc()
    for pool in heap_pools(sedona):
        pool.resetPeakUsage()


def heap_peak_mb(sedona):
    return round(sum(pool.getPeakUsage().getUsed() for pool in heap_pools(sedona)) / MB)


def heap_max_mb(sedona):
    jvm = sedona.sparkContext._jvm
    heap = jvm.java.lang.management.ManagementFactory.getMemoryMXBean().getHeapMemoryUsage()
    return round(heap.getMax() / MB)


def spill_mb(sedona, job_group):
    sc = sedona.sparkContext
    base = f"{sc.uiWebUrl}/api/v1/applications/{sc.applicationId}"
    jobs = json.load(urlopen(f"{base}/jobs"))
    stage_ids = {s for job in jobs if job.get("jobGroup") == job_group for s in job["stageIds"]}
    spilled = 0
    for stage_id in stage_ids:
        for attempt in json.load(urlopen(f"{base}/stages/{stage_id}")):
            spilled += attempt["memoryBytesSpilled"] + attempt["diskBytesSpilled"]
    return round(spilled / MB, 1)


def run_audit(sedona, run_name, pings, catchments):
    sedona.sparkContext.setJobGroup(run_name, run_name)
    reset_heap_peak(sedona)
    start = time.time()

    pings = pings.cache()
    n_pings = pings.count()
    audit = correctness_audit(pings, catchments)
    in_polygon, in_circle, dist = F.col("in_polygon"), F.col("in_circle"), F.col("dist_m")
    far_hit = in_polygon & (dist.isNull() | (dist > CATCHMENT_RADIUS_M + BOUNDARY_TOLERANCE_M))
    deep_miss = ~in_polygon & (dist < CATCHMENT_RADIUS_M - BOUNDARY_TOLERANCE_M)
    row = audit.agg(
        F.sum(in_polygon.cast("int")).alias("polygon_hits"),
        F.sum(in_circle.cast("int")).alias("circle_hits"),
        F.max(F.when(in_polygon, dist)).alias("max_hit_m"),
        F.min(F.when(~in_polygon, dist)).alias("min_miss_m"),
        F.sum((far_hit | deep_miss).cast("int")).alias("wrong_pairs"),
    ).first()

    seconds = round(time.time() - start, 1)
    peak = heap_peak_mb(sedona)
    pings.unpersist()
    time.sleep(2)

    return (
        run_name, n_pings, row["polygon_hits"], row["circle_hits"],
        round(row["max_hit_m"], 2), round(row["min_miss_m"], 2), row["wrong_pairs"],
        seconds, peak, spill_mb(sedona, run_name),
    )


if __name__ == "__main__":
    sedona = get_audit_session()
    catchments = build_catchments(load_stores(sedona)).cache()

    print("=== 1. Catchment geometry audit ===")
    audit_catchments(catchments).show()

    print("=== 2. Join strategy ===")
    for line in join_strategy(make_synthetic_pings(sedona, 1000), catchments):
        print(line)

    print("=== 3. Correctness + memory audit ===")
    real_pings = load_pings(sedona).withColumn("ping_id", F.monotonically_increasing_id())
    results = [run_audit(sedona, "real_20k", real_pings, catchments)]
    for n in AUDIT_SIZES:
        synthetic = make_synthetic_pings(sedona, n)
        results.append(run_audit(sedona, f"synthetic_{n // 1_000_000}M", synthetic, catchments))

    print(f"Driver heap limit: {heap_max_mb(sedona)} MB")
    print(" | ".join(RESULT_COLUMNS))
    for r in results:
        print(" | ".join(str(value) for value in r))

    real_ok = results[0][2] == REAL_EXPECTED_HITS
    no_wrong_pairs = all(r[6] == 0 for r in results)
    no_spill = all(r[9] == 0 for r in results)
    print("Real data matches Week 2 (1076):", real_ok)
    print(f"No wrong pairs beyond {BOUNDARY_TOLERANCE_M} m of the edge:", no_wrong_pairs)
    print("No memory spill to disk:", no_spill)
    print("AUDIT PASSED" if real_ok and no_wrong_pairs and no_spill else "AUDIT FAILED")

    sedona.stop()