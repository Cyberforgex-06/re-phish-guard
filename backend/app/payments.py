"""
Flutterwave integration (test/sandbox mode by default).

Get free test API keys: https://dashboard.flutterwave.com/ -> Settings -> API Keys
(use the "Test" keys, not "Live", while developing)

Docs: https://developer.flutterwave.com/docs/collecting-payments/standard
"""
import hashlib
import hmac

import httpx

from .config import get_settings

PAYMENTS_ENDPOINT = "/payments"


async def create_payment_link(transaction: dict) -> dict:
    """
    Creates a Flutterwave-hosted payment page and returns its redirect URL.

    Critically: amount and recipient context come from OUR transaction
    record (server-side), never from anything the client could tamper
    with in the request. This is what makes the redirect trustworthy.
    """
    settings = get_settings()

    if not settings.FLW_SECRET_KEY:
        # Demo/dry-run mode — no real Flutterwave account configured yet.
        return {
            "status": "unconfigured",
            "payment_link": f"https://demo.flutterwave.invalid/pay/{transaction['id']}",
        }

    payload = {
        "tx_ref": transaction["id"],
        "amount": transaction["amount_ngn"],
        "currency": "NGN",
        "redirect_url": settings.PAYMENT_REDIRECT_URL,
        "customer": {
            "email": transaction["buyer_email"],
            "name": transaction["buyer_name"],
            "phonenumber": transaction["buyer_phone"],
        },
        "customizations": {
            "title": "Property Purchase",
            "description": transaction["property_title"],
        },
    }

    headers = {
        "Authorization": f"Bearer {settings.FLW_SECRET_KEY}",
        "Content-Type": "application/json",
    }

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            response = await client.post(
                f"{settings.FLW_BASE_URL}{PAYMENTS_ENDPOINT}", json=payload, headers=headers
            )
            response.raise_for_status()
            data = response.json()
        return {
            "status": "ok",
            "payment_link": data["data"]["link"],
        }
    except (httpx.HTTPError, KeyError) as e:
        return {"status": "error", "payment_link": None, "message": str(e)}


def verify_webhook_signature(received_signature: str) -> bool:
    """
    Flutterwave sends a 'verif-hash' header that should match the hash
    you configured in your dashboard webhook settings. Compare using a
    constant-time comparison to avoid timing attacks.
    """
    settings = get_settings()
    expected = settings.FLW_SECRET_KEY  # in real setup, use your configured webhook secret hash
    if not expected or not received_signature:
        return False
    return hmac.compare_digest(received_signature, expected)
