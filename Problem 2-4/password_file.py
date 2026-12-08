import os
import re

from argon2 import PasswordHasher
from argon2.exceptions import (
    VerifyMismatchError,
    VerificationError,
    InvalidHashError
)

SPECIAL_CHARACTERS = "!@#$%*&"

def check_password_policy(username, password, weak_password_file = "common_passwords.txt"):
    # check password length
    if not 8 <= len(password) <= 12:
        return False, "Password must be 8-12 characters long."

    # Check uppercase letter
    if not re.search(r"[A-Z]", password):
        return False, "Password must contain an uppercase letter."

    # Check lowercase letter
    if not re.search (r"[a-z]", password):
        return False, "Password must contain a lowercase letter."

    # Check numerical digit
    if not re.search(r"[0-9]", password):
        return False, "Password must contain a numerical digit."

    # Check allowed special character
    if not any (char in SPECIAL_CHARACTERS for char in password):
        return False, "Password must contain an allowed special character."

    # Password cannot match username
    if username.casefold() == password.casefold():
        return False, "Password cannot match the username."

    # Check common weak passwords
    if os.path.exists(weak_password_file):
        with open(weak_password_file, "r") as file:
            weak_passwords = {
                line.strip().casefold()
                for line in file
                if line.strip()
            }
        
        if password.casefold() in weak_passwords:
            return False, "Password is on the prohibited password list."
        
    return True, "Password meets all requirements."


# Argon2id configuration
ph = PasswordHasher(
    time_cost = 3,
    memory_cost = 65536,
    parallelism = 1,
    hash_len = 32,
    salt_len = 16
)

def add_user(username, password, password_file = "passwd.txt", weak_password_file = "common_passwords.txt"):
    
    # Validate username
    if not username or "\t" in username or "\n" in username:
        return False, "Invalid username."

    # Check if username already exists
    if os.path.exists(password_file):
        with open(password_file, "r") as file:
            for line in file:
                fields = line.rstrip("\n").split("\t", 1)

                if len(fields) == 2 and fields[0] == username:
                    return False, "Username already exists."

    # Enforce password policy
    valid, message = check_password_policy(
        username, password, weak_password_file
    )

    if not valid:
        return False, message

    # Generate a salted Argon2id password hash
    # PasswordHasher automatically generates a random salt.
    password_hash = ph.hash(password)

    # Store username and password hash
    with open(password_file, "a") as file:
        file.write(f"{username}\t{password_hash}\n")

    return True, "User successfully registered."

def verify_user(username, password, password_file = "passwd.txt"):

    # Check whether password file exists
    if not os.path.exists(password_file):
        return False

    # Search for the username
    with open(password_file, "r") as file:
        for line in file:
            fields = line.rstrip("\n").split("\t", 1)

            if len(fields) != 2:
                continue

            stored_username, stored_hash = fields

            if stored_username == username:
                try:
                    # Verify entered password against stored hash
                    return ph.verify(stored_hash, password)

                except (
                    VerifyMismatchError,
                    VerificationError,
                    InvalidHashError,
                    ValueError
                ):
                    return False

    # Username not found
    return False

