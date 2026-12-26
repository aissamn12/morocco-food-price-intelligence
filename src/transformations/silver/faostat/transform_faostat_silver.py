
from pyspark.sql import functions as F
from pyspark.sql.types import (
    StructType,
    StructField,
    StringType,
    IntegerType,
    DoubleType,
)

from src.transformations.utils.spark_session import get_spark_session


def main():

    spark = get_spark_session("FAOSTAT_Silver_Transformation")

    input_path = "gs://morocco-food-intelligence-2027-data-lake/bronze/faostat/processed/morocco_agricultural_production.csv"
    output_path = "gs://morocco-food-intelligence-2027-data-lake/silver/faostat/silver_morocco_agricultural_production"
    # 1. Define the source schema explicitly
    schema = StructType([
        StructField("Area Code", IntegerType(), True),
        StructField("Area Code (M49)", StringType(), True),
        StructField("Area", StringType(), True),
        StructField("Item Code", IntegerType(), True),
        StructField("Item Code (CPC)", StringType(), True),
        StructField("Item", StringType(), True),
        StructField("Element Code", IntegerType(), True),
        StructField("Element", StringType(), True),
        StructField("Year Code", IntegerType(), True),
        StructField("Year", IntegerType(), True),
        StructField("Unit", StringType(), True),
        StructField("Value", DoubleType(), True),
        StructField("Flag", StringType(), True),
        StructField("Note", StringType(), True),
    ])

    # 2. Read source data
    df = (
        spark.read
        .option("header", True)
        .schema(schema)
        .csv(input_path)
    )

    print("Initial record count:", df.count())

    # 3. Rename columns and standardize data
    silver_df = (
        df
        .withColumnRenamed("Area Code", "area_code")
        .withColumnRenamed("Area Code (M49)", "area_code_m49")
        .withColumnRenamed("Area", "area")
        .withColumnRenamed("Item Code", "item_code")
        .withColumnRenamed("Item Code (CPC)", "item_code_cpc")
        .withColumnRenamed("Item", "item")
        .withColumnRenamed("Element Code", "element_code")
        .withColumnRenamed("Element", "element")
        .withColumnRenamed("Year Code", "year_code")
        .withColumnRenamed("Year", "year")
        .withColumnRenamed("Unit", "unit")
        .withColumnRenamed("Value", "value")
        .withColumnRenamed("Flag", "flag")
        .withColumnRenamed("Note", "note")

        # Clean string columns
        .withColumn("area_code_m49", F.trim(F.col("area_code_m49")))
        .withColumn(
            "area_code_m49",
            F.regexp_replace(F.col("area_code_m49"), "^'", "")
        )
        .withColumn("item_code_cpc", F.trim(F.col("item_code_cpc")))
        .withColumn(
            "item_code_cpc",
            F.regexp_replace(F.col("item_code_cpc"), "^'", "")
        )
        .withColumn("area", F.trim(F.col("area")))
        .withColumn("item", F.trim(F.col("item")))
        .withColumn("element", F.trim(F.col("element")))
        .withColumn("unit", F.trim(F.col("unit")))
        .withColumn("flag", F.trim(F.col("flag")))
        .withColumn("note", F.trim(F.col("note")))
    )

    # 4. Remove exact duplicate records
    silver_df = silver_df.dropDuplicates()

    print("Silver record count:", silver_df.count())

    # 5. Check missing values
    null_counts = silver_df.select([
        F.count(
            F.when(F.col(column).isNull(), column)
        ).alias(column)
        for column in silver_df.columns
    ])

    print("Null values per column:")
    null_counts.show()

    # 6. Data-quality checks

    # Check records with negative values
    negative_values = silver_df.filter(F.col("value") < 0)

    print("Negative values:", negative_values.count())

    # Check records with missing values
    missing_values = silver_df.filter(
        F.col("area").isNull() |
        F.col("item").isNull() |
        F.col("element").isNull() |
        F.col("year").isNull() |
        F.col("unit").isNull()
    )

    print("Records missing essential fields:", missing_values.count())

    # Check years
    silver_df.select(
        F.min("year").alias("first_year"),
        F.max("year").alias("last_year")
    ).show()

    # 7. Display schema and sample records
    silver_df.printSchema()
    silver_df.show(5, truncate=False)

    # 8. Write Silver dataset as Parquet
    (
        silver_df.write
        .mode("overwrite")
        .parquet(output_path)
    )

    print(f"Silver dataset written to: {output_path}")

    spark.stop()


if __name__ == "__main__":
    main()
