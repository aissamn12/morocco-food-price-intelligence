
from pyspark.sql import SparkSession


def get_spark_session(
    app_name: str = "MoroccoFoodPriceIntelligence"
) -> SparkSession:

    spark = (
        SparkSession.builder
        .appName(app_name)
        .master("local[*]")
        .config("spark.sql.session.timeZone", "Africa/Casablanca")
        .getOrCreate()
    )

    return spark
