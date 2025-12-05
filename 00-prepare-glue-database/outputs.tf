output "data_bucket_account_1" {
  value = aws_s3_bucket.data_bucket_account_1
}

output "query_result_bucket_account_1" {
  value = aws_s3_bucket.query_result_bucket_account_1
}

output "data_bucket_account_2" {
  value = aws_s3_bucket.data_bucket_account_2
}

output "query_result_bucket_account_2" {
  value = aws_s3_bucket.query_result_bucket_account_2
}

output "glue_database_account_1" {
  value = aws_glue_catalog_database.database_account_1
}

output "glue_database_account_2" {
  value = aws_glue_catalog_database.database_account_2
}

output "members_table" {
  value = aws_glue_catalog_table.members_table
}

output "flight_history_table" {
  value = aws_glue_catalog_table.flight_history_table
}

output "publisher_engagement_table" {
  value = aws_glue_catalog_table.publisher_engagement_table
}

output "seed_audience_s3_key" {
  value = aws_s3_object.seed_audience_data.key
}
