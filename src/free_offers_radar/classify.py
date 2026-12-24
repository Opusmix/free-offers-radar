from __future__ import annotations

import re
from datetime import datetime, timedelta, timezone
from urllib.parse import urlparse

from .models import Offer

TIER_ORDER = {"S": 0, "A": 1, "B": 2, "C": 3}

_S_PATTERNS = [
    r"lifetime licence|licence à vie|license à vie",
    r"free server|serveur gratuit|always free",
    r"\b(500|1000|5000|10000)\s*(\$|usd|dollars?)\b",
    r"gpu|compute credits?|crédits? de calcul",
]
_A_PATTERNS = [
    r"free credit|crédit gratuit|credits? offerts?",
    r"paid software|logiciel payant",
    r"long[- ]term free|gratuit sur le long terme",
    r"\b(50|100|200|300)\s*(\$|usd|dollars?)\b",
]
_B_PATTERNS = [
    r"free trial|essai gratuit|trial",
    r"free game|jeu gratuit|game bundle|pack de jeux",
    r"points|jetons|tokens",
]


def _matches(patterns: list[str], text: str) -> bool:
    return any(re.search(pattern, text, flags=re.IGNORECASE) for pattern in patterns)


def classify_offer(offer: Offer) -> Offer:
    """Assign an S/A/B/C tier when the offer does not already carry one."""
    if offer.tier in TIER_ORDER:
        return offer
    text = " ".join([offer.title, offer.category, offer.description, offer.conditions])
    if _matches(_S_PATTERNS, text):
        offer.tier = "S"
    elif _matches(_A_PATTERNS, text):
        offer.tier = "A"
    elif _matches(_B_PATTERNS, text):
        offer.tier = "B"
    else:
        offer.tier = "C"
    # Hard-to-claim offers drop one tier: identity checks and geo locks
    # make an offer much less useful to most readers.
    if offer.requires_identity and offer.geo_restricted and offer.tier in {"S", "A"}:
        offer.tier = "A" if offer.tier == "S" else "B"
    return offer


def _dedupe_key(offer: Offer) -> tuple[str, str, str]:
    host = urlparse(offer.official_url).netloc.lower() if offer.official_url else ""
    title = re.sub(r"[^a-z0-9]+", " ", offer.title.lower()).strip()
    return (offer.provider.lower().strip(), title, host)


def deduplicate(offers: list[Offer]) -> list[Offer]:
    seen: dict[tuple[str, str, str], Offer] = {}
    for offer in offers:
        classify_offer(offer)
        key = _dedupe_key(offer)
        if key not in seen:
            seen[key] = offer
    return sorted(seen.values(), key=lambda item: (TIER_ORDER.get(item.tier or "C", 3), item.title.lower()))


def expiring_soon(offers: list[Offer], *, now: datetime | None = None, hours: int = 24) -> list[Offer]:
    """Important offers (S, A) whose verified deadline falls within the window."""
    current = now or datetime.now(timezone.utc)
    if current.tzinfo is None:
        current = current.replace(tzinfo=timezone.utc)
    limit = current + timedelta(hours=hours)
    result = []
    for offer in offers:
        classify_offer(offer)
        deadline = offer.deadline_dt()
        if deadline is None or offer.tier not in {"S", "A"}:
            continue
        if deadline.tzinfo is None:
            deadline = deadline.replace(tzinfo=timezone.utc)
        if current <= deadline <= limit:
            result.append(offer)
    return result
