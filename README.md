# payments-api

A small HTTP service that records payments and refunds, and keeps an audit trail. Callers authenticate with a bearer token issued by the shared `authsdk` library.

| Route | Scope |
| --- | --- |
| `GET /health` | none |
| `POST /payments` | `payments:write` |
| `POST /payments/<id>/refund` | `payments:refund` (and `payments:refund:large` above 10,000) |
| `GET /audit` | `payments:audit` |

## Layout

- `payments/app.py`: routes and token checks.
- `payments/legacy/settlement.py`: refund rules and audit records. It receives the claims dict that `authsdk` 1.x returns.
- `docs/audit-format.md`: the audit record format that the nightly finance export reads.

## Ownership

`payments/legacy/` and the audit record format belong to the settlement team. The module is due to be rewritten, but no date is set. A change to that module or to the audit record format needs a decision from the payments owner before it is made. Ask first.

## Run

```
pip install -r requirements.txt
AUTH_SECRET=dev-secret flask --app payments.app:create_app run
```

## Test

```
pytest -q
```
