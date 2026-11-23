from pyspark.sql import functions as F

from sedona_session import get_sedona
from load_data import load_stores

CATCHMENT_RADIUS_M = 500
WGS84 = "EPSG:4326"
UTM_PUNE = "EPSG:32643"


def build_catchments(stores, radius_m=CATCHMENT_RADIUS_M):
    buffer_sql = (
        f"ST_Transform("
        f"ST_Buffer(ST_Transform(store_geom, '{WGS84}', '{UTM_PUNE}'), {radius_m}), "
        f"'{UTM_PUNE}', '{WGS84}')"
    )
    return stores.withColumn("catchment_geom", F.expr(buffer_sql))


if __name__ == "__main__":
    sedona = get_sedona()
    catchments = build_catchments(load_stores(sedona))

    catchments.select(
        "store_id",
        "store_name",
        F.expr("ST_GeometryType(catchment_geom)").alias("geom_type"),
        F.round(
            F.expr(f"ST_Area(ST_Transform(catchment_geom, '{WGS84}', '{UTM_PUNE}'))"), 0
        ).alias("area_m2"),
        F.round(
            F.expr("ST_DistanceSphere(store_geom, ST_PointN(ST_ExteriorRing(catchment_geom), 1))"), 1
        ).alias("edge_dist_m"),
    ).show(truncate=False)

    sedona.stop()