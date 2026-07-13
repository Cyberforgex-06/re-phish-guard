const API_BASE_URL = "http://localhost:8001";

async function request(path, options = {}) {
  const response = await fetch(`${API_BASE_URL}${path}`, {
    headers: { "Content-Type": "application/json" },
    ...options,
  });
  if (!response.ok) {
    const body = await response.json().catch(() => ({}));
    throw new Error(body.detail || `Request failed: ${response.status}`);
  }
  return response.json();
}

export const api = {
  listProperties: (type) => request(`/api/properties${type ? `?type=${type}` : ""}`),
  getProperty: (id) => request(`/api/properties/${id}`),

  startCheckout: (payload) =>
    request("/api/checkout/start", { method: "POST", body: JSON.stringify(payload) }),
  verifyKyc: (payload) =>
    request("/api/checkout/verify-kyc", { method: "POST", body: JSON.stringify(payload) }),
  initiatePayment: (payload) =>
    request("/api/checkout/initiate-payment", { method: "POST", body: JSON.stringify(payload) }),
  getTransaction: (id) => request(`/api/checkout/${id}`),

  checkLink: (url) =>
    request("/api/link-check", { method: "POST", body: JSON.stringify({ url }) }),
};
