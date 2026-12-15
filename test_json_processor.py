import json

import pytest

from json_processor import mask_json, mask_json_bytes


def test_nested_customer():
    data = {"customer": {"contact": {"email": "alex@example.com"}}}
    result, counts = mask_json(data)
    assert result == {"customer": {"contact": {"email": "<EMAIL>"}}}
    assert counts["emails"] == 1
    assert data["customer"]["contact"]["email"] == "alex@example.com"


def test_root_list_and_multiple_matches():
    data = [{"phones": ["+1-202-555-0147", 9876543210]}, "a@example.com b@example.com"]
    result, counts = mask_json(data)
    assert result == [{"phones": ["<PHONE>", "<PHONE>"]}, "<EMAIL> <EMAIL>"]
    assert counts["phones"] == counts["emails"] == 2


def test_optional_names():
    data = {"fullName": "Alex Smith", "customer_name": ["Sam Lee", "", None]}
    assert mask_json(data)[0] == data
    result, counts = mask_json(data, mask_names=True)
    assert result == {"fullName": "<NAME>", "customer_name": ["<NAME>", "", None]}
    assert counts["names"] == 2


def test_preserves_types():
    data = ["001", 42, 1.5, True, None, [], {}]
    result, counts = mask_json(data)
    assert result == data
    assert list(map(type, result)) == list(map(type, data))
    assert sum(counts.values()) == 0


def test_identifiers():
    result, counts = mask_json(["ABCDE1234F", "2345 6789 0123", "4111 1111 1111 1111"])
    assert result == ["<PAN>", "<AADHAAR>", "<CREDIT_CARD>"]
    assert sum(counts.values()) == 3


def test_json_download():
    raw = '{"items":[{"full_name":"Alex Smith","city":"Montréal","email":"a@example.com"}]}'
    output, counts = mask_json_bytes(raw.encode("utf-8-sig"), mask_names=True)
    assert json.loads(output) == {
        "items": [{"full_name": "<NAME>", "city": "Montréal", "email": "<EMAIL>"}]
    }
    assert counts["names"] == counts["emails"] == 1


@pytest.mark.parametrize("raw", [b"", b'{"id":1,"id":2}', b"[NaN]", b"{", bytes([255])])
def test_rejects_invalid_upload(raw):
    with pytest.raises(ValueError):
        mask_json_bytes(raw)
