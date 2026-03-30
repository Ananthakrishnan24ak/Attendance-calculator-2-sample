from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    college_id = db.Column(db.Integer, db.ForeignKey('colleges.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    college = db.relationship('College', backref='users')
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.email}>'


class College(db.Model):
    __tablename__ = 'colleges'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(255), unique=True, nullable=False, index=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    timetables = db.relationship('Timetable', backref='college', cascade='all, delete-orphan')
    calendars = db.relationship('Calendar', backref='college', cascade='all, delete-orphan')
    semesters = db.relationship('Semester', backref='college', cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<College {self.name}>'


class Semester(db.Model):
    __tablename__ = 'semesters'
    
    id = db.Column(db.Integer, primary_key=True)
    college_id = db.Column(db.Integer, db.ForeignKey('colleges.id'), nullable=False)
    name = db.Column(db.String(255), nullable=False)  # e.g., "Spring 2024", "Semester 1"
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    timetables = db.relationship('Timetable', backref='semester', cascade='all, delete-orphan')
    calendars = db.relationship('Calendar', backref='semester', cascade='all, delete-orphan')
    
    __table_args__ = (db.UniqueConstraint('college_id', 'name', name='_semester_college_name_uc'),)
    
    def __repr__(self):
        return f'<Semester {self.name}>'


class Timetable(db.Model):
    __tablename__ = 'timetables'
    
    id = db.Column(db.Integer, primary_key=True)
    college_id = db.Column(db.Integer, db.ForeignKey('colleges.id'), nullable=False)
    semester_id = db.Column(db.Integer, db.ForeignKey('semesters.id'), nullable=False)
    course_name = db.Column(db.String(255), nullable=False)
    days = db.Column(db.String(255), nullable=False)  # comma-separated days
    time = db.Column(db.String(100), default='N/A')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<Timetable {self.course_name}>'


class Calendar(db.Model):
    __tablename__ = 'calendars'
    
    id = db.Column(db.Integer, primary_key=True)
    college_id = db.Column(db.Integer, db.ForeignKey('colleges.id'), nullable=False)
    semester_id = db.Column(db.Integer, db.ForeignKey('semesters.id'), nullable=False)
    holiday_date = db.Column(db.Date, nullable=False)
    description = db.Column(db.String(255), default='Holiday')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    __table_args__ = (db.UniqueConstraint('college_id', 'semester_id', 'holiday_date', 
                                          name='_calendar_date_uc'),)
    
    def __repr__(self):
        return f'<Calendar {self.holiday_date}>'
