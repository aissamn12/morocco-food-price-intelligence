# Cloud Composer 3 Deployment

## Environment
- Project: stunning-lambda-518815-j6
- Region: europe-west1
- Airflow: 3.x
- DAG: morocco_food_price_pipeline
- Service account: morocco-composer@stunning-lambda-518815-j6.iam.gserviceaccount.com

## 1. Install dbt dependencies

After creating the Composer environment:

    gcloud.cmd composer environments update ENV_NAME \
      --location europe-west1 \
      --update-pypi-packages-from-file requirements-composer.txt

This updates the environment's custom PyPI package list.

## 2. Retrieve the Composer bucket

    gcloud.cmd composer environments describe ENV_NAME \
      --location europe-west1 \
      --format="value(config.dagGcsPrefix)"

The result identifies the environment's DAGs bucket path.

## 3. Deploy the DAG and dbt project

Upload the DAG to the environment's dags/ directory.

Upload dbt_morocco_food_price_intelligence/ to the environment's data/ directory.

The expected dbt path inside Composer is:

    /home/airflow/gcs/data/dbt_morocco_food_price_intelligence

## 4. Verify deployment

    gcloud.cmd composer environments run ENV_NAME \
      --location europe-west1 dags list

Confirm that morocco_food_price_pipeline appears.

## 5. Execute the pipeline

Trigger morocco_food_price_pipeline from the Airflow UI.

Expected sequence:
- Check Bronze input objects in GCS.
- Run four Dataproc Serverless transformations.
- Load four Silver outputs into BigQuery raw_data.
- Run dbt deps and dbt build.
- Confirm successful completion and dbt tests.

## Important limitations

The current DAG starts from existing Bronze files. Source API ingestion
and Bronze uploads are not yet orchestrated by this DAG.

Composer deployment and execution incur costs. Create the environment
only when the regional image is available and the deployment is ready.
Delete the temporary environment after testing if it is no longer needed.
