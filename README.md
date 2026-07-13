clear# Naija Homes — Real Estate Checkout with a Built-In Scam-Link Checker

A real estate listing site with a KYC-gated payment redirect flow, plus a
"Link Safety Checker" (reusing the phishing-detection engine from
[phishing-detector-v2](../phishing-detector-v2)) so buyers can verify any
payment link before clicking it.

## Why this design

Real estate payment fraud in Nigeria very often works like this: a buyer
is sent a link — by "WhatsApp from the agent," by email, sometimes even a
convincing lookalike of a real payment page — and the money goes to a
scammer's account instead of the seller/agent. Two design choices here
directly target that pattern:

1. **The backend is the single source of truth for amount + recipient.**
   Once a checkout transaction is created, the frontend can never
   override the amount, property, or agent — only the backend (which
   holds the verified listing data) can generate the actual payment link.
   A buyer can't be tricked by a tampered request because there's nothing
   for them to tamper with client-side.
2. **KYC gates payment.** No payment link is generated until identity
   verification passes, adding friction against fully-automated scam
   flows and creating an audit trail.
3. **Link Safety Checker.** If a buyer receives *any other* link claiming
   to be a payment page for this transaction, they can paste it into the
   checker and get an instant heuristic + AI risk assessment before
   clicking.

## Architecture

```
┌────────────────────┐        REST API         ┌──────────────────────────┐
│  React Frontend      │ ──────────────────────▶ │   FastAPI Backend         │
│  (Vite)               │                          │                          │
│  - Listings            │ ◀────────────────────── │  - properties.py         │
│  - Property detail      │      JSON responses      │  - checkout.py (KYC)     │
│  - Checkout flow         │                          │  - payments.py (Flutterwave)│
│  - Link Checker           │                          │  - link_check.py (reused)│
└────────────────────┘                          └──────────────────────────┘
```

## Setup

### 1. Backend

```bash
cd backend
cp .env.example .env
# add your Groq key (link checker) and/or Flutterwave TEST keys (payments)
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8001
```

Or with Docker: `docker compose up --build`

Both external integrations degrade gracefully if unconfigured:
- No `GROQ_API_KEY` → Link Checker still works using heuristics alone
- No `FLW_SECRET_KEY` → checkout still works in a "demo mode" payment link

Get free keys:
- Groq: https://console.groq.com/keys
- Flutterwave (use **Test** keys while developing): https://dashboard.flutterwave.com/

### 2. Frontend

```bash
cd frontend
npm install
npm run dev
```

Visit `http://localhost:5173`. Make sure the backend is running on
`http://localhost:8001` first (the frontend's `api.js` points there).

## Key endpoints

| Endpoint | Purpose |
|---|---|
| `GET /api/properties` | List all properties (optional `?type=sale/rent`) |
| `GET /api/properties/{id}` | Property detail |
| `POST /api/checkout/start` | Begin a transaction (buyer details) |
| `POST /api/checkout/verify-kyc` | Verify identity before payment unlocks |
| `POST /api/checkout/initiate-payment` | Generate the Flutterwave redirect link |
| `POST /api/checkout/webhook` | Flutterwave payment confirmation |
| `POST /api/link-check` | Score any URL for phishing risk (heuristics + Groq) |

## Roadmap / ideas for further work

- [ ] Replace in-memory transaction store with a real database
- [ ] Real KYC provider integration (Smile Identity, Youverify, Prembly)
- [ ] Verify Flutterwave webhook payloads via their transaction-verify
      endpoint rather than trusting the webhook body directly
- [ ] Agent verification badges backed by an actual verification process
- [ ] Add the browser extension from phishing-detector-v2 so link
      checking also works automatically outside this site

## Tech stack

- **Backend:** Python, FastAPI, httpx
- **Frontend:** React 18, Vite, React Router
- **Payments:** Flutterwave (sandbox/test mode by default)
- **AI analysis:** Groq API (Llama 3.3 70B) — reused from phishing-detector-v2

## License

MIT
