# SR Schools - Student Admission Portal

A production-ready, real-time student admission registration and login system built with modern web technologies and AWS serverless architecture.

## 📋 Table of Contents

1. [Overview](#overview)
2. [Architecture](#architecture)
3. [Prerequisites](#prerequisites)
4. [Directory Structure](#directory-structure)
5. [Deployment Guide](#deployment-guide)
6. [Frontend Setup](#frontend-setup)
7. [Testing APIs](#testing-apis)
8. [Features](#features)
9. [Security](#security)
10. [Troubleshooting](#troubleshooting)

---

## 🎯 Overview

**SR Schools** is a comprehensive admission portal offering:

- **Student Registration**: Collect detailed student information during registration
- **Secure Authentication**: Custom JWT-based authentication (no Cognito)
- **Password Security**: PBKDF2 hashing with 100,000 iterations for secure password storage
- **Dashboard**: Protected student dashboard showing admission details
- **Responsive UI**: Mobile-friendly, modern interface with gradient design
- **Serverless Backend**: AWS Lambda + API Gateway for scalable operations
- **Database**: DynamoDB for NoSQL data storage

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      CLIENT BROWSER                          │
│     (Registration → Login → Dashboard)                       │
└─────────────────────┬───────────────────────────────────────┘
                      │
        ┌─────────────▼──────────────┐
        │    S3 STATIC WEBSITE       │
        │  - index.html              │
        │  - login.html              │
        │  - dashboard.html          │
        │  - CSS/JS Assets           │
        └─────────────┬──────────────┘
                      │
        ┌─────────────▼──────────────┐
        │  API GATEWAY (HTTP API)    │
        │  - POST /register          │
        │  - POST /login             │
        └─────────────┬──────────────┘
                      │
        ┌─────────────▼──────────────┐
        │  LAMBDA FUNCTIONS          │
        │  - register_student        │
        │  - login_student           │
        └─────────────┬──────────────┘
                      │
        ┌─────────────▼──────────────┐
        │  DYNAMODB                  │
        │  - students table          │
        │  - email (partition key)   │
        └────────────────────────────┘
```

### Technology Stack

**Frontend:**
- HTML5
- CSS3 (Responsive Design)
- Vanilla JavaScript (ES6+)
- Fetch API for HTTP requests

**Backend:**
- AWS Lambda (Python 3.11)
- AWS API Gateway (HTTP API)
- AWS DynamoDB (NoSQL)
- AWS S3 (Static Hosting)
- AWS IAM (Role-Based Access)

**Infrastructure:**
- Terraform (IaC)
- AWS Region: ap-south-1 (Mumbai)

---

## ✅ Prerequisites

Before deployment, ensure you have:

1. **AWS Account** with appropriate permissions
2. **AWS CLI** installed and configured
3. **Terraform** installed (v1.0 or higher)
4. **Python 3.11** (for local testing)
5. **Git** (for version control)

### AWS CLI Setup

```bash
# Configure AWS credentials
aws configure

# Verify configuration
aws sts get-caller-identity
```

### Terraform Installation

**Windows (PowerShell):**
```powershell
# Using chocolatey
choco install terraform

# Or download from https://www.terraform.io/downloads.html
```

---

## 📁 Directory Structure

```
sr-schools/
│
├── terraform/
│   ├── main.tf              # AWS resource definitions
│   ├── variables.tf         # Input variables
│   ├── outputs.tf          # Output values
│   ├── terraform.tfstate   # State file (auto-generated)
│   └── .terraform/         # Plugin cache (auto-generated)
│
├── lambda/
│   ├── register_student.py # Registration handler
│   └── login_student.py    # Login handler
│
├── frontend/
│   ├── index.html          # Registration page
│   ├── login.html          # Login page
│   ├── dashboard.html      # Student dashboard
│   ├── css/
│   │   └── style.css       # Styling (CSS3)
│   └── js/
│       └── app.js          # Shared utilities
│
└── README.md               # This file
```

---

## 🚀 Deployment Guide

### Step 1: Navigate to Terraform Directory

```bash
cd sr-schools/terraform
```

### Step 2: Initialize Terraform

```bash
terraform init
```

This command:
- Downloads required AWS provider
- Initializes the working directory
- Creates `.terraform` folder

### Step 3: Review Infrastructure Plan

```bash
terraform plan
```

Output shows all resources to be created:
- S3 bucket for frontend
- DynamoDB table
- Lambda functions (2)
- API Gateway with routes
- IAM roles and policies
- CloudWatch logs

### Step 4: Apply Terraform Configuration

```bash
terraform apply
```

When prompted, type `yes` to confirm infrastructure creation.

**⏱️ Deployment takes 2-3 minutes**

### Step 5: Retrieve Outputs

After successful deployment, note the following outputs:

```bash
terraform output
```

Key outputs:
- **api_gateway_url** → Use this in frontend
- **s3_bucket_name** → Upload frontend files here
- **dynamodb_table_name** → Database table name
- **s3_bucket_website_endpoint** → Website URL

**Save these values - you'll need them!**

---

## 📤 Frontend Setup

### Step 1: Upload Frontend Files to S3

Get the S3 bucket name from Terraform output:

```bash
# From Terraform directory, get bucket name
$bucketName = terraform output -raw s3_bucket_name

# Navigate to frontend directory
cd ../frontend

# Upload all files to S3 (Windows PowerShell)
aws s3 sync . "s3://$bucketName/" --region ap-south-1
```

**Linux/Mac:**
```bash
bucketName=$(terraform output -raw s3_bucket_name)
cd ../frontend
aws s3 sync . "s3://$bucketName/" --region ap-south-1
```

### Step 2: Access Website

Visit the S3 website endpoint from Terraform output:

```
http://sr-schools-frontend-XXXXXXXXX.s3-website.ap-south-1.amazonaws.com
```

### Step 3: Store API URL

When you access the registration page for the first time:
- A prompt will ask for API Gateway URL
- Copy the **api_gateway_url** from Terraform output
- Paste it when prompted
- This URL is stored in browser localStorage

---

## 🧪 Testing APIs

### Test Registration

**Using Postman or cURL:**

```bash
curl --location 'https://xxxxx.execute-api.ap-south-1.amazonaws.com/prod/register' \
--header 'Content-Type: application/json' \
--data-raw '{
  "full_name": "John Doe",
  "email": "john@example.com",
  "password": "SecurePassword123",
  "mobile": "9876543210",
  "dob": "2010-05-15",
  "class_applying": "Class V",
  "address": "123 Main Street, Mumbai, India"
}'
```

**Expected Response (Success - 201):**
```json
{
  "success": true,
  "message": "Student registered successfully",
  "email": "john@example.com"
}
```

**Expected Response (Duplicate Email - 409):**
```json
{
  "success": false,
  "message": "Email already registered"
}
```

### Test Login

```bash
curl --location 'https://xxxxx.execute-api.ap-south-1.amazonaws.com/prod/login' \
--header 'Content-Type: application/json' \
--data-raw '{
  "email": "john@example.com",
  "password": "SecurePassword123"
}'
```

**Expected Response (Success - 200):**
```json
{
  "success": true,
  "message": "Login successful",
  "token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "expiration": "2025-01-01T12:00:00",
  "student": {
    "email": "john@example.com",
    "full_name": "John Doe",
    "mobile": "9876543210",
    "dob": "2010-05-15",
    "class_applying": "Class V",
    "address": "123 Main Street, Mumbai, India",
    "created_at": "2025-01-01T12:00:00"
  }
}
```

### Test via Frontend

1. Navigate to registration page
2. Fill registration form
3. Click "Register Now"
4. Redirect to login page
5. Enter credentials
6. View dashboard with stored information

---

## ✨ Features

### Registration Features
✅ Full name validation (minimum 2 characters)  
✅ Email validation with duplicate prevention  
✅ Password validation (minimum 8 characters)  
✅ Mobile number validation (10 digits)  
✅ Date of birth picker  
✅ Class selection dropdown  
✅ Address textarea  
✅ Real-time form validation  
✅ Error messages for each field  
✅ Loading indicators during submission  

### Login Features
✅ Email and password validation  
✅ Secure password verification  
✅ JWT token generation  
✅ 24-hour token expiration  
✅ Token storage in localStorage  
✅ Session management  

### Dashboard Features
✅ Welcome message with student name  
✅ Display all admission details  
✅ Logout functionality  
✅ Protected route (redirects to login if not authenticated)  
✅ Beautiful card-based layout  
✅ Responsive on all devices  

### Security Features
✅ PBKDF2 password hashing (100,000 iterations)  
✅ JWT-based authentication  
✅ CORS enabled for API Gateway  
✅ Input validation (frontend + backend)  
✅ DynamoDB encryption at rest (default)  
✅ IAM least-privilege policies  
✅ Environment variables for secrets  
✅ No sensitive data in logs  

---

## 🔒 Security

### Password Security

Passwords are hashed using **PBKDF2-SHA256**:
- 100,000 iterations
- Random 16-byte salt
- Base64 encoded storage
- Never stored in plaintext
- Never transmitted in logs

### JWT Token Security

- 24-hour expiration
- HMAC-SHA256 signature
- Payload includes email and full_name
- Signature verified on each request
- Token revocation via expiration

### API Security

- CORS configured for S3 origin
- Input validation on all endpoints
- Error messages don't reveal system details
- DynamoDB uses partition key (email) for fast lookups
- CloudWatch logs enabled for monitoring
- AWS IAM restricts Lambda permissions

### Data Privacy

- No sensitive data in CloudWatch logs
- Password hashes never logged
- JWT secret stored in Terraform variables
- Terraform state file should be secured
- DynamoDB backup retention can be configured

---

## 🛠️ Troubleshooting

### Issue: "API URL not configured"

**Solution:**
```bash
# Get API URL from Terraform output
terraform output -raw api_gateway_url

# Copy and paste when prompted in browser
# Or manually in browser console:
localStorage.setItem('apiUrl', 'https://xxxxx.execute-api.ap-south-1.amazonaws.com/prod');
```

### Issue: CORS Error in Browser

**Verify API Gateway CORS configuration:**
```bash
aws apigatewayv2 get-api \
  --api-id YOUR_API_ID \
  --region ap-south-1
```

**The Terraform configuration already enables CORS.**

### Issue: Lambda Functions Not Triggering

**Check Lambda logs:**
```bash
aws logs tail /aws/lambda/sr-schools-register-student --follow
aws logs tail /aws/lambda/sr-schools-login-student --follow
```

### Issue: DynamoDB Access Denied

**Verify IAM role:**
```bash
aws iam get-role-policy \
  --role-name sr-schools-lambda-role \
  --policy-name sr-schools-lambda-dynamodb
```

### Issue: S3 Website Not Loading

**Check bucket policy:**
```bash
aws s3api get-bucket-policy \
  --bucket sr-schools-frontend-XXXXXXXXX
```

**Verify files were uploaded:**
```bash
aws s3 ls s3://sr-schools-frontend-XXXXXXXXX/ --recursive
```

### Issue: File Upload Failed to S3

**Verify credentials and permissions:**
```bash
# Check AWS credentials
aws sts get-caller-identity

# Verify S3 access
aws s3 ls
```

---

## 📊 Monitoring & Logging

### CloudWatch Logs

View Lambda logs:
```bash
aws logs describe-log-groups
aws logs tail /aws/lambda/sr-schools-register-student --follow
```

### Monitor DynamoDB

View table metrics:
```bash
aws cloudwatch get-metric-statistics \
  --namespace AWS/DynamoDB \
  --metric-name ConsumedWriteCapacityUnits \
  --dimensions Name=TableName,Value=sr-schools-students \
  --start-time 2025-01-01T00:00:00Z \
  --end-time 2025-01-02T00:00:00Z \
  --period 3600 \
  --statistics Sum
```

---

## 🗑️ Cleanup

To destroy all AWS resources and avoid charges:

```bash
cd sr-schools/terraform

# View what will be destroyed
terraform plan -destroy

# Destroy infrastructure
terraform destroy
```

When prompted, type `yes` to confirm.

**Note:** This will delete:
- S3 bucket (frontend files)
- DynamoDB table (student data)
- Lambda functions
- API Gateway
- IAM roles
- CloudWatch logs

---

## 📝 API Documentation

### POST /register

**Endpoint:** `{API_URL}/register`

**Request Body:**
```json
{
  "full_name": "string (required, min 2 chars)",
  "email": "string (required, valid email)",
  "password": "string (required, min 8 chars)",
  "mobile": "string (required, 10 digits)",
  "dob": "string (required, YYYY-MM-DD format)",
  "class_applying": "string (required)",
  "address": "string (required, min 5 chars)"
}
```

**Success Response (201):**
```json
{
  "success": true,
  "message": "Student registered successfully",
  "email": "user@example.com"
}
```

**Error Response (400/409/500):**
```json
{
  "success": false,
  "message": "Error description",
  "errors": ["Field-specific error 1", "Field-specific error 2"]
}
```

---

### POST /login

**Endpoint:** `{API_URL}/login`

**Request Body:**
```json
{
  "email": "string (required)",
  "password": "string (required)"
}
```

**Success Response (200):**
```json
{
  "success": true,
  "message": "Login successful",
  "token": "JWT token string",
  "expiration": "ISO 8601 timestamp",
  "student": {
    "email": "string",
    "full_name": "string",
    "mobile": "string",
    "dob": "string",
    "class_applying": "string",
    "address": "string",
    "created_at": "ISO 8601 timestamp"
  }
}
```

**Error Response (401/400/500):**
```json
{
  "success": false,
  "message": "Invalid email or password"
}
```

---

## 📱 Responsive Design

The application is fully responsive:

- **Desktop (1024px+):** Full layout with sidebar and expanded views
- **Tablet (768px-1023px):** Optimized layout with stacked sections
- **Mobile (< 768px):** Mobile-first design with touch-friendly buttons

---

## 🎨 Customization

### Change Primary Colors

Edit `frontend/css/style.css`:
```css
:root {
    --primary-color: #2563eb;      /* Change this */
    --secondary-color: #7c3aed;    /* Change this */
    --accent-color: #ec4899;       /* Change this */
}
```

### Add More Classes

Edit `frontend/index.html` (classApplying select):
```html
<select id="classApplying" name="classApplying" required>
    <option value="">-- Select Class --</option>
    <option value="Class I">Class I</option>
    <option value="Class XI">Class XI</option>
    <!-- Add more classes here -->
</select>
```

### Change JWT Expiration

Edit `terraform/variables.tf` and modify Lambda environment or `lambda/login_student.py`:
```python
expiration = datetime.utcnow() + timedelta(hours=24)  # Change 24 to desired hours
```

---

## 📞 Support

For issues or questions:

1. Check the Troubleshooting section above
2. Review CloudWatch logs for error details
3. Verify AWS credentials and permissions
4. Ensure all prerequisites are installed

---

## 📄 License

This project is provided as-is for educational purposes.

---

## ✅ Pre-Launch Checklist

Before going live:

- [ ] AWS credentials configured
- [ ] Terraform deployed successfully
- [ ] Frontend files uploaded to S3
- [ ] API URL stored in localStorage
- [ ] Test registration with valid data
- [ ] Test login with registered account
- [ ] Verify dashboard displays correctly
- [ ] Test logout functionality
- [ ] Monitor CloudWatch logs for errors
- [ ] Review IAM policies (least privilege)
- [ ] Enable DynamoDB backup
- [ ] Consider Route 53 for custom domain (optional)
- [ ] Enable CloudFront for S3 (optional, for CDN)

---

## 🎉 You're Ready!

Your SR Schools admission portal is now live and ready to accept student registrations!

### Quick Start Summary:
1. `terraform init` → Initialize
2. `terraform apply` → Deploy
3. `aws s3 sync frontend/ s3://bucket-name/` → Upload frontend
4. Visit S3 website endpoint
5. Register and test!

**Happy deploying!** 🚀
