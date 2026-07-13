import React, { useState } from "react";
import { api } from "../api.js";

const VERDICT_DISPLAY = {
  safe: { icon: "✅", label: "This link looks safe" },
  suspicious: { icon: "⚠️", label: "This link is suspicious" },
  phishing: { icon: "🚨", label: "Likely phishing — do not enter payment details" },
};

export default function LinkCheckerPage() {
  const [url, setUrl] = useState("");
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  async function handleCheck(e) {
    e.preventDefault();
    if (!url.trim()) return;
    setLoading(true);
    setError(null);
    setResult(null);
    try {
      const data = await api.checkLink(url.trim());
      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="container" style={{ maxWidth: 600 }}>
      <h2>Link Safety Checker</h2>
      <p style={{ color: "var(--text-muted)" }}>
        Received a "payment link" or property listing link from someone claiming to be an agent?
        Paste it here before clicking — this checks it against known phishing patterns and an AI risk analysis.
      </p>

      <form className="link-check-input" onSubmit={handleCheck}>
        <input
          placeholder="https://example.com/pay/..."
          value={url}
          onChange={(e) => setUrl(e.target.value)}
        />
        <button className="btn" type="submit" disabled={loading}>
          {loading ? "Checking…" : "Check Link"}
        </button>
      </form>

      {error && <div className="alert danger" style={{ marginTop: 16 }}>{error}</div>}

      {result && (
        <>
          <div className={`verdict-banner ${result.verdict}`}>
            <span>{VERDICT_DISPLAY[result.verdict]?.icon}</span>
            <span>{VERDICT_DISPLAY[result.verdict]?.label}</span>
          </div>

          <div className="card">
            <div style={{ display: "flex", justifyContent: "space-between", fontSize: 13, color: "var(--text-muted)" }}>
              <span>Composite risk score</span>
              <strong style={{ color: "var(--text)" }}>{result.composite_score} / 100</strong>
            </div>

            <h4 style={{ marginBottom: 6 }}>Heuristic findings</h4>
            {result.heuristic_reasons.length === 0 ? (
              <p style={{ color: "var(--text-muted)", fontSize: 13 }}>No suspicious patterns found.</p>
            ) : (
              <ul className="reason-list">
                {result.heuristic_reasons.map((r, i) => (
                  <li key={i}>{r.reason} (+{r.weight})</li>
                ))}
              </ul>
            )}

            <h4 style={{ marginTop: 16, marginBottom: 6 }}>AI analysis (Groq)</h4>
            <p style={{ fontSize: 13, color: "var(--text-muted)" }}>
              {result.llm_status === "unconfigured"
                ? "Groq API key not configured on backend."
                : result.llm_status === "error"
                ? "Groq analysis failed."
                : result.llm_reasoning}
            </p>
          </div>
        </>
      )}
    </div>
  );
}
