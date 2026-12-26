from datetime import datetime

from airflow.sdk import DAG
from airflow.providers.standard.operators.bash import BashOperator
from airflow.providers.google.cloud.operators.dataproc import (
    DataprocCreateBatchOperator,
)
from airflow.providers.google.cloud.sensors.dataproc import (
    DataprocBatchSensor,
)
from airflow.providers.google.cloud.operators.bigquery import (
    BigQueryInsertJobOperator,
)
from airflow.providers.google.cloud.sensors.gcs import (
    GCSObjectExistenceSensor,
)


PROJECT_ID = "stunning-lambda-518815-j6"
REGION = "europe-west1"
BUCKET = "morocco-food-intelligence-2027-data-lake"
DATASET = "raw_data"

DBT_PROJECT_DIR = (
    "/home/airflow/gcs/data/dbt_morocco_food_price_intelligence"
)

SERVICE_ACCOUNT = (
    "morocco-data-pipeline@"
    "stunning-lambda-518815-j6.iam.gserviceaccount.com"
)

SOURCES = [
    {
        "id": "hcp",
        "script": "transform_hcp_silver.py",
        "input": [
            "bronze/hcp/processed/hcp_food_cpi.csv",
        ],
        "output": "silver/hcp/silver_hcp_food_cpi",
        "table": "silver_hcp_food_cpi",
    },
    {
        "id": "faostat",
        "script": "transform_faostat_silver.py",
        "input": [
            "bronze/faostat/processed/morocco_agricultural_production.csv",
        ],
        "output": "silver/faostat/silver_morocco_agricultural_production",
        "table": "silver_morocco_agricultural_production",
    },
    {
        "id": "weather",
        "script": "transform_weather_silver.py",
        "input": [
            "bronze/open_meteo/processed/weather_monthly.csv",
        ],
        "output": "silver/open_meteo/silver_weather_monthly",
        "table": "silver_weather_monthly",
    },
    {
        "id": "worldbank",
        "script": "transform_worldbank_silver.py",
        "input": [
            "bronze/worldbank/gdp.json",
            "bronze/worldbank/inflation.json",
            "bronze/worldbank/life_expectancy.json",
            "bronze/worldbank/population.json",
            "bronze/worldbank/unemployment.json",
        ],
        "output": "silver/worldbank/silver_worldbank_indicators",
        "table": "silver_worldbank_indicators",
    },
]


with DAG(
    dag_id="morocco_food_price_pipeline",
    description="Morocco food price intelligence data pipeline",
    start_date=datetime(2026, 1, 1),
    schedule=None,
    catchup=False,
    max_active_runs=1,
    tags=["morocco", "dataproc", "bigquery", "dbt"],
) as dag:

    load_tasks = []

    for source in SOURCES:
        source_id = source["id"]

        # Verify all required Bronze files exist before processing.
        preflight_tasks = []

        for index, input_object in enumerate(source["input"]):
            check_bronze = GCSObjectExistenceSensor(
                task_id=f"check_{source_id}_bronze_{index + 1}",
                bucket=BUCKET,
                object=input_object,
                google_cloud_conn_id="google_cloud_default",
                mode="reschedule",
                poke_interval=30,
                timeout=600,
            )
            preflight_tasks.append(check_bronze)

        batch_id = f"{source_id}-{{{{ ts_nodash | lower }}}}"

        transform = DataprocCreateBatchOperator(
            task_id=f"transform_{source_id}",
            project_id=PROJECT_ID,
            region=REGION,
            batch_id=batch_id,
            batch={
                "pyspark_batch": {
                    "main_python_file_uri": (
                        f"gs://{BUCKET}/jobs/{source['script']}"
                    ),
                    "python_file_uris": [
                        f"gs://{BUCKET}/jobs/src.zip"
                    ],
                },
                "environment_config": {
                    "execution_config": {
                        "service_account": SERVICE_ACCOUNT,
                        "staging_bucket": BUCKET,
                        "ttl": "1800s",
                    }
                },
                "runtime_config": {
                    "version": "2.3.47",
                    "properties": {
                        "spark:spark.driver.cores": "4",
                        "spark:spark.driver.memory": "9600m",
                        "spark:spark.executor.cores": "4",
                        "spark:spark.executor.instances": "2",
                        "spark:spark.executor.memory": "9600m",
                    },
                },
            },
        )

        wait_for_batch = DataprocBatchSensor(
            task_id=f"wait_for_{source_id}",
            project_id=PROJECT_ID,
            region=REGION,
            batch_id=batch_id,
            poke_interval=30,
            timeout=3600,
            mode="reschedule",
        )

        load_to_bigquery = BigQueryInsertJobOperator(
            task_id=f"load_{source_id}_to_bigquery",
            project_id=PROJECT_ID,
            location="EU",
            configuration={
                "load": {
                    "sourceUris": [
                        f"gs://{BUCKET}/{source['output']}/*.parquet"
                    ],
                    "destinationTable": {
                        "projectId": PROJECT_ID,
                        "datasetId": DATASET,
                        "tableId": source["table"],
                    },
                    "sourceFormat": "PARQUET",
                    "writeDisposition": "WRITE_TRUNCATE",
                    "createDisposition": "CREATE_IF_NEEDED",
                }
            },
        )

        preflight_tasks >> transform
        transform >> wait_for_batch >> load_to_bigquery

        load_tasks.append(load_to_bigquery)

    dbt_build = BashOperator(
        task_id="dbt_build",
        bash_command=(
            "set -euo pipefail\n"
            f"cd {DBT_PROJECT_DIR}\n"
            "dbt deps --profiles-dir .\n"
            "dbt build --profiles-dir ."
        ),
    )

    load_tasks >> dbt_build
