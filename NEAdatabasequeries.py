from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import DateTime
import datetime
from datetime import *
from NEAsetupdatabases import db, StudentAccounts, TeacherAccounts, Classes, ClassesStudentLink, DropInSessions, DropInSessionBookingDetails
import base64

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///mainnea.db'
# Initialize the database
db.init_app(app)

# creating all tables (if already created this does nothing)
with app.app_context():
    db.create_all()

# function to add new account to student table
@app.route('/registerstudentaccount', methods=['POST'])
def add_new_student_account():
    # Get data from the request
    data = request.json
    try:
        # Create a new Accounts instance and adding and commiting it to the database
        new_student_account = StudentAccounts(firstname=data['firstname'], lastname=data['lastname'], emailaddress=data['emailaddress'], yeargroup = data['yeargroup'], password = data['password'])
        db.session.add(new_student_account)
        db.session.commit()
        # returning a message to say that the details have been added to the database
        return jsonify('Student registered succesfully'), 200
    except:
        # if there is an error with the try clause this function returns an error message
        return jsonify('Error')
        
# Function to add new teacher account to teacher table
@app.route('/registerteacheraccount', methods=['POST'])
def add_new_teacher_account():
    # Get data from the request
    data = request.json
    try:
        # Create a new Accounts instance and adding and commiting it to the database
        new_teacher_account = TeacherAccounts(firstname=data['firstname'], lastname=data['lastname'], emailaddress=data['emailaddress'], title=data['title'], password = data['password'])
        db.session.add(new_teacher_account)
        db.session.commit()
        # returning a message to say that the details have been added to the database
        return jsonify('Teacher registered succesfully'), 200
    except:
        # if there is an error with the try clause this function returns an error message
        return jsonify('Error')

# function to check whether a teacher account with a given email address exists
@app.route('/checkaccountexists', methods=['GET'])
def check_teacher_account_exists():
    # Get data from the request
    email_address = request.args['emailaddress']
    try:
        # Equate students to the accounts with the email address provided
        teacher_accounts = db.session.query(TeacherAccounts).filter_by(emailaddress=email_address).all()
        # Equate students to the accounts with the email address provided
        students_accounts = db.session.query(StudentAccounts).filter_by(emailaddress=email_address).all()
        # If both of these are empty then no account exists with this email and we return true otherwise we return false
        if len(teacher_accounts)==0 and len(students_accounts)==0:
            return jsonify(False), 200
        else:
            return jsonify(True), 200
    except:
        # if there is an error with the try clause this function returns an error message
        return jsonify('Error')
        
# function to check whether email address and password match for a given student account
@app.route('/checkstudentaccountdetailsmatch', methods=['GET'])
def check_for_student_account():
    # Get data from the request
    email_address = request.args['emailaddress']
    password = request.args['password']
    try:
        # retrieving accounts with email address and password provided
        student_account = db.session.query(StudentAccounts).filter_by(emailaddress=email_address, password=password).all()
        # if this exists the length of student_account will be one so the function will return that there is a match
        # otherwise the function will return that there is not a match
        if len(student_account) == 1:
            return jsonify(True), 200
        else:
            return jsonify(False), 200
    except:
        # if there is an error with the try clause this function returns an error message
        return jsonify('Error')

@app.route('/checkteacheraccountdetailsmatch', methods=['GET'])
def check_for_teacher_account():
    # function to check whether email address and password match for a given teacher account
    # Get data from the request
    email_address = request.args['emailaddress']
    password = request.args['password']
    try:
        # retrieving accounts with email address and password provided
        teacher_account = db.session.query(TeacherAccounts).filter_by(emailaddress=email_address, password=password).all()
        # if this exists the length of teacher_account will be one so the function will return that there is a match
        # otherwise the function will return that there is not a match
        if len(teacher_account) == 1:
            return jsonify(True), 200
        else:
            return jsonify(False), 200
    except:
        # if there is an error with the try clause this function returns an error message
        return jsonify('An error occured'), 500

@app.route('/updatepassword', methods=['POST'])
def update_password():
    try:
        # getting data from request
        data = request.json
        email_address = data['email_address']
        new_password = data['new_password']
        # checking if a teacher or student account and depending on which updating the corresponding table
        # getting student account with email address
        student_account = db.session.query(StudentAccounts).filter_by(emailaddress=email_address).all()
        # if no student account exists with this email address account must be teacher (and email exists bc we have already checked this)
        # if lenght of it is 0 means no student account exists so we update teacher table otherwise update student table
        if len(student_account) == 0:
            # updating the teacher account with the new password using email address to identify
            db.session.query(TeacherAccounts).filter_by(emailaddress=email_address).update({'password': new_password})
            db.session.commit()
            return jsonify('Database updated!'), 200
        else:
            # updating the student account with the new password using email address to identify
            db.session.query(StudentAccounts).filter_by(emailaddress=email_address).update({'password': new_password})
            db.session.commit()
            return jsonify('Database updated!'), 200
    except:
        # if there is an error with the try clause this function returns an error message
        return jsonify('Error')

@app.route('/getstudentsinyeargroup', methods=['GET'])
def get_student_details_in_year_group():
    try:
        # Getting year group from params
        year_group = request.args['yeargroup']
        student_names_list = []

        # Query to retrieve every student with the year group provided
        # Need to include email address in this query because there may be some students with the same first and last name
        students = db.session.query(StudentAccounts.firstname, StudentAccounts.lastname, StudentAccounts.emailaddress).filter(StudentAccounts.yeargroup == year_group).all()
        # If there aren't any students in this year an appropiate message is returned
        # Otherwise return the students first and last name in this year group as a list
        if len(students) == 0:
            return jsonify('Empty'), 200
        else:
            for firstname, lastname, email_address in students:
                student_names_list.append(firstname + ' ' + lastname + ' ' + email_address)
            return jsonify(student_names_list), 200
    except:
        # If an error occurs in this code return an error mesage
        return jsonify('Error')

@app.route('/createclass', methods=['POST'])
def create_class():
    # request to add a class to the Classes table
    data = request.json
    try:
        # creating a new instance of Classes and adding it to the table
        new_class = Classes(classname=data['class_name'], teacheremailaddress=data['teacher_email_address'], yeargroup=data['year_group'])
        db.session.add(new_class)
        db.session.commit()
        # Returning a confirmation message
        return jsonify('Class created'), 200
    except:
        # returning an error message if something in the try clause did not work
        return jsonify('Error')

@app.route('/addstudenttoclass', methods=['POST'])
def add_student_to_class():
    # request to add a student to a class by adding it to the student class link table
    data = request.json
    try:
        # creating a new instance of ClassStudentLink and adding it to the table
        new_student_in_class = ClassesStudentLink(classid=data['class_id'], student_email_address=data['student_email_address'])
        db.session.add(new_student_in_class)
        db.session.commit()
        # Returning a confirmation message
        return jsonify('Student added to class'), 200
    except:
        # returning an error message if something in the try clause did not work
        return jsonify('Error')

@app.route('/getclassid', methods=['GET'])
def get_class_id():
    try:
        class_name = request.args['classname']
        # Query to get the class id
        class_id = db.session.query(Classes.classid).filter_by(classname=class_name).all()
        # Gets the classid with classname provided
        class_id = list(class_id[-1])[0]
        return jsonify(class_id), 200
    except:
        # returning an error message if an error has occured in the try clause
        return jsonify('Error')

@app.route('/classnameexists', methods=['GET'])
def class_name_exists():
    # Get data from the request
    class_name = request.args['class_name']
    try:
        # Query to get all classes with class name provided
        classes = db.session.query(Classes).filter_by(classname=class_name).all()

        # If none exist the length of classes will be 0 so we return False implying no classes exist.
        # If length is not 0 then classes already exist with this class name so we return True
        if len(classes)==0:
            return jsonify(False), 200
        else:
            return jsonify(True), 200
    except:
        # if there is an error with the try clause this function returns an error message
        return jsonify('Error')

############ why dictionary
@app.route('/getteacherclasses', methods=['GET'])
def get_teacher_classes():
    # Get data from the request
    teacher_email_address = request.args['teacher_email_address']
    try:
        # Query to get all class names with the teacher email address provided
        class_names = db.session.query(Classes.classname).filter_by(teacheremailaddress=teacher_email_address).all()

        # Turning the tuples returned into a list where each item is a class name
        class_names_list = []
        for class_name in class_names:
            class_names_list.append(class_name[0])

        # Need to return data as a dictionary
        class_names_dictionary = {'Class names': class_names_list}
        return jsonify(class_names_dictionary), 200
    except:
        # if there is an error with the try clause this function returns an error message
        return jsonify('Error')

@app.route('/getstudentsinclass', methods=['GET'])
def get_students_in_class():
    try:
        # Getting year group from params
        class_id = request.args['class_id']
        student_names_list = []

        # Query to retrieve email address of every student in class
        student_email_addresses = db.session.query(ClassesStudentLink.student_email_address).filter(ClassesStudentLink.classid == class_id).all()

        student_details_list = []
        # Getting first, last name and email address of each student we have already retrieved and adding this to a list we will return
        for student_email_address in student_email_addresses:
            student_email_address = student_email_address[0]
            student_details = db.session.query(StudentAccounts.firstname, StudentAccounts.lastname, StudentAccounts.emailaddress).filter(StudentAccounts.emailaddress == student_email_address).all()
            student_details_list.append(student_details)
        # If there aren't any students in this list an appropiate message is returned
        # Otherwise return the students first and last name in this year group as a list
        student_details_list_to_return = []
        if len(student_details_list) == 0:
            return jsonify('Empty'), 200
        else:
            for student_detail in student_details_list:
                for detail_tuple in student_detail:
                    firstname = detail_tuple[0]
                    lastname = detail_tuple[1]
                    email_address = detail_tuple[2]
                student_details_list_to_return.append(firstname + ' ' + lastname + ' ' + email_address)
            return jsonify(student_details_list_to_return), 200
    except:
        # If an error occurs in this code return an error mesage
        return jsonify('Error')

@app.route('/deletestudentsfromclass', methods=['POST'])
def delete_students_from_class():
    data = request.json
    try:
        student_details = ClassesStudentLink.query.filter_by(classid=data['class_id'], student_email_address=data['student_email_address']).all()
        db.session.delete(student_details[0])
        db.session.commit()
        # Returning a confirmation message
        return jsonify('Students deleted succesfully'), 200
    except:
        # returning an error message if something in the try clause did not work
        return jsonify('Error')

@app.route('/checkdropinsessionexists', methods=['GET'])
def check_drop_in_session_exists():
    try:
        teacher_email_address = request.args['teacher_email_address']
        drop_in_session_datetime = request.args['datetime']
        drop_in_session_datetime = datetime.strptime(drop_in_session_datetime, '%Y-%m-%d %H:%M:%S')
        #try:
        # retrieving drop in sessions with email address and datetime provided
        drop_in_session = db.session.query(DropInSessions).filter_by(teacheremailaddress=teacher_email_address, sessiondatetime=drop_in_session_datetime).all()
        # if this exists the length of drop_in_session will be one so the function will return that there is a match, otherwise the function will return that there is not a match
        if len(drop_in_session) == 1:
            return jsonify(True), 200
        else:
            return jsonify(False), 200
    except:
        # if there is an error with the try clause this function returns an error message
        return jsonify('Error')

@app.route('/createdropinsession', methods=['POST'])
def create_drop_in_session():
    # request to add a drop in session to the DropInSessions class
    data = request.json
    teacher_email_address = data['teacher_email_address']
    drop_in_session_datetime = data['drop_in_session_datetime']
    drop_in_session_datetime = datetime.strptime(drop_in_session_datetime, '%Y-%m-%d %H:%M:%S')
    class_id = data['class_id']
    teacher_comment = data['teacher_comment']
    try:
        # creating a new instance of DropInSessions and adding it to the table
        drop_in_session = DropInSessions(teacheremailaddress=teacher_email_address, sessiondatetime=drop_in_session_datetime, classid = class_id, booked=False, teachercomment = teacher_comment)
        db.session.add(drop_in_session)
        db.session.commit()
        # Returning a confirmation message
        return jsonify('Drop in session created'), 200
    except:
        # returning an error message if something in the try clause did not work
        return jsonify('Error')
    
@app.route('/getfuturedropinsessions', methods=['GET'])
def get_future_drop_in_sessions():
    # Get data from the request
    teacher_email_address = request.args['teacher_email_address']
    current_datetime = request.args['current_datetime']
    try:
        # Query to get all drop in sessions that the teacher runs and that are in the future
        drop_in_sessions = db.session.query(DropInSessions.classid, DropInSessions.sessiondatetime).filter(DropInSessions.sessiondatetime > current_datetime, DropInSessions.teacheremailaddress == teacher_email_address).all()
        # Adding each item in the tuple to a list, then adding each list to the drop_in_sessions list
        drop_in_sessions_list = []
        # looping through each tuple in drop_in_sessions
        for drop_in_session in drop_in_sessions:
            drop_in_session_details_list = []
            count = 1
            # looping through each item in the tuple
            for drop_in_session_detail in drop_in_session:
                if count == 1:
                    # Gets the classname using the class id provided
                    class_id = drop_in_session_detail
                    class_name = db.session.query(Classes.classname).filter_by(classid=class_id).all()
                    class_name = list(class_name[-1])[0]
                    drop_in_session_details_list.append(class_name)
                if count == 2:
                    # turn datetime object into a string
                    datetime_string = drop_in_session_detail.strftime('%Y-%m-%d %H:%M:%S')
                    drop_in_session_details_list.append(datetime_string)
                count += 1
            drop_in_sessions_list.append(drop_in_session_details_list)
        if len(drop_in_sessions_list) == 0:
            return jsonify('Empty'), 200
        else:
            return jsonify({'Drop in sessions':drop_in_sessions_list}), 200
    except:
        # if there is an error with the try clause this function returns an error message
        return jsonify('Error')
    
@app.route('/getalldropinsessions', methods=['GET'])
def get_all_drop_in_sessions():
    # Get data from the request
    teacher_email_address = request.args['teacher_email_address']
    boundary_datetime = request.args['boundary_datetime']
    try:
        # Query to get all drop in sessions that the teacher runs and that are in the last 30 days onwards
        drop_in_sessions = db.session.query(DropInSessions.classid, DropInSessions.sessiondatetime).filter(DropInSessions.sessiondatetime > boundary_datetime, DropInSessions.teacheremailaddress == teacher_email_address).all()
        # Adding each item in the tuple to a list, then adding each list to the drop_in_sessions list
        drop_in_sessions_list = []
        # looping through each tuple in drop_in_sessions
        for drop_in_session in drop_in_sessions:
            drop_in_session_details_list = []
            count = 1
            # looping through each item in the tuple
            for drop_in_session_detail in drop_in_session:
                if count == 1:
                    # Gets the classname using the class id provided
                    class_id = drop_in_session_detail
                    class_name = db.session.query(Classes.classname).filter_by(classid=class_id).all()
                    class_name = list(class_name[-1])[0]
                    drop_in_session_details_list.append(class_name)
                if count == 2:
                    # turn datetime object into a string
                    datetime_string = drop_in_session_detail.strftime('%Y-%m-%d %H:%M:%S')
                    drop_in_session_details_list.append(datetime_string)
                count += 1
            drop_in_sessions_list.append(drop_in_session_details_list)
        if len(drop_in_sessions_list) == 0:
            return jsonify('Empty'), 200
        else:
            return jsonify(drop_in_sessions_list), 200
    except:
        # if there is an error with the try clause this function returns an error message
        return jsonify('Error')

@app.route('/getavailablefuturedropinsessions', methods=['GET'])
def get_available_future_drop_in_sessions():
    try:
        # Get data from the request
        studentemailaddress = request.args['student_email_address']
        current_datetime = request.args['current_datetime']
        
        # Getting the class ids of the classes the student is in and then using this to get the drop in sessions relevant to them
        drop_in_sessions_details = []
        class_ids = db.session.query(ClassesStudentLink.classid).filter_by(student_email_address = studentemailaddress).all()
        for class_id in class_ids:
            # Getting value from tuple
            class_id = class_id[0]
            drop_in_session_class_name_datetime = db.session.query(DropInSessions.classid, DropInSessions.sessiondatetime, DropInSessions.dropinsessionid).filter(DropInSessions.sessiondatetime > current_datetime, DropInSessions.classid == class_id).all()
            for item in drop_in_session_class_name_datetime:
                drop_in_sessions_details.append(item)

        # Adding each item in the tuple to a list, then adding each list to the drop_in_sessions list
        drop_in_sessions_list_to_return = {}
        # looping through each tuple in drop_in_session_details
        for drop_in_session_detail in drop_in_sessions_details:
            drop_in_session_details_string = ''
            # Gets the classname using the class id provided
            class_id = drop_in_session_detail[0]
            class_name = db.session.query(Classes.classname).filter_by(classid=class_id).all()
            class_name = class_name[0][0]
            drop_in_session_id = drop_in_session_detail[2]
            # turning datetime into a string so it can be added to final string that is appended
            drop_in_session_datetime = str(drop_in_session_detail[1])
            drop_in_sessions_list_to_return[class_name + ' ' + drop_in_session_datetime] = drop_in_session_id
        if len(drop_in_sessions_list_to_return) == 0:
            return jsonify('Empty'), 200
        else:
            return jsonify(drop_in_sessions_list_to_return), 200
    except:
        # if there is an error with the try clause this function returns an error message
        return jsonify('Error')

@app.route('/getstudentfuturedropinsessions', methods=['GET'])
def get_student_future_drop_in_sessions():
    try:
        # Get data from the request
        student_email_address = request.args['student_email_address']
        current_datetime = request.args['current_datetime']
        
        # Getting the class ids of the classes the student is in and then using this to get the drop in sessions relevant to them
        drop_in_sessions_details = []
        student_drop_in_sessions = db.session.query(DropInSessionBookingDetails.dropinsessionid).filter_by(studentemailaddress=student_email_address)
        for drop_in_session_id in student_drop_in_sessions:
            # Getting value from tuple
            drop_in_session_id = drop_in_session_id[0]
            drop_in_session_class_name_datetime = db.session.query(DropInSessions.classid, DropInSessions.sessiondatetime, DropInSessions.dropinsessionid).filter(DropInSessions.sessiondatetime > current_datetime, DropInSessions.dropinsessionid == drop_in_session_id).all()
            for item in drop_in_session_class_name_datetime:
                drop_in_sessions_details.append(item)

        # Adding each item in the tuple to a list, then adding each list to the drop_in_sessions list
        drop_in_sessions_dictionary_to_return = {}
        # looping through each tuple in drop_in_session_details
        for drop_in_session_detail in drop_in_sessions_details:
            # Gets the classname using the class id provided
            class_id = drop_in_session_detail[0]
            class_name = db.session.query(Classes.classname).filter_by(classid=class_id).all()
            class_name = class_name[0][0]
            drop_in_session_id = drop_in_session_detail[2]
            # turning datetime into a string so it can be added to final string that is appended
            drop_in_session_datetime = str(drop_in_session_detail[1])
            drop_in_sessions_dictionary_to_return[class_name + ' ' + drop_in_session_datetime] = drop_in_session_id
        if len(drop_in_sessions_dictionary_to_return) == 0:
            return jsonify('Empty'), 200
        else:
            return jsonify(drop_in_sessions_dictionary_to_return), 200
    except:
        # if there is an error with the try clause this function returns an error message
        return jsonify('Error')

@app.route('/getstudentpastdropinsessions', methods=['GET'])
def get_student_past_drop_in_sessions():
    try:
        # Get data from the request
        student_email_address = request.args['student_email_address']
        current_datetime = request.args['current_datetime']
        
        # Getting the class ids of the classes the student is in and then using this to get the drop in sessions relevant to them
        drop_in_sessions_details = []
        student_drop_in_sessions = db.session.query(DropInSessionBookingDetails.dropinsessionid).filter_by(studentemailaddress=student_email_address)
        for drop_in_session_id in student_drop_in_sessions:
            # Getting value from tuple
            drop_in_session_id = drop_in_session_id[0]
            drop_in_session_class_name_datetime = db.session.query(DropInSessions.classid, DropInSessions.sessiondatetime, DropInSessions.dropinsessionid).filter(DropInSessions.sessiondatetime < current_datetime, DropInSessions.dropinsessionid == drop_in_session_id).all()
            for item in drop_in_session_class_name_datetime:
                drop_in_sessions_details.append(item)

        # Adding each item in the tuple to a list, then adding each list to the drop_in_sessions list
        drop_in_sessions_dictionary_to_return = {}
        # looping through each tuple in drop_in_session_details
        for drop_in_session_detail in drop_in_sessions_details:
            drop_in_session_details_string = ''
            # Gets the classname using the class id provided
            class_id = drop_in_session_detail[0]
            class_name = db.session.query(Classes.classname).filter_by(classid=class_id).all()
            class_name = class_name[0][0]
            drop_in_session_id = drop_in_session_detail[2]
            # turning datetime into a string so it can be added to final string that is appended
            drop_in_session_datetime = str(drop_in_session_detail[1])
            drop_in_sessions_dictionary_to_return[class_name + ' ' + drop_in_session_datetime] = drop_in_session_id
        if len(drop_in_sessions_dictionary_to_return) == 0:
            return jsonify('Empty'), 200
        else:
            return jsonify(drop_in_sessions_dictionary_to_return), 200
    except:
        # if there is an error with the try clause this function returns an error message
        return jsonify('Error')

@app.route('/getdropinsessionid', methods=['GET'])
def get_drop_in_session_id():
    new_datetime = request.args['datetime']
    new_datetime = datetime.strptime(new_datetime, '%Y-%m-%d %H:%M:%S')
    teacher_email_address = request.args['teacher_email_address']
    try:
        # getting drop in session id using datetime and teacher email address
        drop_in_session_id = db.session.query(DropInSessions.dropinsessionid).filter_by(teacheremailaddress=teacher_email_address, sessiondatetime = new_datetime).all()
        drop_in_session_id = list(drop_in_session_id[-1])[0]
        return jsonify(drop_in_session_id), 200
    except:
        # if there is an error with the try clause this function returns an error message
        return jsonify('Error')

@app.route('/getdropinsessiondatetime', methods=['GET'])
def get_drop_in_session_datetime():
    drop_in_session_id = request.args['drop_in_session_id']
    try:
        # getting drop in session datetime using drop in session
        drop_in_session_datetime = db.session.query(DropInSessions.sessiondatetime).filter_by(dropinsessionid=drop_in_session_id).all()
        drop_in_session_datetime = list(drop_in_session_datetime[-1])[0]
        return jsonify(drop_in_session_datetime), 200
    except:
        # if there is an error with the try clause this function returns an error message
        return jsonify('Error')

@app.route('/getdropinsessionteachercomment', methods=['GET'])
def get_drop_in_session_teacher_comment():
    drop_in_session_id = request.args['drop_in_session_id']
    try:
        # getting drop in session teacher comment using drop in session
        drop_in_session_tc = db.session.query(DropInSessions.teachercomment).filter_by(dropinsessionid=drop_in_session_id).all()
        drop_in_session_tc = list(drop_in_session_tc[-1])[0]
        return jsonify(drop_in_session_tc), 200
    except:
        # if there is an error with the try clause this function returns an error message
        return jsonify('Error')

@app.route('/getdropinsessionclassid', methods=['GET'])
def get_drop_in_session_class_id():
    drop_in_session_id = request.args['drop_in_session_id']
    try:
        # getting drop in session teacher comment using drop in session
        drop_in_session_class_id = db.session.query(DropInSessions.classid).filter_by(dropinsessionid=drop_in_session_id).all()
        drop_in_session_class_id = list(drop_in_session_class_id[-1])[0]
        return jsonify(drop_in_session_class_id), 200
    except:
        # if there is an error with the try clause this function returns an error message
        return jsonify('Error')

@app.route('/getdropinsessionbookedstatus', methods=['GET'])
def get_drop_in_session_booked_status():
    drop_in_session_id = request.args['drop_in_session_id']
    try:
        # getting drop in session teacher comment using drop in session
        drop_in_session_booked_status = db.session.query(DropInSessions.booked).filter_by(dropinsessionid=drop_in_session_id).all()
        drop_in_session_booked_status = list(drop_in_session_booked_status[-1])[0]
        return jsonify(drop_in_session_booked_status), 200
    except:
        # if there is an error with the try clause this function returns an error message
        return jsonify('Error')

@app.route('/getstudentcomment', methods=['GET'])
def get_student_comment():
    drop_in_session_id = request.args['drop_in_session_id']
    student_email_address = request.args['student_email_address']
    try:
        # getting student comment
        student_comment = db.session.query(DropInSessionBookingDetails.studentcomment).filter_by(dropinsessionid=drop_in_session_id, studentemailaddress = student_email_address).all()
        student_comment = list(student_comment[-1])[0]
        return jsonify(student_comment), 200
    except:
        # if there is an error with the try clause this function returns an error message
        return jsonify('Error')

## update comment
@app.route('/getadditionalnotes', methods=['GET'])
def get_additional_notes():
    try:
        drop_in_session_id = request.args['drop_in_session_id']
        student_email_address = request.args['student_email_address']
        # getting student comment
        additional_notes = db.session.query(DropInSessionBookingDetails.additionalnotes).filter_by(dropinsessionid=drop_in_session_id, studentemailaddress = student_email_address).all()
        additional_notes = list(additional_notes[-1])[0]
        return jsonify(additional_notes), 200
    except:
        # if there is an error with the try clause this function returns an error message
        return jsonify('Error')

###########
@app.route('/getuploadedwork', methods=['GET'])
def get_uploaded_work():
    try:
        drop_in_session_id = request.args['drop_in_session_id']
        student_email_address = request.args['student_email_address']
        # getting uploaded work
        uploaded_work = db.session.query(DropInSessionBookingDetails.uploadedphoto).filter_by(dropinsessionid=drop_in_session_id, studentemailaddress = student_email_address).all()
        uploaded_work = list(uploaded_work[-1])[0]
        # if there is no uploaded work the variable is None so the code will return NULL
        if uploaded_work == None:
            return jsonify('NULL')
        # if there was an uploaded image this part of the code will run
        # Decode the binary data in uploaded work to return
        binary_data = base64.b64encode(uploaded_work)
        return binary_data
    except:
        # if there is an error with the try clause this function returns an error message
        return jsonify('Error')

@app.route('/updatedropinsession', methods=['POST'])
def update_drop_in_session():
    # getting the data and then individual new drop in session details
    data = request.json
    new_datetime = data['new_datetime']
    # putting datetime into datetime data format
    try:
        new_datetime = datetime.strptime(new_datetime, '%Y-%m-%d %H:%M:%S')
    except:
        new_datetime = datetime.strptime(new_datetime, '%a, %d %b %Y %H:%M:%S %Z')
    new_class_id = data['new_class_id']
    new_teacher_comment = data['new_teacher_comment']
    teacher_email_address = data['teacher_email_address']
    drop_in_session_id = data['drop_in_session_id']
    try:
        # updating the database in line with the new details usin the drop in session id
        db.session.query(DropInSessions).filter_by(dropinsessionid=drop_in_session_id).update({'sessiondatetime': new_datetime, 'classid':new_class_id, 'teachercomment':new_teacher_comment})
        db.session.commit()
        return jsonify('Database updated!'), 200
    except:
        # if there is an error with the try clause this function returns an error message
        return jsonify('Error')

@app.route('/deletedropinsession', methods=['POST'])
def delete_drop_in_session():
    data = request.json
    drop_in_session_id = data['drop_in_session_id']
    try:
        # if it has been booked, then each instance involving it in DropInSessionDeleted is deleted first
        booked = db.session.query(DropInSessions.booked).filter_by(dropinsessionid=drop_in_session_id).all()
        # getting the boolean value of booked
        booked = booked[0][0]
        # If the session has been booked all the item referencing it in DropInSessionBookingDetails are deleted
        if booked == True:
            drop_in_session_details = db.session.query(DropInSessionBookingDetails).filter_by(dropinsessionid = drop_in_session_id)
            for drop_in_session_detail in drop_in_session_details:
                db.session.delete(drop_in_session_detail)
                db.session.commit()
        #getting the drop in session by identifying it with its id and then deleting it from the DropInSessions table
        drop_in_session = db.session.query(DropInSessions).filter_by(dropinsessionid=drop_in_session_id).all()
        db.session.delete(drop_in_session[0])
        db.session.commit()
        # Returning a confirmation message
        return jsonify('Item deleted succesfully'), 200
    except:
        # returning an error message if something in the try clause did not work
        return jsonify('Error'), 500

@app.route('/getstudentdetailstodisplay')
def get_student_details_to_display():
    drop_in_session_id = request.args['drop_in_session_id']
    try:
        # getting student email addresses using the drop in session id. Need the .join bit because it is a foreign key in this db
        student_email_addresses = db.session.query(DropInSessionBookingDetails.studentemailaddress).join(DropInSessions, DropInSessionBookingDetails.dropinsessionid == DropInSessions.dropinsessionid).filter_by(dropinsessionid=drop_in_session_id).all()

        student_details_to_return = []
        # Going through each email address and getting the first and last name of the student as well and then adding this to a list as a string
        for student_email_address in student_email_addresses:
            student_email_address = student_email_address[0]
            # query to get first and last name of student from their email address
            student_first_and_last_name = db.session.query(StudentAccounts.firstname, StudentAccounts.lastname).filter_by(emailaddress=student_email_address).all()
            # getting first and last name from tuple and adding all data to the string then appending it to the list to return
            first_name = student_first_and_last_name[0][0]
            last_name = student_first_and_last_name[0][1]
            student_details_string = first_name + ' ' + last_name + ' ' + student_email_address
            student_details_to_return.append(student_details_string)
        return jsonify(student_details_to_return), 200
    except:
        # if there is an error with the try clause this function returns an error message
        return jsonify('Error')

@app.route('/updatedropinsessionbookingdetailsadditionalnotes', methods=['POST'])
def update_drop_in_session_details_additional_notes():
    # getting the data and then individual new drop in session details
    data = request.json
    new_additional_notes = data['new_additional_notes']
    student_email_address = data['student_email_address']
    drop_in_session_id = data['drop_in_session_id']
    try:
        # updating the database in line with the new additional notes using the drop in session id and student email address to identify it
        db.session.query(DropInSessionBookingDetails).filter_by(dropinsessionid=drop_in_session_id, studentemailaddress=student_email_address).update({'additionalnotes': new_additional_notes})
        db.session.commit()
        return jsonify('Database updated!'), 200
    except:
        # if there is an error with the try clause this function returns an error message
        return jsonify('Error')

@app.route('/checkstudentbookingexists', methods=['GET'])
def check_student_booking_exists():
    # function to check if a booking for a drop in session already exists for a given student email address
    # Get data from the request
    student_email_address = request.args['student_email_address']
    drop_in_session_id = request.args['drop_in_session_id']
    try:
        # Query to get bookings with this student email address for the drop in session
        bookings = db.session.query(DropInSessionBookingDetails).filter_by(studentemailaddress=student_email_address, dropinsessionid=drop_in_session_id).all()
        # If the student has not yet booked this drop in session then bookings has a length of 0 False will be returned implying no accounts with this email address exist
        if len(bookings)==0:
            return jsonify(False), 200
        else:
            return jsonify(True), 200
    except:
        # if there is an error with the try clause this function returns an error message
        return jsonify('Error')

@app.route('/createstudentbooking', methods=['POST'])
def create_student_booking():
    # request to add a drop in session to the DropInSessions class
    try:
        data = request.json
        student_email_address = data['student_email_address']
        drop_in_session_id = data['drop_in_session_id']
        student_comment = data['student_comment']
        try:
            image_binary_base_64 = data['image_binary_encoded']
            image_binary = base64.b64decode(image_binary_base_64)
            file_uploaded = True
        except:
            file_uploaded = False
        # creating a new instance of DropInSessions and adding it to the table
        # if a file was uploaded adding this to the database and if not not adding anything and leaving attribute NULL
        if file_uploaded == False:
            student_booking = DropInSessionBookingDetails(studentemailaddress=student_email_address, dropinsessionid=drop_in_session_id, studentcomment=student_comment, additionalnotes='')
        else:
            student_booking = DropInSessionBookingDetails(studentemailaddress=student_email_address, dropinsessionid=drop_in_session_id, studentcomment=student_comment, additionalnotes='', uploadedphoto=image_binary)
        db.session.add(student_booking)
        db.session.commit()

        # If the booking record in the DropInSessions table is not True its set to true (if its already true this query does nothing)
        db.session.query(DropInSessions).filter_by(dropinsessionid=drop_in_session_id).update({'booked': True})
        db.session.commit()
        # Returning a confirmation message
        return jsonify('New item added successfully.'), 200
    except:
        # returning an error message if something in the try clause did not work
        return jsonify('Error')

@app.route('/cancelstudentbooking', methods=['POST'])
def cancel_student_booking():
    data = request.json
    drop_in_session_id = data['drop_in_session_id']
    student_email_address = data['student_email_address']
    try:
        # deleting the record in DropInSessionBookingDetails with the student email address and drop in session id provided
        drop_in_session_detail = db.session.query(DropInSessionBookingDetails).filter_by(studentemailaddress = student_email_address, dropinsessionid = drop_in_session_id)
        db.session.delete(drop_in_session_detail[0])
        db.session.commit()

        # Now checking if any other students have booked this drop in session and if not then booked is updated to False in the DropInSessions table
        drop_in_session_details = db.session.query(DropInSessionBookingDetails).filter_by(dropinsessionid = drop_in_session_id).all()
        if len(drop_in_session_details) == 0:
            db.session.query(DropInSessions).filter_by(dropinsessionid=drop_in_session_id).update({'booked': False})
            db.session.commit()
        return jsonify('Item deleted succesfully'), 200
    except:
        # returning an error message if something in the try clause did not work
        return jsonify('Error')

@app.route('/getattendancereportdetails', methods=['GET'])
def get_attendance_report_details():
    #try:
    # getting data from request
    start_datetime = request.args['start_datetime']
    end_datetime = request.args['end_datetime']
    teacher_email_address = request.args['teacher_email_address']

    # getting all drop in sessions ids in datetime range provided
    drop_in_session_ids = db.session.query(DropInSessions.dropinsessionid).filter(DropInSessions.sessiondatetime >= start_datetime,DropInSessions.sessiondatetime <= end_datetime, teacheremailaddress=teacher_email_address).all()

    attendance_report = {}
    # looping through each drop in session 
    for drop_in_session_id in drop_in_session_ids:
        drop_in_session_id = drop_in_session_id[0]

        # getting class id and datetime of drop in session
        class_id_and_datetime = db.session.query(DropInSessions.classid, DropInSessions.sessiondatetime).filter_by(dropinsessionid=drop_in_session_id).all()
        drop_in_session_datetime = class_id_and_datetime[0][1]
        # turning data from datetime object to a string
        drop_in_session_datetime = drop_in_session_datetime.strftime('%Y-%m-%d %H:%M:%S')

        # getting class name from class id
        class_id = class_id_and_datetime[0][0]
        drop_in_session_class_name = (db.session.query(Classes.classname).filter_by(classid = class_id).all())[0][0]
        # turning this data into one string to equate the students who attended the drop in session to 
        drop_in_session_detail_string = 'Drop in session: Class ' + drop_in_session_class_name + ', Date and time: ' + drop_in_session_datetime

        # db query to get all the students who attended the drop in session with the id provided
        students_attending = db.session.query(DropInSessionBookingDetails.studentemailaddress).filter_by(dropinsessionid=drop_in_session_id).all()

        if len(students_attending) > 0:
            students_who_attended_string = '. Students who attended: '
            for student_attending in students_attending:
                student_email_address = student_attending[0]
                # query to get first and last name of student from email address
                student_first_last_name = db.session.query(StudentAccounts.firstname, StudentAccounts.lastname).filter_by(emailaddress=student_email_address).all()
                # getting details from db query
                student_first_name = student_first_last_name[0][0]
                student_last_name = student_first_last_name[0][1]
                # adding this to the list of students who attended this drop in session
                students_who_attended_string += (student_first_name + ' ' + student_last_name + ' (email address: ' + student_email_address + '), ')
            # getting rid of final ', '
            students_who_attended_string = students_who_attended_string[:-2]
            attendance_report[drop_in_session_detail_string] = students_who_attended_string
        else:
            attendance_report[drop_in_session_detail_string] = 'Students who attended: None'
    return jsonify(attendance_report), 200
    # except:
    #     # if there is an error with the try clause this function returns an error message
    #     return jsonify('Error')

if __name__ == '__main__':
    app.run(debug=True)

# check #except bits
# make sure i have not made sending email notifications important or uploading student work
## try sending session reminders via flask server