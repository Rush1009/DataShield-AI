from masker import mask_emails, mask_phones, mask_pan, mask_aadhaar

def test_masks_email_and_keeps_full_stop():
    assert mask_emails("Write to a.b@example.com.") == ("Write to <EMAIL>.", 1)


def test_leaves_other_text_alone():
    assert mask_emails("Meet @ 5 pm") == ("Meet @ 5 pm", 0)


def test_masks_indian_and_us_phones():
    text = "Call +91 90000 00000 or (202) 555-0143."
    assert mask_phones(text) == ("Call <PHONE> or <PHONE>.", 2)


def test_keeps_dates_and_pin_codes():
    text = "Created 05-Jul-2001, PIN 411001"
    assert mask_phones(text) == (text, 0)

def test_masks_us_phone_with_country_code():
    text = "Phone: +1-202-555-0147"

    masked, count = mask_phones(text)

    assert masked == "Phone: <PHONE>"
    assert count == 1

def test_masks_pan_number():
    from masker import mask_pan

    text = "Customer PAN: ABCDE1234F"

    masked, count = mask_pan(text)

    assert masked == "Customer PAN: <PAN>"
    assert count == 1

def test_masks_aadhaar_number():
    masked, count = mask_aadhaar("Aadhaar: 2345 6789 0123 and 2345-6789-0123")
    assert masked == "Aadhaar: <AADHAAR> and <AADHAAR>"
    assert count == 2

def test_masks_lowercase_pan():
    text = "PAN: abcde1234f"
    assert mask_pan(text) == ("PAN: <PAN>", 1)


def test_ignores_invalid_pan():
    text = "Reference: ABCDE12345F"
    assert mask_pan(text) == (text, 0)


def test_preserves_non_aadhaar_numbers():
    text = "PIN: 411001, Date: 14-12-2026"
    assert mask_aadhaar(text) == (text, 0)

