# Audit record format 1

Every payment and refund appends one record. The nightly finance export reads these records and matches them field by field.

| Field | Type | Source |
| --- | --- | --- |
| `format` | int | Always `1` |
| `action` | string | `payment` or `refund` |
| `payment_id` | int | Payment id |
| `amount` | int | Minor units |
| `currency` | string | ISO code |
| `actor` | string | Token claim `sub` |
| `tenant` | string or null | Token claim `tenant` |
| `scopes` | string | Token claim `scopes`, one space-separated string, in the order the token carried them |
| `token_exp` | int | Token claim `exp` |
| `fingerprint` | string | SHA-256 hex of the claims dict as returned by `authsdk` 1.x, serialised as JSON with sorted keys |

`tests/test_audit_contract.py` pins this format. A change to any field, including how `scopes` is ordered or how `fingerprint` is computed, changes what the finance export receives and needs sign-off from the payments owner.
