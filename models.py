from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class User(db.Model):
    id=db.Column(db.Integer, primary_key=True )
    name=db.Column(db.String(50), nullable=False )
    email = db.Column(db.String(50), unique=True, nullable=False)
    password=db.Column(db.String(50), nullable=False)
    is_admin=db.Column(db.Boolean, default=False)
    is_company=db.Column(db.Boolean, default=False)
    blacklist=db.Column(db.Boolean, default=False)

class Company(db.Model):
    id=db.Column(db.Integer, primary_key=True)
    user_id=db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name=db.Column(db.String(50), nullable=False )
    hr_contact=db.Column(db.String(100), nullable=False)
    industry=db.Column(db.String(50), nullable=False)
    website=db.Column(db.String(200), nullable= False)
    approval=db.Column(db.String(10), default='pending')
    
class Student(db.Model):
    id=db.Column(db.Integer, primary_key=True)
    user_id=db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name=db.Column(db.String(50), nullable=False)
    cgpa=db.Column(db.Float, nullable=False)
    dept=db.Column(db.String(40), nullable=False)
    skills=db.Column(db.String(200), nullable=False, default='N/A')
    resume=db.Column(db.String(200), nullable=False)

class PlacementDrive(db.Model):
    id=db.Column(db.Integer, primary_key=True)
    company_id=db.Column(db.Integer, db.ForeignKey('company.id'), nullable=False)
    job_title=db.Column(db.String(100), nullable=False )
    job_desc=db.Column(db.String(500), nullable=False )
    elig=db.Column(db.String(500), nullable=False )
    skills=db.Column(db.String(200), nullable=False, default='N/A')
    experience=db.Column(db.String(100), nullable=False, default='N/A')
    salary_range=db.Column(db.String(100), nullable=False, default='N/A')
    created=db.Column(db.DateTime,nullable=False, default=datetime.utcnow) 
    deadline=db.Column(db.Date, nullable=False )
    status=db.Column(db.String(50), nullable=False, default='pending' )

class Application(db.Model):
    id=db.Column(db.Integer, primary_key=True)
    student_id=db.Column(db.Integer, db.ForeignKey('student.id'), nullable=False)
    drive_id=db.Column(db.Integer, db.ForeignKey('placement_drive.id'), nullable=False) 
    date=db.Column(db.DateTime, nullable=False, default=datetime.utcnow )
    resume=db.Column(db.String(100), nullable=False )
    status=db.Column(db.String(50), nullable=False, default='applied' )