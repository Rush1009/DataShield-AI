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