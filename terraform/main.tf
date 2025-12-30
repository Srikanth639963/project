terraform {
  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = "~> 5.0"
    }
  }
  required_version = ">= 1.0"
}

provider "aws" {
  region = var.aws_region
}

# S3 Bucket for Frontend
resource "aws_s3_bucket" "frontend" {
  bucket        = "${var.project_name}-frontend-${data.aws_caller_identity.current.account_id}"
  force_destroy = true

  tags = {
    Name        = "${var.project_name}-frontend"
    Environment = var.environment
  }
}

# Block public access settings
resource "aws_s3_bucket_public_access_block" "frontend" {
  bucket = aws_s3_bucket.frontend.id

  block_public_acls       = false
  block_public_policy     = false
  ignore_public_acls      = false
  restrict_public_buckets = false
}

# S3 Bucket Policy for public read
resource "aws_s3_bucket_policy" "frontend" {
  bucket = aws_s3_bucket.frontend.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Sid    = "PublicRead"
        Effect = "Allow"
        Principal = "*"
        Action   = "s3:GetObject"
        Resource = "${aws_s3_bucket.frontend.arn}/*"
      }
    ]
  })

  depends_on = [aws_s3_bucket_public_access_block.frontend]
}

# S3 Website Configuration
resource "aws_s3_bucket_website_configuration" "frontend" {
  bucket = aws_s3_bucket.frontend.id

  index_document {
    suffix = "index.html"
  }

  error_document {
    key = "index.html"
  }
}

# Enable CORS for S3
resource "aws_s3_bucket_cors_configuration" "frontend" {
  bucket = aws_s3_bucket.frontend.id

  cors_rule {
    allowed_headers = ["*"]
    allowed_methods = ["GET", "HEAD"]
    allowed_origins = var.allowed_origins
    expose_headers  = ["ETag"]
    max_age_seconds = 3000
  }
}

# DynamoDB Table for Students
resource "aws_dynamodb_table" "students" {
  name           = "${var.project_name}-students"
  billing_mode   = "PAY_PER_REQUEST"
  hash_key       = "email"

  attribute {
    name = "email"
    type = "S"
  }

  point_in_time_recovery {
    enabled = true
  }

  ttl {
    attribute_name = "expires_at"
    enabled        = false
  }

  tags = {
    Name        = "${var.project_name}-students"
    Environment = var.environment
  }
}

# IAM Role for Lambda
resource "aws_iam_role" "lambda_role" {
  name = "${var.project_name}-lambda-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Principal = {
          Service = "lambda.amazonaws.com"
        }
      }
    ]
  })

  tags = {
    Name        = "${var.project_name}-lambda-role"
    Environment = var.environment
  }
}

# IAM Policy for Lambda CloudWatch Logs
resource "aws_iam_role_policy" "lambda_logs" {
  name = "${var.project_name}-lambda-logs"
  role = aws_iam_role.lambda_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "logs:CreateLogGroup",
          "logs:CreateLogStream",
          "logs:PutLogEvents"
        ]
        Resource = "arn:aws:logs:${var.aws_region}:${data.aws_caller_identity.current.account_id}:log-group:/aws/lambda/${var.project_name}-*"
      }
    ]
  })
}

# IAM Policy for DynamoDB Access
resource "aws_iam_role_policy" "lambda_dynamodb" {
  name = "${var.project_name}-lambda-dynamodb"
  role = aws_iam_role.lambda_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "dynamodb:GetItem",
          "dynamodb:PutItem",
          "dynamodb:Query",
          "dynamodb:UpdateItem"
        ]
        Resource = aws_dynamodb_table.students.arn
      }
    ]
  })
}

# IAM Policy for DynamoDB Access (All Tables - NEW)
resource "aws_iam_role_policy" "lambda_dynamodb_all" {
  name = "${var.project_name}-lambda-dynamodb-all"
  role = aws_iam_role.lambda_role.id

  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Effect = "Allow"
        Action = [
          "dynamodb:GetItem",
          "dynamodb:PutItem",
          "dynamodb:Query",
          "dynamodb:UpdateItem",
          "dynamodb:Scan"
        ]
        Resource = [
          aws_dynamodb_table.students.arn,
          aws_dynamodb_table.courses.arn,
          aws_dynamodb_table.faculty.arn,
          aws_dynamodb_table.announcements.arn,
          aws_dynamodb_table.fees.arn,
          aws_dynamodb_table.admission_status.arn
        ]
      }
    ]
  })
}

# Register Student Lambda Function
resource "aws_lambda_function" "register_student" {
  filename      = "lambda_register.zip"
  function_name = "${var.project_name}-register-student"
  role          = aws_iam_role.lambda_role.arn
  handler       = "register_student.lambda_handler"
  runtime       = "python3.11"
  timeout       = 30
  memory_size   = 256

  environment {
    variables = {
      DYNAMODB_TABLE = aws_dynamodb_table.students.name
      JWT_SECRET     = var.jwt_secret
      BCRYPT_ROUNDS  = var.bcrypt_rounds
    }
  }

  source_code_hash = data.archive_file.register_lambda.output_base64sha256

  tags = {
    Name        = "${var.project_name}-register-student"
    Environment = var.environment
  }

  depends_on = [aws_iam_role_policy.lambda_dynamodb]
}

# Login Student Lambda Function
resource "aws_lambda_function" "login_student" {
  filename      = "lambda_login.zip"
  function_name = "${var.project_name}-login-student"
  role          = aws_iam_role.lambda_role.arn
  handler       = "login_student.lambda_handler"
  runtime       = "python3.11"
  timeout       = 30
  memory_size   = 256

  environment {
    variables = {
      DYNAMODB_TABLE = aws_dynamodb_table.students.name
      JWT_SECRET     = var.jwt_secret
    }
  }

  source_code_hash = data.archive_file.login_lambda.output_base64sha256

  tags = {
    Name        = "${var.project_name}-login-student"
    Environment = var.environment
  }

  depends_on = [aws_iam_role_policy.lambda_dynamodb]
}

# Apply Course Lambda Function (NEW)
resource "aws_lambda_function" "apply_course" {
  filename      = "lambda_apply.zip"
  function_name = "${var.project_name}-apply-course"
  role          = aws_iam_role.lambda_role.arn
  handler       = "apply_course.lambda_handler"
  runtime       = "python3.11"
  timeout       = 30
  memory_size   = 256

  environment {
    variables = {
      DYNAMODB_TABLE_STATUS = aws_dynamodb_table.admission_status.name
    }
  }

  source_code_hash = data.archive_file.apply_lambda.output_base64sha256

  tags = {
    Name        = "${var.project_name}-apply-course"
    Environment = var.environment
  }

  depends_on = [aws_iam_role_policy.lambda_dynamodb_all]
}

# Archive file for Apply Lambda
data "archive_file" "apply_lambda" {
  type        = "zip"
  source_file = "../lambda/apply_course.py"
  output_path = "lambda_apply.zip"
}

# Get Dashboard Data Lambda Function (NEW)
resource "aws_lambda_function" "get_dashboard_data" {
  filename      = "lambda_dashboard.zip"
  function_name = "${var.project_name}-get-dashboard-data"
  role          = aws_iam_role.lambda_role.arn
  handler       = "get_dashboard_data.lambda_handler"
  runtime       = "python3.11"
  timeout       = 30
  memory_size   = 256

  environment {
    variables = {
      DYNAMODB_TABLE_STUDENTS      = aws_dynamodb_table.students.name
      DYNAMODB_TABLE_COURSES       = aws_dynamodb_table.courses.name
      DYNAMODB_TABLE_FACULTY       = aws_dynamodb_table.faculty.name
      DYNAMODB_TABLE_ANNOUNCEMENTS = aws_dynamodb_table.announcements.name
      DYNAMODB_TABLE_FEES          = aws_dynamodb_table.fees.name
      DYNAMODB_TABLE_STATUS        = aws_dynamodb_table.admission_status.name
    }
  }

  source_code_hash = data.archive_file.dashboard_lambda.output_base64sha256

  tags = {
    Name        = "${var.project_name}-get-dashboard-data"
    Environment = var.environment
  }

  depends_on = [aws_iam_role_policy.lambda_dynamodb_all]
}

# Archive files for Lambda
data "archive_file" "register_lambda" {
  type        = "zip"
  source_file = "../lambda/register_student.py"
  output_path = "lambda_register.zip"
}

data "archive_file" "login_lambda" {
  type        = "zip"
  source_file = "../lambda/login_student.py"
  output_path = "lambda_login.zip"
}

data "archive_file" "dashboard_lambda" {
  type        = "zip"
  source_file = "../lambda/get_dashboard_data.py"
  output_path = "lambda_dashboard.zip"
}

# API Gateway - HTTP API
resource "aws_apigatewayv2_api" "api" {
  name          = "${var.project_name}-api"
  protocol_type = "HTTP"
  cors_configuration {
    allow_origins = ["*"]
    allow_methods = ["POST", "GET", "PUT", "DELETE", "OPTIONS"]
    allow_headers = ["*"]
  }

  tags = {
    Name        = "${var.project_name}-api"
    Environment = var.environment
  }
}

# API Gateway - Register Integration
resource "aws_apigatewayv2_integration" "register_integration" {
  api_id           = aws_apigatewayv2_api.api.id
  integration_type = "AWS_PROXY"
  integration_uri  = aws_lambda_function.register_student.invoke_arn

  payload_format_version = "2.0"
}

# API Gateway - Login Integration
resource "aws_apigatewayv2_integration" "login_integration" {
  api_id           = aws_apigatewayv2_api.api.id
  integration_type = "AWS_PROXY"
  integration_uri  = aws_lambda_function.login_student.invoke_arn

  payload_format_version = "2.0"
}

# API Gateway - Register Route
resource "aws_apigatewayv2_route" "register_route" {
  api_id    = aws_apigatewayv2_api.api.id
  route_key = "POST /register"
  target    = "integrations/${aws_apigatewayv2_integration.register_integration.id}"
}

# API Gateway - Login Route
resource "aws_apigatewayv2_route" "login_route" {
  api_id    = aws_apigatewayv2_api.api.id
  route_key = "POST /login"
  target    = "integrations/${aws_apigatewayv2_integration.login_integration.id}"
}

# API Gateway - Get Courses Integration (NEW)
resource "aws_apigatewayv2_integration" "dashboard_integration" {
  api_id           = aws_apigatewayv2_api.api.id
  integration_type = "AWS_PROXY"
  integration_uri  = aws_lambda_function.get_dashboard_data.invoke_arn

  payload_format_version = "2.0"
}

# API Gateway - Apply Course Integration (NEW)
resource "aws_apigatewayv2_integration" "apply_integration" {
  api_id           = aws_apigatewayv2_api.api.id
  integration_type = "AWS_PROXY"
  integration_uri  = aws_lambda_function.apply_course.invoke_arn

  payload_format_version = "2.0"
}

# API Gateway - Courses Route (NEW)
resource "aws_apigatewayv2_route" "courses_route" {
  api_id    = aws_apigatewayv2_api.api.id
  route_key = "GET /courses"
  target    = "integrations/${aws_apigatewayv2_integration.dashboard_integration.id}"
}

# API Gateway - Faculty Route (NEW)
resource "aws_apigatewayv2_route" "faculty_route" {
  api_id    = aws_apigatewayv2_api.api.id
  route_key = "GET /faculty"
  target    = "integrations/${aws_apigatewayv2_integration.dashboard_integration.id}"
}

# API Gateway - Announcements Route (NEW)
resource "aws_apigatewayv2_route" "announcements_route" {
  api_id    = aws_apigatewayv2_api.api.id
  route_key = "GET /announcements"
  target    = "integrations/${aws_apigatewayv2_integration.dashboard_integration.id}"
}

# API Gateway - Fees Route (NEW)
resource "aws_apigatewayv2_route" "fees_route" {
  api_id    = aws_apigatewayv2_api.api.id
  route_key = "GET /fees"
  target    = "integrations/${aws_apigatewayv2_integration.dashboard_integration.id}"
}

# API Gateway - Status Route (NEW)
resource "aws_apigatewayv2_route" "status_route" {
  api_id    = aws_apigatewayv2_api.api.id
  route_key = "GET /admission-status"
  target    = "integrations/${aws_apigatewayv2_integration.dashboard_integration.id}"
}

# API Gateway - Apply Course Route (NEW)
resource "aws_apigatewayv2_route" "apply_route" {
  api_id    = aws_apigatewayv2_api.api.id
  route_key = "POST /apply-course"
  target    = "integrations/${aws_apigatewayv2_integration.apply_integration.id}"
}

# API Gateway - Stage
resource "aws_apigatewayv2_stage" "api_stage" {
  api_id      = aws_apigatewayv2_api.api.id
  name        = var.environment
  auto_deploy = true

  tags = {
    Name        = "${var.project_name}-stage"
    Environment = var.environment
  }
}

# Lambda Permissions for API Gateway
resource "aws_lambda_permission" "api_register" {
  statement_id  = "AllowAPIGatewayInvoke"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.register_student.function_name
  principal     = "apigateway.amazonaws.com"
  source_arn    = "${aws_apigatewayv2_api.api.execution_arn}/*/*"
}

resource "aws_lambda_permission" "api_login" {
  statement_id  = "AllowAPIGatewayInvoke"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.login_student.function_name
  principal     = "apigateway.amazonaws.com"
  source_arn    = "${aws_apigatewayv2_api.api.execution_arn}/*/*"
}

resource "aws_lambda_permission" "api_dashboard" {
  statement_id  = "AllowAPIGatewayInvoke"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.get_dashboard_data.function_name
  principal     = "apigateway.amazonaws.com"
  source_arn    = "${aws_apigatewayv2_api.api.execution_arn}/*/*"
}

resource "aws_lambda_permission" "api_apply" {
  statement_id  = "AllowAPIGatewayInvoke"
  action        = "lambda:InvokeFunction"
  function_name = aws_lambda_function.apply_course.function_name
  principal     = "apigateway.amazonaws.com"
  source_arn    = "${aws_apigatewayv2_api.api.execution_arn}/*/*"
}

# Data source for current AWS account
data "aws_caller_identity" "current" {}
