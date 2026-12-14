import re

EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")


def mask_emails(text):
    """Return the masked text and the number of emails replaced."""
    return EMAIL.subn("<EMAIL>", text)