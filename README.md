# SYSC 4810 - Assignment FALL 2026

### Requirements
- Python 3
- Flask
- argon2-cffi

### Install the required packages:

`python -m pip install flask argon2-cffi`

Run the commands below from the relevant problem directory. On Windows,
use py instead of python if that is how Python is configured on your computer.

### Problem 1 -- Access Control
The Problem 1 Directory contains the RBAC implementation and its tests:
- access_control.py: contains the access-control policy and permission-checking logic.
- test_access_control.py: contains tests for the access-control implementation.

### To run the tests: 

`cd "Problem 1"`

`python -m unittest -v test_access_control.py`

### Problem 2--4 -- Passwords, Enrolment, and Login

The Problem 2-4 Directory contains the Flask application and password-handling code:
- app.py: contains the Flask routes, enrolment and login workflow, database initialization, and dashboard.
- password_file.py: validates passwords, stores Argon2id password hashes and verifies passwords.
- common_passwords.txt: contains passwords that the password checker rejects.
- templates/: contains the signup, success, login, and dashboard pages.
- test_password_file.py: contains automated tests for password validation and password-file operations.

### Run the Application

From the repository's Problem 2-4 directory:

`cd "Problem 2-4"`

`python app.py`

Open the following address in your browser:

http://127.0.0.1:5000/

The home page should redirect to the login page. New users can use the signup link to enrol.
After successful registration, the account is assigned the default `Client` role. An enrolled user
can then log in and view their username, role, and permissions on the dashboard.

Stop the development server with Ctrl+C in the terminal. 

### Run the Password Tests

From inside Problem2-4:

`python -m unittest -v test_password_file.py`

If additional enrolment or login test files are added, run them in the same way, for example:

`python -m unittest discover -v`

### Testing Different Roles

Newly enrolled users receive the `Client` role by default. To test the dashboard permissions
for other roles, update a test account's role directly in the local SQLite database using a SQLite
database viewer or SQL:

`UPDATE users`

`SET role = 'Premium Client'`

`WHERE username = 'TestUser';`

`SELECT username, role FROM users;`

Replace `TestUser` wit an existing test username. Repeat with the roles
`Client`, `Premium Client`, `Financial Advisor`, `Financial Planner`,
and `Teller`. Log out and log back in after each role change to check
the permissions displayed for that role.

Teller access is restricted to the configured business-hours window.
Test both an allowed time and a time outside that window.
