# 📊 Managing Your Dynamic Data

Your SR Schools system now pulls **real data from AWS cloud**. Here's how to view, update, and manage it.

---

## 🔍 View Current Data

### Option 1: AWS Console (Easiest)

1. **Go to AWS Console:** [https://console.aws.amazon.com](https://console.aws.amazon.com)
2. **Search for DynamoDB**
3. **Click on your table:**
   - `sr-schools-courses`
   - `sr-schools-faculty`
   - `sr-schools-announcements`
   - etc.
4. **Click "Explore Items" tab**
5. **See all your data**

### Option 2: AWS CLI

**View all courses:**
```bash
aws dynamodb scan --table-name sr-schools-courses --region ap-south-1
```

**View all faculty:**
```bash
aws dynamodb scan --table-name sr-schools-faculty --region ap-south-1
```

**View specific course:**
```bash
aws dynamodb get-item \
  --table-name sr-schools-courses \
  --key '{"course_id":{"S":"CLASS-X"}}' \
  --region ap-south-1
```

### Option 3: Python Script

```python
import boto3

dynamodb = boto3.resource('dynamodb', region_name='ap-south-1')

# View all courses
courses_table = dynamodb.Table('sr-schools-courses')
response = courses_table.scan()

print("📚 All Courses:")
for course in response['Items']:
    print(f"  - {course['name']}: ₹{course['fee']}")

# View all faculty
faculty_table = dynamodb.Table('sr-schools-faculty')
response = faculty_table.scan()

print("\n👨‍🏫 All Faculty:")
for person in response['Items']:
    print(f"  - {person['name']} ({person['department']})")
```

---

## ➕ Add New Data

### Add a Course

```bash
aws dynamodb put-item \
  --table-name sr-schools-courses \
  --item '{
    "course_id": {"S": "CLASS-II"},
    "name": {"S": "Class II - Primary"},
    "board": {"S": "CBSE Board"},
    "fee": {"N": "78000"},
    "highlights": {"SS": ["Early Learning", "Creative Play", "Phonics"]}
  }' \
  --region ap-south-1
```

### Add Faculty Member

```bash
aws dynamodb put-item \
  --table-name sr-schools-faculty \
  --item '{
    "faculty_id": {"S": "FAC-010"},
    "name": {"S": "Mr. New Teacher"},
    "title": {"S": "Subject Teacher"},
    "department": {"S": "Mathematics"},
    "experience": {"N": "10"},
    "qualification": {"S": "M.Sc. Subject"},
    "expertise": {"SS": ["Topic1", "Topic2"]}
  }' \
  --region ap-south-1
```

### Add Announcement

```bash
aws dynamodb put-item \
  --table-name sr-schools-announcements \
  --item '{
    "announcement_id": {"S": "ANN-004"},
    "title": {"S": "New Announcement"},
    "content": {"S": "Your announcement text here"},
    "date": {"S": "2025-01-01T10:00:00"},
    "priority": {"S": "medium"}
  }' \
  --region ap-south-1
```

### Using Python Script

Create `add_data.py`:

```python
import boto3
from datetime import datetime

dynamodb = boto3.resource('dynamodb', region_name='ap-south-1')

# Add a new course
courses_table = dynamodb.Table('sr-schools-courses')
courses_table.put_item(Item={
    'course_id': 'CLASS-II',
    'name': 'Class II - Primary',
    'board': 'CBSE Board',
    'fee': 78000,
    'highlights': ['Early Learning', 'Creative Play', 'Phonics']
})
print("✅ Course added")

# Add faculty member
faculty_table = dynamodb.Table('sr-schools-faculty')
faculty_table.put_item(Item={
    'faculty_id': 'FAC-010',
    'name': 'Mr. John Doe',
    'title': 'Senior Teacher',
    'department': 'Mathematics',
    'experience': 15,
    'qualification': 'M.A. Mathematics',
    'expertise': ['Calculus', 'Geometry', 'Problem Solving']
})
print("✅ Faculty added")

# Add announcement
announcements_table = dynamodb.Table('sr-schools-announcements')
announcements_table.put_item(Item={
    'announcement_id': 'ANN-004',
    'title': 'Congratulations to Class X',
    'content': 'Class X students achieved 98% pass rate in board exams!',
    'date': datetime.now().isoformat(),
    'priority': 'high'
})
print("✅ Announcement added")
```

Run it:
```bash
python add_data.py
```

---

## ✏️ Update Existing Data

### Update Course Fee

```bash
aws dynamodb update-item \
  --table-name sr-schools-courses \
  --key '{"course_id":{"S":"CLASS-I"}}' \
  --update-expression "SET fee = :newFee" \
  --expression-attribute-values '{":newFee":{"N":"76000"}}' \
  --region ap-south-1
```

### Update Faculty Qualification

```python
import boto3

dynamodb = boto3.resource('dynamodb', region_name='ap-south-1')
faculty_table = dynamodb.Table('sr-schools-faculty')

# Update faculty member
faculty_table.update_item(
    Key={'faculty_id': 'FAC-001'},
    UpdateExpression='SET qualification = :qual, experience = :exp',
    ExpressionAttributeValues={
        ':qual': 'Ph.D. in Education Leadership',
        ':exp': 19
    }
)
print("✅ Faculty updated")
```

---

## 🗑️ Delete Data

### Delete a Course

```bash
aws dynamodb delete-item \
  --table-name sr-schools-courses \
  --key '{"course_id":{"S":"CLASS-II"}}' \
  --region ap-south-1
```

### Delete Faculty Member

```python
import boto3

dynamodb = boto3.resource('dynamodb', region_name='ap-south-1')
faculty_table = dynamodb.Table('sr-schools-faculty')

faculty_table.delete_item(Key={'faculty_id': 'FAC-010'})
print("✅ Faculty deleted")
```

---

## 🔄 Bulk Operations

### Import CSV Data to Courses

Create `courses.csv`:
```
course_id,name,board,fee,highlights
CLASS-IX,Class IX - Secondary,CBSE Board,110000,Board Prep|Science Labs
CLASS-VII,Class VII - Middle,CBSE Board,90000,Advanced Learning|Competitions
```

Create `import_courses.py`:
```python
import csv
import boto3

dynamodb = boto3.resource('dynamodb', region_name='ap-south-1')
courses_table = dynamodb.Table('sr-schools-courses')

with open('courses.csv', 'r') as f:
    reader = csv.DictReader(f)
    for row in reader:
        courses_table.put_item(Item={
            'course_id': row['course_id'],
            'name': row['name'],
            'board': row['board'],
            'fee': int(row['fee']),
            'highlights': row['highlights'].split('|')
        })
        print(f"✅ Added {row['name']}")
```

Run:
```bash
python import_courses.py
```

---

## 📊 Query Data

### Get All Courses of a Type

```python
import boto3

dynamodb = boto3.resource('dynamodb', region_name='ap-south-1')
courses_table = dynamodb.Table('sr-schools-courses')

# Scan all items
response = courses_table.scan()
courses = response['Items']

# Filter by fee range
expensive = [c for c in courses if c['fee'] > 100000]
print(f"Courses > ₹100k: {len(expensive)}")
```

### Get Faculty by Department

```python
import boto3

dynamodb = boto3.resource('dynamodb', region_name='ap-south-1')
faculty_table = dynamodb.Table('sr-schools-faculty')

response = faculty_table.scan()
faculty = response['Items']

# Group by department
from collections import defaultdict
by_dept = defaultdict(list)
for f in faculty:
    by_dept[f['department']].append(f)

for dept, members in by_dept.items():
    print(f"\n{dept}:")
    for m in members:
        print(f"  - {m['name']}")
```

---

## 🔌 Verify API Responses

### Test Courses API

```bash
curl -X GET https://krlg7umn58.execute-api.ap-south-1.amazonaws.com/prod/courses
```

Response:
```json
{
  "courses": [
    {
      "course_id": "CLASS-I",
      "name": "Class I - Primary",
      "fee": 75000,
      ...
    }
  ]
}
```

### Test Faculty API

```bash
curl -X GET https://krlg7umn58.execute-api.ap-south-1.amazonaws.com/prod/faculty
```

---

## 📋 Current Data Summary

**Courses Table (sr-schools-courses)**
- Total items: 6
- Fields: course_id (PK), name, board, fee, highlights

**Faculty Table (sr-schools-faculty)**
- Total items: 9
- Fields: faculty_id (PK), name, title, department, experience, qualification, expertise

**Announcements Table (sr-schools-announcements)**
- Total items: 3
- Fields: announcement_id (PK), title, content, date, priority

**Fees Table (sr-schools-fees)**
- Total items: 2
- Fields: fee_id (PK), class, annual_fee, components, due_date

**Admission Status Table (sr-schools-admission-status)**
- Total items: 0
- Fields: application_id (PK), email (SK), status, documents, interview_date

**Documents Table (sr-schools-documents)**
- Total items: 0
- Fields: application_id (PK), document_type (SK), url, verification_status

**Messages Table (sr-schools-messages)**
- Total items: 0
- Fields: conversation_id (PK), timestamp (SK), sender, message, read

---

## 🎯 Common Tasks

### Task 1: Add New Class to Admission
1. Add item to `sr-schools-courses` table
2. Reload courses page in browser
3. **New course appears automatically!**

### Task 2: Update Faculty Information
1. Edit item in `sr-schools-faculty` table
2. Reload faculty page
3. **Updates show instantly!**

### Task 3: Post New Announcement
1. Add item to `sr-schools-announcements` table
2. Reload dashboard
3. **Announcement appears automatically!**

### Task 4: Change Course Fee
1. Update fee field in `sr-schools-courses`
2. Reload courses page
3. **New fee displays immediately!**

---

## ⚡ Best Practices

✅ **DO:**
- Use descriptive IDs (CLASS-I, FAC-001, ANN-004)
- Keep data consistent
- Backup before bulk changes
- Test on sample data first
- Use Python for complex operations

❌ **DON'T:**
- Delete active courses without archiving
- Leave empty fields
- Use special characters in IDs
- Manual DynamoDB edits while app is running
- Forget to restart frontend cache

---

## 🚨 Troubleshooting

**"No courses showing on page?"**
- Check DynamoDB table has items
- Verify API route is working
- Check browser console for errors
- Try clearing browser cache
- Restart application

**"Old data still showing?"**
- Clear browser cache: Ctrl+Shift+Delete
- Close and reopen the page
- Check DynamoDB for latest items
- Verify API endpoint is correct

**"Faculty page blank?"**
- Check sr-schools-faculty table exists
- Verify table has items
- Test `/faculty` API endpoint directly
- Check CloudWatch Lambda logs

**"Courses page slow?"**
- DynamoDB may be warming up (usually <300ms)
- Check internet connection
- Verify AWS API Gateway is responsive
- Review CloudWatch metrics

---

## 📞 Quick Reference

**Add Course:**
```bash
aws dynamodb put-item --table-name sr-schools-courses \
  --item '{"course_id":{"S":"CLASS-IX"},"name":{"S":"Class IX"},"fee":{"N":"110000"},...}' \
  --region ap-south-1
```

**Add Faculty:**
```bash
aws dynamodb put-item --table-name sr-schools-faculty \
  --item '{"faculty_id":{"S":"FAC-010"},"name":{"S":"New Teacher"},...}' \
  --region ap-south-1
```

**Add Announcement:**
```bash
aws dynamodb put-item --table-name sr-schools-announcements \
  --item '{"announcement_id":{"S":"ANN-005"},"title":{"S":"News"},...}' \
  --region ap-south-1
```

**View all Courses:**
```bash
aws dynamodb scan --table-name sr-schools-courses --region ap-south-1
```

**View all Faculty:**
```bash
aws dynamodb scan --table-name sr-schools-faculty --region ap-south-1
```

---

**Your data is live in the cloud and updates instantly!** 🚀
