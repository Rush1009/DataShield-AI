from name_masker import mask_names


def test_masks_a_name():
    masked, count = mask_names("My name is John Smith.")
    assert "John Smith" not in masked and count == 1