from __future__ import annotations

import argparse
import csv
import io
import json
import sys
from pathlib import Path

from .classify import TIER_ORDER, deduplicate, expiring_soon
from .exa_client import search_exa
from .models import Offer
from .queries import query_pack
from .verify import verify_offer

TIER_ICONS = {"S": "🔴", "A": "🟠", "B": "🟢", "C": "⚪"}


def load_offers(path: str) -> list[Offer]:
    text = Path(path).read_text(encoding="utf-8")
    if path.endswith(".csv"):
        rows = list(csv.DictReader(io.StringIO(text)))
        return [Offer.from_dict({key: _coerce(value) for key, value in row.items() if key}) for row in rows]
    data = json.loads(text)
    items = data.get("offers", []) if isinstance(data, dict) else data
    return [Offer.from_dict(item) for item in items]


def _coerce(value: str):
    lowered = value.strip().lower()
    if lowered in {"true", "yes", "oui", "1"}:
        return True
    if lowered in {"false", "no", "non", "0"}:
        return False
    return value


def render_markdown(offers: list[Offer]) -> str:
    lines = ["# Free offers bulletin", ""]
    soon = expiring_soon(offers)
    if soon:
        lines += ["## ⏰ Expiring within 24 hours", ""]
        for offer in soon:
            lines.append(f"- **{offer.title}** — deadline {offer.deadline} — {offer.official_url}")
        lines.append("")
    for tier in sorted(TIER_ORDER, key=TIER_ORDER.get):
        group = [offer for offer in offers if offer.tier == tier]
        if not group:
            continue
        lines += [f"## {TIER_ICONS[tier]} Tier {tier}", ""]
        for offer in group:
            lines.append(f"### {offer.title}")
            if offer.description:
                lines.append(offer.description)
            if offer.conditions:
                lines.append(f"- Conditions: {offer.conditions}")
            if offer.deadline:
                lines.append(f"- Deadline: {offer.deadline}")
            warnings = offer.trap_warnings()
            if warnings:
                lines.append(f"- ⚠️ Traps: {', '.join(warnings)}")
            if offer.official_url:
                lines.append(f"- Official link: {offer.official_url}")
            lines.append("")
    return "\n".join(lines).strip() + "\n"


def render(offers: list[Offer], output_format: str) -> str:
    offers = deduplicate(offers)
    if output_format == "json":
        return json.dumps({"offers": [offer.to_dict() for offer in offers]}, ensure_ascii=False, indent=2) + "\n"
    if output_format == "csv":
        buffer = io.StringIO()
        fields = ["title", "provider", "category", "tier", "description", "official_url", "deadline"]
        writer = csv.DictWriter(buffer, fieldnames=fields)
        writer.writeheader()
        for offer in offers:
            writer.writerow({field: getattr(offer, field) or "" for field in fields})
        return buffer.getvalue()
    return render_markdown(offers)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="free-offers-radar")
    subparsers = parser.add_subparsers(dest="command", required=True)

    classify_parser = subparsers.add_parser("classify", help="classify offers from a JSON or CSV file")
    classify_parser.add_argument("path")
    classify_parser.add_argument("--format", choices=["markdown", "json", "csv"], default="markdown")

    search_parser = subparsers.add_parser("search", help="search free-offer leads with the Exa API")
    search_parser.add_argument("query", nargs="?", help="search query; omit with --pack")
    search_parser.add_argument("--language", default="en", help="query pack language: en, fr, zh, or ja")
    search_parser.add_argument("--pack", action="store_true", help="search every query in the language pack")
    search_parser.add_argument("--category", help="limit --pack to ai_api, servers, software, games, or domains")
    search_parser.add_argument("--limit", type=int, default=10)
    search_parser.add_argument("--format", choices=["markdown", "json", "csv"], default="markdown")

    queries_parser = subparsers.add_parser("queries", help="print a multilingual discovery query pack")
    queries_parser.add_argument("--language", default="en")
    queries_parser.add_argument("--category")

    verify_parser = subparsers.add_parser("verify", help="score offer records for completeness and risk")
    verify_parser.add_argument("path")

    args = parser.parse_args(argv)
    try:
        if args.command == "queries":
            sys.stdout.write("\n".join(query_pack(args.language, args.category)) + "\n")
            return 0
        if args.command == "verify":
            for offer in deduplicate(load_offers(args.path)):
                result = verify_offer(offer)
                issues = "; ".join(result.issues) or "no issues"
                sys.stdout.write(f"{result.score:3d} {result.status:10s} {offer.title} — {issues}\n")
            return 0
        if args.command == "classify":
            offers = load_offers(args.path)
        elif args.pack:
            offers = []
            for query in query_pack(args.language, args.category):
                offers.extend(search_exa(query, limit=args.limit))
        elif args.query:
            offers = search_exa(args.query, limit=args.limit)
        else:
            parser.error("search needs a query or --pack")
    except (OSError, ValueError, RuntimeError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    sys.stdout.write(render(offers, args.format))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
