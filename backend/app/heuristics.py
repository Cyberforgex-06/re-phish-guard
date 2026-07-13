"""
Heuristic phishing indicators.

Each check returns (triggered: bool, weight: int, reason: str).
Weights are summed into a 0-100 "suspicion score" (capped at 100).
These are intentionally simple/explainable rules — easy to extend
and easy to justify in a report or viva.
"""
import re
import ipaddress
from urllib.parse import urlparse

import tldextract

# Disable live fetching of the public suffix list (no network dependency,
# faster startup, works fine offline/in containers). Uses the bundled snapshot.
_TLD_EXTRACTOR = tldextract.TLDExtract(suffix_list_urls=())

# Common brand names frequently impersonated in phishing kits.
# Used for a lightweight "brand + suspicious-domain" combo check.
COMMONLY_IMPERSONATED_BRANDS = [
    "paypal", "microsoft", "apple", "google", "amazon", "netflix",
    "facebook", "instagram", "whatsapp", "bankofamerica", "chase",
    "gtbank", "gtb", "firstbank", "zenithbank", "uba", "access bank",
    "kuda", "opay", "paystack", "flutterwave", "binance", "coinbase",
]

SUSPICIOUS_TLDS = {
    "zip", "mov", "xyz", "top", "tk", "ml", "ga", "cf", "gq",
    "work", "click", "link", "loan", "download",
}

SHORTENER_DOMAINS = {
    "bit.ly", "tinyurl.com", "t.co", "goo.gl", "ow.ly", "is.gd",
    "buff.ly", "rebrand.ly", "cutt.ly",
}


def _domain_parts(url: str):
    ext = _TLD_EXTRACTOR(url)
    return ext


def check_ip_as_host(url: str):
    host = urlparse(url).hostname or ""
    try:
        ipaddress.ip_address(host)
        return True, 25, "URL uses a raw IP address instead of a domain name"
    except ValueError:
        return False, 0, ""


def check_https(url: str):
    if not url.lower().startswith("https://"):
        return True, 10, "Connection is not using HTTPS"
    return False, 0, ""


def check_at_symbol(url: str):
    if "@" in url:
        return True, 20, "URL contains '@', which can hide the real destination"
    return False, 0, ""


def check_url_length(url: str):
    if len(url) > 90:
        return True, 10, "URL is unusually long (common obfuscation technique)"
    return False, 0, ""


def check_excessive_subdomains(url: str):
    ext = _domain_parts(url)
    subdomain_count = len([p for p in ext.subdomain.split(".") if p])
    if subdomain_count >= 3:
        return True, 15, f"URL has {subdomain_count} subdomains (unusual nesting)"
    return False, 0, ""


def check_suspicious_tld(url: str):
    ext = _domain_parts(url)
    if ext.suffix.split(".")[-1].lower() in SUSPICIOUS_TLDS:
        return True, 15, f"Uses a TLD commonly abused in phishing ('.{ext.suffix}')"
    return False, 0, ""


def check_url_shortener(url: str):
    ext = _domain_parts(url)
    domain = f"{ext.domain}.{ext.suffix}".lower()
    if domain in SHORTENER_DOMAINS:
        return True, 10, "URL uses a link shortener (real destination is hidden)"
    return False, 0, ""


def check_hyphens_in_domain(url: str):
    ext = _domain_parts(url)
    if ext.domain.count("-") >= 2:
        return True, 10, "Domain contains multiple hyphens (common in lookalike domains)"
    return False, 0, ""


def check_punycode(url: str):
    if "xn--" in url.lower():
        return True, 20, "URL uses punycode encoding (possible homograph/lookalike attack)"
    return False, 0, ""


def check_brand_impersonation(url: str):
    ext = _domain_parts(url)
    domain = ext.domain.lower()
    full_host = f"{ext.subdomain}.{ext.domain}.{ext.suffix}".lower()

    for brand in COMMONLY_IMPERSONATED_BRANDS:
        brand_clean = brand.replace(" ", "")
        if brand_clean in domain and domain != brand_clean:
            # e.g. "paypal-secure-login" but not the real "paypal"
            return True, 25, f"Domain contains brand name '{brand}' but is not the official domain"
        if brand_clean in full_host and brand_clean not in domain:
            return True, 15, f"Brand name '{brand}' appears only in subdomain (lookalike pattern)"
    return False, 0, ""


def check_suspicious_keywords(url: str):
    keywords = ["verify", "secure", "account", "update", "confirm",
                "login", "signin", "banking", "webscr", "suspended"]
    path_and_query = urlparse(url).path.lower() + urlparse(url).query.lower()
    hits = [k for k in keywords if k in path_and_query]
    if len(hits) >= 2:
        return True, 10, f"URL path contains multiple urgency/credential keywords: {', '.join(hits)}"
    return False, 0, ""


ALL_CHECKS = [
    check_ip_as_host,
    check_https,
    check_at_symbol,
    check_url_length,
    check_excessive_subdomains,
    check_suspicious_tld,
    check_url_shortener,
    check_hyphens_in_domain,
    check_punycode,
    check_brand_impersonation,
    check_suspicious_keywords,
]


def analyze_url(url: str) -> dict:
    """Run all heuristic checks and return a composite result."""
    total_score = 0
    reasons = []

    for check in ALL_CHECKS:
        triggered, weight, reason = check(url)
        if triggered:
            total_score += weight
            reasons.append({"reason": reason, "weight": weight})

    total_score = min(total_score, 100)

    return {
        "score": total_score,
        "reasons": reasons,
    }
