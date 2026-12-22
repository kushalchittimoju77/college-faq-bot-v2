"""Spots messages that look like they contain private details."""
import re

# 10 or more digits in a row (spaces and dashes allowed): Aadhaar, phone, bank numbers
LONG_NUMBER = re.compile(r"(?<!\d)\d(?:[\s-]?\d){9,}(?!\d)")
# "password is abc", "otp: 1234"
SECRET = re.compile(r"\b(?:password|passcode|otp|pin)\b\s*(?:is\b|[:=])\s*\S+", re.IGNORECASE)


def has_private_details(text):
    return bool(LONG_NUMBER.search(text) or SECRET.search(text))
