from io import BytesIO
from pathlib import Path

import pandas as pd
import pytest
from fastapi.testclient import TestClient

from api import app

client = TestClient(app)


def upload(name, content, names=False):
    return client.post("/mask/file", files={"file": (name, content)},
                       data={"mask_names": str(names).lower()})


def test_text_attachment():
    r = upload("private.TXT", b"Contact alex@example.com")
    assert r.text == "Contact <EMAIL>"
    assert r.headers["content-disposition"] == 'attachment; filename="masked.txt"'
    assert r.headers["x-masked-count"] == "1"
    assert r.headers["cache-control"] == "no-store"


@pytest.mark.parametrize("enabled", [True, False])
def test_json_names(enabled):
    r = upload("a.json", b'[{"name":"Sam Lee","email":"a@example.org"}]', enabled)
    assert r.json() == [{"name": "<NAME>" if enabled else "Sam Lee", "email": "<EMAIL>"}]


def test_csv_ids():
    r = upload("a.csv", b"ID,Name,Email\n001,Alex Smith,a@example.org", True)
    assert r.text.splitlines() == ["ID,Name,Email", "001,<NAME>,<EMAIL>"]


def test_excel_sheets():
    buf = BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as writer:
        for sheet in ("Customers", "Employees"):
            pd.DataFrame({"Email": ["a@example.org"]}).to_excel(writer, sheet_name=sheet, index=False)
    r = upload("data.xlsx", buf.getvalue())
    sheets = pd.read_excel(BytesIO(r.content), sheet_name=None)
    assert list(sheets) == ["Customers", "Employees"]
    assert all(df.iloc[0, 0] == "<EMAIL>" for df in sheets.values())
    assert r.headers["x-masked-count"] == "2"


def test_pdf_returns_text():
    r = upload("sample.pdf", Path(__file__).with_name("sample.pdf").read_bytes())
    assert r.text == "Dummy PDF file"
    assert "masked.txt" in r.headers["content-disposition"]


@pytest.mark.parametrize("extension", ["txt", "json", "csv", "pdf", "xlsx"])
def test_bad_input(extension):
    r = upload("private." + extension, b"secret@example.org\x00\xff")
    assert r.status_code == 422
    assert "secret" not in r.text


def test_limits(monkeypatch):
    assert upload("a.exe", b"abc").status_code == 415
    assert upload("a.txt", b"").status_code == 422
    monkeypatch.setattr("file_api.MAX_BYTES", 2)
    assert upload("a.txt", b"abc").status_code == 413


def test_swagger_upload():
    route = client.get("/openapi.json").json()["paths"]["/mask/file"]["post"]
    assert "multipart/form-data" in route["requestBody"]["content"]
