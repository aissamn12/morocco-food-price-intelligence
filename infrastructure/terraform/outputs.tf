
output "gcp_project_id" {
  description = "Google Cloud project ID"
  value       = var.project_id
}

output "gcs_bucket_name" {
  description = "GCS data lake bucket name"
  value       = google_storage_bucket.data_lake.name
}

output "gcs_bucket_url" {
  description = "GCS data lake URI"
  value       = "gs://${google_storage_bucket.data_lake.name}"
}

output "bigquery_raw_dataset" {
  description = "BigQuery source dataset"
  value       = google_bigquery_dataset.raw_data.dataset_id
}

output "bigquery_analytics_dataset" {
  description = "BigQuery analytics dataset"
  value       = google_bigquery_dataset.analytics.dataset_id
}

output "pipeline_service_account" {
  description = "Data pipeline service account email"
  value       = google_service_account.data_pipeline.email
}

