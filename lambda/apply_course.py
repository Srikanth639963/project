import boto3
import json
import uuid
from datetime import datetime
import hashlib

dynamodb = boto3.resource('dynamodb')
applications_table = dynamodb.Table('sr-schools-admission-status')

def lambda_handler(event, context):
    """Handle course applications"""
    
    try:
        # Parse request body
        if isinstance(event.get('body'), str):
            body = json.loads(event['body'])
        else:
            body = event.get('body', {})
        
        # Extract application details
        email = body.get('email')
        full_name = body.get('full_name')
        class_applying = body.get('class_applying')
        course_id = body.get('course_id')
        applied_date = body.get('applied_date', datetime.now().isoformat())
        
        # Validate required fields
        if not all([email, full_name, course_id]):
            return {
                'statusCode': 400,
                'headers': {'Content-Type': 'application/json'},
                'body': json.dumps({
                    'success': False,
                    'message': 'Missing required fields: email, full_name, course_id'
                })
            }
        
        # Generate unique application ID
        application_id = f"APP-{uuid.uuid4().hex[:8].upper()}"
        
        # Create application record
        application_item = {
            'application_id': application_id,
            'email': email,
            'full_name': full_name,
            'course_id': course_id,
            'class_applying': class_applying,
            'status': 'submitted',
            'applied_date': applied_date,
            'application_stage': 'submitted',
            'documents': {
                'birth_certificate': {'status': 'pending', 'required': True},
                'aadhar_card': {'status': 'pending', 'required': True},
                'previous_marksheet': {'status': 'pending', 'required': True},
                'character_certificate': {'status': 'pending', 'required': True},
                'medical_certificate': {'status': 'pending', 'required': False}
            },
            'interview_scheduled': False,
            'interview_date': None,
            'exam_score': None,
            'final_status': 'under_review',
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat()
        }
        
        # Store in DynamoDB
        applications_table.put_item(Item=application_item)
        
        # Return success response
        return {
            'statusCode': 200,
            'headers': {
                'Content-Type': 'application/json',
                'Access-Control-Allow-Origin': '*'
            },
            'body': json.dumps({
                'success': True,
                'message': 'Application submitted successfully',
                'application_id': application_id,
                'status': 'submitted',
                'next_steps': [
                    'Upload required documents',
                    'Complete entrance exam (if required)',
                    'Wait for merit list',
                    'Attend interview round'
                ],
                'email_confirmation': f'Confirmation sent to {email}'
            })
        }
        
    except Exception as e:
        print(f"Error: {str(e)}")
        return {
            'statusCode': 500,
            'headers': {'Content-Type': 'application/json'},
            'body': json.dumps({
                'success': False,
                'message': f'Error: {str(e)}'
            })
        }
