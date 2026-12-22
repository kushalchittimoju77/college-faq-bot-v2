"""Run once to create the admin password: python set_password.py"""
import hashlib
import hmac
import os
from getpass import getpass
from pathlib import Path

PASSWORD_PATH = Path(__file__).parent / "data" / "admin_password.txt"


def _scramble(password, salt):
    return hashlib.scrypt(password.encode(), salt=salt, n=2**14, r=8, p=1).hex()


def save_password(password):
    """Save a scrambled copy. The real password is never written anywhere."""
    salt = os.urandom(16)
    PASSWORD_PATH.write_text(salt.hex() + ":" + _scramble(password, salt))


def is_correct(password):
    salt, saved = PASSWORD_PATH.read_text().strip().split(":")
    return hmac.compare_digest(_scramble(password, bytes.fromhex(salt)), saved)


if __name__ == "__main__":
    print("The letters stay invisible while you type. That is normal.")
    first = getpass("New admin password (at least 8 characters): ")
    if len(first) < 8:
        print("Too short. Nothing was saved. Run this again.")
    elif first != getpass("Type it again: "):
        print("The two passwords are different. Nothing was saved. Run this again.")
    else:
        save_password(first)
        print("Admin password saved.")
