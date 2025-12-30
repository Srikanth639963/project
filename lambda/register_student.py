import json
import os
import re
import hashlib
import hmac
import base64
from datetime import datetime, timedelta
import boto3
from decimal import Decimal

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table(os.environ['DYNAMODB_TABLE'])

JWT_SECRET = os.environ.get('JWT_SECRET', 'sr-schools-secret-key')
BCRYPT_ROUNDS = int(os.environ.get('BCRYPT_ROUNDS', 12))


def hash_password(password):
    """Hash password using PBKDF2 with SHA256"""
    salt = os.urandom(16)
    key = hashlib.pbkdf2_hmac('sha256', password.encode(), salt, 100000)
    return base64.b64encode(salt + key).decode()


def validate_email(email):
    """Validate email format"""
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None


def validate_mobile(mobile):
    """Validate mobile number (10 digits)"""
    return re.match(r'^\d{10}$', mobile) is not None


def validate_input(data):
    """Validate registration input"""
    errors = []
    
    if not data.get('full_name') or len(data.get('full_name', '').strip()) < 2:
        errors.append("Full name must be at least 2 characters")
    
    if not data.get('email') or not validate_email(data.get('email', '')):
        errors.append("Invalid email format")
    
    if not data.get('password') or len(data.get('password', '')) < 8:
        errors.append("Password must be at least 8 characters")
    
    if not data.get('mobile') or not validate_mobile(data.get('mobile', '')):
        errors.append("Mobile number must be 10 digits")
    
    if not data.get('dob'):
        errors.append("Date of birth is required")
    
    if not data.get('class_applying') or len(data.get('class_applying', '').strip()) == 0:
        errors.append("Class applying for is required")
    
    if not data.get('address') or len(data.get('address', '').strip()) < 5:
        errors.append("Address must be at least 5 characters")
    
    return errors


def lambda_handler(event, context):
    """Handle student registration"""
    try:
        body = json.loads(event['body']) if isinstance(event.get('body'), str) else event.get('body', {})
        
        # Validate input
        errors = validate_input(body)
        if errors:
            return {
                'statusCode': 400,
                'body': json.dumps({
                    'success': False,
                    'message': 'Validation failed',
                    'errors': errors
                }),
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                }
            }
        
        email = body['email'].lower().strip()
        
        # Check if email already exists
        response = table.get_item(Key={'email': email})
        if 'Item' in response:
            return {
                'statusCode': 409,
                'body': json.dumps({
                    'success': False,
                    'message': 'Email already registered'
                }),
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                }
            }
        
        # Hash password
        hashed_password = hash_password(body['password'])
        
        # Store student data
        student_data = {
            'email': email,
            'full_name': body['full_name'].strip(),
            'mobile': body['mobile'],
            'dob': body['dob'],
            'class_applying': body['class_applying'].strip(),
            'address': body['address'].strip(),
            'password_hash': hashed_password,
            'created_at': datetime.utcnow().isoformat(),
            'status': 'active'
        }
        
        table.put_item(Item=student_data)
        
        return {
            'statusCode': 201,
            'body': json.dumps({
                'success': True,
                'message': 'Student registered successfully',
                'email': email
            }),
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            }
        }
    
    except Exception as e:
        print(f"Error: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({
                'success': False,
                'message': 'Internal server error',
                'error': str(e)
            }),
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            }
        }
