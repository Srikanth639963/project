# Additional DynamoDB Tables for Enhanced Features

# ===== COURSES TABLE =====
resource "aws_dynamodb_table" "courses" {
  name           = "${var.project_name}-courses"
  billing_mode   = "PAY_PER_REQUEST"
  hash_key       = "course_id"

  attribute {
    name = "course_id"
    type = "S"
  }

  tags = {
    Name = "${var.project_name}-courses"
  }
}

# ===== FACULTY TABLE =====
resource "aws_dynamodb_table" "faculty" {
  name           = "${var.project_name}-faculty"
  billing_mode   = "PAY_PER_REQUEST"
  hash_key       = "faculty_id"

  attribute {
    name = "faculty_id"
    type = "S"
  }

  tags = {
    Name = "${var.project_name}-faculty"
  }
}

# ===== ADMISSION STATUS TABLE =====
resource "aws_dynamodb_table" "admission_status" {
  name           = "${var.project_name}-admission-status"
  billing_mode   = "PAY_PER_REQUEST"
  hash_key       = "application_id"

  attribute {
    name = "application_id"
    type = "S"
  }

  tags = {
    Name = "${var.project_name}-admission-status"
  }
}

# ===== DOCUMENTS TABLE =====
resource "aws_dynamodb_table" "documents" {
  name           = "${var.project_name}-documents"
  billing_mode   = "PAY_PER_REQUEST"
  hash_key       = "application_id"
  range_key      = "document_type"

  attribute {
    name = "application_id"
    type = "S"
  }

  attribute {
    name = "document_type"
    type = "S"
  }

  tags = {
    Name = "${var.project_name}-documents"
  }
}

# ===== MESSAGES TABLE =====
resource "aws_dynamodb_table" "messages" {
  name           = "${var.project_name}-messages"
  billing_mode   = "PAY_PER_REQUEST"
  hash_key       = "conversation_id"
  range_key      = "timestamp"

  attribute {
    name = "conversation_id"
    type = "S"
  }

  attribute {
    name = "timestamp"
    type = "S"
  }

  tags = {
    Name = "${var.project_name}-messages"
  }
}

# ===== ANNOUNCEMENTS TABLE =====
resource "aws_dynamodb_table" "announcements" {
  name           = "${var.project_name}-announcements"
  billing_mode   = "PAY_PER_REQUEST"
  hash_key       = "announcement_id"

  attribute {
    name = "announcement_id"
    type = "S"
  }

  tags = {
    Name = "${var.project_name}-announcements"
  }
}

# ===== FEES TABLE =====
resource "aws_dynamodb_table" "fees" {
  name           = "${var.project_name}-fees"
  billing_mode   = "PAY_PER_REQUEST"
  hash_key       = "fee_id"

  attribute {
    name = "fee_id"
    type = "S"
  }

  tags = {
    Name = "${var.project_name}-fees"
  }
}
