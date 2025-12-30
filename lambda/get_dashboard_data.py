import json
import boto3
import os
from datetime import datetime

dynamodb = boto3.resource('dynamodb')

# Tables
courses_table = dynamodb.Table(os.environ.get('COURSES_TABLE', 'sr-schools-courses'))
faculty_table = dynamodb.Table(os.environ.get('FACULTY_TABLE', 'sr-schools-faculty'))
announcements_table = dynamodb.Table(os.environ.get('ANNOUNCEMENTS_TABLE', 'sr-schools-announcements'))
fees_table = dynamodb.Table(os.environ.get('FEES_TABLE', 'sr-schools-fees'))
admission_status_table = dynamodb.Table(os.environ.get('ADMISSION_STATUS_TABLE', 'sr-schools-admission-status'))


def lambda_handler(event, context):
    """Get dashboard data for student"""
    try:
        http_method = event.get('requestContext', {}).get('http', {}).get('method', 'GET')
        path = event.get('requestContext', {}).get('http', {}).get('path', '')
        
        # Get courses
        if 'courses' in path:
            return get_courses()
        
        # Get faculty
        elif 'faculty' in path:
            return get_faculty()
        
        # Get announcements
        elif 'announcements' in path:
            return get_announcements()
        
        # Get fee structure
        elif 'fees' in path:
            return get_fees()
        
        # Get admission status for a student
        elif 'admission-status' in path:
            application_id = event.get('queryStringParameters', {}).get('application_id')
            return get_admission_status(application_id)
        
        # Default dashboard overview
        else:
            return get_dashboard_overview()
            
    except Exception as e:
        print(f"Error: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({'success': False, 'message': 'Internal server error'}),
            'headers': {'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'}
        }


def get_courses():
    """Get all available courses"""
    try:
        response = courses_table.scan(Limit=20)
        courses = response.get('Items', [])
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'success': True,
                'courses': courses,
                'count': len(courses)
            }),
            'headers': {'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'}
        }
    except Exception as e:
        print(f"Error fetching courses: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({'success': False, 'message': 'Error fetching courses'}),
            'headers': {'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'}
        }


def get_faculty():
    """Get faculty information"""
    try:
        response = faculty_table.scan(Limit=20)
        faculty = response.get('Items', [])
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'success': True,
                'faculty': faculty,
                'count': len(faculty)
            }),
            'headers': {'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'}
        }
    except Exception as e:
        print(f"Error fetching faculty: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({'success': False, 'message': 'Error fetching faculty'}),
            'headers': {'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'}
        }


def get_announcements():
    """Get latest announcements"""
    try:
        response = announcements_table.scan(Limit=10)
        announcements = sorted(
            response.get('Items', []),
            key=lambda x: x.get('timestamp', ''),
            reverse=True
        )
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'success': True,
                'announcements': announcements[:10]
            }),
            'headers': {'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'}
        }
    except Exception as e:
        print(f"Error fetching announcements: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({'success': False, 'message': 'Error fetching announcements'}),
            'headers': {'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'}
        }


def get_fees():
    """Get fee structure"""
    try:
        response = fees_table.scan()
        fees = response.get('Items', [])
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'success': True,
                'fees': fees
            }),
            'headers': {'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'}
        }
    except Exception as e:
        print(f"Error fetching fees: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({'success': False, 'message': 'Error fetching fees'}),
            'headers': {'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'}
        }


def get_admission_status(application_id):
    """Get admission status for a student"""
    try:
        if not application_id:
            return {
                'statusCode': 400,
                'body': json.dumps({'success': False, 'message': 'Application ID required'}),
                'headers': {'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'}
            }
        
        response = admission_status_table.get_item(Key={'application_id': application_id})
        status = response.get('Item', {})
        
        if not status:
            return {
                'statusCode': 404,
                'body': json.dumps({'success': False, 'message': 'Application not found'}),
                'headers': {'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'}
            }
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'success': True,
                'status': status
            }),
            'headers': {'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'}
        }
    except Exception as e:
        print(f"Error fetching admission status: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({'success': False, 'message': 'Error fetching status'}),
            'headers': {'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'}
        }


def get_dashboard_overview():
    """Get dashboard overview with all data"""
    try:
        courses = courses_table.scan(Limit=5).get('Items', [])
        announcements = announcements_table.scan(Limit=5).get('Items', [])
        faculty = faculty_table.scan(Limit=3).get('Items', [])
        
        return {
            'statusCode': 200,
            'body': json.dumps({
                'success': True,
                'overview': {
                    'courses': courses,
                    'announcements': announcements,
                    'faculty': faculty,
                    'timestamp': datetime.utcnow().isoformat()
                }
            }),
            'headers': {'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'}
        }
    except Exception as e:
        print(f"Error fetching overview: {str(e)}")
        return {
            'statusCode': 500,
            'body': json.dumps({'success': False, 'message': 'Error fetching overview'}),
            'headers': {'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*'}
        }
