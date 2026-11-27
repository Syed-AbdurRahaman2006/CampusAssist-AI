"""
Analyze CampusAssist AI Capabilities
"""
import json
from collections import defaultdict

# Load FAQ data
with open('data.json', 'r', encoding='utf-8') as f:
    faq_data = json.load(f)

print("="*80)
print("CAMPUSASSIST AI - CAPABILITY ANALYSIS REPORT")
print("="*80)

print(f"\n📊 RETRIEVAL AI DATASET: {len(faq_data)} FAQ entries\n")

# Categorize questions by topic
categories = defaultdict(list)

for item in faq_data:
    question = item['question'].lower()
    
    if 'admission' in question or 'apply' in question or 'application' in question:
        categories['Admissions'].append(item)
    elif 'course' in question or 'registration' in question or 'register' in question:
        categories['Course Registration'].append(item)
    elif 'library' in question or 'book' in question or 'borrow' in question:
        categories['Library Services'].append(item)
    elif 'exam' in question or 'test' in question or 'result' in question or 'grade' in question:
        categories['Examinations & Results'].append(item)
    elif 'attendance' in question:
        categories['Attendance'].append(item)
    elif 'scholarship' in question or 'financial' in question or 'loan' in question:
        categories['Scholarships & Financial Aid'].append(item)
    elif 'id card' in question or 'student id' in question or 'visitor' in question or 'campus access' in question:
        categories['Campus Access & ID'].append(item)
    elif 'hostel' in question or 'accommodation' in question or 'residence' in question:
        categories['Hostel & Accommodation'].append(item)
    elif 'bus' in question or 'transport' in question or 'parking' in question or 'vehicle' in question:
        categories['Transportation & Parking'].append(item)
    elif 'placement' in question or 'internship' in question or 'job' in question or 'career' in question:
        categories['Placements & Internships'].append(item)
    elif 'department' in question or 'faculty' in question or 'advisor' in question:
        categories['Departments & Faculty'].append(item)
    else:
        categories['Other'].append(item)

print("📁 CATEGORIES COVERED:\n")
for category, items in sorted(categories.items()):
    print(f"  • {category}: {len(items)} questions")

print("\n" + "="*80)
print("SAMPLE QUESTIONS FROM EACH CATEGORY")
print("="*80)

for category, items in sorted(categories.items()):
    if items:
        print(f"\n📌 {category.upper()} ({len(items)} questions)")
        print("-" * 80)
        for i, item in enumerate(items[:3], 1):
            print(f"\n{i}. Q: {item['question']}")
            print(f"   A: {item['answer'][:150]}..." if len(item['answer']) > 150 else f"   A: {item['answer']}")

# Load SMU training data
print("\n\n" + "="*80)
print("SMU FAQ TRAINING DATASET ANALYSIS")
print("="*80)

try:
    with open('datasets/smu_faq/processed/train.json', 'r', encoding='utf-8') as f:
        smu_train = json.load(f)
    
    with open('datasets/smu_faq/processed/val.json', 'r', encoding='utf-8') as f:
        smu_val = json.load(f)
    
    print(f"\n📊 Training samples: {len(smu_train)}")
    print(f"📊 Validation samples: {len(smu_val)}")
    print(f"📊 Total SMU dataset: {len(smu_train) + len(smu_val)}")
    
    # Analyze SMU topics
    smu_categories = defaultdict(int)
    
    for item in smu_train + smu_val:
        question = item['question'].lower()
        
        if 'parking' in question or 'permit' in question or 'ticket' in question:
            smu_categories['Parking & Permits'] += 1
        elif 'residence' in question or 'hostel' in question or 'room' in question:
            smu_categories['Residence Life'] += 1
        elif 'food' in question or 'dining' in question or 'cafeteria' in question:
            smu_categories['Food Services'] += 1
        elif 'exam' in question or 'grade' in question or 'gpa' in question:
            smu_categories['Exams & Grades'] += 1
        elif 'course' in question or 'registration' in question:
            smu_categories['Course Registration'] += 1
        elif 'counselling' in question or 'health' in question or 'medical' in question:
            smu_categories['Health & Counselling'] += 1
        elif 'library' in question or 'book' in question:
            smu_categories['Library'] += 1
        elif 'scholarship' in question or 'financial' in question:
            smu_categories['Financial Aid'] += 1
        elif 'tour' in question or 'visit' in question or 'campus' in question:
            smu_categories['Campus Information'] += 1
        elif 'society' in question or 'club' in question or 'student' in question:
            smu_categories['Student Life'] += 1
        else:
            smu_categories['Other'] += 1
    
    print(f"\n📁 SMU TRAINING TOPICS:\n")
    for topic, count in sorted(smu_categories.items(), key=lambda x: x[1], reverse=True):
        print(f"  • {topic}: {count} questions")
    
    print(f"\n📝 SAMPLE SMU TRAINING QUESTIONS:\n")
    for i, item in enumerate(smu_train[:10], 1):
        print(f"{i}. {item['question'][:80]}..." if len(item['question']) > 80 else f"{i}. {item['question']}")

except FileNotFoundError as e:
    print(f"❌ SMU training data not found: {e}")

print("\n" + "="*80)
print("ANALYSIS COMPLETE")
print("="*80)
