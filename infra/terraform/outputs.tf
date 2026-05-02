output "raw_bucket" {
  value = aws_s3_bucket.raw.bucket
}

output "curated_bucket" {
  value = aws_s3_bucket.curated.bucket
}

output "athena_results_bucket" {
  value = aws_s3_bucket.athena_results.bucket
}

output "glue_database" {
  value = aws_glue_catalog_database.lakehouse.name
}

output "dynamodb_table" {
  value = aws_dynamodb_table.exchange_rates_gold.name
}

output "api_gateway_url" {
  value = aws_apigatewayv2_api.http_api.api_endpoint
}

output "athena_workgroup" {
  value = aws_athena_workgroup.lakehouse.name
}