from __future__ import annotations

import json
import os
import urllib.request

from .models import Offer

EXA_SEARCH_URL = "https://api.exa.ai/search"


def search_exa(query: str, *, limit: int = 10, api_key: str | None = None) -> list[Offer]:
    """Search recent free offers with Exa and return them as unverified leads.

    Results are leads only: a human or a verification step must confirm each
    offer on the provider's official page before it is presented as real.
    """
    key = api_key or os.environ.get("EXA_API_KEY")
    if not key:
        raise RuntimeError("EXA_API_KEY is not set; export it or use the classify command offline")
    payload = {
        "query": query,
        "numResults": max(1, min(limit, 50)),
        "type": "auto",
        "contents": {"text": {"maxCharacters": 1200}},
    }
    request = urllib.request.Request(
        EXA_SEARCH_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "x-api-key": key},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=30) as response:
        data = json.loads(response.read().decode("utf-8"))
    offers = []
    for result in data.get("results", []):
        offers.append(
            Offer(
                title=result.get("title") or result.get("url") or "Untitled lead",
                description=(result.get("text") or "")[:500].strip(),
                official_url=result.get("url") or "",
                source_url=result.get("url") or "",
                extra={"verified": False},
            )
        )
    return offers
