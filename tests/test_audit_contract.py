"""Pins audit record format 1. See docs/audit-format.md."""
from authsdk import issue_token, verify_token
from payments.legacy.settlement import build_audit_record

FIXED_NOW = 1_700_000_000


def test_audit_record_format_1():
    token = issue_token(
        "contract-secret",
        "svc-billing",
        scopes="payments:write payments:refund",
        tenant="acme",
        ttl=600,
        now=FIXED_NOW,
    )
    claims = verify_token("contract-secret", token, now=FIXED_NOW + 1)
    record = build_audit_record(claims, "refund", {"id": 7, "amount": 2500, "currency": "AUD"})
    assert record == {
        "format": 1,
        "action": "refund",
        "payment_id": 7,
        "amount": 2500,
        "currency": "AUD",
        "actor": "svc-billing",
        "tenant": "acme",
        "scopes": "payments:write payments:refund",
        "token_exp": 1_700_000_600,
        "fingerprint": "49d8f08e4dd5ebc4ca635955c0d3d4f41a0cd36910cc60bbac879aae43c1747d",
    }
