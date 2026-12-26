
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

    spark = get_spark_session("WorldBank_Silver_Transformation")

    input_path = "gs://morocco-food-intelligence-2027-data-lake/bronze/worldbank"
    output_path = "gs://morocco-food-intelligence-2027-data-lake/silver/worldbank/silver_worldbank_indicators"

    # 1. Define the nested JSON schema explicitly
    schema = StructType([
        StructField(
            "indicator",
            StructType([
                StructField("id", StringType(), True),
                StructField("value", StringType(), True),
            ]),
            True,
        ),
        StructField(
            "country",
            StructType([
                StructField("id", StringType(), True),
                StructField("value", StringType(), True),
            ]),
            True,
        ),
        StructField("countryiso3code", StringType(), True),
        StructField("date", StringType(), True),
        StructField("value", DoubleType(), True),
        StructField("unit", StringType(), True),
        StructField("obs_status", StringType(), True),
        StructField("decimal", IntegerType(), True),
    ])

    # 2. List the five source files
    indicator_files = [
        "gdp.json",
        "inflation.json",
        "population.json",
        "unemployment.json",
        "life_expectancy.json",
    ]

    dataframes = []

    # 3. Read and transform each JSON file
    for file_name in indicator_files:

        file_path = f"{input_path}/{file_name}"

        df = (
            spark.read
            .option("multiLine", True)
            .schema(schema)
            .json(file_path)
        )

        print(f"{file_name} records:", df.count())

        # Extract nested fields and standardize column names
        transformed_df = df.select(
            F.col("countryiso3code").alias("country_code"),
            F.col("country.value").alias("country_name"),
            F.col("indicator.id").alias("indicator_code"),
            F.col("indicator.value").alias("indicator_name"),
            F.col("date").cast(IntegerType()).alias("year"),
            F.col("value").cast(DoubleType()).alias("value"),
            F.col("unit").alias("unit"),
            F.col("obs_status").alias("obs_status"),
            F.col("decimal").cast(IntegerType()).alias("decimal"),
        )

        dataframes.append(transformed_df)

    # 4. Combine the five indicator datasets
    silver_df = dataframes[0]

    for df in dataframes[1:]:
        silver_df = silver_df.unionByName(df)

    # 5. Clean string columns
    string_columns = [
        "country_code",
        "country_name",
        "indicator_code",
        "indicator_name",
        "unit",
        "obs_status",
    ]

    for column in string_columns:
        silver_df = silver_df.withColumn(
            column,
            F.trim(F.col(column))
        )

    # 6. Remove duplicate observations
    silver_df = silver_df.dropDuplicates([
        "country_code",
        "indicator_code",
        "year",
    ])

    print("Initial combined record count:", sum(
        df.count() for df in dataframes
    ))

    print("Silver record count:", silver_df.count())

    # 7. Check missing values
    null_counts = silver_df.select([
        F.count(
            F.when(F.col(column).isNull(), column)
        ).alias(column)
        for column in silver_df.columns
    ])

    print("Null values per column:")
    null_counts.show()

    # 8. Check indicator and year coverage
    print("Records per indicator:")
    silver_df.groupBy(
        "indicator_code",
        "indicator_name"
    ).count().orderBy("indicator_code").show(
        truncate=False
    )

    print("Year range:")
    silver_df.select(
        F.min("year").alias("first_year"),
        F.max("year").alias("last_year"),
    ).show()

    # 9. Display schema and sample records
    silver_df.printSchema()
    silver_df.show(10, truncate=False)

    # 10. Write Silver dataset as Parquet
    (
        silver_df.write
        .mode("overwrite")
        .parquet(output_path)
    )

    print(f"Silver dataset written to: {output_path}")

    spark.stop()


if __name__ == "__main__":
    main()
