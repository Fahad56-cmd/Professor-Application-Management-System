#!/usr/bin/env python
"""
Seed script to populate demo data into Carrier Bird database.
Creates realistic professors, students, and opportunities for demonstration.
"""

import sys
from datetime import datetime, timedelta
from pathlib import Path

# Add backend to path
backend_path = Path(__file__).parent / "backend"
sys.path.insert(0, str(backend_path))

from sqlmodel import Session, select
from app.db import engine, create_db_and_tables
from app.models import (
    User, Student, Professor, Opportunity,
    RoleEnum, AccountStatus, OppTypeEnum, OppStatusEnum
)
from app.core.auth import hash_password


def seed_demo_data():
    """Populate database with demo data."""
    
    # Ensure tables exist
    print("[*] Creating database tables...")
    create_db_and_tables()
    print("[OK] Database tables created/verified")
    
    with Session(engine) as session:
        # Check if data already exists
        existing_users = session.exec(select(User)).all()
        if len(existing_users) > 1:  # More than just system users
            print("[!] Database already has data. Skipping seed.")
            return
        
        print("\n[*] Seeding demo data...")
        
        # CREATE PROFESSORS
        professors_data = [
            {
                "name": "Dr. Sarah Chen",
                "email": "sarah.chen@university.edu",
                "password": "password123",
                "institution": "MIT",
                "department": "Computer Science",
                "designation": "Associate Professor",
                "faculty_id": "CS-0001"
            },
            {
                "name": "Prof. James Wilson",
                "email": "james.wilson@university.edu",
                "password": "password123",
                "institution": "Stanford",
                "department": "Machine Learning",
                "designation": "Senior Professor",
                "faculty_id": "ML-0002"
            }
        ]
        
        professors = []
        for prof_data in professors_data:
            user = User(
                name=prof_data["name"],
                email=prof_data["email"],
                password_hash=hash_password(prof_data["password"]),
                role=RoleEnum.PROFESSOR,
                status=AccountStatus.ACTIVE,
                created_at=datetime.utcnow()
            )
            session.add(user)
            session.flush()
            
            professor = Professor(
                professor_id=user.user_id,
                institution=prof_data["institution"],
                department=prof_data["department"],
                designation=prof_data["designation"],
                faculty_id=prof_data["faculty_id"],
                is_verified=True
            )
            session.add(professor)
            professors.append(professor)
            print(f"[+] Professor: {prof_data['name']}")
        
        # CREATE STUDENTS
        students_data = [
            {
                "name": "Alice Johnson",
                "email": "alice.johnson@student.edu",
                "password": "password123",
                "institution": "MIT",
                "degree_program": "B.S. Computer Science",
                "semester": 7
            },
            {
                "name": "Bob Smith",
                "email": "bob.smith@student.edu",
                "password": "password123",
                "institution": "Stanford",
                "degree_program": "M.S. Machine Learning",
                "semester": 4
            },
            {
                "name": "Carol Martinez",
                "email": "carol.martinez@student.edu",
                "password": "password123",
                "institution": "MIT",
                "degree_program": "B.S. AI & Robotics",
                "semester": 5
            },
            {
                "name": "David Lee",
                "email": "david.lee@student.edu",
                "password": "password123",
                "institution": "Stanford",
                "degree_program": "Ph.D. Computer Vision",
                "semester": 8
            },
            {
                "name": "Emma Brown",
                "email": "emma.brown@student.edu",
                "password": "password123",
                "institution": "MIT",
                "degree_program": "B.S. Data Science",
                "semester": 6
            }
        ]
        
        students = []
        for student_data in students_data:
            user = User(
                name=student_data["name"],
                email=student_data["email"],
                password_hash=hash_password(student_data["password"]),
                role=RoleEnum.STUDENT,
                status=AccountStatus.ACTIVE,
                created_at=datetime.utcnow()
            )
            session.add(user)
            session.flush()
            
            student = Student(
                student_id=user.user_id,
                institution=student_data["institution"],
                degree_program=student_data["degree_program"],
                semester=student_data["semester"],
                gpa=3.5 + (0.3 if student_data["name"] == "David Lee" else 0),
                projects="Published 2 projects on GitHub",
                publications=1 if student_data["name"] == "David Lee" else 0,
                skills="Python, Machine Learning, Data Analysis"
            )
            session.add(student)
            students.append(student)
            print(f"[+] Student: {student_data['name']}")
        
        # CREATE OPPORTUNITIES
        deadline_base = datetime.utcnow() + timedelta(days=45)
        
        opportunities_data = [
            {
                "professor": professors[0],
                "title": "Research Assistant - AI Safety",
                "type": OppTypeEnum.RESEARCH,
                "domain": "Artificial Intelligence & Safety",
                "description": "Join our team working on AI safety and alignment. We are researching interpretability in large language models. You will work on implementing interpretability techniques, conducting experiments, and writing technical reports.",
                "required_qualifications": "Strong Python skills, understanding of neural networks, familiarity with PyTorch or TensorFlow",
                "min_zindex_threshold": 70.0,
                "num_openings": 2,
                "deadline": deadline_base.date(),
                "status": OppStatusEnum.OPEN,
                "published_at": datetime.utcnow()
            },
            {
                "professor": professors[1],
                "title": "Machine Learning Internship",
                "type": OppTypeEnum.JOB,
                "domain": "Machine Learning",
                "description": "Full-time internship opportunity in our ML engineering team. You will work on developing and deploying machine learning models for real-world applications. Hands-on experience with production ML systems.",
                "required_qualifications": "Python, Machine Learning, SQL, Git version control",
                "min_zindex_threshold": 75.0,
                "num_openings": 3,
                "deadline": (deadline_base + timedelta(days=7)).date(),
                "status": OppStatusEnum.OPEN,
                "published_at": datetime.utcnow()
            },
            {
                "professor": professors[0],
                "title": "Data Science Scholarship",
                "type": OppTypeEnum.SCHOLARSHIP,
                "domain": "Data Science",
                "description": "Prestigious scholarship for exceptional students pursuing data science research. Includes monthly stipend, conference travel funding, and mentorship from leading researchers.",
                "required_qualifications": "GPA > 3.5, published research or strong portfolio, demonstrated leadership",
                "min_zindex_threshold": 80.0,
                "num_openings": 1,
                "deadline": (deadline_base + timedelta(days=14)).date(),
                "status": OppStatusEnum.OPEN,
                "published_at": datetime.utcnow()
            },
            {
                "professor": professors[1],
                "title": "Computer Vision Research Project",
                "type": OppTypeEnum.RESEARCH,
                "domain": "Computer Vision",
                "description": "Collaborative research project on 3D object detection in autonomous driving. We are looking for motivated students to contribute to our cutting-edge research and help publish papers.",
                "required_qualifications": "Experience with computer vision, deep learning frameworks, image processing",
                "min_zindex_threshold": 72.0,
                "num_openings": 2,
                "deadline": (deadline_base + timedelta(days=21)).date(),
                "status": OppStatusEnum.DRAFT,
                "published_at": None
            },
            {
                "professor": professors[0],
                "title": "Software Engineering Internship",
                "type": OppTypeEnum.JOB,
                "domain": "Software Engineering",
                "description": "Internship in our software engineering division. Work on building scalable backend systems using Python and cloud technologies. Great opportunity to learn industry best practices.",
                "required_qualifications": "Python, web frameworks (FastAPI/Django), SQL databases, basic DevOps knowledge",
                "min_zindex_threshold": 65.0,
                "num_openings": 2,
                "deadline": (deadline_base + timedelta(days=30)).date(),
                "status": OppStatusEnum.OPEN,
                "published_at": datetime.utcnow() - timedelta(days=5)
            }
        ]
        
        for opp_data in opportunities_data:
            opportunity = Opportunity(
                professor_id=opp_data["professor"].professor_id,
                title=opp_data["title"],
                type=opp_data["type"],
                domain=opp_data["domain"],
                description=opp_data["description"],
                required_qualifications=opp_data["required_qualifications"],
                min_zindex_threshold=opp_data["min_zindex_threshold"],
                num_openings=opp_data["num_openings"],
                deadline=opp_data["deadline"],
                status=opp_data["status"],
                published_at=opp_data["published_at"],
                created_at=datetime.utcnow()
            )
            session.add(opportunity)
            status_text = "OPEN" if opp_data["status"] == OppStatusEnum.OPEN else "DRAFT"
            print(f"[+] Opportunity ({status_text}): {opp_data['title']}")
        
        session.commit()
        print(f"\n[OK] Demo data seeded successfully!")
        print(f"    - Professors: {len(professors)}")
        print(f"    - Students: {len(students)}")
        print(f"    - Opportunities: {len(opportunities_data)}")
        print(f"\n[INFO] Default credentials for testing:")
        print(f"    Professor 1: sarah.chen@university.edu / password123")
        print(f"    Professor 2: james.wilson@university.edu / password123")
        print(f"    Student 1: alice.johnson@student.edu / password123")
        print(f"    Student 2: bob.smith@student.edu / password123")
        print(f"    Student 3: carol.martinez@student.edu / password123")
        print(f"    Student 4: david.lee@student.edu / password123")
        print(f"    Student 5: emma.brown@student.edu / password123")


if __name__ == "__main__":
    try:
        seed_demo_data()
    except Exception as e:
        print(f"[ERROR] {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
