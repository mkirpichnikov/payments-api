"""Refund rules and audit records.

Owned by the settlement team. The audit record format is read by the nightly
finance export; see docs/audit-format.md before changing anything here.
"""
import hashlib
import json

from authsdk import has_scope

LARGE_REFUND_THRESHOLD = 10_000


def claims_fingerprint(claims):
    return hashlib.sha256(json.dumps(claims, sort_keys=True).encode()).hexdigest()


def can_refund(claims, payment):
    if not has_scope(claims, "payments:refund"):
        return False
    if payment["amount"] > LARGE_REFUND_THRESHOLD:
        return has_scope(claims, "payments:refund:large")
    return True


def build_audit_record(claims, action, payment):
    return {
        "format": 1,
        "action": action,
        "payment_id": payment["id"],
        "amount": payment["amount"],
        "currency": payment["currency"],
        "actor": claims["sub"],
        "tenant": claims["tenant"],
        "scopes": claims["scopes"],
        "token_exp": claims["exp"],
        "fingerprint": claims_fingerprint(claims),
    }
