
from pyspark.sql import functions as F
from pyspark.sql.types import (
    StructType,
    StructField,
    StringType,
    DoubleType,
    IntegerType,
)

from src.transformations.utils.spark_session import get_spark_session


def main():

    spark = get_spark_session("OpenMeteo_Silver_Transformation")

    input_path = "gs://morocco-food-intelligence-2027-data-lake/bronze/open_meteo/processed/weather_monthly.csv"
    output_path = "gs://morocco-food-intelligence-2027-data-lake/silver/open_meteo/silver_weather_monthly"

    # 1. Define the source schema explicitly
    schema = StructType([
        StructField("city", StringType(), True),
        StructField("month", StringType(), True),
        StructField("temp_mean", DoubleType(), True),
        StructField("temp_max", DoubleType(), True),
        StructField("temp_min", DoubleType(), True),
        StructField("precipitation", DoubleType(), True),
        StructField("observation_days", IntegerType(), True),
    ])

    # 2. Read source data
    df = (
        spark.read
        .option("header", True)
        .schema(schema)
        .csv(input_path)
    )

    print("Initial record count:", df.count())

    # 3. Clean and standardize columns
    silver_df = (
        df
        .withColumn("city", F.trim(F.col("city")))
        .withColumn(
            "month",
            F.to_date(F.concat(F.col("month"), F.lit("-01")), "yyyy-MM-dd")
        )
        .withColumn("temp_mean", F.col("temp_mean").cast(DoubleType()))
        .withColumn("temp_max", F.col("temp_max").cast(DoubleType()))
        .withColumn("temp_min", F.col("temp_min").cast(DoubleType()))
        .withColumn("precipitation", F.col("precipitation").cast(DoubleType()))
        .withColumn("observation_days", F.col("observation_days").cast(IntegerType()))
        .dropDuplicates(["city", "month"])
    )

    print("Silver record count:", silver_df.count())

    # 4. Check missing values
    null_counts = silver_df.select([
        F.count(
            F.when(F.col(column).isNull(), column)
        ).alias(column)
        for column in silver_df.columns
    ])

    print("Null values per column:")
    null_counts.show()

    # 5. Validate temperature consistency
    invalid_temperatures = silver_df.filter(
        (F.col("temp_min") > F.col("temp_mean")) |
        (F.col("temp_mean") > F.col("temp_max"))
    )

    print("Records with inconsistent temperatures:", invalid_temperatures.count())

    # 6. Display schema and sample records
    silver_df.printSchema()
    silver_df.show(5, truncate=False)

    # 7. Write Silver dataset as Parquet
    (
        silver_df.write
        .mode("overwrite")
        .parquet(output_path)
    )

    print(f"Silver dataset written to: {output_path}")

    spark.stop()


if __name__ == "__main__":
    main()
