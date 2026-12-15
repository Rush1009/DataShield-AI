from io import BytesIO

import pandas as pd

from excel_processor import mask_excel


def test_masks_excel_emails():
    df = pd.DataFrame({
        "Email": ["john@example.com", "alice@example.com"]
    })

    file = BytesIO()

    with pd.ExcelWriter(file, engine="openpyxl") as writer:
        df.to_excel(writer, sheet_name="Customers", index=False)

    file.seek(0)

    output, counts = mask_excel(file)

    result = pd.read_excel(output, sheet_name="Customers")

    assert result["Email"].tolist() == ["<EMAIL>", "<EMAIL>"]
    assert counts["emails"] == 2


def test_preserves_multiple_sheets():
    file = BytesIO()

    with pd.ExcelWriter(file, engine="openpyxl") as writer:
        pd.DataFrame({
            "Email": ["john@example.com"]
        }).to_excel(writer, sheet_name="Customers", index=False)

        pd.DataFrame({
            "Department": ["Engineering"]
        }).to_excel(writer, sheet_name="Employees", index=False)

    file.seek(0)

    output, counts = mask_excel(file)

    sheets = pd.read_excel(output, sheet_name=None)

    assert list(sheets.keys()) == ["Customers", "Employees"]
    assert sheets["Employees"]["Department"][0] == "Engineering"
    assert counts["emails"] == 1