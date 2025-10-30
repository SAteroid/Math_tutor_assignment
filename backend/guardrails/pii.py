import re
from typing import Tuple

PHONE_REGEX = re.compile(r"\b(\+?\d{1,3}[\s-]?)?\d{3}[\s-]?\d{3,4}[\s-]?\d{4}\b")
EMAIL_REGEX = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")

def redact_pii(text: str) -> Tuple[str, bool]:
    """
    Replace phone numbers / emails with placeholders.
    Return (redacted_text, pii_found)
    """
    pii_found = False
    new_text = text

    if PHONE_REGEX.search(new_text):
        pii_found = True
        new_text = PHONE_REGEX.sub("<REDACTED_PHONE>", new_text)

    if EMAIL_REGEX.search(new_text):
        pii_found = True
        new_text = EMAIL_REGEX.sub("<REDACTED_EMAIL>", new_text)

    return new_text, pii_found
