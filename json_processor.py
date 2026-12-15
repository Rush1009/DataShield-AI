import json

from masker import mask_credit_cards, mask_emails, mask_pan, mask_aadhaar, mask_phones

MASKERS = {
    "credit_cards": mask_credit_cards,
    "emails": mask_emails,
    "pan": mask_pan,
    "aadhaar": mask_aadhaar,
    "phones": mask_phones,
}
NAME_FIELDS = {"name", "customername", "fullname", "firstname", "lastname", "employeename"}


def mask_json(data, mask_names=False):
    """Return a new JSON-compatible value and counts across all levels."""
    counts = dict.fromkeys(MASKERS, 0)
    counts["names"] = 0

    def visit(value, key=""):
        if isinstance(value, dict):
            return {k: visit(v, k) for k, v in value.items()}
        if isinstance(value, list):
            return [visit(item, key) for item in value]

        # Keep booleans, nulls and ordinary numbers in their original types.
        if not isinstance(value, str) and type(value) is not int:
            return value

        field = key.lower().replace("_", "").replace(" ", "").replace("-", "")
        if mask_names and field in NAME_FIELDS and isinstance(value, str) and value.strip():
            counts["names"] += 1
            return "<NAME>"

        original = str(value)
        text = original
        for category, masker in MASKERS.items():
            text, count = masker(text)
            counts[category] += count
        return value if text == original else text

    return visit(data), counts


def _unique_object(pairs):
    result = dict(pairs)
    if len(result) != len(pairs):
        raise ValueError("Duplicate JSON keys")
    return result


def mask_json_bytes(raw, mask_names=False):
    """Build one JSON document for both the preview and download."""
    data = json.loads(raw.decode("utf-8-sig"), object_pairs_hook=_unique_object)
    masked, counts = mask_json(data, mask_names=mask_names)
    document = json.dumps(masked, ensure_ascii=False, indent=2, allow_nan=False)
    return document.encode("utf-8"), counts
