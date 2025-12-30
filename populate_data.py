#!/usr/bin/env python3
import boto3
from datetime import datetime

dynamodb = boto3.resource('dynamodb', region_name='ap-south-1')

# Populate Courses
courses_table = dynamodb.Table('sr-schools-courses')
courses = [
    {
        'course_id': 'CLASS-I',
        'name': 'Class I - Primary',
        'class': 'Class I',
        'board': 'CBSE Board',
        'strength': 45,
        'fee': 75000,
        'highlights': ['Foundational Learning', 'Play-based Teaching', 'Holistic Development']
    },
    {
        'course_id': 'CLASS-III',
        'name': 'Class III - Primary',
        'class': 'Class III',
        'board': 'CBSE Board',
        'strength': 45,
        'fee': 80000,
        'highlights': ['Reading & Writing', 'Math Fundamentals', 'Creative Activities']
    },
    {
        'course_id': 'CLASS-V',
        'name': 'Class V - Upper Primary',
        'class': 'Class V',
        'board': 'CBSE Board',
        'strength': 42,
        'fee': 85000,
        'highlights': ['Advanced Skills', 'Subject Integration', 'Personality Development']
    },
    {
        'course_id': 'CLASS-VI',
        'name': 'Class VI - Middle',
        'class': 'Class VI',
        'board': 'CBSE Board',
        'strength': 40,
        'fee': 90000,
        'highlights': ['Science Labs', 'Subject Experts', 'Project-based Learning']
    },
    {
        'course_id': 'CLASS-VIII',
        'name': 'Class VIII - Middle',
        'class': 'Class VIII',
        'board': 'CBSE Board',
        'strength': 40,
        'fee': 95000,
        'highlights': ['Advanced Science', 'Tech Integration', 'Competition Prep']
    },
    {
        'course_id': 'CLASS-X',
        'name': 'Class X - Secondary',
        'class': 'Class X',
        'board': 'CBSE Board',
        'strength': 38,
        'fee': 120000,
        'highlights': ['Board Exam Prep', 'Expert Faculty', 'Career Guidance', 'Mock Tests']
    }
]

print("📚 Populating Courses Table...")
for course in courses:
    courses_table.put_item(Item=course)
    print(f"  ✓ Added {course['name']}")

# Populate Faculty
faculty_table = dynamodb.Table('sr-schools-faculty')
faculty = [
    {
        'faculty_id': 'FAC-001',
        'name': 'Dr. Rajesh Kumar',
        'title': 'Principal',
        'department': 'Administration',
        'experience': 18,
        'qualification': 'Ph.D. Education',
        'expertise': ['Educational Leadership', 'Curriculum Design', 'School Management']
    },
    {
        'faculty_id': 'FAC-002',
        'name': 'Mrs. Priya Sharma',
        'title': 'Vice Principal',
        'department': 'Administration',
        'experience': 15,
        'qualification': 'M.A. English',
        'expertise': ['Academic Coordination', 'Student Affairs', 'Faculty Management']
    },
    {
        'faculty_id': 'FAC-003',
        'name': 'Mr. Arun Patel',
        'title': 'Mathematics Teacher',
        'department': 'Mathematics',
        'experience': 12,
        'qualification': 'M.Sc. Mathematics',
        'expertise': ['Algebra', 'Geometry', 'Statistics', 'Competitive Math']
    },
    {
        'faculty_id': 'FAC-004',
        'name': 'Ms. Neha Verma',
        'title': 'Science Teacher',
        'department': 'Science',
        'experience': 10,
        'qualification': 'M.Sc. Physics',
        'expertise': ['Physics', 'Laboratory Work', 'Experiments', 'STEM']
    },
    {
        'faculty_id': 'FAC-005',
        'name': 'Mr. Vikram Singh',
        'title': 'English Teacher',
        'department': 'Languages',
        'experience': 14,
        'qualification': 'M.A. English',
        'expertise': ['Literature', 'Grammar', 'Creative Writing', 'Communication']
    },
    {
        'faculty_id': 'FAC-006',
        'name': 'Dr. Anita Gupta',
        'title': 'Biology Teacher',
        'department': 'Science',
        'experience': 16,
        'qualification': 'Ph.D. Biology',
        'expertise': ['Biology', 'Ecology', 'Botany', 'Zoology']
    },
    {
        'faculty_id': 'FAC-007',
        'name': 'Mr. Suresh Reddy',
        'title': 'Social Studies Teacher',
        'department': 'Social Studies',
        'experience': 11,
        'qualification': 'M.A. History',
        'expertise': ['Indian History', 'Geography', 'Civics', 'Cultural Studies']
    },
    {
        'faculty_id': 'FAC-008',
        'name': 'Mrs. Meera Desai',
        'title': 'Technology Teacher',
        'department': 'Technology',
        'experience': 9,
        'qualification': 'B.Tech. IT',
        'expertise': ['Programming', 'Web Design', 'Digital Literacy', 'Coding']
    },
    {
        'faculty_id': 'FAC-009',
        'name': 'Mr. Rohan Kumar',
        'title': 'Sports Director',
        'department': 'Sports',
        'experience': 13,
        'qualification': 'M.Ed. Physical Education',
        'expertise': ['Cricket', 'Basketball', 'Athletics', 'Fitness', 'Team Building']
    }
]

print("👨‍🏫 Populating Faculty Table...")
for member in faculty:
    faculty_table.put_item(Item=member)
    print(f"  ✓ Added {member['name']}")

# Populate Announcements
announcements_table = dynamodb.Table('sr-schools-announcements')
announcements = [
    {
        'announcement_id': 'ANN-001',
        'title': 'Admission Results Announced',
        'content': 'Class X admission results have been declared. Please check your email for further instructions.',
        'date': datetime.now().isoformat(),
        'priority': 'high'
    },
    {
        'announcement_id': 'ANN-002',
        'title': 'Annual Sports Day - January 15',
        'content': 'Join us for our exciting annual sports day celebration. All students are encouraged to participate.',
        'date': datetime.now().isoformat(),
        'priority': 'medium'
    },
    {
        'announcement_id': 'ANN-003',
        'title': 'Science Exhibition - February 2025',
        'content': 'Students are invited to showcase their science projects. Registration deadline: January 25.',
        'date': datetime.now().isoformat(),
        'priority': 'medium'
    }
]

print("📢 Populating Announcements Table...")
for announcement in announcements:
    announcements_table.put_item(Item=announcement)
    print(f"  ✓ Added {announcement['title']}")

# Populate Fees
fees_table = dynamodb.Table('sr-schools-fees')
fees = [
    {
        'fee_id': 'FEE-CLASS-I',
        'class': 'Class I',
        'annual_fee': 75000,
        'components': {
            'tuition': 50000,
            'activity': 15000,
            'miscellaneous': 10000
        },
        'due_date': '2025-06-30'
    },
    {
        'fee_id': 'FEE-CLASS-X',
        'class': 'Class X',
        'annual_fee': 120000,
        'components': {
            'tuition': 80000,
            'activity': 20000,
            'miscellaneous': 20000
        },
        'due_date': '2025-06-30'
    }
]

print("💰 Populating Fees Table...")
for fee in fees:
    fees_table.put_item(Item=fee)
    print(f"  ✓ Added fees for {fee['class']}")

print("\n✅ All data populated successfully!")
print(f"✓ Added {len(courses)} courses")
print(f"✓ Added {len(faculty)} faculty members")
print(f"✓ Added {len(announcements)} announcements")
print(f"✓ Added {len(fees)} fee structures")
