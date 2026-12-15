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

PAN = re.compile(
    r"\b[A-Z]{5}[0-9]{4}[A-Z]\b",
    re.IGNORECASE | re.ASCII
)

def mask_pan(text):
    """Mask PAN numbers and return the replacement count."""
    return PAN.subn("<PAN>", text)

AADHAAR = re.compile(r"\b[2-9][0-9]{3}[\s-]?[0-9]{4}[\s-]?[0-9]{4}\b")


def mask_aadhaar(text):
    """Mask Aadhaar numbers and return the replacement count."""
    return AADHAAR.subn("<AADHAAR>", text)

def is_valid_luhn(number):
    digits = [int(d) for d in number]
    total = 0

    for index, digit in enumerate(reversed(digits)):
        if index % 2 == 1:
            digit *= 2
            if digit > 9:
                digit -= 9

        total += digit

    return total % 10 == 0

CREDIT_CARD = re.compile(
    r"(?<!\d)(?:[0-9][ -]?){12,18}[0-9](?!\d)"
)


def mask_credit_cards(text):
    count = 0

    def replace_card(match):
        nonlocal count

        number = re.sub(r"[ -]", "", match.group())

        if is_valid_luhn(number):
            count += 1
            return "<CREDIT_CARD>"

        return match.group()

    masked = CREDIT_CARD.sub(replace_card, text)

    return masked, count