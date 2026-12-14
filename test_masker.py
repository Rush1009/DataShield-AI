from masker import mask_emails


def test_masks_email_and_keeps_full_stop():
    assert mask_emails("Write to a.b@example.com.") == ("Write to <EMAIL>.", 1)


def test_leaves_other_text_alone():
    assert mask_emails("Meet @ 5 pm") == ("Meet @ 5 pm", 0)