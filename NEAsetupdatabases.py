from flask_sqlalchemy import SQLAlchemy
import datetime
from datetime import *

# creating the database
db = SQLAlchemy()

# Create table for student accounts
class StudentAccounts(db.Model):
    __tablename__ = 'StudentAccounts'
    firstname = db.Column(db.String(200), nullable=False)
    lastname = db.Column(db.String(200), nullable=False)
    yeargroup = db.Column(db.String(200), nullable=False)
    emailaddress = db.Column(db.String(200), nullable=False, primary_key=True)
    password = db.Column(db.String(200), nullable=False)
    
# Create table for teacher accounts
class TeacherAccounts(db.Model):
    __tablename__ = 'TeacherAccounts'
    firstname = db.Column(db.String(200), nullable=False)
    lastname = db.Column(db.String(200), nullable=False)
    emailaddress = db.Column(db.String(200), nullable=False, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    password = db.Column(db.String(200), nullable=False)

# Create table for classes
class Classes(db.Model):
    __tablename__ = 'Classes'
    classid = db.Column(db.Integer, primary_key=True)
    classname = db.Column(db.String(200), nullable=False)
    teacheremailaddress = db.Column(db.String(200), nullable=False)
    yeargroup = db.Column(db.String(200), nullable=False)

# Create a link table between Classes and students
class ClassesStudentLink(db.Model):
    __tablename__ = 'ClassesStudentLink'
    ClassStudentLinkId = db.Column(db.Integer, primary_key=True, nullable=False)
    classid = db.Column(db.String(200), db.ForeignKey('Classes.classid'), nullable=False)
    student_email_address = db.Column(db.String(200), db.ForeignKey('StudentAccounts.emailaddress'), nullable=False)

# Create a table for drop in session details
class DropInSessions(db.Model):
    __tablename__ = 'DropInSessions'
    dropinsessionid = db.Column(db.Integer, primary_key=True, nullable=False)
    teacheremailaddress = db.Column(db.String(200), db.ForeignKey('TeacherAccounts.emailaddress'), nullable=False)
    sessiondatetime = db.Column(db.DateTime, nullable=False)
    booked = db.Column(db.Boolean, nullable=False)
    classid = db.Column(db.Integer, db.ForeignKey('Classes.classid'), nullable=False)
    teachercomment = db.Column(db.String, nullable=False)

# Create a table that has the details of booked drop in sessions
class DropInSessionBookingDetails(db.Model):
    __tablename__ = 'DropInSessionBookingDetails'
    dropinsessiondetailid = db.Column(db.Integer, primary_key=True)
    dropinsessionid = db.Column(db.Integer, db.ForeignKey('DropInSessions.dropinsessionid'))
    studentemailaddress = db.Column(db.String(200), db.ForeignKey('StudentAccounts.emailaddress'))
    studentcomment = db.Column(db.String)
    additionalnotes = db.Column(db.String)
    uploadedphoto = db.Column(db.BLOB)