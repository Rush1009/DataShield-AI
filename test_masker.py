from masker import mask_emails, mask_phones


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