import React from "react";
import { Link } from "react-router-dom";

function formatNaira(amount) {
  return new Intl.NumberFormat("en-NG", { style: "currency", currency: "NGN", maximumFractionDigits: 0 }).format(amount);
}

export default function PropertyCard({ property }) {
  return (
    <Link to={`/properties/${property.id}`} className="property-card">
      <img src={`${property.image}?auto=format&fit=crop&w=500&q=60`} alt={property.title} />
      <div className="property-card-body">
        <h3>
          {property.title}
          {property.agent.verified && <span className="badge verified">✓ Verified Agent</span>}
        </h3>
        <div className="location">{property.location}</div>
        <div className="price">
          {formatNaira(property.price_ngn)}
          {property.type === "rent" && <span style={{ fontSize: 12, color: "var(--text-muted)" }}> /year</span>}
        </div>
      </div>
    </Link>
  );
}
