import pytest
from fastapi.testclient import TestClient

from api import app

client = TestClient(app)


def test_health_and_docs():
    assert client.get("/health").json() == {"status": "ok"}
    assert client.get("/docs").status_code == 200
    paths = client.get("/openapi.json").json()["paths"]
    assert {"/mask/text", "/mask/json"} <= paths.keys()


def test_text():
    result = client.post("/mask/text", json={"text": "a@example.com +1-202-555-0147"}).json()
    assert result["masked"] == "<EMAIL> <PHONE>"
    assert sum(result["counts"].values()) == 2


def test_text_names():
    result = client.post("/mask/text", json={"text": "John Smith lives in London.", "mask_names": True})
    assert result.json()["masked"] == "<NAME> lives in London."


@pytest.mark.parametrize("enabled", [True, False])
def test_nested_api(enabled):
    data = [{"name": "Sam Lee", "info": {"email": "a@example.com", "active": True}}]
    result = client.post("/mask/json", json={"data": data, "mask_names": enabled}).json()
    assert result["masked"][0]["name"] == ("<NAME>" if enabled else "Sam Lee")
    assert result["masked"][0]["info"] == {"email": "<EMAIL>", "active": True}
    assert result["counts"]["names"] == int(enabled)


@pytest.mark.parametrize("body", [{}, {"text": ""}, {"text": ["a@example.com"]},
                                  {"text": "a@example.com", "mask_names": "yes"}])
def test_private_validation_errors(body):
    response = client.post("/mask/text", json=body)
    assert response.status_code == 422
    assert "a@example.com" not in response.text
