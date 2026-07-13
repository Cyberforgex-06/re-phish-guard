import React, { useEffect, useState } from "react";
import { useParams, useNavigate } from "react-router-dom";
import { api } from "../api.js";

function formatNaira(amount) {
  return new Intl.NumberFormat("en-NG", { style: "currency", currency: "NGN", maximumFractionDigits: 0 }).format(amount);
}

export default function PropertyDetailPage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [property, setProperty] = useState(null);
  const [error, setError] = useState(null);

  useEffect(() => {
    api.getProperty(id).then(setProperty).catch((e) => setError(e.message));
  }, [id]);

  if (error) return <div className="container"><div className="alert danger">{error}</div></div>;
  if (!property) return <div className="container"><p>Loading…</p></div>;

  return (
    <div className="container">
      <div className="detail-hero">
        <img src={`${property.image}?auto=format&fit=crop&w=1000&q=70`} alt={property.title} />
      </div>

      <h1 style={{ marginBottom: 4 }}>{property.title}</h1>
      <p style={{ color: "var(--text-muted)" }}>{property.location}</p>

      <div className="detail-meta">
        <span>🛏 {property.bedrooms} bed</span>
        <span>🛁 {property.bathrooms} bath</span>
        <span>📐 {property.size_sqm} sqm</span>
      </div>

      <p>{property.description}</p>

      <div className="card">
        <div style={{ display: "flex", justifyContent: "space-between", alignItems: "center" }}>
          <div>
            <div className="price" style={{ fontSize: 24 }}>{formatNaira(property.price_ngn)}</div>
            <div style={{ color: "var(--text-muted)", fontSize: 13 }}>
              Listed by {property.agent.name}
              {property.agent.verified && <span className="badge verified">✓ Verified</span>}
            </div>
          </div>
          <button className="btn" onClick={() => navigate(`/checkout/${property.id}`)}>
            {property.type === "sale" ? "Start Purchase" : "Start Rental"}
          </button>
        </div>
      </div>

      <div className="alert info" style={{ marginTop: 20 }}>
        💡 Tip: Only ever pay through the link generated inside this app after KYC.
        If anyone sends you a separate "payment link" via WhatsApp or email, paste it into
        the <a href="/link-checker" style={{ textDecoration: "underline" }}>Link Safety Checker</a> first.
      </div>
    </div>
  );
}
