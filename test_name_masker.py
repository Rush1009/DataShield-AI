import re


from name_masker import mask_names


def test_masks_a_name():
    masked, count = mask_names("My name is John Smith.")
    assert "John Smith" not in masked and count == 1


def test_masks_complete_author_name():
    text = "Author: Guido van Rossum <<EMAIL>>,"
    masked, count = mask_names(text)

    assert masked == "Author: <NAME> <<EMAIL>>,"
    assert count == 1

def test_preserves_email_labels():
    text = (
        "Customer Information Report \n \n"
        "Customer Name: John Smith \n"
        "Email: <EMAIL> \n"
        "Phone: <PHONE> \n \n"
        "Customer Name: Alice Johnson \n"
        "Email: <EMAIL> \n"
        "Phone: <PHONE> \n \n"
        "Department: Data Engineering \n"
        "Date: 14-12-2026 \n"
        "PIN Code: 411001"
    )

    masked, count = mask_names(text)

    assert masked.count("Email: <EMAIL>") == 2
    assert masked.count("Customer Name: <NAME>") == 2
    assert count == 2


def test_preserves_customer_name_labels():
    text = (
        "Customer Information Report\r\n\r\n"
        "Customer Name: John Smith\r\n"
        "Email: <EMAIL>\r\n"
        "Phone: <PHONE>\r\n"
        "PAN: <PAN>\r\n"
        "Aadhaar: <AADHAAR>\r\n\r\n"
        "Customer Name: Alice Johnson\r\n"
        "Email: <EMAIL>\r\n"
        "Phone: <PHONE>\r\n"
        "PAN: <PAN>\r\n"
        "Aadhaar: <AADHAAR>\r\n\r\n"
        "Department: Data Engineering\r\n"
        "Date: 15-12-2026\r\n"
        "PIN Code: 411001"
    )

    masked, count = mask_names(text)

    assert masked.count("Customer Name: <NAME>") == 2
    assert masked.count("Email: <EMAIL>") == 2
    assert count == 2

def test_preserves_credit_card_labels():
    text = (
        "Customer Name: John Smith\r\n"
        "Credit Card: <CREDIT_CARD>\r\n"
        "Invalid Reference: 4111111111111112"
    )

    masked, count = mask_names(text)

    assert "Customer Name: <NAME>" in masked
    assert "Credit Card: <CREDIT_CARD>" in masked
    assert "Invalid Reference: 4111111111111112" in masked
    assert count == 1