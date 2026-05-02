variable "aws_region" {
  description = "Região AWS"
  type        = string
  default     = "us-east-1"
}

variable "project_name" {
  description = "Nome do projeto"
  type        = string
  default     = "serasa-data-platform"
}

variable "environment" {
  description = "Ambiente"
  type        = string
  default     = "dev"
}

variable "raw_bucket_name" {
  description = "Bucket Raw/Bronze"
  type        = string
}

variable "curated_bucket_name" {
  description = "Bucket Curated/Silver/Gold"
  type        = string
}

variable "athena_results_bucket_name" {
  description = "Bucket para resultados Athena"
  type        = string
}

variable "glue_database_name" {
  description = "Database Glue"
  type        = string
  default     = "serasa_lakehouse"
}

variable "dynamodb_table_name" {
  description = "Tabela DynamoDB"
  type        = string
  default     = "exchange_rates_gold"
}