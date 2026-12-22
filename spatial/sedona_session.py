from sedona.spark import SedonaContext

SEDONA_PACKAGES = ",".join([
    "org.apache.sedona:sedona-spark-shaded-3.5_2.12:1.7.1",
    "org.datasyslab:geotools-wrapper:1.7.1-28.5",
])


def get_sedona(app_name="geopulse-spatial"):
    config = (
        SedonaContext.builder()
        .appName(app_name)
        .master("local[*]")
        .config("spark.jars.packages", SEDONA_PACKAGES)
        .config("spark.sql.shuffle.partitions", "8")
        .getOrCreate()
    )
    sedona = SedonaContext.create(config)
    sedona.sparkContext.setLogLevel("WARN")
    return sedona


if __name__ == "__main__":
    sedona = get_sedona()
    print("Spark version:", sedona.version)
    sedona.sql(
        "SELECT ST_AsText(ST_Point(73.8410, 18.5250)) AS fc_road_store"
    ).show(truncate=False)
    sedona.stop()