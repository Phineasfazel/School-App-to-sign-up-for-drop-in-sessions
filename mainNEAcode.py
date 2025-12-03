# importing all libraries and modules used
import tkinter as tk
from tkinter import ttk
import NEAdatabasequeries
import requests
from tkinter import messagebox
from tkinter import *
import re
import datetime
from datetime import *
import time
from email.message import EmailMessage
import ssl
import smtplib
from tkinter import filedialog
from PIL import ImageTk, Image
import base64
import io

class Stack:
    def __init__(self, size):
        self.size = size
        self.array = [None for i in range(size)]
        self.stackIndex = -1

    def push(self, item):
        # adding an item to stack 
        # if the stack is full items cant be added so an error message is printed
        if self.isFull():
            print(f"Stack is full. Cannot push.")
            return
        self.stackIndex += 1
        self.array[self.stackIndex] = item

    def pop(self):
        # popping an item from the stack
        # if the stack is empty items cant be removed so an error message is printed
        if self.isEmpty():
            print(f"Stack is empty. Cannot pop.")
            return
        item = self.array[self.stackIndex]
        self.stackIndex -= 1
        return item

    def isEmpty(self):
        # if the index of the stack is less than 0 then the stack is empty so True is returned otherwise False is returned
        return self.stackIndex < 0

    def isFull(self):
        # if the index of the stack is greater than or equal to the size of the stack-1 (-1 because index starts at 0 not 1) then the stack is full so True is returned otherwise False is returned
        return self.stackIndex >= self.size - 1

class RandomNumberGenerator:
    def __init__(self, seed=None, multiplier=1664525, increment=1013904223, modulus=2**32):
        if seed is None:
            # using the current time to generate a seed
            seed = int(time.time() * 1000)
        self.seed = seed
        self.multiplier = multiplier
        self.increment = increment
        self.modulus = modulus

    def generate(self):
        # generating the number
        self.random_number = (self.multiplier * self.seed + self.increment) % self.modulus
        return self.random_number

class BaseWindow(ttk.Frame):
    # Declaring subroutines and tkinter widgets that are general and can be used by many classes
    def __init__(self, master=None):
        super().__init__(master)
        self.master=master
        self.grid()
        # Creating a stack of size 10
        self.stack = Stack(10)
        # defining the salt used in the hashing algorithm
        self.salt = 'B85ooOJX1bGu9+mzxAGa4VO'

        # Creating a back button that takes you back to the last frame
        self.back_button = ttk.Button(self, text='Back', command=self.go_to_last_frame)
        self.back_button.grid(row=0, column = 0, columnspan=3)
    
    def go_to_last_frame(self):
        # function that takes the user back to the last frame they were using
        # popping the top item from the stack. This will be the last frame that user was on because every time a new frame is created the last frame is added to the stack
        last_frame = self.stack.pop()

        # making the current frame empty and then creating a new frame depending on the last frame the user was on
        # passing in either nothing into the class, the back button stack, the email address (of the student or teacher depending on who the class is for) or both the back button stack and the email address
        self.reset_window()
        if last_frame == 'MainMenu':
            main_menu_frame = MainMenu(self)
        if last_frame == 'Login':
            login_frame = Login(self, self.stack)
        if last_frame == 'TeacherHomePage':
            teacher_home_page_frame = TeacherHomePage(self, self.stack, self.email_address)
        if last_frame == 'Classes':
            classes_frame = Classes(self, self.stack, self.email_address)
        if last_frame == 'DropInSessions':
            drop_in_sessions_frame = DropInSessions(self, self.stack, self.email_address)
        if last_frame == 'StudentHomePage':
            student_home_page_frame = StudentHomePage(self, self.stack, self.email_address)
        if last_frame == 'ForgotPassword':
            forgot_password_frame = ForgotPassword(self, self.stack)

    def create_page_title(self, title):
        # Creating the title of the page. Creating and placing the title label
        self.page_title = ttk.Label(self, text=title, font = 25)
        self.page_title.grid(row=1, column=0)
    
    def create_error_message_label(self, row_number):
        # Create and place the error message label
        # Its default state is being empty displaying no error but if one is detected then it is updated correspondingly
        self.error_message_label = ttk.Label(self, text='')
        self.error_message_label.grid(row=row_number, column=0)

    def reset_window(self):
        # Makes the current window empty
        # Remove all widgets from the frame
        for widget in self.winfo_children():
            widget.destroy()

    def merge_sort(self, list_input):
        if len(list_input) > 1:
            # finding middle of list
            mid = len(list_input) // 2
            # creating 2 lists which are top and bottom half of list
            left = list_input[:mid]
            right = list_input[mid:]

            # Recursive call on each half
            self.merge_sort(left)
            self.merge_sort(right)

            # Two iterators for traversing the two halves
            i = 0
            j = 0
            
            # Iterator for the main list
            k = 0
            
            while i < len(left) and j < len(right):
                if left[i] <= right[j]:
                    # The value from the left half has been used
                    list_input[k] = left[i]
                    # Move the iterator forward
                    i += 1
                else:
                    list_input[k] = right[j]
                    j += 1
                # Move to the next slot
                k += 1

            # For all the remaining values
            while i < len(left):
                list_input[k] = left[i]
                i += 1
                k += 1

            while j < len(right):
                list_input[k]=right[j]
                j += 1
                k += 1
        return list_input

    def in_email_address_form(self, email_address):
        # Using regular expressions to check if something is in the email address format. The pattern ^[^@\s]+@[^@\s]+\.[^@\s]+$ checks if there are 1 or more characters that aren't '@' or whitespace, then '@', then 1 or more characters that aren't '@' or whitespace, then '.', then 1 or more characters that aren't '@' or whitespace
        if re.match('^[^@\s]+@[^@\s]+\.[^@\s]+$', email_address):
            return True
        else:
            return False

    def complex_password(self, password):
        # Checking if there is a special character (including numbers) included in the password
        special_characters = ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '!', '@', '#', '$', '%', '^', '&', '*', '(', ')', '-', '_', '=', '+', '`', '~', '{', '}', '[', ']', '|', '\\', ':', ';', '"', "'", '<', '>', ',', '.', '/', '?']
        special_characters_count = 0
        # going through each item and checking if it is in the special_characters list, if so then adding 1 to the special characters count
        for item in list(password):
            if item in special_characters:
                special_characters_count += 1
        # if the special characters count is 0 then none have been used in the password therefore an error message is returned
        if special_characters_count == 0:
            return 'Password must contain special characters'

    def mix(self, hashed_value, character_value, salt_character_sum, recursion_depth):
        # if the recursion depth has reached 0 then no more recursion will be done and the mixed value will be returned
        if recursion_depth == 0:
            return hashed_value
        # otherwise the recursion value is decrease by one and the mixed value is mixed again
        else:
            recursion_depth -= 1

        # doing a bitwise left shift on the hashed value by 5 positions and performing a bitwise xor operation with this and the character value
        first_half = (hashed_value << 5) ^ (character_value)
        # doing a bitwise right shift on the character value by 3 positions and performing a bitwise xor operation with this and the character value
        second_half = (character_value >> 3) ^ (character_value)
        # adding both these results together with the salt and recursion depth
        mixed_value = first_half + second_half + salt_character_sum + recursion_depth
        # performing a bitwise logical and with 4294967295 (in binary a 32 bit number where each value a 1) to ensure that the returned value is 32 bits
        mixed_value_to_return = mixed_value & 4294967295
        # Recursive call with decreased recursion depth
        return self.mix(mixed_value_to_return, character_value, salt_character_sum, recursion_depth)

    def hashing_algorithm(self, password, salt):
        # turning password into bytes
        password_as_bytes = password.encode()
        # adding 0s to password_as_bytes until length of password a multiple of 4
        while len(password_as_bytes) % 4 != 0:
            password_as_bytes += '0'.encode()
        # adding bytes to a list in groups of 4
        bytes_list = []
        for i in range(0, len(password_as_bytes), 4):
            four_bytes = []
            for x in range(4):
                four_bytes.append(password_as_bytes[i+x])
            bytes_list.append(four_bytes)
        
        # creating the start value by xoring the sum of the characters in the password and the salt
        password_character_sum = 0
        for character in password:
            password_character_sum += ord(character)
        salt_character_sum = 0
        for character in salt:
            salt_character_sum += ord(character)
        start_value = password_character_sum ^ salt_character_sum

        # setting last sum to be start value
        last_sum = start_value
        for four_bytes in bytes_list:
            # for each byte in this list multiplying first by 256^3, second by 256^2, third by 256 and fourth by 1.
            byte_one = four_bytes[0]*(256**3)
            byte_two = four_bytes[1]*(256**2)
            byte_three = four_bytes[2]*256
            byte_four = four_bytes[3]*1
            # adding all these together to get a 32 bit integer
            sum = byte_one + byte_two + byte_three + byte_four
            # calling the mix operation on the sum and last sum (also inputting a salt character sum and recursion depth)
            # defining a recursion depth which is passed into the mix function
            recursion_depth = 5
            last_sum = self.mix(sum, last_sum, salt_character_sum, recursion_depth)

        # setting the hashed password to be the last sum
        hashed_password = last_sum
        return hashed_password

class MainMenu(BaseWindow, ttk.Frame):
    def __init__(self, master=None):
        super().__init__(master)
        self.master=master
        # Creating login button for main menu which when clicked will load the login page
        self.login_button = ttk.Button(self, text='Login', command=self.create_login_frame)
        self.login_button.grid(row=0, column=0)

        # Creating a register button for main menu which when clicked will load the register page
        self.register_button = ttk.Button(self, text='Register', command = self.create_register_frame)
        self.register_button.grid(row=0, column=1)
    
    def create_register_frame(self):
        # Pushing the current frame onto the stack and then loading the new one
        self.stack.push('MainMenu')
        # Load the register page
        self.reset_window()
        # Creating an instance of the regsiter class, loading the register page
        register_window = Register(self, self.stack)

    def create_login_frame(self):
        # Pushing the current frame onto the stack and then loading the new one
        self.stack.push('MainMenu')
        # make the current window empty and load the login frame
        self.reset_window()
        login_frame = Login(self, self.stack)

class Login(BaseWindow, ttk.Frame):
    def __init__(self, master=None, stack=None):
        super().__init__(master)
        self.stack=stack
        self.master=master

        # creating title of page and the error message label
        self.create_page_title('Login')
        self.create_error_message_label(6)

        # Creating and placing the Label and dropdown for the account type
        self.dropdown_label = ttk.Label(self, text='Account type:')
        self.dropdown_label.grid(row=2, column=0)

        self.account_type_dropdown_var = tk.StringVar(self)
        self.account_type_dropdown = ttk.Combobox(self, values=['Teacher', 'Student'], state='readonly', textvariable=self.account_type_dropdown_var)
        self.account_type_dropdown.grid(row=2, column=1)

        # Creating and placing the Label and Entry for the username
        self.email_address_label = ttk.Label(self, text='Email address: ')
        self.email_address_label.grid(row=3, column=0)
        
        self.email_address_entry = ttk.Entry(self)
        self.email_address_entry.grid(row=3, column=1)

        # Creating and placing the Label and Entry for the password
        self.password_label = ttk.Label(self, text='Password: ')
        self.password_label.grid(row=4, column=0)

        self.password_entry = ttk.Entry(self, show="•")
        self.password_entry.grid(row=4, column=1)

        # Create and place the login button
        # Calls the login function to check if the details are correct for an account or wrong and so an error message should be displayed
        self.login_button = ttk.Button(self, text='Login', command=self.login)
        self.login_button.grid(row=5, column=0)

        # Create and place the forgot password button that takes you to a page where you can reset your password
        self.forgot_password_button = ttk.Button(self, text='Forgot password', command=self.create_forgot_password_frame)
        self.forgot_password_button.grid(row=5, column=1)

    def create_forgot_password_frame(self):
        # Pushing the current frame onto the stack and then loading the new one
        self.stack.push('Login')
        # make the current window empty and load the login frame
        self.reset_window()
        forgot_password_frame = ForgotPassword(self, self.stack)

    def login(self):
        #checking if the login was a succesful match
        # Checking if they have not chosen an account type and an appropiate error message is displayed
        if self.get_account_type() == '':
            self.error_message_label.config(text='You have not selected an account type')
        # If email address and password do not match appropiate error message displayed
        elif self.check_account_exists(self.get_account_type()) == False:
            # Updating the error label to tell the user that the details they inputted do not match for an account
            self.error_message_label.config(text='Username and password do not match. Input your details again')
        # if an error arises appropiate error message displayed
        elif self.check_account_exists(self.get_account_type()) == 'Error':
            # Updating the error label to tell the user that the details they inputted do not match for an account
            self.error_message_label.config(text='Error')
            return
        # If email and password match for an account homepage displayed
        else:
            self.error_message_label.config(text='Login succesful!')
            email_address = self.email_address_entry.get()
            account_type = self.get_account_type()
            # reset window to blank so the homepage frame will be blank and new widgets can be created
            self.reset_window()
            # Load homepage
            if account_type == 'Student':
                # Pushing the current frame onto the stack and then loading the new one
                self.stack.push('Login')
                student_home_page_frame = StudentHomePage(self, self.stack, email_address=email_address)
            else:
                # Pushing the current frame onto the stack and then loading the new one
                self.stack.push('Login')
                teacher_home_page_frame = TeacherHomePage(self, self.stack, email_address=email_address)

    def check_account_exists(self, account_type):
        # Send GET request to check if an account with this email address and password exists
        email_address = self.email_address_entry.get()
        password_input = self.password_entry.get()
        # hashing the inputted password and adding the hased password to the database
        hashed_password = self.hashing_algorithm(password_input, self.salt)
        if account_type == 'Student':
            url = 'http://127.0.0.1:5000/checkstudentaccountdetailsmatch'
        else:
            url = 'http://127.0.0.1:5000/checkteacheraccountdetailsmatch'
        data = {'emailaddress':email_address, 'password':hashed_password}
        # getting the response and returning this
        response = requests.get(url, params=data)
        data_response = response.json()
        return data_response

    def get_account_type(self):
        # Getting the users input
        self.account_type = self.account_type_dropdown_var.get()
        # If the user selects teacher, this function returns teacher, and if the user selects student then this function returns student
        return self.account_type

class ForgotPassword(BaseWindow, ttk.Frame):
    def __init__(self, master=None, stack=None):
        super().__init__(master)
        self.stack=stack
        self.master=master

        # creating page title and error message label
        self.create_page_title('Forgot password')
        self.create_error_message_label(5)

        # creating and placing label and entry for email address
        self.email_address_label = ttk.Label(self, text='Email address')
        self.email_address_label.grid(row=2, column=0)
        self.email_address_entry = ttk.Entry(self)
        self.email_address_entry.grid(row=2, column=1)

        # creating and placing button that sends a unique code to the email that the user can input and if this matches they can reset their password
        self.send_code_button = ttk.Button(self, text='Send code', command=self.send_code_to_email)
        self.send_code_button.grid(row=3, column=0)

    def send_code_to_email(self):
        # getting the inputted email address
        email_address = self.email_address_entry.get()
        # checking if no email address inputted
        if email_address == '':
            self.error_message_label.config(text='Enter an email address')
            return
        # Checking if email address in correct format
        if self.in_email_address_form(email_address) == False:
            self.error_message_label.config(text='Email address in wrong format')
            return
        
        # checking if an account with email address inputted exists
        account_with_email_address_exists = self.check_account_with_email_address_exists(email_address)
        if account_with_email_address_exists == 'Error':
            self.error_message_label.config(text='Error')
            return
        if  account_with_email_address_exists == False:
            self.error_message_label.config(text='No account exists with this email address')
            return

        # creating a unique random code to send to their email address
        # using the random number generator class to get a number
        random_number_generator = RandomNumberGenerator()
        random_number = random_number_generator.generate()
        # this number will be longer than 6 digits so I am making the number 6 digits long
        self.unique_code = int(str(random_number)[:6])
        # calling a function to send the unique code to their email address with a message
        email_sent = self.send_email(email_address, self.unique_code)
        if email_sent == 'Eror':
            self.error_message_label.config(text='Error sending email')
        else:
            self.error_message_label.config(text='Email sent succesfully')

            # creating a button that takes you to a new page where you can reset your password and enter the unique code sent to your email address. This is only available if the code was sent succesfully to the email address
            self.reset_password_button = ttk.Button(self, text='Reset password', command=self.load_reset_password_frame)
            self.reset_password_button.grid(row=3, column=1)

    def check_account_with_email_address_exists(email_address):
        # checking if the email address exists for an account
        # Send GET request to the database to see an account with the email address provided exists
        url = 'http://127.0.0.1:5000/checkaccountexists'
        data = {'emailaddress':email_address}
        response = requests.get(url, params=data)
        data_response = response.json()
        return data_response
    
    def load_reset_password_frame(self):
        # Pushing the current frame onto the stack and then loading the new one
        self.stack.push('ForgotPassword')
        # getting the email address from the email address entry
        email_address = self.email_address_entry.get()
        # make the current window empty and load the login frame
        self.reset_window()
        reset_password_frame = ResetPassword(self, self.stack, self.unique_code, email_address)
    
    def send_email(self, email_address, unique_code):
        try:
            # using a google account with email address neacodingproject999 and password hglw cphy hoam weqv. email will be sent to email address passed in as a parameter with the unique code contained in the email
            email_sender = 'neacodingproject999@gmail.com'
            email_password = 'hglw cphy hoam weqv'
            email_receiver = email_address

            # defining content of email
            subject = 'Reset password'
            body = 'Your code to reset your password is: ' + unique_code
            email = EmailMessage()
            email['From'] = email_sender
            email['To'] = email_receiver
            email['Subject'] = subject
            email.set_content(body)

            # adding security and sending email
            context = ssl.create_default_context()
            with smtplib.SMTP_SSL('smtp.gmail.com', 465, context=context) as smtp:
                smtp.login(email_sender, email_password)
                smtp.sendmail(email_sender, email_receiver, email.as_string())
            return 'Email sent'
        except:
            # returning an error message if an error arose
            return 'Error'

class ResetPassword(BaseWindow, ttk.Frame):
    def __init__(self, master=None, stack=None, unique_code=None, email_address=None):
        super().__init__(master)
        self.stack=stack
        self.master=master
        self.unique_code = '147980'
        self.email_address=email_address
        # creating page title and error message label
        self.create_page_title('Reset password')
        self.create_error_message_label(6)

        # creating and placing label and entry for email address
        self.unique_code_label = ttk.Label(self, text='Code sent to your email address:')
        self.unique_code_label.grid(row=2, column=0)
        self.unique_code_entry = ttk.Entry(self)
        self.unique_code_entry.grid(row=2, column=1)

        # Creating and placing the Label and Entry for the new password
        self.password_label = ttk.Label(self, text='New password: ')
        self.password_label.grid(row=3, column=0)
        self.password_entry = ttk.Entry(self, show="•")
        self.password_entry.grid(row=3, column=1)

        # Creating and placing the Label and Entry for the confirm new password
        self.confirm_password_label = ttk.Label(self, text='Confirm new password: ')
        self.confirm_password_label.grid(row=4, column=0)
        self.confirm_password_entry = ttk.Entry(self, show="•")
        self.confirm_password_entry.grid(row=4, column=1)

        # creating and placing button that resets their password (updates the stored password (hashed version) in the db), which does error checks to ensure correct information was entered
        self.reset_password_button = ttk.Button(self, text='Reset your password', command=self.reset_password)
        self.reset_password_button.grid(row=5, column=0)
    
    def reset_password(self):
        # getting values inputted
        code_input = self.unique_code_entry.get()
        password = self.password_entry.get()
        confirm_password = self.confirm_password_entry.get()
        # displaying an error message if the code input is empty (empty string)
        if code_input == '':
            self.error_message_label.config(text='Enter a code')
            return
        # displaying an error message and exiting this function if the user inputted is different to the same one generated and sent to their email.
        if code_input != self.unique_code:
            self.error_message_label.config(text='Code does not match code sent to your email')
            return
        # displaying an error message if the user has not inputted a password
        if password == '':
            self.error_message_label.config(text='Enter a password')
            return
        # if the password does not have a length of at least 5 then an error message is displayed and this function is exited
        if len(password) < 5:
            self.error_message_label.config(text='Password must be longer')
            return
        # if the password does not contain special characters then an error message is displayed and this function is exited
        if self.complex_password(password) == 'Password must contain special characters':
            self.error_message_label.config(text='Password must contain special characters')
            return
        # if the data in the password and confirm password entries do not match an error message is displayed and this function is exited
        if password != confirm_password:
            self.error_message_label.config(text='Passwords do not match')
            return
        
        # if no errors have arisen a query will be sent to the database to identify the user's account and then update it
        # Send POST request to update database
        url = 'http://127.0.0.1:5000/updatepassword'
        # hashing the inputted password and entering this into the database alongside the rest of the data
        hashed_pasword = self.hashing_algorithm(password, self.salt)
        data = {'email_address': self.email_address, 'new_password':hashed_pasword}
        response = requests.post(url, json=data)
        # displaying appropiate messages depending on the result of the database operation
        if response.status_code == 200:
            self.error_message_label.config(text='Password updated!')
        else:
            self.error_message_label.config(text='Password not updated, error')

class Register(BaseWindow, ttk.Frame):
    def __init__(self, master=None, stack=None):
        super().__init__(master)
        self.stack=stack
        self.master=master
        # Account type variable that will be updated later in the code according to account type user selects
        self.account_type = ''

        # creating page title and error message label
        self.create_page_title('Register')
        self.create_error_message_label(10)

        # Creating and placing the Label and dropdown for the account type
        # If the account type is Teacher then teacher widgets are created, and if student then student widgets are created
        self.dropdown_label = ttk.Label(self, text='Account type:')
        self.dropdown_label.grid(row=2, column=0)

        self.account_type_dropdown_var = tk.StringVar()
        self.account_type_dropdown = ttk.Combobox(self, values=["Teacher", "Student"], state='readonly', textvariable=self.account_type_dropdown_var)
        self.account_type_dropdown.grid(row=2, column=1)
        self.account_type_dropdown.bind("<<ComboboxSelected>>", self.handle_selection)
    
    def get_account_type(self):
        # Getting the users input
        self.account_type = self.account_type_dropdown_var.get()
        # If the user selects teacher, this function returns teacher, and if the user selects student then this function returns student
        return self.account_type

    def handle_selection(self, event):
        # Getting the users input
        self.account_type = self.account_type_dropdown_var.get()

        # loading the initial widgets that are the same for both teacher and student account layouts
        self.initial_widgets()

        # Function will be called to create remaning widgets depending on account type input
        if self.account_type == 'Teacher':
            self.load_teacher_widgets()
        if self.account_type == 'Student':
            self.load_student_widgets()

    def initial_widgets(self):
        # Creating and placing the label and entry for the first name
        self.first_name_label = ttk.Label(self, text='First name: ')
        self.first_name_label.grid(row=3, column=0)
        self.first_name_entry = ttk.Entry(self)
        self.first_name_entry.grid(row=3, column=1)

        # Creating and placing the label and entry for the last name
        self.last_name_label = ttk.Label(self, text='Last Name: ')
        self.last_name_label.grid(row=4, column=0)
        self.last_name_entry = ttk.Entry(self)
        self.last_name_entry.grid(row=4, column=1)

        # Creating and placing the label and entry  for the email address
        self.email_label = ttk.Label(self, text='Email Address: ')
        self.email_label.grid(row=5, column=0)
        self.email_entry = ttk.Entry(self)
        self.email_entry.grid(row=5, column=1)
    
        # Creating and placing the label and entry  for the password
        self.password_label = ttk.Label(self, text='Password: ')
        self.password_label.grid(row=7, column=0)
        self.password_entry = ttk.Entry(self, show="•")
        self.password_entry.grid(row=7, column=1)

        # Creating and placing the label and entry for the confirm password
        self.confirm_password_label = ttk.Label(self, text='Confirm Password: ')
        self.confirm_password_label.grid(row=8, column=0)
        self.confirm_password_entry = ttk.Entry(self, show="•")
        self.confirm_password_entry.grid(row=8, column=1)

        # Create and place the register button
        # Calls the register function to check if the details are correct for an account or wrong and so an error message should be displayed
        self.register_button = ttk.Button(self, text='Register', command=self.register)
        self.register_button.grid(row=9, column = 0)

    def load_student_widgets(self):
        # in the title label and entry exists because a teacher account type was previously selected they are deleted if they exist. if they don't exist nothing will happen
        try:
            self.title_label.destroy()
            self.title_entry.destroy()
            self.login_button.destroy()
            self.error_message_label.config(text='')
        except:
            pass
        
        # Creating and placing the Label and Entry for the year group
        self.year_group_label = ttk.Label(self, text='Year group: ')
        self.year_group_label.grid(row=6, column=0)
        self.year_group_entry = ttk.Entry(self)
        self.year_group_entry.grid(row=6, column=1)

    def load_teacher_widgets(self):
        # in the year group label and entry exists because a student account type was previously selected they are deleted if they exist. otherwise nothing happens
        try:
            self.year_group_label.destroy()
            self.year_group_entry.destroy()
            self.login_button.destroy()
            self.error_message_label.config(text='')
        except:
            pass

        # Creating and placing the Label and Entry for the title
        self.title_label = ttk.Label(self, text='Title: ')
        self.title_label.grid(row=6, column=0)
        self.title_entry = ttk.Entry(self)
        self.title_entry.grid(row=6, column=1)

    def register(self):
        # checks if details are not already in DB
        # checks if all details inputted are valid
        # get account type and adds to the corresponding database

        # getting inputted values
        password = self.password_entry.get()
        confirm_password = self.confirm_password_entry.get()
        first_name = self.first_name_entry.get()
        last_name = self.last_name_entry.get()
        email_address = self.email_entry.get()
        # Check if passwords match. If they don't an error message is displayed
        if password != confirm_password:
            self.error_message_label.config(text="Passwords don't match")
            return
        # Check account with the email used to register does not already exist with a registered account. If it does already exist then an error message is displayed
        if self.check_account_with_email_registered_exists(email_address) == True:
            self.error_message_label.config(text='Account with this email address already exists')
            return
        # Check there is not an error returned from the db query
        if self.check_account_with_email_registered_exists(email_address) == 'Error':
            self.error_message_label.config(text='Error')
            return

        # depending on the account type different queries will be sent to the db
        if self.account_type == 'Student':
            year_group = self.year_group_entry.get()
            # validate_account_input checks if there are any issues with the data input and returns the appropiate error message if there is an issue which will be displayed
            if self.validate_account_input(first_name, last_name, email_address, password, year_group, None) != None:
                self.error_message_label.config(text=self.validate_account_input(first_name, last_name, email_address, password, year_group, None))
                return
            
            # will get to here if there are no errors with the user input
            # hashing the inputted password and entering this into the database
            hashed_pasword = self.hashing_algorithm(password, self.salt)
            # Send POST request to add new item
            url = 'http://127.0.0.1:5000/registerstudentaccount'
            data = {'firstname': first_name, 'lastname':last_name, 'emailaddress':email_address, 'yeargroup':year_group,'password':hashed_pasword}
            response = requests.post(url, json=data)
            # displaying appropiate messages depending on the result of the database operation
            if response.status_code == 200:
                self.error_message_label.config(text='Account created!')
            else:
                self.error_message_label.config(text='Account not created, error')
                return

        if self.account_type == 'Teacher':
            title = self.title_entry.get()
            # validate_account_input checks if there are any issues with the data input and returns the appropiate error message if there is an issue which will be displayed
            if self.validate_account_input(first_name, last_name, email_address, password, None, title) != None:
                self.error_message_label.config(text=self.validate_account_input(first_name, last_name, email_address, password, None, title))
                return
            
            # will get to here if no issues with user input
            # hashing the inputted password and entering this into the database
            hashed_pasword = self.hashing_algorithm(password, self.salt)
            # Send POST request to add new item
            url = 'http://127.0.0.1:5000/registerteacheraccount'
            data = {'firstname': first_name, 'lastname':last_name, 'emailaddress':email_address, 'title':title, 'password':hashed_pasword}
            response = requests.post(url, json=data)
            # displaying appropiate messages depending on the result of the database operation
            if response.status_code == 200:
                self.error_message_label.config(text='Account created!')
            else:
                self.error_message_label.config(text='Account not created, error')
                return

        # If the account has been succesfully registered then a button will appear that when pressed takes you to the page to log in to your account
        # Create and place the Login button
        # Makes the current window empty and then creates the Login frame. 
        self.login_button = ttk.Button(self, text='Log in to your account', command=self.create_login_frame)
        self.login_button.grid(row=9, column=1)

    def validate_account_input(self, first_name, last_name, email_address, password, year_group, title):
        # checking if a first name, last name, email address has been entered
        if len(first_name) == 0:
            return 'Enter a first name'
        if len(last_name) == 0:
            return 'Enter a last name'
        if len(email_address) == 0:
            return 'Enter an email address'#
        # checking if email address in correct foramt
        if self.in_email_address_form(email_address) == False:
            return 'Email address not in correct format'
        # year group is set to none if this function is called for a teacher acount so it wont be checked because it does not exist (teachers do not input year groups)
        if year_group != None:
            # checking if a valid year group was entered
            if year_group not in ['0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12', '13']:
                return 'Enter an integer between 1 and 13 for your year group'
        # title is set to none if this function is called for a student acount so it wont be checked because it does not exist (students do not input titles)
        if title != None:
            if len(title) == 0:
                return 'Enter a title'
            if title not in ['Mr', 'Miss', 'Mrs', 'Ms', 'Dr', 'Prof', 'Professor', 'Sir', 'Lady', 'Lord']:
                return 'Enter a valid title'
        # checking if the password is long enough and contains special characters
        if len(password) < 5:
            return 'Password is too short'
        if self.complex_password(password) != True:
            return self.complex_password(password)
        # if no issues have arisen None is returned
        return None

    def check_account_with_email_registered_exists(self, email_address):
        # checking if an account with the email address inputted exists already
        url = 'http://127.0.0.1:5000/checkaccountexists'
        # Send GET request to the database
        data = {'emailaddress':email_address}
        response = requests.get(url, params=data)
        data_response = response.json()
        return data_response

    def create_login_frame(self):
        # Pushing the current frame onto the stack and then loading the new one
        self.stack.push('MainMenu')
        # make the current window empty and load the login frame
        self.reset_window()
        login_frame = Login(self, self.stack)

class TeacherHomePage(BaseWindow, ttk.Frame):
    def __init__(self, master=None, stack=None, email_address=None):
        super().__init__(master)
        self.stack=stack
        self.master=master
        self.email_address = email_address

        # creating page title
        self.create_page_title('Homepage')

        # Creating the create classes button that takes you to a page to create classes
        self.create_classes_frame_button = ttk.Button(self, text='Classes', command=self.create_classes_frame)
        self.create_classes_frame_button.grid(row=2, column=0)

        # Creating the create drop in sessions button that takes you to a page to create drop in sessions
        self.create_drop_in_sessions_button = ttk.Button(self, text='Drop in sessions', command=self.create_drop_in_sessions_frame)
        self.create_drop_in_sessions_button.grid(row=3, column=0)

    def create_drop_in_sessions_frame(self):
        # Pushing the current frame onto the stack and then loading the new one
        self.stack.push('TeacherHomePage')
        # make current frame empty and load classes page frame 
        self.reset_window()
        drop_in_sessions_frame = DropInSessions(self, self.stack, email_address=self.email_address)
    
    def create_classes_frame(self):
        # Pushing the current frame onto the stack and then loading the new one
        self.stack.push('TeacherHomePage')
        # make current frame empty and load classes page frame 
        self.reset_window()
        classes_frame = Classes(self, self.stack, email_address=self.email_address)
        
class Classes(BaseWindow, ttk.Frame):
    def __init__(self, master=None, stack=None, email_address=None):
        super().__init__(master)
        self.stack = stack
        self.master=master
        self.email_address = email_address

        # creating page title
        self.create_page_title('Classes')

        # Creating the create classes button that takes you to the CreateClasses class
        self.create_classes_button = ttk.Button(self, text='Create classes', command=self.load_create_classes_frame)
        self.create_classes_button.grid(row=2, column=0)

        # Creating the button for adding students to a class. When the button is clicked a new frame will be loaded where the user can add students to a class
        self.add_students_button = ttk.Button(self, text='Add students to a class', command=self.load_add_students_to_class_frame)
        self.add_students_button.grid(row=3, column=0)

        # Creating the button for deleting students from a class. When the button is clicked a new frame will be loaded where the user can delete students from a class
        self.delete_students_button = ttk.Button(self, text='Delete students from a class', command=self.load_delete_students_from_class_frame)
        self.delete_students_button.grid(row=4, column=0)

        # Creating the button for viewing class details. When the button is clicked a new frame will be loaded where the user can view these details
        self.class_details_button = ttk.Button(self, text='View details of a class', command=self.load_view_class_details_frame)
        self.class_details_button.grid(row=5, column=0)

    def load_view_class_details_frame(self):
        # Pushing the current frame onto the stack and then loading the new one
        self.stack.push('Classes')
        # make current frame empty and load new frame
        self.reset_window()
        view_class_details_frame = ViewClassDetails(self, self.stack, self.email_address)

    def load_delete_students_from_class_frame(self):
        # Pushing the current frame onto the stack and then loading the new one
        self.stack.push('Classes')
        # make current frame empty and load new frame
        self.reset_window()
        delete_students_from_class_frame = DeleteStudentsFromClass(self, self.stack, self.email_address)
    
    def load_add_students_to_class_frame(self):
        # Pushing the current frame onto the stack and then loading the new one
        self.stack.push('Classes')
        # make current frame empty and load new frame
        self.reset_window()
        add_students_to_class_frame = AddStudentsToClass(self, self.stack, self.email_address)
    
    def load_create_classes_frame(self):
        # Pushing the current frame onto the stack and then loading the new one
        self.stack.push('Classes')
        # Making the current frame empty and creating the CreateClasses frame
        self.reset_window()
        create_classes_frame = CreateClasses(self, self.stack, self.email_address)

class BaseClasses(BaseWindow, ttk.Frame):
    def __init__(self, master=None,email_address=None):
        super().__init__(master)
        self.master=master
        self.load_students_details_error = ''

    def classes_dropdown_clicked(self, events, row_input=3, column_input=1):
        # Getting the current class name selected
        self.current_class_name = self.variable.get()
        # Creating the menu
        self.menubutton = tk.Menubutton(self, text="Select students", indicatoron=True)
        self.students_menu = tk.Menu(self.menubutton, tearoff=False)
        self.menubutton.configure(menu=self.students_menu)
        # placing the menu in the position passed into the function via the parameters, the default is 3rd row and 1st column
        self.menubutton.grid(row=row_input, column=column_input)

        # Getting a list of all students from the year group of the class and that are not in the class already
        self.students = self.get_student_details_to_display()
        # Checking if an error has been encountered and if so an error message is displayed, returned and the subroutine is stopped
        if self.students in ['Error', 'Empty', 'Select a class']:
            if self.students == 'Empty':
                self.error_message_label.config(text='There are no students accounts')
            else:
                self.error_message_label.config(text=self.students)
            self.load_students_details_error = self.students
            return self.students

        # Resetting the error message label to empty if no errors are encountered
        self.error_message_label.config(text='')
        # Creating a dictionary where we will assign 0s and 1s to choices depending on if they are selected or not
        self.students_dictionary = {}
        for student in self.students:
            self.students_dictionary[student] = tk.IntVar(value=0)
            self.students_menu.add_checkbutton(label=student, variable=self.students_dictionary[student], onvalue=1, offvalue=0)

    def load_classes_dropdown(self, teacher_email_address, row_input=2, column_input=1):
        # Dropdown will be loaded with all the classes that the teacher teaches
        #sql query that returns a list with every class that the teacher teaches
        # if an error is encountered the error message label will be updated in correspondance, the error will be returned and the subroutine will be stopped
        self.class_names = self.get_teacher_class_names(teacher_email_address)
        if self.class_names == 'Empty':
            self.error_message_label.config(text='You have not created any classes')
            return self.class_names
        elif self.class_names == 'Error':
            self.error_message_label.config(text='Error')
            return self.class_names
        
        # Setting error message label to blank if no errors are encountered
        self.error_message_label.config(text='')
        # Creating a menu to display the class names where one class can be selected
        self.variable = StringVar(self)
        # Setting default value of dropdown menu as 'Select a class' - this is what will be shown on the top of the dropdown so it is clear to the teacher to click it
        self.variable.set('Select a class')
        # Populating the dropdown menu with the class names of the classes that the teacher is included in
        self.classes_dropdown_menu = OptionMenu(self, self.variable, *self.class_names, command=self.classes_dropdown_clicked)
        # placing dropdown
        self.classes_dropdown_menu.grid(row=row_input, column=column_input)

    def get_teacher_class_names(self, teacher_email_address):
        # sends a request to get the class names with the teacher email address provided
        url = 'http://127.0.0.1:5000/getteacherclasses'
        data = {'teacher_email_address':teacher_email_address}
        response = requests.get(url, params=data)
        # If errors/issues are encountered appropiate messages are returned otherwise the data is returned
        if response.status_code == 200:
            data_response = response.json()['Class names']
            if len(data_response) == 0:
                return 'Empty'
            else:
                return data_response
        else:
            return 'Error'

    def get_students_in_class(self):
        # sends a request to get the students in the current class
        self.current_class_name = self.variable.get()
        self.class_id = self.get_class_id(self.current_class_name)
        url = 'http://127.0.0.1:5000/getstudentsinclass'
        data = {'class_id':self.class_id}
        response = requests.get(url, params=data)
        # If errors/issues are encountered appropiate messages are returned otherwise the data is returned
        # this usually responds the student's first name, last name and their email address because this uniquely identifies students (there may be students with both the same first and last name)
        if response.status_code == 200:
            data_response = response.json()
            if data_response != 'Empty':
                return data_response
            else:
                return 'Empty'
        else:
            return 'Error'

    def get_students_in_year_group(self):
        # sends a request to get the students in the year group
        year_group = self.class_year_group_entry.get()
        url = 'http://127.0.0.1:5000/getstudentsinyeargroup'
        data = {'yeargroup':year_group}
        response = requests.get(url, params=data)
        # this usually responds the student's first name, last name and their email address because this uniquely identifies students (there may be students with both the same first and last name)
        if response.status_code==200:
            data_response = response.json()
            if data_response != 'Empty':
                return data_response
            else:
                return 'Empty'
        else:
            return 'Error'
     
    def get_class_id(self, classname):
        # flask query to the db to get the class id from the class name (the class name is unique)
        url = 'http://127.0.0.1:5000/getclassid'
        data = {'classname':classname}
        response = requests.get(url, params=data)
        data_response = response.json()
        return data_response

class CreateClasses(BaseClasses, ttk.Frame):
    def __init__(self, master=None, stack=None, email_address=None):
        super().__init__(master)
        self.stack = stack
        self.master=master
        self.email_address = email_address

        # creating page title and error message label
        self.create_page_title('Create a class')
        self.create_error_message_label(6)

        # Creating the label and entry for the class name
        self.class_name_label = ttk.Label(self, text='Class name (in form Subject-Yeargroup-Letter e.g. English-11-X): ') # This is the form my school has for class names and it ensures that they are unique
        self.class_name_label.grid(row=2, column=0)
        self.class_name_entry = ttk.Entry(self)
        self.class_name_entry.grid(row=2, column=1)
        # Creating a popup for extra info on the format of the class name
        self.class_name_info = ttk.Button(self, text='Extra information', command=self.extra_info_popup)
        self.class_name_info.grid(row=2, column=2)

        # Creating the label and entry for the year group for the class
        self.class_year_group_label = ttk.Label(self, text='Year group')
        self.class_year_group_label.grid(row=3, column=0)
        self.class_year_group_entry = ttk.Entry(self)
        self.class_year_group_entry.grid(row=3, column=1)

        # when the teacher enters a year group then the dropdown will populate itself with students from that year group which the teacher can select and add to the class
        self.class_year_group_entry.bind("<KeyRelease>", self.create_student_options)

        # Create the label and dropdown for adding students to the class
        # There will be a dropdown which will populate with students from the year group provided when the year group is inputted
        self.add_students_label = ttk.Label(self, text='Add students')
        self.add_students_label.grid(row=4, column=0)

        # Create and place the create class button that will create the class with the student details provided
        self.create_class_button = ttk.Button(self, text='Create class', command=self.create_class)
        self.create_class_button.grid(row=5, column=0)
    
    def create_class(self):
        # if there are no issues/errors with inputted data class is added to the db otherwise error messages are displayed
        # getting inputted data
        class_name = self.class_name_entry.get()
        year_group = self.class_year_group_entry.get()
        # calling a function to validate the data input and None is not returned (implying no issue) an error message is displayed
        validation_message = self.validate_class_input(class_name, year_group)
        if validation_message != None:
            self.error_message_label.config(text=validation_message)
            return
        self.error_message_label.config(text='')

        # checking a valid year group inputted
        if year_group not in ['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12', '13']:
            self.error_message_label.config(text='Year group needs to be a number between 1 and 12')
            return

        if self.students == 'Empty':
            # If there are no students in this year group and therefore the user has not selected any students an appropiate error message is displayed
            self.error_message_label.config(text='There are no student accounts in this year group')
            return
        if self.students == 'Error':
            # If there was an error in getting the students in the year group an appropiate error message is displayed
            self.error_message_label.config(text='There are no student accounts in this year group')

        # Calling a function to return the students' email addresses selected from the dropdown by the user
        students_chosen = self.get_students_chosen(self.students_dictionary)

        # Checking if the teacher has not selected any students and there are students to select from (this is guranteed because we have checked if self.students == 'Empty')
        if len(students_chosen) == 0:
            # If there are students in this year group and they have not selected any students an appropiate error message is displayed
            self.error_message_label.config(text='You need to select students to add to the class')
            return

        # Checking if the class name and year group they have entered match
        if (class_name.split('-')[1]) != year_group:
            self.error_message_label.config(text='The year group included in your class name and year group you have entered have to match')
            return
        
        # Creating the class with the class name, teacher email address and year group
        url = 'http://127.0.0.1:5000/createclass'
        data = {'class_name': class_name, 'teacher_email_address':self.email_address, 'year_group':year_group}
        response = requests.post(url, json=data)
        if response.status_code == 200:
            self.error_message_label.config(text='Class created!')
        else:
            self.error_message_label.config(text='Error creating class')
            return
        
        # For each student in the students_chosen list they will be added to the link class using the class name and the student's email address
        for student_email_address in students_chosen:
            url = 'http://127.0.0.1:5000/addstudenttoclass'
            class_id = self.get_class_id(class_name)
            data = {'class_id': class_id, 'student_email_address':student_email_address}
            response = requests.post(url, json=data)
            if response.status_code == 200:
                self.error_message_label.config(text='Class created!')
            else:
                self.error_message_label.config(text='Error adding student to class')
                return
    
    def validate_class_input(self, class_name, year_group):
        # Using regular expressions to check if in form a string of letters of length 1 or more, followed by a dash, followed by a year group (number between 1-13 inclusive), folowed by a dash, followed by a letter (capital/non capital). This checks if it is in the right form for the class name. the if not class_name_format: line checks if class_name_format is true or false corresponding to it being in the right or wrong format
        class_name_format = re.search("^([a-zA-Z\s]+)-([1-9]|1[0-3])-([a-zA-Z])$", class_name)

        # checking if a class name was entered
        if len(class_name) == 0:
            return 'You need to enter a class name'
        # checking if year group was entered
        elif len(year_group) == 0:
            return 'You need to enter a year group'
        # checking if year group a valid number
        elif year_group not in ['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12', '13']:
            return 'Year group needs to be a number between 1 and 12'
        # checking if class name in correct format
        elif not class_name_format:
            return 'Class name needs to be in correct format'
        elif (class_name.split('-'))[1] not in ['1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12', '13']:
            return 'Class name needs to be in correct format'
        # checking if class name already used by another class (class names are unique)
        elif self.class_name_already_exists(class_name) == True:
            return 'Class name already exists'
        # returning None if no issues with input data
        return None
    
    def class_name_already_exists(self, class_name):
        # checking if the class name inputted is already used for another class (class names must be unique)
        url = 'http://127.0.0.1:5000/classnameexists'
        data = {'class_name':class_name}
        response = requests.get(url, params=data)
        data_response = response.json()
        return data_response
        
    def create_student_options(self, events):
        # Creating and placing the menu
        self.menubutton = tk.Menubutton(self, text="Select students", indicatoron=True)
        self.menu = tk.Menu(self.menubutton, tearoff=False)
        self.menubutton.configure(menu=self.menu)
        self.menubutton.grid(row=4, column=1)

        # Getting a list of all students from the year group provided
        self.students = self.get_students_in_year_group()
        # If there is an error with this request or the list is empty the erorr message label will be updated with appropiate error messages
        if self.students == 'Error':
            self.error_message_label.config(text='Error')
            return
        if self.students == 'Empty':
            self.error_message_label.config(text='There are no student accounts in this year group')
            return
        # Resetting the error message label to empty
        self.error_message_label.config(text='')
        # Creating a dictionary where we will assign 0s and 1s to choices depending on if they are selected or not
        self.students_dictionary = {}
        for student in self.students:
            self.students_dictionary[student] = tk.IntVar(value=0)
            self.menu.add_checkbutton(label=student, variable=self.students_dictionary[student], onvalue=1, offvalue=0)
    
    def get_students_chosen(self, students_list):
        # goes through the dictionary provided and for every item in the dictionary assigned a value of 1 the email address of this student will be added to a list so that when the class is created only these students will be added to the class
        email_address_list = []
        # Going through each group of first name, last name, email address in the students_list dictionary
        for item in students_list:
            # If the item has a value of 1 the email address of the item is added to the email_address_list
            if students_list[item].get() == 1:
                item_listed = item.split(' ')
                email_address = item_listed[2]
                email_address_list.append(email_address)
        return email_address_list

    def extra_info_popup(self):
        messagebox.showinfo("Popup", "Class name has to be in format Subject name-Year group-Character. This is so the class can be uniquely identified. No extra spaces. Split every data item with a dash.")

class AddStudentsToClass(BaseClasses, ttk.Frame):
    def __init__(self, master=None, stack=None, email_address=None):
        super().__init__(master)
        self.stack=stack
        self.master=master
        # Teacher email address
        self.email_address = email_address
        # creating page titel and error message label
        self.create_page_title('Add students to class')
        self.create_error_message_label(5)

        # Creating a label and dropdown for selecting the class to add students to
        self.load_classes_label = ttk.Label(self, text='Classes: ')
        self.load_classes_label.grid(row=2, column=0)
        self.load_classes_dropdown(self.email_address, 2, 1)

        # Creating the label for adding students to class
        # The options are created automatically when a class is selected (within self.load_classes_dropdown())
        self.add_students_label = ttk.Label(self, text='Select students to add: ')
        self.add_students_label.grid(row=3, column=0)

        # Creating the button to add the selected students to the class
        self.add_students_to_class_button = ttk.Button(self, text='Add students', command=self.add_students_to_class)
        self.add_students_to_class_button.grid(row=4, column=0)
    
    def add_students_to_class(self):
        # If an error message has been encountered it will have already been displayed so the function will just be ended
        try:
            if self.class_names in ['Empty', 'Error'] or self.load_students_details_error in ['Error', 'Empty', 'Select a class']:
                return
        except:
            self.error_message_label.config(text='Error')
            return
        
        # Getting the students that the teacher has selected
        self.selected_students = []
        try:
            for student in self.students_dictionary:
                if self.students_dictionary[student].get() == 1:
                    self.selected_students.append(student)
            # Checking if this is empty and then displaying an appropiate error message and ending this subroutine
            if len(self.selected_students) == 0:
                self.error_message_label.config(text='Select students to add to the class')
                return
        except:
            # This will be trigerred if self.students_dictionary has not yet been created and therefore an error message will be displayed
            self.error_message_label.config(text='Select a class')
            return

        # adding each student in self.selected_students to the class selected
        # For each student in the self.selected_students list they will be added to the link class using the class name and the student's email address
        for item in self.selected_students:
            self.class_id = self.get_class_id(self.current_class_name)
            item = item.split(' ')
            student_email_address = item[2]
            url = 'http://127.0.0.1:5000/addstudenttoclass'
            data = {'class_id': self.class_id, 'student_email_address':student_email_address}
            response = requests.post(url, json=data)
            if response.status_code == 200:
                # If no issues/errors encountered then the students will be added to the class and a confirmation message will be shown
                self.error_message_label.config(text='Students added to class!')
            else:
                # If an error arose in this get request an error message is displayed and the subroutine is ended
                self.error_message_label.config(text='Error adding student to class')
                return

        # Reloading the student dropdown because the students who have now been added to the class should be removed from the dropdown so be recreating it the students added to the class will no longer be there
        self.classes_dropdown_clicked('')
        self.error_message_label.config(text='Students added to class!')

    def get_student_details_to_display(self):
        # get students in year group
        # get students in class
        # return students in year group and not in class
        students_in_year_group_not_in_class = []

        # getting students in the year group
        students_in_year_group = self.get_students_in_year_group()
        # If there are errors/issues in either of the queries then these are returned in order to be displayed
        if students_in_year_group in ['Select a class', 'Error', 'Empty']:
            return students_in_year_group
        students_in_class = self.get_students_in_class()
        if students_in_class in ['Error', 'Empty']:
            return students_in_class
        
        # Getting the students in the year group that are not already in the class
        for student in students_in_year_group:
            if student not in students_in_class:
                students_in_year_group_not_in_class.append(student)
        # If no students exist in the year group that are not already in the class empty is returned otherwise the list of students is returned
        if len(students_in_year_group_not_in_class)==0:
            return 'Empty'
        else:
            return students_in_year_group_not_in_class

    def get_students_in_year_group(self):
        # sends a request to get the students in the year group
        # Getting the year group from the class name
        self.current_class_name = self.variable.get()
        if self.current_class_name == 'Select a class':
            return 'Select a class'
        year_group = (self.current_class_name.split('-'))[1]
        url = 'http://127.0.0.1:5000/getstudentsinyeargroup'
        data = {'yeargroup':year_group}
        # this usually responds the student's first name, last name and their email address because this uniquely identifies students (there may be students with both the same first and last name)
        response = requests.get(url, params=data)
        data_response = response.json()
        return data_response

class DeleteStudentsFromClass(BaseClasses, ttk.Frame):
    def __init__(self, master=None, stack=None, email_address=None):
        super().__init__(master)
        self.stack=stack
        self.master=master
        self.email_address = email_address

        # creating title of page and error message label
        self.create_page_title('Remove students from class')
        self.create_error_message_label(5)

        # Creating a label and dropdown for selecting the class to add students to
        self.load_classes_label = ttk.Label(self, text='Classes: ')
        self.load_classes_label.grid(row=2, column=0)
        self.load_classes_dropdown(self.email_address)
    
        # Creating the label for deleting students from the class
        # The options are created automatically when a class is selected (within self.load_classes_dropdown())
        self.add_students_label = ttk.Label(self, text='Select students to remove: ')
        self.add_students_label.grid(row=3, column=0)

        # Creating the button to add the selected students to the class
        self.add_students_to_class_button = ttk.Button(self, text='Delete students', command=self.delete_students_from_class)
        self.add_students_to_class_button.grid(row=4, column=0)

    def delete_students_from_class(self):
        # If an error message has been encountered it will have already been displayed so the function will just be ended
        try:
            if self.class_names in ['Empty', 'Error'] or self.load_students_details_error in ['Error', 'Empty', 'Select a class']:
                return
        except:
            self.error_message_label.config(text='Error')
            return

        # Getting the students that the teacher has selected
        self.selected_students = []
        try:
            for student in self.students_dictionary:
                if self.students_dictionary[student].get() == 1:
                    self.selected_students.append(student)
            # Checking if this is empty and then displaying an appropiate error message and ending this subroutine
            if len(self.selected_students) == 0:
                    self.error_message_label.config(text='Select student to delete from the class')
                    return
        except:
            # This will be trigerred if self.students_dictionary has not yet been created and therefore an error message will be displayed
            self.error_message_label.config(text='Select a class')
            return
        
        # deleting each student in self.selected_students from the class selected
        # For each student in the self.selected_students list they will be deleted from the link class using the class name and the student's email address
        for item in self.selected_students:
            item = item.split(' ')
            student_email_address = item[2]
            self.class_id = self.get_class_id(self.current_class_name)
            url = 'http://127.0.0.1:5000/deletestudentsfromclass'
            data = {'class_id': self.class_id, 'student_email_address':student_email_address}
            response = requests.post(url, json=data)
            if response.status_code != 200:
                # If an error arose in this get request an error message is displayed and the subroutine is ended
                self.error_message_label.config(text='Error deleting student from class')
                return

        # Reloading the student dropdown because the students who have now been added to the class should be removed from the dropdown so be recreating it the students added to the class will no longer be there
        self.classes_dropdown_clicked('')
        # If no issues/errors encountered then the students will be added to the class and a confirmation message will be shown
        self.error_message_label.config(text='Students deleted from class!')
        return

    def get_student_details_to_display(self):
        # get students' first name, last name and email addresses who are in the class
        # this usually responds the student's first name, last name and their email address because this uniquely identifies students (there may be students with both the same first and last name)
        self.students_in_class = self.get_students_in_class()
        if len(self.students_in_class)==0:
            return 'Empty'
        else:
            return self.students_in_class

class ViewClassDetails(BaseClasses, ttk.Frame):
    def __init__(self, master=None, stack=None, email_address=None):
        super().__init__(master)
        self.stack=stack
        self.master=master
        # Teacher email address
        self.email_address = email_address

        # creating page title
        self.create_page_title('View class details')
        self.create_error_message_label(5)

        # creating label and dropdown for classes that the teacher runs
        self.classes_label = ttk.Label(self, text='Select a class:')
        self.classes_label.grid(row=2, column=0)
        self.load_classes_dropdown(self.email_address)

    def classes_dropdown_clicked(self, events):
        # Getting the current class name selected
        self.current_class_name = self.variable.get()

        # Getting a list of all students in the class
        self.students = self.get_students_in_class()

        # Checking if an error has been encountered and if so an error message is displayed, returned and the subroutine is stopped
        if self.students in ['Error', 'Empty', 'Select a class']:
            if self.students == 'Empty':
                self.error_message_label.config(text='There are no students in this class')
            else:
                self.error_message_label.config(text=self.students)
            self.load_students_details_error = self.students
            return self.students

        # Resetting the error message label to empty if no errors are encountered
        self.error_message_label.config(text='')
        
        # Creating and placing the Label and dropdown for the students in the class
        self.student_in_class_label = ttk.Label(self, text='Students in the class:')
        self.student_in_class_label.grid(row=3, column=0)
        self.student_in_class_variable = tk.StringVar()
        self.students_in_class_dropdown = ttk.Combobox(self, values=self.students, state='readonly', textvariable=self.student_in_class_variable,width=45)
        self.students_in_class_dropdown.grid(row=3, column=1)

class DropInSessions(BaseWindow, ttk.Frame):
    def __init__(self, master=None, stack=None, email_address=None):
        super().__init__(master)
        self.stack=stack
        self.master=master
        self.email_address = email_address

        # creating title of page
        self.create_page_title('Drop in sessions')

        # Creating buttons for different options that take you to different frames
        self.create_drop_in_sessions_button = ttk.Button(self, text='Create drop in sessions', command=self.create_create_drop_in_sessions_frame)
        self.create_drop_in_sessions_button.grid(row=2, column=0)

        self.edit_drop_in_sessions_button = ttk.Button(self, text='Edit/Delete drop in sessions', command=self.create_edit_drop_in_sessions_frame)
        self.edit_drop_in_sessions_button.grid(row=3, column=0)

        self.view_upcoming_drop_in_sessions_button = ttk.Button(self, text='View details of upcoming drop in sessions', command=self.create_view_upcoming_drop_in_sessions_frame)
        self.view_upcoming_drop_in_sessions_button.grid(row=4, column=0)
        
        self.add_to_drop_in_session_notes = ttk.Button(self, text="Add notes to a student's booking", command=self.create_add_to_notes_frame)
        self.add_to_drop_in_session_notes.grid(row=5, column=0)

        # Creating the create drop in session attendance report button that takes you to a page to create an attendance report
        self.attendance_report_button = ttk.Button(self, text='Create an attendance report', command=self.create_attendance_report_frame)
        self.attendance_report_button.grid(row=6, column=0, columnspan=4)
    
    def create_attendance_report_frame(self):
        # Pushing the current frame onto the stack and then loading the new one
        self.stack.push('DropInSessions')
        # Make current frame empty and load new frame
        self.reset_window()
        attendance_report_frame = AttendanceReport(self, self.stack, self.email_address) 
    
    def create_add_to_notes_frame(self):
        # Pushing the current frame onto the stack and then loading the new one
        self.stack.push('DropInSessions')
        # Make current frame empty and load new frame
        self.reset_window()
        create_add_to_notes_frame = AddToNotes(self, self.stack, self.email_address)

    def create_create_drop_in_sessions_frame(self):
        # Pushing the current frame onto the stack and then loading the new one
        self.stack.push('DropInSessions')
        # Make current frame empty and load new frame
        self.reset_window()
        create_drop_in_sessions_frame = CreateDropInSessions(self, self.stack, self.email_address)

    def create_edit_drop_in_sessions_frame(self):
        # Pushing the current frame onto the stack and then loading the new one
        self.stack.push('DropInSessions')
        # Make current frame empty and load new frame
        self.reset_window()
        edit_drop_in_sessions_frame = EditDropInSessions(self, self.stack, self.email_address)

    def create_view_upcoming_drop_in_sessions_frame(self):
        # Pushing the current frame onto the stack and then loading the new one
        self.stack.push('DropInSessions')
        # Make current frame empty and load new frame
        self.reset_window()
        view_upcoming_drop_in_sessions_frame = ViewUpcomingDropInSessions(self, self.stack, self.email_address)        

class BaseDropInSessions(BaseClasses, ttk.Frame):
    # will be using lots of functions involving classes so inheriting from the BaseClasses class
    def __init__(self, master=None):
        super().__init__(master)
        self.master=master

    def create_drop_in_sessions_dropdown(self, row_input=2, sorted_alphabetically=False, sorted_chronologically = False):
        # Dropdown will be loaded with all the dropdowns that the self.get_drop_in_sessions function returns using an sql query that returns all these drop in sessions (usually future drop in sessions)
        # if an error is encountered the error message label will be updated in correspondance, the error will be returned and the subroutine will be stopped
        self.drop_in_sessions_details = self.get_drop_in_sessions(self.email_address)

        if self.drop_in_sessions_details == 'Error':
            self.error_message_label.config(text='Error')
            return self.drop_in_sessions_details
        elif self.drop_in_sessions_details == 'Empty':
            self.temporary_label = ttk.Label(self, text='None')
            self.temporary_label.grid(row=row_input, column=1)
            self.error_message_label.config(text='No drop in sessions exist')
            return self.drop_in_sessions_details
    
        # If the sorted_alphabeticaly parameter is set to true then the drop in session details list is sorted alphabetically using merge sort
        if sorted_alphabetically == True:
            self.drop_in_sessions_details = self.merge_sort(self.drop_in_sessions_details)
        # If the sorted_chronologically parameter is set to true then the drop in session details list is sorted chronologically using merge sort on the datetimes. Using an elif statement here because the list can't be sorted both alphabetically and chronologically
        elif sorted_chronologically == True:
            self.drop_in_sessions_details = self.sort_chronologically(self.drop_in_sessions_details)

        # formatting the drop in session details so they can be displayed
        drop_in_session_details_to_display = []
        # looping through each item in the list of drop in session details
        for drop_in_session in self.drop_in_sessions_details:
            # Combining the class name and datetime into a string which is added to the drop_in_session_details_to_display list
            drop_in_session_details_string = 'Class ' + drop_in_session[0] + ', Date and time: ' + drop_in_session[1]
            drop_in_session_details_to_display.append(drop_in_session_details_string)
        
        # Setting error message label to blank if no errors are encountered
        self.error_message_label.config(text='')
        # Creating a menu to display the drop in sessions details when clicked
        self.drop_in_sessions_variable = StringVar(self)
        # Setting default value of dropdown menu as 'Select a drop in session' - this is what will be shown on the top of the dropdown so it is clear to the teacher to click it
        self.drop_in_sessions_variable.set('Select a drop in session')
        # Populating the dropdown menu with the drop in session details of drop in sessions that the teacher has created that are in the future
        self.drop_in_session_dropdown_menu = OptionMenu(self, self.drop_in_sessions_variable, *drop_in_session_details_to_display, command=self.load_rest_of_frame)
        self.drop_in_session_dropdown_menu.grid(row=row_input, column=1, sticky='nesw')
    
    def get_drop_in_sessions(self, teacher_email_address):
        # getting drop in sessions that the teacher runs that have not yet occured (in future)
        # Getting current datetime and geting it into form YYYY-MM-DD HH:MM:SS
        current_datetime = datetime.now()
        current_datetime = current_datetime.strftime("%Y-%m-%d %H:%M:%S")
        url = 'http://127.0.0.1:5000/getfuturedropinsessions'
        data = {'teacher_email_address':teacher_email_address, 'current_datetime':current_datetime}
        response = requests.get(url, params=data)
        if response.status_code == 200:
            data_response = response.json()
            if data_response == 'Empty':
                return 'Empty'
            else:
                return data_response['Drop in sessions']
        else:
            return 'Error'

    def get_drop_in_session_id(self, teacher_email_address, datetime):
        # getting the drop in session id of a drop in session using the teacher email address and datetime to identify the drop in session (these uniquely identify a drop in session)
        url = 'http://127.0.0.1:5000/getdropinsessionid'
        data = {'teacher_email_address':teacher_email_address, 'datetime':datetime}
        response = requests.get(url, params=data)
        data_response = response.json()
        return data_response

    def get_drop_in_session_datetime(self, drop_in_session_id):
        # getting the datetime of a drop in session using its drop in session id
        url = 'http://127.0.0.1:5000/getdropinsessiondatetime'
        data = {'drop_in_session_id':drop_in_session_id}
        response = requests.get(url, params=data)
        data_response = response.json()
        return data_response

    def get_drop_in_session_teachercomment(self, drop_in_session_id):
        # getting the teacher comment of a drop in session using its drop in session id
        url = 'http://127.0.0.1:5000/getdropinsessionteachercomment'
        data = {'drop_in_session_id':drop_in_session_id}
        response = requests.get(url, params=data)
        data_response = response.json()
        return data_response

    def get_drop_in_session_class_id(self, drop_in_session_id):
        # getting the class id that a drop in session is for using its drop in session id
        url = 'http://127.0.0.1:5000/getdropinsessionclassid'
        data = {'drop_in_session_id':drop_in_session_id}
        response = requests.get(url, params=data)
        data_response = response.json()
        return data_response

    def get_drop_in_session_booked_status(self, drop_in_session_id):
        # getting the booked status of a drop in session using its drop in session id
        url = 'http://127.0.0.1:5000/getdropinsessionbookedstatus'
        data = {'drop_in_session_id':drop_in_session_id}
        response = requests.get(url, params=data)
        data_response = response.json()
        return data_response

    def check_drop_in_session_exists(self, teacher_email_address, drop_in_session_datetime):
        # checking if a drop in session for a specific teacher exists already at the datetime provided (teacher cant have 2 drop in sessions at the same time)
        url = 'http://127.0.0.1:5000/checkdropinsessionexists'
        data = {'teacher_email_address':teacher_email_address, 'datetime':drop_in_session_datetime}
        response = requests.get(url, params=data)
        data_response = response.json()
        return data_response

    def validate_drop_in_session_input(self, date, time, class_selected):
        # checking if drop in session data inputted exists and is in correct form
        # this function is used sometimes just to validate a date or time and then the other variables are set to None so this is so that an individual check for e.g. date can be done without causing errors
        if class_selected != None:
            if class_selected == 'Select a class':
                return 'Class not selected'
        if date != None:
            # using regular expressions to check if date is in form YYYY-MM-DD, where YYYY must be between 0000-9999, MM is between 1-12 inclusive, and DD is between 1-31 inclusive
            date_format = "^([0-9][0-9][0-9][0-9])\-(0?[1-9]|1[012])\-(0?[1-9]|[12][0-9]|3[01])$"
            if not re.match(date_format, date):
                if len(date) == 0:
                    return 'Enter a date'
                return 'Date in wrong format'
        if time != None:
            # using regular expressions to check if time is in form HH:MM:SS, where HH is between 00-23 inclusive, MM is between 0-59 inclusive, and SS is between 0-59 inclusive
            time_format = "^([01]\d|2[0123]):([012345]\d):([012345]\d)$"
            if not re.match(time_format, time):
                if len(time) == 0:
                    return 'Enter a time'
                return 'Time in wrong format'
        return None
    
    def check_if_datetime_in_past(self, inputted_datetime):
        # Turning the datetime parameter into the datetime data object format
        formatted_inputted_datetime = datetime.strptime(inputted_datetime, '%Y-%m-%d %H:%M:%S')
        # Getting the current datetime and comparing it with the inputted datetime, returning True if the inputted datetime is in the past (less than the current) or else False
        current_datetime = datetime.now()
        if formatted_inputted_datetime < current_datetime:
            return True
        else:
            return False

    def time_popup(self):
        # displaying a popup with some text
        messagebox.showinfo("Popup", "Enter data in form HH:MM:SS")

    def date_popup(self):
        # displaying a popup with some text
        messagebox.showinfo("Popup", "Enter data in form YYYY-MM-DD")

    def sort_chronologically(self, list_input):
        # using merge sort to chronologically sort items
        # Each item in the input list will be in the form Class name, Date and time: datetime of drop in session (as a string). So just the datetime of the drop in session needs to be compared
        if len(list_input) > 1:
            mid = len(list_input) // 2
            left = list_input[:mid]
            right = list_input[mid:]

            # Recursive call on each half
            self.merge_sort(left)
            self.merge_sort(right)

            # Two iterators for traversing the two halves
            i = 0
            j = 0
            
            # Iterator for the main list
            k = 0
            
            # left[i] is in form [Class name, Datetime (as a string)]. E.g. ['Maths-5-X', '2024-05-05 15:30:00']. The datetime as a string is selected by doing left[i][1]
            # because this datetime is a string, the datetime.strptime(item_datetime, '%Y-%m-%d %H:%M:%S') part of the line turns the string into a datetime data object so it can be compared
            while i < len(left) and j < len(right):
                if datetime.strptime(left[i][1], '%Y-%m-%d %H:%M:%S') <= datetime.strptime(right[j][1], '%Y-%m-%d %H:%M:%S'):
                    # The value from the left half has been used
                    list_input[k] = left[i]
                    # Move the iterator forward
                    i += 1
                else:
                    list_input[k] = right[j]
                    j += 1
                # Move to the next slot
                k += 1

            # For all the remaining values
            while i < len(left):
                list_input[k] = left[i]
                i += 1
                k += 1

            while j < len(right):
                list_input[k]=right[j]
                j += 1
                k += 1
        return list_input
 
    def get_additional_notes(self, student_email_address, drop_in_session_id):
        # getting the additional notes of a drop in session which are specific to a student and drop in session
        url = 'http://127.0.0.1:5000/getadditionalnotes'
        data = {'student_email_address': student_email_address, 'drop_in_session_id':drop_in_session_id}
        response = requests.get(url, params=data)
        data_response = response.json()
        return data_response

    def get_uploaded_work(self, student_email_address, drop_in_session_id):
        # getting the uploaded work in binary of a drop in session which are specific to a student and drop in session
        url = 'http://127.0.0.1:5000/getuploadedwork'
        data = {'student_email_address': student_email_address, 'drop_in_session_id':drop_in_session_id}
        response = requests.get(url, params=data)
        # returning the content of the response 
        # if there was no uploaded work or there was an error these response will be sent in json format but if there was uploaded work this will not be sent in the json format. The try except will be able to handle if the response was a json format with a string returned or binary data that was not in the json format
        try:
            data_response = response.json()
            if data_response == 'NULL':
                return 'NULL'
            if data_response == 'Error':
                return 'Error'
        except:
            return response.content
    
    def turn_binary_data_to_image(self, binary_data):
        # data was encoded so now decoding it so it can be used
        binary_data_decoded = base64.b64decode(binary_data)
        # creating the image from the binary data
        img = Image.open(io.BytesIO(binary_data_decoded))
        return img

    def create_students_dropdown(self, drop_in_session_id, sorted_alphabetically=False, row_input=10):
        # Dropdown will be loaded with all the students that exist in the dropdown
        # if an error is encountered the error message label will be updated in correspondance, the error will be returned and the subroutine will be stopped
        self.students = self.get_student_details_to_display(drop_in_session_id)

        if self.students == 'Error':
            self.error_message_label.config(text='Error')
            return self.students
    
        # If the sorted_alphabeticaly parameter is set to true then the drop in session details list is sorted alphabetically using merge sort
        if sorted_alphabetically == True:
            self.students = self.merge_sort(self.students)
        
        # Setting error message label to blank if no errors are encountered
        self.error_message_label.config(text='')
        # Creating a menu to display the drop in sessions details when clicked
        self.student_details_variable = StringVar(self)
        # Setting default value of dropdown menu as 'Select a student' - this is what will be shown on the top of the dropdown so it is clear to the teacher to click it
        self.student_details_variable.set('Select a student')
        # Populating the dropdown menu with the student details
        self.student_details_dropdown_menu = OptionMenu(self, self.student_details_variable, *self.students, command=self.students_dropdown_command)
        self.student_details_dropdown_menu.grid(row=row_input, column=1, sticky='nesw')

    def get_student_comment(self, student_email_address, drop_in_session_id):
        # getting the student comment of a drop in session which can be identified by a drop n session id and student email address (e.g. what the student wants to work on)
        url = 'http://127.0.0.1:5000/getstudentcomment'
        data = {'student_email_address': student_email_address, 'drop_in_session_id':drop_in_session_id}
        response = requests.get(url, params=data)
        data_response = response.json()
        return data_response

class CreateDropInSessions(BaseDropInSessions, ttk.Frame):
    def __init__(self, master=None, stack=None, email_address=None):
        super().__init__(master)
        self.stack=stack
        self.master=master
        self.email_address = email_address

        # creating title of the page and error message label
        self.create_error_message_label(8)
        self.create_page_title('Create drop in sessions')

        # Creating the label for and dropdown with classes the teacher runs to select for the drop in session
        self.classes_dropdown_label = ttk.Label(self, text='Select a class for the drop in session:')
        self.classes_dropdown_label.grid(row=2, column=0)
        self.load_classes_dropdown(self.email_address)

        # Creating label and entry for date and times of the session the teacher is creating.
        self.date_label = ttk.Label(self, text='Date of the session (in form YYYY-MM-DD):')
        self.date_label.grid(row=3, column=0)
        self.date_entry = ttk.Entry(self)
        self.date_entry.grid(row=3, column=1)
        self.time_label = ttk.Label(self, text='Time of the session (in form HH:MM:DD):')
        self.time_label.grid(row=4, column=0)
        self.time_entry = ttk.Entry(self)
        self.time_entry.grid(row=4, column=1)

        # Creating label and entry for teacher comment
        self.teacher_comment_label = ttk.Label(self, text='Comment for the students to see when booking (optional):')
        self.teacher_comment_label.grid(row=5, column=0)
        self.teacher_comment_entry = ttk.Entry(self)
        self.teacher_comment_entry.grid(row=5, column=1)

        # Creating button to create the drop in session that calls a function to check all necessary data has been inputted and date and time are in right data format
        self.create_drop_in_session_button = ttk.Button(self, text='Create drop in session', command=self.create_drop_in_session)
        self.create_drop_in_session_button.grid(row=6, column=0)

    def create_drop_in_session(self):
        # checking if all values inputted are in correct form and have been inputted and if they are then the drop in session with its details is added to the database

        # Getting the values inputted (or default values) from the entries and dropdowns
        drop_in_session_date = self.date_entry.get()
        drop_in_session_time = self.time_entry.get()
        teacher_comment = self.teacher_comment_entry.get()
        class_selected = self.variable.get()
        # validating input, checking it has been entered and if date and time are in the right data format - if either is not the case then an error message is displayed and this function is stopped
        validate_drop_in_session_input_response = self.validate_drop_in_session_input(drop_in_session_date, drop_in_session_time, class_selected)
        if validate_drop_in_session_input_response in ['Enter a date', 'Enter a time', 'Date in wrong format', 'Time in wrong format', 'Class not selected', 'Error']:
            self.error_message_label.config(text=validate_drop_in_session_input_response)
            return

        # Checking if a drop in session at this time already exists for this teacher
        drop_in_session_datetime = drop_in_session_date + ' ' + drop_in_session_time
        drop_in_session_exists = self.check_drop_in_session_exists(self.email_address, drop_in_session_datetime)
        # if a drop in session exists or an error occured when retrieving drop in sessions occured appropiate error messages are displayed
        if drop_in_session_exists == 'Error':
            self.error_message_label.config(text='Error')
            return
        if drop_in_session_exists == True:
            self.error_message_label.config(text='You have already created a drop in session at this date at this time')
            return
        # checking if the datetime inputted is in the past and if so an error message is displayed
        if self.check_if_datetime_in_past(drop_in_session_datetime) == True:
            self.error_message_label.config(text="You can't create a drop in session with a date and time in the past")
            return
        # checking if the inputted datetime is more than one year into the future and if it is displaying an error message
        if self.datetime_more_than_one_year_in_future(drop_in_session_datetime) == True:
            self.error_message_label.config(text="You can't create a drop in session more than a year in advance")
            return
        
        # Flask query to add the details to the drop in session table in the database
        url = 'http://127.0.0.1:5000/createdropinsession'
        # flask query to get the class id from the class name
        class_id = self.get_class_id(class_selected)
        data = {'teacher_email_address': self.email_address, 'drop_in_session_datetime':drop_in_session_datetime, 'class_id':class_id, 'teacher_comment':teacher_comment}
        response = requests.post(url, json=data)
        if response.status_code == 200:
            self.error_message_label.config(text='Drop in session created!')
        else:
            self.error_message_label.config(text='Drop in session not created, error')
        
    def datetime_more_than_one_year_in_future(self, drop_in_session_datetime):
        # turning the inputted drop in session datetime from a string to a datetime object
        drop_in_session_datetime = datetime.strptime(drop_in_session_datetime, '%Y-%m-%d %H:%M:%S')
        # getting the current datetime
        current_datetime = datetime.now()
        # comparing the difference between the datetimes with a year. If their difference is less than or equal to a year this will return False and if it is greater than a year it will return True
        if drop_in_session_datetime - current_datetime > timedelta(days=365):
            return True
        else:
            return False

    # Overriding subroutines called in parents classes causing them to do nothing
    def load_students_details(self, events):
        pass
    def classes_dropdown_clicked(self, events):
        pass

class EditDropInSessions(BaseDropInSessions, ttk.Frame):
    def __init__(self, master=None, stack=None, email_address=None):
        super().__init__(master)
        self.stack = stack
        self.master=master
        self.email_address = email_address

        # creating title of page and error message label
        self.create_page_title('Edit drop in sessions')
        self.create_error_message_label(11)

        # Creating an explanatory label
        self.explanatory_popup = ttk.Button(self, text='Click for information on how this page works', command=self.explanatory_popup)
        self.explanatory_popup.grid(row=3, column=0)
        # Creating label and dropdown for drop in sessions dropdown
        self.drop_in_sessions_dropdown_label = ttk.Label(self, text='Select a drop in session:')
        self.drop_in_sessions_dropdown_label.grid(row=4, column=0, sticky='nesw')
        self.create_drop_in_sessions_dropdown(4)

    def explanatory_popup(self):
        # displaying a popup with some text
        messagebox.showinfo('Popup', 'You can input new data into any of the details of the drop in session you want to change, or select the drop in session you want to delete and click the delete button and it will be deleted. If you want to change the date of a session you also have to input its new time vice versa.')

    def load_rest_of_frame(self, event):
        # Creating label and dropdown for a new class
        self.classes_dropdown_label = ttk.Label(self, text='Select a new class')
        self.classes_dropdown_label.grid(row=5, column=0)
        self.load_classes_dropdown(self.email_address, 5)
        # Creating label and entry for new date and times for the drop in sessions. Creating popups for each to explain the input format
        self.date_label = ttk.Label(self, text='Date of the session:')
        self.date_label.grid(row=6, column=0)
        self.date_entry = ttk.Entry(self)
        self.date_entry.grid(row=6, column=1)
        self.date_entry_popup = ttk.Button(self, text='Extra information on data format', command=self.date_popup)
        self.date_entry_popup.grid(row=6, column=2)
        self.time_label = ttk.Label(self, text='Time of the session:')
        self.time_label.grid(row=7, column=0)
        self.time_entry = ttk.Entry(self)
        self.time_entry.grid(row=7, column=1)
        self.time_entry_popup = ttk.Button(self, text='Extra information on data format', command=self.time_popup)
        self.time_entry_popup.grid(row=7, column=2)

        # Creating label and entry for teacher comment
        self.teacher_comment_label = ttk.Label(self, text='Additional comment for the student to see (optional):')
        self.teacher_comment_label.grid(row=8, sticky='nesw', column=0)
        self.teacher_comment_entry = ttk.Entry(self)
        self.teacher_comment_entry.grid(row=8, sticky='nesw', column=1)

        # Creating and placing a button to update the drop in session that calls a function to check all necessary data has been inputted and date and time are in right data format and then updates the details
        self.update_drop_in_session_button = ttk.Button(self, text='Update the drop in session details', command=self.update_drop_in_session)
        self.update_drop_in_session_button.grid(row=9, sticky='nesw', column=0)
        # Creating and placing a button to delete drop in sessions. when clicked a function is called to delete the drop in session from the database
        self.delete_drop_in_session_button = ttk.Button(self, text='Delete the drop in session', command=self.delete_drop_in_session)
        self.delete_drop_in_session_button.grid(row=9, sticky='nesw', column=1)
        pass

    def classes_dropdown_clicked(self, events):
        # overriding subroutine in parent class and making it do nothing
        pass

    def update_drop_in_session(self):
        # if a drop in session has just been updated then the drop in sessions dropdown variable will be reset to 'Select a drop in session' so if this is what it is equal to when the user tries to update the drop in session an error message is displayed
        if self.drop_in_sessions_variable.get() == 'Select a drop in session':
            self.error_message_label.config(text='Select a drop in session')
            return

        # resetting the error message label to nothing
        self.error_message_label.config(text='')

        # Getting data inputted, and if no data is inputted the variable is set to None so it will not be validated by the validation function
        new_date = self.date_entry.get()
        if new_date == '':
            new_date = None
        new_time = self.time_entry.get()
        if new_time == '':
            new_time = None
        new_teacher_comment = self.teacher_comment_entry.get()
        if new_teacher_comment == '':
            new_teacher_comment = None
        class_selected = self.variable.get()
        if class_selected == 'Select a class':
            class_selected = None

        # Getting the datetime of the drop in session (in form Class name, Date and time: datetime of drop in session)
        drop_in_session_selected = self.drop_in_sessions_variable.get()
        # this splits the string into a list with the first item being the class name of the drop in session and the second item being the datetime of the drop in session
        splitted_class_datetime_string = drop_in_session_selected.split(", Date and time: ")
        actual_datetime = splitted_class_datetime_string[1]
        # If this is in the past then show an error message because you cant edit past drop in sessions
        datetime_in_past = self.check_if_datetime_in_past(actual_datetime)
        if datetime_in_past == True:
            self.error_message_label.config(text="You can't edit a drop in session from the past")
            return 
        
        # Checking if no new data has been inputted
        if new_date == None and new_time == None and new_teacher_comment == None and class_selected == None:
            self.error_message_label.config(text='You must input new details in order to update the drop in session')
            return
            
        # Due to the the datatype of when the drop_in_session occurs being datetime both the date and time need to be inputted 
        if (new_date != None and new_time == None) or (new_date == None and new_time != None):
            self.error_message_label.config(text='If you want to change the date of a session you also have to input its new time vice versa.')
            return

        # validating input, checking it has been entered and if date and time are in the right data format - if either is not the case then an error message is displayed and this function is stopped
        validate_drop_in_session_input_response = self.validate_drop_in_session_input(new_date, new_time, class_selected)
        if validate_drop_in_session_input_response in ['Enter a date', 'Enter a time', 'Date in wrong format', 'Time in wrong format', 'Class not selected', 'Error']:
            self.error_message_label.config(text=validate_drop_in_session_input_response)
            return
        
        # Checking if a drop in session at this time already exists for this teacher if they have selected a new date and time or if the new datetime of the drop in session is in the past
        if new_date != None and new_time != None:
            new_datetime = new_date + ' ' +  new_time
            drop_in_session_exists = self.check_drop_in_session_exists(self.email_address, new_datetime)
            if drop_in_session_exists == 'Error':
                self.error_message_label.config(text='Error')
                return
            if drop_in_session_exists == True:
                self.error_message_label.config(text='You have already created a drop in session at this date at this time')
                return
            
            # checking if the new datetime of the drop in session is in the past
            # turning new_datetime (currently a string) into a datetime data object so it can be compared with the current datetime
            new_datetime_data_object = datetime.strptime(new_datetime, '%Y-%m-%d %H:%M:%S')
            current_datetime = datetime.now()
            # if the new datetime is in the past an error message is returned
            if new_datetime_data_object < current_datetime:
                self.error_message_label.config(text="You can't make the drop in session's new date and time be in the past")
                return

        # If no errors/issues have occured the database can be updated
        # Getting drop in session id
        drop_in_session_id = self.get_drop_in_session_id(self.email_address, actual_datetime)
        if drop_in_session_id == 'Error':
            self.error_message_label.config(text='Error')
            return
        # setting all the details where nothing has been inputted to their original values from the drop in session
        if class_selected == None:
            new_class_id = self.get_drop_in_session_class_id(drop_in_session_id)
            if class_selected == 'Error':
                self.error_message_label.config(text='Error')
                return
        else:
            # Getting class id using the class name
            new_class_id = self.get_class_id(class_selected)
            if new_class_id == 'Error':
                self.error_message_label.config(text='Error')
                return
        if new_date == None and new_time == None:
            new_datetime = self.get_drop_in_session_datetime(drop_in_session_id)
            if new_datetime == 'Error':
                self.error_message_label.config(text='Error')
                return
        if new_teacher_comment == None:
            new_teacher_comment = self.get_drop_in_session_teachercomment(drop_in_session_id)
            if new_teacher_comment == 'Error':
                self.error_message_label.config(text='Error')
                return

        # Send POST request to update database
        url = 'http://127.0.0.1:5000/updatedropinsession'
        data = {'new_datetime': new_datetime, 'new_class_id':new_class_id, 'teacher_email_address':self.email_address, 'new_teacher_comment':new_teacher_comment,'drop_in_session_id':drop_in_session_id}
        response = requests.post(url, json=data)
        if response.status_code == 200:
            # recreating the drop in sessions dropdown so now the updated drop in session is displayed
            self.create_drop_in_sessions_dropdown(4)
            self.error_message_label.config(text='Database updated!')
        else:
            self.error_message_label.config(text='Database not updated, error')

    def delete_drop_in_session(self):
        # Getting the datetime of the drop in session (in form Class name, Date and time: datetime of drop in session)
        drop_in_session_selected = self.drop_in_sessions_variable.get()
        # this splits the string into a list with the first item being the class name of the drop in session and the second item being the datetime of the drop in session
        splitted_drop_in_session_selected = drop_in_session_selected.split(", Date and time: ")
        drop_in_session_datetime = splitted_drop_in_session_selected[1]
        if self.check_if_datetime_in_past(drop_in_session_datetime) == True:
            self.error_message_label.config(text="You can't delete a drop in session form the past")
            return
        
        # getting the drop in session id
        drop_in_session_id = self.get_drop_in_session_id(self.email_address, drop_in_session_datetime)
        
        # sending a delete request to the database using the dropinsessionid we retrieved
        url = 'http://127.0.0.1:5000/deletedropinsession'
        data = {'drop_in_session_id': drop_in_session_id}
        response = requests.post(url, json=data)
        data_response = response.json()
        if data_response == 'Empty':
            # If an error arose in this get request an error message is displayed and the subroutine is ended
            self.error_message_label.config(text='Error deleting drop in session')
        else:
            # recreating the drop in sessions dropdown to update it with the removed drop in session
            self.drop_in_session_dropdown_menu.destroy()
            self.create_drop_in_sessions_dropdown(4)
            self.error_message_label.config(text='Drop in session deleted!')

class ViewUpcomingDropInSessions(BaseDropInSessions, ttk.Frame):
    def __init__(self, master=None, stack=None, email_address=None):
        super().__init__(master)
        self.stack=stack
        self.master=master
        self.email_address = email_address

        # creating title of page and error message label
        self.create_page_title('View upcoming drop in sessions')
        self.create_error_message_label(14)
        # Creating label and dropdown for drop in sessions dropdown
        self.drop_in_sessions_dropdown_label = ttk.Label(self, text='Select a drop in session:')
        self.drop_in_sessions_dropdown_label.grid(row=4, column=0, sticky='nesw')
        self.create_drop_in_sessions_dropdown(4)

        # Button for sorting the drop in sessions dropdown alphabetically. When it is clicked it calls a function which recreates the drop in sessions dropdown and passes the parameter True into the create_drop_in_sessions dropdown function indicating that it should be sorted alphabetically
        self.sort_alphabetically_button = ttk.Button(self, text='Sort alphabetically', command=self.sort_alphabetically_button)
        self.sort_alphabetically_button.grid(row=5, column=0)

        # Button for sorting the drop in sessions dropdown chronologically. When it is clicked it calls a function which recreates the drop in sessions dropdown and passes the parameters False, True into the create_drop_in_sessions dropdown function indicating that it should be sorted chronoloigcally
        self.sort_chronologically_button = ttk.Button(self, text='Sort chronologically', command=self.sort_chronologically_button)
        self.sort_chronologically_button.grid(row=5, column=1)
    
    def load_rest_of_frame(self, events):
        # If a drop in session has already been clicked then these will be loaded with already existing details of other sessions. This means that if they exist they are destroyed and recreated with correct details
        try:
            self.datetime_label.destroy()
            self.class_name_label.destroy()
            self.teacher_comment_label.destroy()
            self.booked_label.destroy()
        except:
            pass
        # Getting the datetime of the drop in session selected
        drop_in_session_datetime = (self.drop_in_sessions_variable.get().split(", Date and time: "))[1]

        # Getting the drop in session id of the drop in session selected
        drop_in_session_id = self.get_drop_in_session_id(self.email_address, drop_in_session_datetime)
        self.drop_in_session_id = drop_in_session_id

        # Getting the booked status of the drop in session (True or False). Turning it into an appropiate message to be displayed if True or false
        booked_status = self.get_drop_in_session_booked_status(drop_in_session_id)
        if booked_status == False:
            booked_status = 'Not booked'
        else:
            booked_status = 'Booked'

        # Getting the class name of the drop in session selected
        drop_in_session_class_name = (self.drop_in_sessions_variable.get().split(", Date and time: "))[0]

        # Getting teacher comment of drop in session selected
        drop_in_session_tc = self.get_drop_in_session_teachercomment(drop_in_session_id)

        # Creating labels for the datetime, class name, teacher comment and booked status of the selected drop in session
        self.datetime_label = ttk.Label(self,text='Date and time of the drop in session: ' + drop_in_session_datetime)
        self.datetime_label.grid(row=6, column=0)
        self.class_name_label = ttk.Label(self, text='Class the drop in session is for: ' + drop_in_session_class_name)
        self.class_name_label.grid(row=7, column=0)
        self.teacher_comment_label = ttk.Label(self, text= 'Additional comment: ' + drop_in_session_tc)
        self.teacher_comment_label.grid(row=8, column=0)
        self.booked_label = ttk.Label(self, text= 'Booked status: ' + booked_status)
        self.booked_label.grid(row=9, column=0)

        if booked_status == 'Booked':
            # If a session has been booked. The teacher can select a student that has booekd the drop in session and view additional details
            # A dropdown with the student first and last names and email addresses is created and according to which is selected the relevant details of their booking are displayed
            self.students_dropdown_label = ttk.Label(self, text='Select a student booking to view details of')
            self.students_dropdown_label.grid(row=11, column=0)
            self.create_students_dropdown(drop_in_session_id, False, 11)

    def students_dropdown_command(self, events):
        # once the dropdown with the student details has been pressed and a student has been selected this function is called
        # if this has already been called the self.student_comment_label self.additional_notes_label, self.uploaded_work_label and self.uploaded_work_image will have already been created with different information so a try clause will remove these if they exist and if they do not nothing will happen
        try:
            self.student_comment_label.destroy()
            self.additonal_notes_label.destroy()
            self.uploaded_work_label.destroy()
            self.uploaded_work_image.destroy()
        except:
            pass

        # Getting student email address from the dropdown menu (each item is in format first name space last name space email address)
        student_email_address = (self.student_details_variable.get()).split(' ')[2]
        student_comment = self.get_student_comment(student_email_address, self.drop_in_session_id)
        additional_notes = self.get_additional_notes(student_email_address, self.drop_in_session_id)
        uploaded_work = self.get_uploaded_work(student_email_address, self.drop_in_session_id)
        if student_comment == 'Error' or additional_notes == 'Error' or uploaded_work == 'Error':
            self.error_message_label.config(text='Error')
            return
        # Creating labels to show these details
        # If either are empty the label says that it is empty, otherwise they are shown
        if student_comment == '':
            self.student_comment_label = ttk.Label(self, text='Student comment: None' + student_comment)
            self.student_comment_label.grid(row=12, column=0)
        else:
            self.student_comment_label = ttk.Label(self, text='Student comment: ' + student_comment)
            self.student_comment_label.grid(row=12, column=0)
        if additional_notes == '':
            self.additonal_notes_label = ttk.Label(self, text='Additional notes: None' + additional_notes)
            self.additonal_notes_label.grid(row=13, column=0)
        else:
            self.additonal_notes_label = ttk.Label(self, text='Additional notes: ' + additional_notes)
            self.additonal_notes_label.grid(row=13, column=0)
        if uploaded_work == 'NULL':
            # this is triggered if there was no uploaded work and therefore will be diplaying None instead of an image
            self.uploaded_work_label = ttk.Label(self, text='Uploaded work: None')
            self.uploaded_work_label.grid(row=14, column=0)
            self.uploaded_work_image = ttk.Label(self)
            self.uploaded_work_image.grid(row=14, column=1)
        else:
            # this will display the uploaded work of a student (image)
            self.uploaded_work_label = ttk.Label(self, text='Uploaded work:')
            self.uploaded_work_label.grid(row=14, column=0)

            # getting image from binary data
            work_uploaded = self.turn_binary_data_to_image(uploaded_work)
            # image size
            work_uploaded.thumbnail((300, 300))
            self.photo = ImageTk.PhotoImage(work_uploaded)

            # displaying the image
            self.uploaded_work_image = ttk.Label(self, image=self.photo)
            self.uploaded_work_image.grid(row=14, column=1)

    def sort_alphabetically_button(self):
        # Creating the drop in sessions dropdown and ordering its contents alphabetically
        self.create_drop_in_sessions_dropdown(4, True)

    def sort_chronologically_button(self):
        # Creating the drop in sessions dropdown and ordering its contents chronologically
        self.create_drop_in_sessions_dropdown(4, False, True)
    
    def get_student_details_to_display(self, drop_in_session_id):
        # flask request that gets the student first name, last name and email address from the database that will be displayed
        url = 'http://127.0.0.1:5000/getstudentdetailstodisplay'
        data = {'drop_in_session_id':drop_in_session_id}
        response = requests.get(url, params=data)
        data_response = response.json()
        return data_response

class AddToNotes(BaseDropInSessions, ttk.Frame):
    def __init__(self, master=None, stack=None, email_address=None):
        super().__init__(master)
        self.stack=stack
        self.master=master
        self.email_address = email_address
        # creating title of page and error message label
        self.create_page_title("Add additional notes for a student's booking")
        self.create_error_message_label(6)

        # Creating a label and dropdown for the drop in sessions
        self.drop_in_sessions_dropdown_label = ttk.Label(self, text='Select a drop in session')
        self.drop_in_sessions_dropdown_label.grid(row=2, column=0)
        self.create_drop_in_sessions_dropdown()
    
    def load_rest_of_frame(self, events):
        # This is called when an option for the drop in sessions dropdown is called
        # Getting the datetime of the drop in session selected
        drop_in_session_datetime = (self.drop_in_sessions_variable.get().split(", Date and time: "))[1]
        # Getting the drop in session id of the drop in session selected
        drop_in_session_id = self.get_drop_in_session_id(self.email_address, drop_in_session_datetime)
        self.drop_in_session_id = drop_in_session_id
        if self.get_drop_in_session_booked_status(self.drop_in_session_id) == False:
            self.error_message_label.config(text='No students have booked this drop in session')
            return
        # Creating the label for and dropdown with student details
        self.students_dropdown_label = ttk.Label(self, text='Select a student')
        self.students_dropdown_label.grid(row=3, column=0)
        self.create_students_dropdown(drop_in_session_id, False, 3)

    def students_dropdown_command(self, events):
        # This is called when a student is selected from the students dropdown
        # This will load a label and entry for the additional notes. The entry will already have what the additional notes were in it
        self.additional_notes_label = ttk.Label(self, text='Add to additional notes:')
        self.additional_notes_label.grid(row=4, column=0)
        # getting student email addres then calling a function to get the additional notes
        self.student_email_address = (self.student_details_variable.get().split(' '))[2]
        current_additional_notes = self.get_additional_notes(self.student_email_address, self.drop_in_session_id)
        # Creating the entry (using text here instead of entry so it can span over multiple lines) for additional notes and inserting what additional notes already exist into it
        self.additional_notes_text = Text(self, wrap="word", height=5, width=50, font=("TkDefaultFont", 9))
        self.additional_notes_text.insert("1.0", current_additional_notes)
        self.additional_notes_text.grid(row=4, column=1)

        # Creating an update additional notes button
        self.update_additional_notes_button = ttk.Button(self, text='Update', command=self.update_additional_notes)
        self.update_additional_notes_button.grid(row=5, column=0)

    def update_additional_notes(self):
        # this function is called when the update button is pressed, it will update the additional notes record in the database for this drop in session
        # Send POST request to update database
        url = 'http://127.0.0.1:5000/updatedropinsessionbookingdetailsadditionalnotes'
        # Retrieve all data in the text excluding new lines
        self.new_additional_notes = self.additional_notes_text.get("1.0", "end-1c")
        data = {'new_additional_notes': self.new_additional_notes, 'student_email_address':self.student_email_address,'drop_in_session_id':self.drop_in_session_id}
        response = requests.post(url, json=data)
        if response.status_code == 200:
            self.error_message_label.config(text='Additional notes updated!')
        else:
            self.error_message_label.config(text='Additional notes not updated, error')
    
    def get_student_details_to_display(self, drop_in_session_id):
        # flask request that gets the student first name, last name and email address from the database that will be displayed
        url = 'http://127.0.0.1:5000/getstudentdetailstodisplay'
        data = {'drop_in_session_id':drop_in_session_id}
        response = requests.get(url, params=data)
        data_response = response.json()
        return data_response

    def get_drop_in_sessions(self, teacher_email_address):
        # this is overriding the get drop in sessions function in the base drop in sessions class
        # this function is different because it gets drop in sessions from all times not just future. Because the teacher may also want to edit the additional notes of past drop in sessions (e.g. provide resources after a drop in session) this will return all the drop in sessions of the teacher (for past ones only the ones in the last 30 days because there is not a need to edit drop in sessions older than this and it will just make the list of drop in sessions too full)
        # getting all the drop in sessions the teacher runs

        # Getting current datetime and geting it into form YYYY-MM-DD HH:MM:SS
        current_datetime = datetime.now()
        # taking 30 days away from it
        boundary_datetime = current_datetime - timedelta(days=30)
        boundary_datetime = boundary_datetime.strftime("%Y-%m-%d %H:%M:%S")
        url = 'http://127.0.0.1:5000/getalldropinsessions'
        data = {'teacher_email_address':teacher_email_address, 'boundary_datetime':boundary_datetime}
        response = requests.get(url, params=data)
        if response.status_code == 200:
            data_response = response.json()
            if data_response == 'Empty':
                return 'Empty'
            else:
                return data_response
        else:
            return 'Error'

class AttendanceReport(BaseDropInSessions, ttk.Frame):
    def __init__(self, master=None, stack=None, email_address=None):
        super().__init__(master)
        self.stack=stack
        self.master=master
        self.email_address = email_address

        # creating title of page and error message label
        self.create_page_title('Create an attendance report')
        self.create_error_message_label(7)

        # creating and placing label for the start and end date
        self.start_date_label = ttk.Label(self, text='Start date for attendance report (format YYYY:MM:DD):')
        self.start_date_label.grid(row=2, column=0)
        self.start_date_entry = ttk.Entry(self)
        self.start_date_entry.grid(row=2, column=1)

        self.end_date_label = ttk.Label(self, text='End date for attendance report (format YYYY:MM:DD):')
        self.end_date_label.grid(row=3, column=0)
        self.end_date_entry = ttk.Entry(self)
        self.end_date_entry.grid(row=3, column=1)

        # creating and placing a button that when clicked will create and display the attendance report for the given time interval
        self.create_attendance_report_button = ttk.Button(self, text='Create attendance report', command=self.create_attendance_report)
        self.create_attendance_report_button.grid(row=4, column=0)
    
    def create_attendance_report(self):
        # this is called when the button to create an attendance report is clicked. First checking all details are inputted and inputted correctly and if they are then the attendance report is displayed

        # checking if the start and end dates have been inputted and are in the right format by calling a function on them
        start_date_entry_validated = self.validate_drop_in_session_input(self.start_date_entry.get(), None, None)
        end_date_entry_validated = self.validate_drop_in_session_input(self.end_date_entry.get(), None, None)
        # displaying appropiate messages if issues arose
        if start_date_entry_validated != None:
            if start_date_entry_validated == 'Enter a date':
                self.error_message_label.config(text='Enter a start date')
                return
            self.error_message_label.config(text=start_date_entry_validated)
            return
        if end_date_entry_validated != None:
            if self.end_date_entry == 'Enter a date':
                self.error_message_label.config(text='Enter an end date')
                return
            self.error_message_label.config(text=end_date_entry_validated)
            return

        # Turning start and end date into datetime format so they can be compared (making start date be the earliest time of the day and end date be the latest time of the day in order to display drop in sessions that occured thorughout both the start and end dates)
        start_datetime_string = self.start_date_entry.get() + ' 00:00:00'
        start_datetime = datetime.strptime(start_datetime_string, '%Y-%m-%d %H:%M:%S')
        end_datetime_string = self.end_date_entry.get() + ' 23:59:59'
        end_datetime = datetime.strptime(end_datetime_string, '%Y-%m-%d %H:%M:%S')
        
        # Checking if end date before or equals start date vice versa
        if start_datetime >= end_datetime or end_datetime < start_datetime:
            self.error_message_label.config(text='Start date has to be before end date')
            return
        if end_datetime > datetime.now():
            self.error_message_label.config(text='Dates must be in the past for an attendance report')
            return

        # sending flask query to get data from db
        url = 'http://127.0.0.1:5000/getattendancereportdetails'
        data = {'start_datetime':start_datetime, 'end_datetime':end_datetime, 'teacher_email_address':self.email_address}
        response = requests.get(url, params=data)
        data_response = response.json()
        # displaying an error message if an error arose in retrieving the data
        if data_response == 'Error':
            self.error_message_label.config(text='Error')
            return
        # If nothing was returned that means that there are no drop in sessions between the dates provided so an error message is displayed
        if len(data_response) == 0:
            self.error_message_label.config(text='You had no drop in sessions in this time period')
            return
        
        # turning the data response received from the flask request from the db into an attendance report that can be displayed
        # data response is currently a dictionary in form {'class name and datetime of drop in session': students who attended this drop in session} for each drop in session this teacher ran in the time interval
        # want to get into form: class name and datetime of drop in session: students who attended (each student's first, last name, email address) where each student is seperated by a comma. Each drop in session and the students who attended will be displayed on a new line

        # setting the error message label to nothing if there were no errors (there are no errors if you get to this bit of the code)
        self.error_message_label.config(text='')

        string_to_display = ''
        attendance_report = data_response
        # looping through each item in the dictionary
        for item in attendance_report:
            # adding the item (all the students who attended)
            string_to_display += item
            string_to_display += ' '
            # adding the item's identifier (drop in session class name and date and time)
            string_to_display += attendance_report[item]
            # adding a new line
            string_to_display += '\n'
        # displaying the attendance report as a label
        self.attendance_report_label = ttk.Label(self, text=string_to_display)
        self.attendance_report_label.grid(row=6, column=0)

class StudentBaseDropInSessions(BaseDropInSessions, ttk.Frame):
    def __init__(self, master=None):
        super().__init__(master)
        self.master=master

    def display_teacher_comment(self, row_input=3):
        # getting the teaher comment from the db using the drop in session id
        teacher_comment = self.get_drop_in_session_teachercomment(self.drop_in_session_id)
        # displaying the teacher comment as a label and placing this label
        self.teacher_comment_label = ttk.Label(self, text='Teacher comment: ' + teacher_comment)
        self.teacher_comment_label.grid(row=row_input, column=0)

    def get_drop_in_sessions(self, student_email_address):
        # Getting the class ids of the classes the student is in 
        # Getting current datetime and getting it into form YYYY-MM-DD HH:MM:SS
        current_datetime = datetime.now()
        current_datetime = current_datetime.strftime("%Y-%m-%d %H:%M:%S")
        if self.drop_in_session_type == 'Available':
            url = 'http://127.0.0.1:5000/getavailablefuturedropinsessions'
        elif self.drop_in_session_type == 'Past':
            url = 'http://127.0.0.1:5000/getstudentpastdropinsessions'
        else:
            url = 'http://127.0.0.1:5000/getstudentfuturedropinsessions'
        # defining dictionary that will be sent in the flask request to the database
        data = {'student_email_address':student_email_address, 'current_datetime':current_datetime}
        response = requests.get(url, params=data)
        if response.status_code == 200:
            data_response = response.json()
            if data_response == 'Empty':
                return 'Empty'
            else:
                self.drop_in_session_ids = data_response
                # getting the class_name and drop in session datetime into a list from the dictionary
                # currently data response provided is in form {'Class name space drop in session datetime': drop in session id}
                drop_in_session_details_list = []
                for item in data_response:
                    class_name = item.split(' ')[0]
                    drop_in_session_datetime = item.split(' ')[1] + ' ' + item.split(' ')[2]
                    drop_in_session_details_list.append([class_name, drop_in_session_datetime])
                return drop_in_session_details_list
        else:
            return 'Error'

    def get_drop_in_session_id_from_dropdown(self):
        # called when an option in the drop in sessions dropdown is selected
        # getting what was selected
        print(self.drop_in_sessions_variable)
        self.selected_choice = self.drop_in_sessions_variable.get()
        class_part_of_selected_choice = self.selected_choice.split(', Date and time: ')[0]
        class_name = class_part_of_selected_choice.split('Class ')[1]
        drop_in_session_datetime = self.selected_choice.split(', Date and time: ')[1]
        # turning this value into the form of the drop in session ids dictionary where the strings value in the dictionary is the drop in session
        drop_in_session_string = class_name + ' ' + drop_in_session_datetime
        # getting the value in the dictionary from the string (the drop in session id)
        self.drop_in_session_id = self.drop_in_session_ids[drop_in_session_string]
        return self.drop_in_session_id

    def load_rest_of_frame(self, events):
        try:
            self.teacher_comment_label.destroy()
            self.student_comment_label.destroy()
            self.additonal_notes_label.destroy()
            self.uploaded_work_label.destroy()
            self.uploaded_work_image.destroy()
        except:
            pass
        # called when a drop in session is selected from the dropdown
        # Getting the drop in session id
        self.drop_in_session_id = self.get_drop_in_session_id_from_dropdown()
        # Getting the teacher's comment for this drop in session

        # getting different details to display
        drop_in_session_tc = self.get_drop_in_session_teachercomment(self.drop_in_session_id)
        student_email_address = self.email_address
        student_comment = self.get_student_comment(student_email_address, self.drop_in_session_id)
        additional_notes = self.get_additional_notes(student_email_address, self.drop_in_session_id)
        uploaded_work = self.get_uploaded_work(student_email_address, self.drop_in_session_id)
        if student_comment == 'Error' or additional_notes == 'Error' or uploaded_work == 'Error':
            self.error_message_label.config(text='Error')
            return

        # Creating labels to show these details
        # If either are empty the label says that it is empty, otherwise they are shown
        if drop_in_session_tc == '':
            self.teacher_comment_label = ttk.Label(self, text= 'Teacher comment: None')
            self.teacher_comment_label.grid(row=4, column=0)
        else:
            self.teacher_comment_label = ttk.Label(self, text= 'Teacher comment: ' + drop_in_session_tc)
            self.teacher_comment_label.grid(row=4, column=0)
        self.teacher_comment_label.grid(row=4, column=0)
        if student_comment == '':
            self.student_comment_label = ttk.Label(self, text='Student comment: None')
            self.student_comment_label.grid(row=5, column=0)
        else:
            self.student_comment_label = ttk.Label(self, text='Student comment: ' + student_comment)
            self.student_comment_label.grid(row=5, column=0)
        if additional_notes == '':
            self.additonal_notes_label = ttk.Label(self, text='Additional notes: None')
            self.additonal_notes_label.grid(row=6, column=0)
        else:
            self.additonal_notes_label = ttk.Label(self, text='Additional notes: ' + additional_notes)
            self.additonal_notes_label.grid(row=6, column=0)
        if uploaded_work == 'NULL':
            # this is triggered if there was no uploaded work and therefore will be diplaying None instead of an image
            self.uploaded_work_label = ttk.Label(self, text='Uploaded work: None')
            self.uploaded_work_label.grid(row=7, column=0)
            self.uploaded_work_image = ttk.Label(self)
            self.uploaded_work_image.grid(row=7, column=1)
        else:
            # this will display the uploaded work of a student (image)
            self.uploaded_work_label = ttk.Label(self, text='Uploaded work:')
            self.uploaded_work_label.grid(row=7, column=0)

            # getting image from binary data
            work_uploaded = self.turn_binary_data_to_image(uploaded_work)
            # image size
            work_uploaded.thumbnail((300, 300))
            self.photo = ImageTk.PhotoImage(work_uploaded)

            # displaying the image
            self.uploaded_work_image = ttk.Label(self, image=self.photo)
            self.uploaded_work_image.grid(row=7, column=1)
        
    def sort_alphabetically_button_command(self):
        # Creating the drop in sessions dropdown and ordering its contents alphabetically
        self.create_drop_in_sessions_dropdown(2, True)

    def sort_chronologically_button_command(self):
        # Creating the drop in sessions dropdown and ordering its contents chronologically
        self.create_drop_in_sessions_dropdown(2, sorted_chronologically= True)

class StudentHomePage(BaseWindow, ttk.Frame):
    def __init__(self, master=None, stack=None, email_address=None):
        super().__init__(master)
        self.stack=stack
        self.master=master
        self.email_address = email_address

        # creating title of the page and error message label
        self.create_page_title('Homepage')
        self.create_error_message_label(11)

        # Creating the book drop in session button that takes you to a page to book a drop in session
        self.book_drop_in_session_button = ttk.Button(self, text='Book a drop in session', command=self.book_drop_in_session_frame)
        self.book_drop_in_session_button.grid(row=2, column=0)

        # Creating the view your upcoming drop in sessions button that takes you to a page where the details of your upcoming drop in sessions are displayed
        self.view_upcoming_drop_in_sessions_button = ttk.Button(self, text='View your upcoming drop in sessions', command=self.create_view_upcoming_drop_in_sessions_frame)
        self.view_upcoming_drop_in_sessions_button.grid(row=3, column=0)

        # Creating the view past drop in sessions button that takes you to a page to view the details of a student's past booked drop in sessions
        self.view_past_drop_in_sessions_button = ttk.Button(self, text='View past drop in sessions', command=self.create_view_past_drop_in_sessions_frame)
        self.view_past_drop_in_sessions_button.grid(row=4, column=0)
    
        # Creating the cancel drop in session button that takes you to a page to cancel a drop in sesion you have upcoming
        self.cancel_drop_in_sessions_button = ttk.Button(self, text='Cancel a drop in session', command=self.create_cancel_drop_in_session_frame)
        self.cancel_drop_in_sessions_button.grid(row=5, column=0)
    
    def book_drop_in_session_frame(self):
        # Pushing the current frame onto the stack and then loading the new one
        self.stack.push('StudentHomePage')
        # Make current frame empty and load new frame
        self.reset_window()
        book_drop_in_session_frame = BookDropInSession(self, self.stack, self.email_address) 

    def create_view_upcoming_drop_in_sessions_frame(self):
        # Pushing the current frame onto the stack and then loading the new one
        self.stack.push('StudentHomePage')
        # Make current frame empty and load new frame
        self.reset_window()
        view_drop_in_sessions_frame = StudentViewUpcomingDropInSessions(self, self.stack, self.email_address) 

    def create_view_past_drop_in_sessions_frame(self):
        # Pushing the current frame onto the stack and then loading the new one
        self.stack.push('StudentHomePage')
        # Make current frame empty and load new frame
        self.reset_window()
        view_past_drop_in_sessions_frame = StudentViewPastDropInSessions(self, self.stack, self.email_address)

    def create_cancel_drop_in_session_frame(self):
        # Pushing the current frame onto the stack and then loading the new one
        self.stack.push('StudentHomePage')
        # Make current frame empty and load new frame
        self.reset_window()
        cancel_drop_in_session_frame = CancelDropInSession(self, self.stack, self.email_address)

class BookDropInSession(StudentBaseDropInSessions, ttk.Frame):
    def __init__(self, master=None, stack=None, email_address=None):
        super().__init__(master)
        self.stack=stack
        self.master=master
        self.email_address = email_address
        self.file_uploaded = False

        # creating title of page and error message label
        self.create_page_title('Book a drop in session')
        self.create_error_message_label(7)

        # creating and placing label for drop in session and dropdown populated with future drop in sessions that the student can book (for their class)
        self.drop_in_sessions_dropdown_label = ttk.Label(self, text='Drop in sessions: ')
        self.drop_in_sessions_dropdown_label.grid(row=2, column=0)
        # Specifying the type of drop in session we want to display which is used when retrieving the drop in session to display
        self.drop_in_session_type = 'Available'
        self.create_drop_in_sessions_dropdown()

    def load_rest_of_frame(self, events):
        # called when a drop in session is selected from the dropdown

        # resetting error message to nothing
        self.error_message_label.config(text='')
        # getting drop in session id
        self.drop_in_session_id = self.get_drop_in_session_id_from_dropdown()
        
        self.display_teacher_comment()

        # Creating label and entry for student comment
        self.student_comment_label = ttk.Label(self, text="Any comment (e.g. what you'd like to work on):")
        self.student_comment_label.grid(row=4, column=0)
        self.student_comment_entry = ttk.Entry(self, width=45)
        self.student_comment_entry.grid(row=4, column=1)

        # creating and placing a button that opens your files and allows you to pick an image to upload
        self.file_path_button = ttk.Button(self, text='Click here to upload an image of your work', command=self.upload_file)
        self.file_path_button.grid(row=5, column=0)
        # creating and placing label which displays the photo. Initally set to nothing/empty string because if no photo is uploaded nothing will be displayed and initally no photo is uploaded
        self.display_photo_label = ttk.Label(self)
        self.display_photo_label.grid(row=5, column=1)

        # Creating a button that adds the booking to the db
        self.book_drop_in_session_button = ttk.Button(self, text='Book drop in session', command=self.book_drop_in_session)
        self.book_drop_in_session_button.grid(row=6, column=0)
    
    def upload_file(self):
        # allowing the user to choose a file which is an image type
        self.file_path = filedialog.askopenfilename(filetypes=[("Image files", "*.png;*.jpg;*.jpeg;*.gif;*.bmp")])
        # if a file was selected displaying it and making it so it can be added to the database
        if self.file_path:
            self.file_uploaded = True
            self.image = Image.open(self.file_path)
            # image size
            self.image.thumbnail((300, 300))
            self.photo = ImageTk.PhotoImage(self.image)
            # displaying the photo on the screen
            self.display_photo_label.config(image=self.photo)
            with open(self.file_path, 'rb') as file_uploaded:
                # turning image data into binary
                self.image_binary = file_uploaded.read()
    
    def book_drop_in_session(self):
        # function that checks all data has been inputted correctly and that the student is able to book this and if student books drop in session and data added to db

        # check student has not booked session already
        booked_already = self.check_drop_in_session_already_booked(self.email_address, self.drop_in_session_id)
        if booked_already == True:
            self.error_message_label.config(text='You have already booked this drop in session')
            return
        
        # add student booking to db
        # getting the student comment
        student_comment = self.student_comment_entry.get()
        url = 'http://127.0.0.1:5000/createstudentbooking'
        # data for the request
        # adding the the image uploaded in binary to the database if one was uploaded by the student
        if self.file_uploaded == True:
            self.image_binary_base64 = base64.b64encode(self.image_binary).decode('utf-8')
            data = {'student_email_address':self.email_address, 'drop_in_session_id':self.drop_in_session_id, 'student_comment': student_comment, 'image_binary_encoded':self.image_binary_base64}
        else:
            data = {'student_email_address':self.email_address, 'drop_in_session_id':self.drop_in_session_id, 'student_comment': student_comment}

        response = requests.post(url, json=data)
        if response.status_code == 200:
            self.error_message_label.config(text='Drop in session booked!')
        else:
            self.error_message_label.config(text='Drop in session not booked, error')
    
    def check_drop_in_session_already_booked(self, student_email_address, drop_in_session_id):
        # checking a particular student with the student email address has already booked the drop in session that they have selected
        url = 'http://127.0.0.1:5000/checkstudentbookingexists'
        data = {'student_email_address':student_email_address, 'drop_in_session_id':drop_in_session_id}
        response = requests.get(url, params=data)
        data_response = response.json()
        return data_response

class StudentViewUpcomingDropInSessions(StudentBaseDropInSessions, ttk.Frame):
    def __init__(self, master=None, stack=None, email_address=None):
        super().__init__(master)
        self.stack=stack
        self.master=master
        self.email_address = email_address

        # creating title of page and error message label
        self.create_page_title('View upcoming drop in sessions')
        self.create_error_message_label(7)

        # Label to explain dropdown
        self.drop_in_sessions_dropdown = ttk.Label(self, text='Select an upcoming drop in session: ')
        self.drop_in_sessions_dropdown.grid(row=2, column=0)
        # Specifying the type of drop in session we want to display which is used when retrieving the drop in session to display
        self.drop_in_session_type = 'Future'
        # Loads dropdown with the student's future drop in sessions
        self.create_drop_in_sessions_dropdown()

        # Button for sorting the drop in sessions dropdown alphabetically. When it is clicked it calls a function which recreates the drop in sessions dropdown and passes the parameter True into the create_drop_in_sessions dropdown function indicating that it should be sorted alphabetically
        self.sort_alphabetically_button = ttk.Button(self, text='Sort alphabetically', command=self.sort_alphabetically_button_command)
        self.sort_alphabetically_button.grid(row=3, column=0)

        # Button for sorting the drop in sessions dropdown chronologically. When it is clicked it calls a function which recreates the drop in sessions dropdown and passes the parameters False, True into the create_drop_in_sessions dropdown function indicating that it should be sorted chronoloigcally
        self.sort_chronologically_button = ttk.Button(self, text='Sort chronologically', command=self.sort_chronologically_button_command)
        self.sort_chronologically_button.grid(row=3, column=1)

class StudentViewPastDropInSessions(StudentBaseDropInSessions, ttk.Frame):
    def __init__(self, master=None, stack=None,email_address=None):
        super().__init__(master)
        self.stack=stack
        self.master=master
        self.email_address = email_address

        # creating title of page and error message label
        self.create_page_title('View past drop in sessions')
        self.create_error_message_label(7)

        # Label to explain dropdown
        self.drop_in_sessions_dropdown = ttk.Label(self, text='Select an upcoming drop in session: ')
        self.drop_in_sessions_dropdown.grid(row=2, column=0)
        # Specifying the type of drop in session we want to display which is used when retrieving the drop in session to display
        self.drop_in_session_type = 'Past'
        # Loads dropdown with the student's past drop in sessions
        self.create_drop_in_sessions_dropdown()

        # Button for sorting the drop in sessions dropdown alphabetically. When it is clicked it calls a function which recreates the drop in sessions dropdown and passes the parameter True into the create_drop_in_sessions dropdown function indicating that it should be sorted alphabetically
        self.sort_alphabetically_button = ttk.Button(self, text='Sort alphabetically', command=self.sort_alphabetically_button_command)
        self.sort_alphabetically_button.grid(row=3, column=0)

        # Button for sorting the drop in sessions dropdown chronologically. When it is clicked it calls a function which recreates the drop in sessions dropdown and passes the parameters False, True into the create_drop_in_sessions dropdown function indicating that it should be sorted chronoloigcally
        self.sort_chronologically_button = ttk.Button(self, text='Sort chronologically', command=self.sort_chronologically_button_command)
        self.sort_chronologically_button.grid(row=3, column=1)

class CancelDropInSession(StudentBaseDropInSessions, ttk.Frame):
    def __init__(self, master=None, stack=None, email_address=None):
        super().__init__(master)
        self.stack=stack
        self.master=master
        self.email_address = email_address

        # creating title of page and error message label
        self.create_page_title('Cancel a drop in session')
        self.create_error_message_label(9)

        # Label to explain dropdown
        self.drop_in_sessions_dropdown = ttk.Label(self, text='Select an upcoming drop in session: ')
        self.drop_in_sessions_dropdown.grid(row=2, column=0)
        # Specifying the type of drop in session we want to display which is used when retrieving the drop in session to display
        self.drop_in_session_type = 'Future'
        # Loads dropdown with the student's future drop in sessions
        self.create_drop_in_sessions_dropdown()
        
        # Creating a button that when clicked calls a function that deletes the student's booking
        self.cancel_button = ttk.Button(self, text='Cancel drop in session', command=self.cancel_drop_in_session)
        self.cancel_button.grid(row=8, column=0)

    def cancel_drop_in_session(self):
        try:
            # checking if the user has not selected a drop in session to cancel
            if self.drop_in_sessions_variable.get() == 'Select a drop in session':
                self.error_message_label.config(text='Select a drop in session to cancel')
                return
            # sending a flask query to delete this item from db and if there are no more students who have booked this making the booked record in DropInSessions table to be false
            self.drop_in_session_id = self.get_drop_in_session_id_from_dropdown()
            url = 'http://127.0.0.1:5000/cancelstudentbooking'
            # flask query to get the class id from the class name
            data = {'student_email_address':self.email_address, 'drop_in_session_id':self.drop_in_session_id}
            response = requests.post(url, json=data)
            if response.status_code == 200:
                # reloading drop in session dropdown which now does not have the cancelled drop in session
                self.create_drop_in_sessions_dropdown()
                self.error_message_label.config(text='Drop in session cancelled!')
            else:
                self.error_message_label.config(text='Drop in session not cancelled, error')
        except:
            self.error_message_label.config(text='There are no drop in sessions you can cancel \n (you have not made any drop in session bookings for the future)')

class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title('App')
        self.geometry('600x400')

        # Create an instance of the MainMenu class
        stack=Stack(10)
        stack.push('StudentHomePage')
        main_menu_frame = ViewUpcomingDropInSessions(self, stack=stack, email_address='t@gmail.com') #StudentViewUpcomingDropInSessions(self, stack=stack, email_address='jacksmith@gmail.com')#

def main():
    # Create an instance of the App class
    if __name__ == "__main__":
        app = App()
        app.mainloop()
main()

# create files for attendance report
# send email notifications

# for view upcoming drop in sessions when you go to a booked then unbooked drop in session the select a student thing still exists
# could add some randomness for hash function then realize it does not create same password every time and fix to fixed iterations
# issues with tkinter and showing booked sessions etc (fix by recreating dropdown once booked at end) fix with try except delete statements (for student home page)