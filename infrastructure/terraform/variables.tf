
variable "project_id" {
  description = "Google Cloud project ID"
  type        = string
}

variable "region" {
  description = "Default Google Cloud region"
  type        = string
  default     = "europe-west1"
}

variable "zone" {
  description = "Default Google Cloud zone"
  type        = string
  default     = "europe-west1-b"
}

variable "bucket_name" {
  description = "Globally unique name for the data lake bucket"
  type        = string
}

variable "bigquery_dataset_location" {
  description = "Location for BigQuery datasets"
  type        = string
  default     = "EU"
}

variable "bucket_location" {
  description = "Location of the GCS data lake bucket"
  type        = string
  default     = "EU"
}

