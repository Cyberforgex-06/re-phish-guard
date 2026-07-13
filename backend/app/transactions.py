"""
In-memory transaction store.

Demo-grade persistence only — swap for a real DB (Postgres) in production.
The core security idea modeled here: the backend is the single source of
truth for "what property, what amount, which verified agent" — the
frontend/buyer never gets to specify or override those values once a
transaction is created. This is what prevents the classic real-estate
scam pattern where a buyer is sent a link with a swapped payment
destination.
"""
import uuid
from datetime import datetime, timezone

TRANSACTIONS: dict[str, dict] = {}


def create_transaction(property_data: dict, buyer: dict) -> dict:
    tx_id = f"txn_{uuid.uuid4().hex[:12]}"
    tx = {
        "id": tx_id,
        "property_id": property_data["id"],
        "property_title": property_data["title"],
        "amount_ngn": property_data["price_ngn"],
        "agent_name": property_data["agent"]["name"],
        "buyer_name": buyer["name"],
        "buyer_email": buyer["email"],
        "buyer_phone": buyer["phone"],
        "status": "pending_kyc",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "kyc": None,
        "payment_link": None,
        "flw_tx_ref": None,
    }
    TRANSACTIONS[tx_id] = tx
    return tx


def get_transaction(tx_id: str) -> dict | None:
    return TRANSACTIONS.get(tx_id)


def update_transaction(tx_id: str, **fields) -> dict | None:
    tx = TRANSACTIONS.get(tx_id)
    if not tx:
        return None
    tx.update(fields)
    return tx
