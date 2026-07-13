"""
Groq LLM-based phishing analysis.

Groq has no threat-intelligence database — it can't tell you a URL has been
reported malicious. What it CAN do is reason over the URL's structure,
wording, and context the way a trained analyst would: catching brand
confusion, odd phrasing, or social-engineering patterns that fixed
heuristic rules miss. Treat this as a second opinion, not a blacklist.

Get a free API key at https://console.groq.com/keys
"""
import json

import httpx

from .config import get_settings

GROQ_ENDPOINT = "https://api.groq.com/openai/v1/chat/completions"

SYSTEM_PROMPT = """You are a phishing-detection analyst. You will be given a \
URL and a list of heuristic findings already computed for it. Assess the \
URL for phishing risk using your own reasoning about brand impersonation, \
domain structure, wording, and context — do not just repeat the heuristics \
given to you.

Respond with ONLY a JSON object (no markdown, no preamble) in exactly this \
shape:
{
  "score": <integer 0-100, higher = more suspicious>,
  "reasoning": "<one or two sentence explanation>"
}"""


async def analyze_url(url: str, heuristic_reasons: list[dict]) -> dict:
    settings = get_settings()

    if not settings.GROQ_API_KEY:
        return {"status": "unconfigured", "score": 0, "reasoning": ""}

    reasons_text = (
        ", ".join(r["reason"] for r in heuristic_reasons)
        if heuristic_reasons
        else "none detected"
    )

    user_prompt = f"URL: {url}\nHeuristic findings so far: {reasons_text}"

    payload = {
        "model": settings.GROQ_MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ],
        "temperature": 0,
        "max_tokens": 200,
        "response_format": {"type": "json_object"},
    }

    headers = {
        "Authorization": f"Bearer {settings.GROQ_API_KEY}",
        "Content-Type": "application/json",
    }

    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            response = await client.post(GROQ_ENDPOINT, json=payload, headers=headers)
            response.raise_for_status()
            data = response.json()
        raw_content = data["choices"][0]["message"]["content"]
        parsed = json.loads(raw_content)
        score = max(0, min(100, int(parsed.get("score", 0))))
        reasoning = str(parsed.get("reasoning", "")).strip()
        return {"status": "ok", "score": score, "reasoning": reasoning}
    except (httpx.HTTPError, KeyError, ValueError, json.JSONDecodeError) as e:
        return {"status": "error", "score": 0, "reasoning": f"Groq analysis failed: {e}"}
