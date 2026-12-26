
provider "google" {
  project = var.project_id
  region  = var.region
  zone    = var.zone
}

# Enable required Google Cloud APIs
resource "google_project_service" "required_apis" {
  for_each = toset([
    "storage.googleapis.com",
    "bigquery.googleapis.com",
    "iam.googleapis.com",
    "cloudresourcemanager.googleapis.com",
    "dataproc.googleapis.com",
    "composer.googleapis.com"
  ])

  project            = var.project_id
  service            = each.value
  disable_on_destroy = false
}


# GCS Data Lake Bucket
resource "google_storage_bucket" "data_lake" {
  name     = var.bucket_name
  location = var.bucket_location
  project  = var.project_id

  uniform_bucket_level_access = true

  versioning {
    enabled = true
  }

  depends_on = [
    google_project_service.required_apis
  ]
}

# BigQuery dataset for source data
resource "google_bigquery_dataset" "raw_data" {
  dataset_id = "raw_data"
  project    = var.project_id
  location   = var.bigquery_dataset_location

  description = "Source datasets loaded from the Silver data lake"

  delete_contents_on_destroy = false

  depends_on = [
    google_project_service.required_apis
  ]
}

# BigQuery dataset for dbt transformations
resource "google_bigquery_dataset" "analytics" {
  dataset_id = "analytics"
  project    = var.project_id
  location   = var.bigquery_dataset_location

  description = "Analytical models managed by dbt"

  delete_contents_on_destroy = false

  depends_on = [
    google_project_service.required_apis
  ]
}



# Service account for the data pipeline
resource "google_service_account" "data_pipeline" {
  account_id   = "morocco-data-pipeline"
  display_name = "Morocco Food Intelligence Data Pipeline"
  description  = "Service account for data ingestion and processing workloads"

  project = var.project_id

  depends_on = [
    google_project_service.required_apis
  ]
}

# Service account for Cloud Composer (Airflow)
resource "google_service_account" "composer" {
  account_id   = "morocco-composer"
  display_name = "Morocco Food Intelligence Composer"
  description  = "Service account for Cloud Composer orchestration workloads"

  project = var.project_id

  depends_on = [
    google_project_service.required_apis
  ]
}



# Allow the pipeline to read and write objects in the data lake
resource "google_storage_bucket_iam_member" "pipeline_storage_access" {
  bucket = google_storage_bucket.data_lake.name
  role   = "roles/storage.objectAdmin"
  member = "serviceAccount:${google_service_account.data_pipeline.email}"
}

# Allow the pipeline to manage source tables
resource "google_bigquery_dataset_iam_member" "pipeline_raw_data_access" {
  project    = var.project_id
  dataset_id = google_bigquery_dataset.raw_data.dataset_id
  role       = "roles/bigquery.dataEditor"
  member     = "serviceAccount:${google_service_account.data_pipeline.email}"
}

# Allow the pipeline to manage analytical models
resource "google_bigquery_dataset_iam_member" "pipeline_analytics_access" {
  project    = var.project_id
  dataset_id = google_bigquery_dataset.analytics.dataset_id
  role       = "roles/bigquery.dataEditor"
  member     = "serviceAccount:${google_service_account.data_pipeline.email}"
}

# Allow the pipeline to execute BigQuery jobs
resource "google_project_iam_member" "pipeline_bigquery_job_user" {
  project = var.project_id
  role    = "roles/bigquery.jobUser"
  member  = "serviceAccount:${google_service_account.data_pipeline.email}"
}

# Allow the pipeline to execute Dataproc workloads
resource "google_project_iam_member" "pipeline_dataproc_worker" {
  project = var.project_id
  role    = "roles/dataproc.worker"
  member  = "serviceAccount:${google_service_account.data_pipeline.email}"
}

# Allow Composer to operate Airflow workloads
resource "google_project_iam_member" "composer_worker" {
  project = var.project_id
  role    = "roles/composer.worker"
  member  = "serviceAccount:${google_service_account.composer.email}"
}

# Allow Composer to create and monitor Dataproc batches
resource "google_project_iam_member" "composer_dataproc_editor" {
  project = var.project_id
  role    = "roles/dataproc.editor"
  member  = "serviceAccount:${google_service_account.composer.email}"
}

# Allow Composer to execute BigQuery jobs
resource "google_project_iam_member" "composer_bigquery_job_user" {
  project = var.project_id
  role    = "roles/bigquery.jobUser"
  member  = "serviceAccount:${google_service_account.composer.email}"
}

# Allow Composer to load data into raw tables
resource "google_bigquery_dataset_iam_member" "composer_raw_data_access" {
  project    = var.project_id
  dataset_id = google_bigquery_dataset.raw_data.dataset_id
  role       = "roles/bigquery.dataEditor"
  member     = "serviceAccount:${google_service_account.composer.email}"
}

# Allow Composer/dbt to create and update analytical models
resource "google_bigquery_dataset_iam_member" "composer_analytics_access" {
  project    = var.project_id
  dataset_id = google_bigquery_dataset.analytics.dataset_id
  role       = "roles/bigquery.dataEditor"
  member     = "serviceAccount:${google_service_account.composer.email}"
}

# Allow Composer to use the pipeline service account for Dataproc
resource "google_service_account_iam_member" "composer_use_pipeline_account" {
  service_account_id = google_service_account.data_pipeline.name
  role               = "roles/iam.serviceAccountUser"
  member             = "serviceAccount:${google_service_account.composer.email}"
}
# Allow Composer to check and read data lake objects
resource "google_storage_bucket_iam_member" "composer_storage_viewer" {
  bucket = google_storage_bucket.data_lake.name
  role   = "roles/storage.objectViewer"
  member = "serviceAccount:${google_service_account.composer.email}"
}
