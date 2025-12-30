output "api_gateway_url" {
  value       = aws_apigatewayv2_stage.api_stage.invoke_url
  description = "API Gateway endpoint URL"
}

output "s3_bucket_website_endpoint" {
  value       = aws_s3_bucket_website_configuration.frontend.website_endpoint
  description = "S3 website endpoint for frontend"
}

output "s3_bucket_name" {
  value       = aws_s3_bucket.frontend.id
  description = "S3 bucket name for frontend"
}

output "dynamodb_table_name" {
  value       = aws_dynamodb_table.students.name
  description = "DynamoDB table name"
}

output "lambda_register_function_name" {
  value       = aws_lambda_function.register_student.function_name
  description = "Register Lambda function name"
}

output "lambda_login_function_name" {
  value       = aws_lambda_function.login_student.function_name
  description = "Login Lambda function name"
}
