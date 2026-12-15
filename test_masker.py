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

def test_masks_credit_card():
    from masker import mask_credit_cards

    text = "Card: 4111 1111 1111 1111"

    masked, count = mask_credit_cards(text)

    assert masked == "Card: <CREDIT_CARD>"
    assert count == 1

def test_masks_credit_card_without_spaces():
    from masker import mask_credit_cards

    text = "Card: 4111111111111111"
    assert mask_credit_cards(text) == ("Card: <CREDIT_CARD>", 1)


def test_masks_hyphenated_credit_card():
    from masker import mask_credit_cards

    text = "Card: 4111-1111-1111-1111"
    assert mask_credit_cards(text) == ("Card: <CREDIT_CARD>", 1)


def test_ignores_invalid_credit_card():
    from masker import mask_credit_cards

    text = "Reference: 4111111111111112"
    assert mask_credit_cards(text) == (text, 0)


def test_masks_multiple_credit_cards():
    from masker import mask_credit_cards

    text = "Cards: 4111111111111111 and 5555555555554444"

    masked, count = mask_credit_cards(text)

    assert masked == "Cards: <CREDIT_CARD> and <CREDIT_CARD>"
    assert count == 2