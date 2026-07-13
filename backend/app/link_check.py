"""
Link Safety Checker — lets a buyer paste any link they were sent (e.g.
a "payment link" from someone claiming to be an agent) and get a
phishing-risk assessment before clicking it. This is the direct
countermeasure to the redirect-swap scam pattern.
"""
from fastapi import APIRouter
from pydantic import BaseModel

from .heuristics import analyze_url
from . import groq_analysis

router = APIRouter(prefix="/api/link-check", tags=["link-check"])


class LinkCheckRequest(BaseModel):
    url: str


@router.post("")
async def check_link(payload: LinkCheckRequest):
    url = payload.url.strip()
    if not (url.startswith("http://") or url.startswith("https://")):
        url = "http://" + url

    heuristic_result = analyze_url(url)
    llm_result = await groq_analysis.analyze_url(url, heuristic_result["reasons"])

    if llm_result["status"] == "ok":
        composite = heuristic_result["score"] * 0.5 + llm_result["score"] * 0.5
    else:
        composite = heuristic_result["score"]

    verdict = "phishing" if composite >= 50 else ("suspicious" if composite >= 25 else "safe")

    return {
        "url": url,
        "verdict": verdict,
        "composite_score": round(composite, 1),
        "heuristic_reasons": heuristic_result["reasons"],
        "llm_status": llm_result["status"],
        "llm_reasoning": llm_result["reasoning"],
    }
