"""Conservative indicator extraction and canonicalisation."""
from __future__ import annotations
import re
from urllib.parse import urlsplit, urlunsplit
URL_RE = re.compile(r"(?i)\b(?:https?://|www\.)[^\s<>\"']+")
EMAIL_RE = re.compile(r"(?i)\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b")
UPI_RE = re.compile(r"(?i)\b[A-Z0-9._-]{2,}@[A-Z][A-Z0-9-]{1,}\b")
PHONE_RE = re.compile(r"(?<!\w)(?:\+?91[ -]?)?[6-9]\d{9}(?!\w)")
SUPPORTED_TYPES = {"url", "email", "upi", "phone", "handle"}

def normalize_indicator(kind: str, value: str) -> str:
    kind = kind.lower().strip()
    raw = value.strip().strip(".,;:!?)]}")
    if kind not in SUPPORTED_TYPES: raise ValueError("Unsupported indicator type")
    if kind == "url":
        candidate = raw if "://" in raw else f"https://{raw}"
        parsed = urlsplit(candidate)
        if not parsed.hostname or parsed.username or parsed.password:
            raise ValueError("URL must include a valid host and no embedded credentials")
        host = parsed.hostname.encode("idna").decode("ascii").lower()
        try: port = f":{parsed.port}" if parsed.port else ""
        except ValueError as exc: raise ValueError("URL port is invalid") from exc
        path = parsed.path.rstrip("/")
        return urlunsplit((parsed.scheme.lower(), host + port, path, parsed.query, ""))
    if kind == "email":
        if not EMAIL_RE.fullmatch(raw): raise ValueError("Email indicator is invalid")
        return raw.lower()
    if kind == "upi":
        if not UPI_RE.fullmatch(raw): raise ValueError("UPI-like indicator is invalid")
        return raw.lower()
    if kind == "handle":
        if not re.fullmatch(r"[A-Za-z0-9_.@-]{2,100}", raw): raise ValueError("Handle indicator is invalid")
        return raw.lower()
    digits = re.sub(r"\D", "", raw)
    if len(digits) == 12 and digits.startswith("91"): digits = digits[2:]
    if not 10 <= len(digits) <= 13: raise ValueError("Phone indicator must contain 10–13 digits")
    return digits

def extract_indicators(text: str) -> list[dict[str, str]]:
    found: dict[tuple[str, str], dict[str, str]] = {}
    patterns = (("url", URL_RE), ("email", EMAIL_RE), ("upi", UPI_RE), ("phone", PHONE_RE))
    for kind, pattern in patterns:
        for match in pattern.findall(text or ""):
            try: value = normalize_indicator(kind, match)
            except ValueError: continue
            found[(kind, value)] = {"type": kind, "value": value}
    return list(found.values())
