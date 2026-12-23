import re

EMAIL_PATTERN = r"[^@\s]+@[^@\s]+\.[^@\s]+"


def is_valid_email(email: str) -> bool:
    return re.fullmatch(EMAIL_PATTERN, email) is not None