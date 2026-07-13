import React, { useEffect, useState } from "react";
import { api } from "../api.js";
import PropertyCard from "../components/PropertyCard.jsx";

export default function PropertyListPage() {
  const [properties, setProperties] = useState([]);
  const [filter, setFilter] = useState("all");
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    setLoading(true);
    api
      .listProperties(filter === "all" ? undefined : filter)
      .then(setProperties)
      .catch((e) => setError(e.message))
      .finally(() => setLoading(false));
  }, [filter]);

  return (
    <div className="container">
      <div className="hero">
        <h1>Find your next home in Lagos</h1>
        <p>Every listing here comes from a verified agent — and every payment link is checkable before you click it.</p>
      </div>

      <div className="filter-bar">
        {["all", "sale", "rent"].map((f) => (
          <button
            key={f}
            className={`filter-btn ${filter === f ? "active" : ""}`}
            onClick={() => setFilter(f)}
          >
            {f === "all" ? "All" : f === "sale" ? "For Sale" : "For Rent"}
          </button>
        ))}
      </div>

      {error && <div className="alert danger">Could not load listings: {error}. Is the backend running on localhost:8001?</div>}
      {loading && !error && <p style={{ textAlign: "center", color: "var(--text-muted)" }}>Loading listings…</p>}

      <div className="property-grid">
        {properties.map((p) => (
          <PropertyCard key={p.id} property={p} />
        ))}
      </div>
    </div>
  );
}
