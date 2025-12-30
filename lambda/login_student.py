import json
import os
import base64
import hashlib
import hmac
from datetime import datetime, timedelta
import boto3

dynamodb = boto3.resource('dynamodb')
table = dynamodb.Table(os.environ['DYNAMODB_TABLE'])

JWT_SECRET = os.environ.get('JWT_SECRET', 'sr-schools-secret-key')


def verify_password(password, password_hash):
    """Verify password against PBKDF2 hash"""
    try:
        decoded = base64.b64decode(password_hash)
        salt = decoded[:16]
        key = decoded[16:]
        
        new_key = hashlib.pbkdf2_hmac('sha256', password.encode(), salt, 100000)
        return key == new_key
    except Exception as e:
        print(f"Password verification error: {str(e)}")
        return False


def create_jwt_token(email, full_name):
    """Create a simple JWT token (header.payload.signature)"""
    try:
        # Header
        header = base64.urlsafe_b64encode(json.dumps({
            'alg': 'HS256',
            'typ': 'JWT'
        }).encode()).decode().rstrip('=')
        
        # Payload
        expiration = datetime.utcnow() + timedelta(hours=24)
        payload = base64.urlsafe_b64encode(json.dumps({
            'email': email,
            'full_name': full_name,
            'iat': datetime.utcnow().isoformat(),
            'exp': expiration.isoformat()
        }).encode()).decode().rstrip('=')
        
        # Signature
        message = f"{header}.{payload}"
        signature = base64.urlsafe_b64encode(
            hmac.new(JWT_SECRET.encode(), message.encode(), hashlib.sha256).digest()
        ).decode().rstrip('=')
        
        token = f"{message}.{signature}"
        return token, expiration.isoformat()
    
    except Exception as e:
        print(f"JWT creation error: {str(e)}")
        raise


def lambda_handler(event, context):
    """Handle student login"""
    try:
        body = json.loads(event['body']) if isinstance(event.get('body'), str) else event.get('body', {})
        
        email = body.get('email', '').lower().strip()
        password = body.get('password', '')
        
        # Validate input
        if not email or not password:
            return {
                'statusCode': 400,
                'body': json.dumps({
                    'success': False,
                    'message': 'Email and password are required'
                }),
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                }
            }
        
        # Get student from DynamoDB
        response = table.get_item(Key={'email': email})
        
        if 'Item' not in response:
            return {
                'statusCode': 401,
                'body': json.dumps({
                    'success': False,
                    'message': 'Invalid email or password'
                }),
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                }
            }
        
        student = response['Item']
        
        # Verify password
        if not verify_password(password, student['password_hash']):
            return {
                'statusCode': 401,
                'body': json.dumps({
                    'success': False,
                    'message': 'Invalid email or password'
                }),
                'headers': {
                    'Content-Type': 'application/json',
                    'Access-Control-Allow-Origin': '*'
                }
            }
        
        # Create JWT token
        token, expiration = create_jwt_token(email, student['full_name'])
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'success': True,
                'message': 'Login successful',
                'token': token,
                'expiration': expiration,
                'student': {
                    'email': student['email'],
                    'full_name': student['full_name'],
                    'mobile': student['mobile'],
                    'dob': student['dob'],
                    'class_applying': student['class_applying'],
                    'address': student['address'],
                    'created_at': student.get('created_at', '')
                }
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
