import unittest
import tempfile
import os

from password_file import add_user, verify_user

class TestPasswordFile(unittest.TestCase):
    
    def setUp(self):
        # Create temporary directory for testing
        self.temp_dir = tempfile.TemporaryDirectory()

        self.password_file = os.path.join(
            self.temp_dir.name, "passwd.txt"
        )

        self.weak_file = os.path.join(
            self.temp_dir.name, "common_passwords.txt"
        )

        with open(self.weak_file, "w") as file:
            file.write("password123\n")
            file.write("admin123\n")

    def tearDown(self):
        self.temp_dir.cleanup()

    # Account creation tests

    def test_add_valid_user(self):
        result, message = add_user(
            "SashaKim", "Hello123!",
            self.password_file, self.weak_file
        )

        self.assertTrue(result)

    def test_reject_short_password(self):
        result, message = add_user(
            "User1", "Hi1!",
            self.password_file, self.weak_file
        )

        self.assertFalse(result)

    def test_reject_long_password(self):
        result, message = add_user(
            "User1", "Hello123456789!",
            self.password_file, self.weak_file
        )

        self.assertFalse(result)

    def test_reject_missing_uppercase(self):
        result, message = add_user(
            "User1", "hello123!",
            self.password_file, self.weak_file
        )

        self.assertFalse(result)

    def test_reject_missing_lowercase(self):
        result, message = add_user(
            "User1", "HELLO123!",
            self.password_file, self.weak_file
        )

        self.assertFalse(result)

    def test_reject_missing_digit(self):
        result, message = add_user(
            "User1", "HelloWorld!",
            self.password_file, self.weak_file
        )

        self.assertFalse(result)

    def test_reject_missing_special_character(self):
        result, message = add_user(
            "User1", "Hello1234",
            self.password_file, self.weak_file
        )

        self.assertFalse(result)

    def test_reject_weak_password(self):
        result, message = add_user(
            "User1", "password123",
            self.password_file, self.weak_file
        )

        self.assertFalse(result)

    def test_reject_password_matching_username(self):
        result, message = add_user(
            "SashaKim", "SashaKim",
            self.password_file, self.weak_file
        )

        self.assertFalse(result)

    def test_reject_duplicate_username(self):
        add_user(
            "SashaKim", "Hello123!",
            self.password_file, self.weak_file
        )

        result, message = add_user(
            "SashaKim", "Different123!",
            self.password_file, self.weak_file
        )

        self.assertFalse(result)

    # Password storage tests

    def test_password_is_not_stored_as_plaintext(self):
        add_user(
            "SashaKim", "Hello123!",
            self.password_file, self.weak_file
        )

        with open(self.password_file, "r") as file:
            contents = file.read()

        self.assertNotIn("Hello123!", contents)
        self.assertIn("$argon2id$", contents)

    def test_different_salts_for_same_password(self):
        add_user(
            "User1", "Hello123!",
            self.password_file, self.weak_file
        )

        add_user(
            "User2", "Hello123!",
            self.password_file, self.weak_file
        )

        with open(self.password_file, "r") as file:
            records = file.readlines()

        hash1 = records[0].strip().split("\t", 1)[1]
        hash2 = records[1].strip().split("\t", 1)[1]

        self.assertNotEqual(hash1, hash2)

    # Login tests

    def test_login_with_correct_password(self):
        add_user(
            "SashaKim", "Hello123!",
            self.password_file, self.weak_file
        )

        self.assertTrue(
            verify_user("SashaKim", "Hello123!", self.password_file)
        )

    def test_login_with_incorrect_password(self):
        add_user(
            "SashaKim", "Hello123!",
            self.password_file, self.weak_file
        )

        self.assertFalse(
            verify_user("SashaKim", "Wrong123!", self.password_file)
        )

    def test_login_with_unknown_username(self):
        self.assertFalse(
            verify_user("UnknownUser", "Hello123!", self.password_file)
        )

    def test_login_with_missing_password_file(self):
        missing_file = os.path.join(
            self.temp_dir.name, "missing.txt"
        )

        self.assertFalse(
            verify_user("SashaKim", "Hello123!", missing_file)
        )


if __name__ == "__main__":
    unittest.main()