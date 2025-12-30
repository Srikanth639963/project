variable "aws_region" {
  type        = string
  default     = "ap-south-1"
  description = "AWS region for SR Schools"
}

variable "project_name" {
  type        = string
  default     = "sr-schools"
  description = "Project name"
}

variable "environment" {
  type        = string
  default     = "prod"
  description = "Environment name"
}

variable "jwt_secret" {
  type        = string
  default     = "sr-schools-secret-key-2025-super-secure"
  description = "JWT secret key for token generation"
  sensitive   = true
}

variable "bcrypt_rounds" {
  type        = number
  default     = 12
  description = "Bcrypt rounds for password hashing"
}

variable "allowed_origins" {
  type        = list(string)
  default     = ["*"]
  description = "CORS allowed origins for API Gateway"
}
