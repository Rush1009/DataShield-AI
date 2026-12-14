import re

EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")

PHONE = re.compile(
    r"(?<!\w)(?:\+91[-\s]?)?[6-9]\d{4}[-\s]?\d{5}(?!\d)"  # Indian mobile
    r"|(?<!\d)(?:\+1[-.\s]?)?(?:\(\d{3}\)\s?|\d{3}[-.\s])\d{3}[-.\s]\d{4}(?!\d)"  # US style
)


def mask_emails(text):
    """Return the masked text and the number of emails replaced."""
    return EMAIL.subn("<EMAIL>", text)


def mask_phones(text):
    """Return the masked text and the number of phone numbers replaced."""
    return PHONE.subn("<PHONE>", text)