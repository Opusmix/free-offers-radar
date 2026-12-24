from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from urllib.parse import urlparse

from .models import Offer

SUSPICIOUS_HOST_PARTS = ("free-gift", "claim-now", "verify-account", "login-secure", "bonus-claim")


@dataclass
class Verification:
    score: int
    status: str
    issues: list[str]


def verify_offer(offer: Offer, *, now: datetime | None = None) -> Verification:
    """Score how complete and trustworthy an offer record looks.

    This is a record-quality check, not proof that an offer is real. A human
    still has to confirm the offer on the provider's official page.
    """
    current = now or datetime.now(timezone.utc)
    if current.tzinfo is None:
        current = current.replace(tzinfo=timezone.utc)
    score = 0
    issues: list[str] = []

    parsed = urlparse(offer.official_url)
    if parsed.scheme == "https" and parsed.netloc:
        score += 30
    else:
        issues.append("official_url is missing or not HTTPS")
    if any(part in parsed.netloc.lower() for part in SUSPICIOUS_HOST_PARTS):
        score -= 30
        issues.append("official_url host looks like a phishing pattern")
    if offer.provider:
        score += 15
    else:
        issues.append("provider is missing")
    if offer.description:
        score += 15
    else:
        issues.append("description is missing")
    if offer.conditions:
        score += 15
    else:
        issues.append("conditions are not recorded")
    trap_fields = [
        offer.requires_card,
        offer.requires_identity,
        offer.auto_renewal,
        offer.geo_restricted,
        offer.new_users_only,
    ]
    known_traps = sum(value is not None for value in trap_fields)
    score += known_traps * 3
    if known_traps < len(trap_fields):
        issues.append("some trap conditions are unknown")
    deadline = offer.deadline_dt()
    if offer.deadline and deadline is None:
        issues.append("deadline is not a valid ISO date")
    elif deadline is not None:
        if deadline.tzinfo is None:
            deadline = deadline.replace(tzinfo=timezone.utc)
        if deadline < current:
            score = min(score, 20)
            issues.append("deadline has passed; archive this offer")
        else:
            score += 10
    score = max(0, min(100, score))
    status = "ready" if score >= 80 else "review" if score >= 50 else "incomplete"
    return Verification(score=score, status=status, issues=issues)
