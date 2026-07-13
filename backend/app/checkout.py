"""
Checkout flow: start -> verify KYC -> initiate payment (redirect) -> webhook confirms.

The redirect to Flutterwave only happens AFTER KYC is marked verified, and
the amount/recipient are always pulled from the server-side transaction
record — never from client input at payment time. This models the
"real" version of a safe redirect, as opposed to a scam link that swaps
the destination account silently.
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr

from . import payments, transactions
from .properties import PROPERTIES

router = APIRouter(prefix="/api/checkout", tags=["checkout"])


class StartCheckoutRequest(BaseModel):
    property_id: str
    buyer_name: str
    buyer_email: EmailStr
    buyer_phone: str


class VerifyKycRequest(BaseModel):
    transaction_id: str
    id_type: str       # e.g. "NIN", "passport", "drivers_license"
    id_number: str


class InitiatePaymentRequest(BaseModel):
    transaction_id: str


def _find_property(property_id: str) -> dict:
    for p in PROPERTIES:
        if p["id"] == property_id:
            return p
    raise HTTPException(status_code=404, detail="Property not found")


@router.post("/start")
def start_checkout(payload: StartCheckoutRequest):
    prop = _find_property(payload.property_id)
    tx = transactions.create_transaction(
        prop,
        {"name": payload.buyer_name, "email": payload.buyer_email, "phone": payload.buyer_phone},
    )
    return tx


@router.post("/verify-kyc")
def verify_kyc(payload: VerifyKycRequest):
    tx = transactions.get_transaction(payload.transaction_id)
    if not tx:
        raise HTTPException(status_code=404, detail="Transaction not found")

    if not payload.id_number or len(payload.id_number.strip()) < 5:
        raise HTTPException(status_code=400, detail="ID number looks invalid")

    # Mock KYC check — in production this would call an identity
    # verification provider (e.g. Smile Identity, Youverify, Prembly)
    tx = transactions.update_transaction(
        tx["id"],
        status="kyc_verified",
        kyc={"id_type": payload.id_type, "verified": True},
    )
    return tx


@router.post("/initiate-payment")
async def initiate_payment(payload: InitiatePaymentRequest):
    tx = transactions.get_transaction(payload.transaction_id)
    if not tx:
        raise HTTPException(status_code=404, detail="Transaction not found")
    if tx["status"] != "kyc_verified":
        raise HTTPException(status_code=400, detail="KYC must be verified before payment")

    result = await payments.create_payment_link(tx)

    if result["status"] == "error":
        raise HTTPException(status_code=502, detail=f"Payment provider error: {result.get('message')}")

    tx = transactions.update_transaction(
        tx["id"],
        status="awaiting_payment",
        payment_link=result["payment_link"],
    )
    return {**tx, "payment_provider_status": result["status"]}


@router.get("/{transaction_id}")
def get_transaction_status(transaction_id: str):
    tx = transactions.get_transaction(transaction_id)
    if not tx:
        raise HTTPException(status_code=404, detail="Transaction not found")
    return tx


@router.post("/webhook")
async def flutterwave_webhook(payload: dict):
    """
    Flutterwave calls this after a payment completes. Always re-verify
    the transaction server-side via Flutterwave's own verify-by-reference
    endpoint in production — never trust the webhook body alone.
    """
    tx_ref = payload.get("data", {}).get("tx_ref")
    status = payload.get("data", {}).get("status")

    if not tx_ref:
        raise HTTPException(status_code=400, detail="Missing tx_ref")

    tx = transactions.get_transaction(tx_ref)
    if not tx:
        raise HTTPException(status_code=404, detail="Unknown transaction")

    if status == "successful":
        transactions.update_transaction(tx_ref, status="paid")
    else:
        transactions.update_transaction(tx_ref, status="payment_failed")

    return {"received": True}
