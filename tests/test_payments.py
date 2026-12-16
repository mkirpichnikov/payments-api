import pytest

from authsdk import issue_token
from payments.app import create_app

SECRET = "test-secret"
ALL = "payments:write payments:refund payments:audit"


@pytest.fixture
def client():
    return create_app(SECRET).test_client()


def bearer(scopes=ALL, sub="svc-billing", tenant="acme", **kwargs):
    token = issue_token(SECRET, sub, scopes=scopes, tenant=tenant, **kwargs)
    return {"Authorization": "Bearer " + token}


def test_health_needs_no_token(client):
    assert client.get("/health").status_code == 200


def test_bad_tokens_are_401(client):
    assert client.post("/payments", json={"amount": 100}).status_code == 401
    assert client.post("/payments", json={"amount": 100}, headers=bearer(ttl=-1)).status_code == 401


def test_payment_needs_write_scope(client):
    response = client.post("/payments", json={"amount": 100}, headers=bearer(scopes="payments:audit"))
    assert response.status_code == 403


def test_payment_then_refund(client):
    created = client.post("/payments", json={"amount": 2500}, headers=bearer())
    assert created.status_code == 201
    refunded = client.post("/payments/1/refund", headers=bearer())
    assert refunded.get_json()["status"] == "refunded"
    assert client.post("/payments/1/refund", headers=bearer()).status_code == 409


def test_large_refund_needs_extra_scope(client):
    client.post("/payments", json={"amount": 50_000}, headers=bearer())
    assert client.post("/payments/1/refund", headers=bearer()).status_code == 403
    allowed = bearer(scopes=ALL + " payments:refund:large")
    assert client.post("/payments/1/refund", headers=allowed).status_code == 200


def test_audit_trail_records_actor_and_scopes(client):
    client.post("/payments", json={"amount": 2500}, headers=bearer())
    client.post("/payments/1/refund", headers=bearer())
    records = client.get("/audit", headers=bearer()).get_json()["records"]
    assert [record["action"] for record in records] == ["payment", "refund"]
    assert records[0]["actor"] == "svc-billing"
    assert records[0]["tenant"] == "acme"
    assert records[0]["scopes"] == ALL
