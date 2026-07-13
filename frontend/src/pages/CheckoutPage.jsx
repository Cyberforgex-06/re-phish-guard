import React, { useEffect, useState } from "react";
import { useParams } from "react-router-dom";
import { api } from "../api.js";

const STEPS = ["Buyer Details", "Identity Verification", "Payment"];

export default function CheckoutPage() {
  const { propertyId } = useParams();
  const [property, setProperty] = useState(null);
  const [step, setStep] = useState(0);
  const [transaction, setTransaction] = useState(null);
  const [error, setError] = useState(null);
  const [submitting, setSubmitting] = useState(false);

  const [buyer, setBuyer] = useState({ buyer_name: "", buyer_email: "", buyer_phone: "" });
  const [kyc, setKyc] = useState({ id_type: "NIN", id_number: "" });

  useEffect(() => {
    api.getProperty(propertyId).then(setProperty).catch((e) => setError(e.message));
  }, [propertyId]);

  async function handleStartCheckout(e) {
    e.preventDefault();
    setSubmitting(true);
    setError(null);
    try {
      const tx = await api.startCheckout({ property_id: propertyId, ...buyer });
      setTransaction(tx);
      setStep(1);
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  }

  async function handleVerifyKyc(e) {
    e.preventDefault();
    setSubmitting(true);
    setError(null);
    try {
      const tx = await api.verifyKyc({ transaction_id: transaction.id, ...kyc });
      setTransaction(tx);
      setStep(2);
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  }

  async function handleInitiatePayment() {
    setSubmitting(true);
    setError(null);
    try {
      const tx = await api.initiatePayment({ transaction_id: transaction.id });
      setTransaction(tx);
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  }

  if (!property) return <div className="container"><p>Loading…</p></div>;

  return (
    <div className="container" style={{ maxWidth: 560 }}>
      <h2>Checkout — {property.title}</h2>

      <div className="step-indicator">
        {STEPS.map((_, i) => (
          <div key={i} className={`step ${i <= step ? "done" : ""}`} />
        ))}
      </div>

      {error && <div className="alert danger">{error}</div>}

      {step === 0 && (
        <form className="card" onSubmit={handleStartCheckout}>
          <h3 style={{ marginTop: 0 }}>Your details</h3>
          <div className="form-group">
            <label>Full name</label>
            <input required value={buyer.buyer_name} onChange={(e) => setBuyer({ ...buyer, buyer_name: e.target.value })} />
          </div>
          <div className="form-group">
            <label>Email</label>
            <input required type="email" value={buyer.buyer_email} onChange={(e) => setBuyer({ ...buyer, buyer_email: e.target.value })} />
          </div>
          <div className="form-group">
            <label>Phone</label>
            <input required value={buyer.buyer_phone} onChange={(e) => setBuyer({ ...buyer, buyer_phone: e.target.value })} />
          </div>
          <button className="btn" type="submit" disabled={submitting}>
            {submitting ? "Submitting…" : "Continue"}
          </button>
        </form>
      )}

      {step === 1 && (
        <form className="card" onSubmit={handleVerifyKyc}>
          <h3 style={{ marginTop: 0 }}>Identity verification (KYC)</h3>
          <p style={{ color: "var(--text-muted)", fontSize: 13 }}>
            Required before any payment link is generated — protects both you and the seller.
          </p>
          <div className="form-group">
            <label>ID type</label>
            <select value={kyc.id_type} onChange={(e) => setKyc({ ...kyc, id_type: e.target.value })}>
              <option value="NIN">NIN</option>
              <option value="passport">International Passport</option>
              <option value="drivers_license">Driver's License</option>
            </select>
          </div>
          <div className="form-group">
            <label>ID number</label>
            <input required value={kyc.id_number} onChange={(e) => setKyc({ ...kyc, id_number: e.target.value })} />
          </div>
          <button className="btn" type="submit" disabled={submitting}>
            {submitting ? "Verifying…" : "Verify & Continue"}
          </button>
        </form>
      )}

      {step === 2 && (
        <div className="card">
          <h3 style={{ marginTop: 0 }}>Payment</h3>
          {!transaction?.payment_link ? (
            <>
              <p style={{ color: "var(--text-muted)", fontSize: 13 }}>
                We'll generate a secure payment link via Flutterwave for the exact verified amount —
                this link is created server-side and cannot be altered.
              </p>
              <button className="btn" onClick={handleInitiatePayment} disabled={submitting}>
                {submitting ? "Generating link…" : "Generate Payment Link"}
              </button>
            </>
          ) : (
            <>
              <div className="alert info">
                Payment link generated for {property.title} — you'll be redirected to Flutterwave's
                secure checkout.
                {transaction.payment_provider_status === "unconfigured" && (
                  <> (Demo mode — no live Flutterwave key configured on the backend yet.)</>
                )}
              </div>
              <a className="btn" href={transaction.payment_link} target="_blank" rel="noreferrer">
                Proceed to Payment →
              </a>
            </>
          )}
        </div>
      )}
    </div>
  );
}
