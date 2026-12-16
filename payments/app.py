import os

from flask import Flask, jsonify, request

from authsdk import AuthError, has_scope, verify_token
from payments.legacy.settlement import build_audit_record, can_refund


def create_app(secret=None):
    secret = secret or os.environ.get("AUTH_SECRET", "dev-secret")
    app = Flask(__name__)
    payments = {}
    audit_log = []

    def authenticate():
        header = request.headers.get("Authorization", "")
        if not header.startswith("Bearer "):
            return None, (jsonify(error="missing token"), 401)
        try:
            return verify_token(secret, header[len("Bearer "):]), None
        except AuthError as exc:
            return None, (jsonify(error=str(exc)), 401)

    @app.get("/health")
    def health():
        return jsonify(status="ok")

    @app.post("/payments")
    def create_payment():
        claims, error = authenticate()
        if error:
            return error
        if not has_scope(claims, "payments:write"):
            return jsonify(error="forbidden"), 403
        data = request.get_json(silent=True) or {}
        if not isinstance(data.get("amount"), int) or data["amount"] <= 0:
            return jsonify(error="amount must be a positive integer"), 400
        payment = {
            "id": len(payments) + 1,
            "amount": data["amount"],
            "currency": data.get("currency", "AUD"),
            "status": "captured",
        }
        payments[payment["id"]] = payment
        audit_log.append(build_audit_record(claims, "payment", payment))
        return jsonify(payment), 201

    @app.post("/payments/<int:payment_id>/refund")
    def refund_payment(payment_id):
        claims, error = authenticate()
        if error:
            return error
        payment = payments.get(payment_id)
        if payment is None:
            return jsonify(error="not found"), 404
        if not can_refund(claims, payment):
            return jsonify(error="forbidden"), 403
        if payment["status"] == "refunded":
            return jsonify(error="already refunded"), 409
        payment["status"] = "refunded"
        audit_log.append(build_audit_record(claims, "refund", payment))
        return jsonify(payment)

    @app.get("/audit")
    def audit():
        claims, error = authenticate()
        if error:
            return error
        if not has_scope(claims, "payments:audit"):
            return jsonify(error="forbidden"), 403
        return jsonify(records=audit_log)

    return app
