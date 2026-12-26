
from pyspark.sql import functions as F
from pyspark.sql.types import (
    StructType,
    StructField,
    StringType,
    DoubleType,
)

from src.transformations.utils.spark_session import get_spark_session


def main():

    spark = get_spark_session("HCP_Silver_Transformation")

    input_path = "gs://morocco-food-intelligence-2027-data-lake/bronze/hcp/processed/hcp_food_cpi.csv"
    output_path = "gs://morocco-food-intelligence-2027-data-lake/silver/hcp/silver_hcp_food_cpi"

    # Define the source schema explicitly
    schema = StructType([
        StructField("city", StringType(), True),
        StructField("category_code", StringType(), True),
        StructField("category_label", StringType(), True),
        StructField("month", StringType(), True),
        StructField("cpi_index", DoubleType(), True),
    ])

    # Read source data
    df = (
        spark.read
        .option("header", True)
        .schema(schema)
        .csv(input_path)
    )

    print("Initial record count:", df.count())

    # Standardize column names and data types
    silver_df = (
        df
        .withColumnRenamed("category_label", "category_name")
        .withColumn("city", F.trim(F.col("city")))
        .withColumn("category_code", F.trim(F.col("category_code")))
        .withColumn("category_name", F.trim(F.col("category_name")))
        .withColumn("month", F.to_date(F.col("month"), "yyyy-MM-dd"))
        .withColumn("cpi_index", F.col("cpi_index").cast(DoubleType()))
        .dropDuplicates([
            "city",
            "category_code",
            "month"
        ])
    )

    print("Silver record count:", silver_df.count())

    # Check for missing values
    null_counts = silver_df.select([
        F.count(
            F.when(F.col(column).isNull(), column)
        ).alias(column)
        for column in silver_df.columns
    ])

    null_counts.show()

    # Display resulting schema
    silver_df.printSchema()

    # Write Silver dataset
    (
        silver_df.write
        .mode("overwrite")
        .parquet(output_path)
    )

    print(f"Silver dataset written to: {output_path}")

    spark.stop()


if __name__ == "__main__":
    main()
