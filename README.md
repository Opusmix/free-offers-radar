# Free Offers Radar

Free Offers Radar is an open-source command-line tool that helps people discover, verify, classify, and track genuinely free offers: AI subscriptions, free APIs, credits, servers, domains, genuine software, games, and subscription perks.

It is built for a simple problem: free offers are scattered across forums, social posts, GitHub, and provider pages, and many of them hide traps such as a required bank card, identity verification, automatic renewal, geographic restrictions, or new-user-only conditions.

## What it does

- Searches the web for recent free offers through the [Exa API](https://exa.ai) when an `EXA_API_KEY` is available.
- Works offline too: import offers from JSON or CSV, classify them, deduplicate them, and export a clean bulletin.
- Classifies every offer into four tiers:
  - **S** — high-value subscriptions, lifetime licences, large compute volumes, free servers.
  - **A** — high-value limited free access, paid software given away, long-term free resources.
  - **B** — ordinary subscription trials, small point volumes, game bundles.
  - **C** — low-value offers or offers that are hard to claim.
- Flags traps clearly: bank card required, identity verification, automatic renewal, geographic restriction, and new-user-only status.
- Deduplicates offers by provider, title, and official URL.
- Warns about important offers expiring within 24 hours.
- Exports JSON, CSV, and a Markdown bulletin grouped by tier.
- Ships multilingual discovery query packs in English, French, Chinese, and Japanese.
- Scores each record for completeness and risk before publication: official HTTPS URL, provider, description, conditions, known trap fields, and expired deadlines.

## Quick start

```bash
python -m pip install -e .
free-offers-radar classify examples/offers.json --format markdown
```

Search with Exa:

```bash
export EXA_API_KEY="your-key"
free-offers-radar search "free AI API credits" --language en --limit 10 --format markdown
```

The API key is read only from the environment. It is never written to disk by this tool.

Discovery query packs and record verification:

```bash
free-offers-radar queries --language fr --category ai_api
free-offers-radar queries --language zh
free-offers-radar verify examples/offers.json
free-offers-radar search --pack --language ja --category servers --limit 5
```

## Offer format

```json
{
  "offers": [
    {
      "title": "Example API — 100 USD free credit",
      "provider": "Example",
      "category": "AI & API",
      "description": "100 USD of API credit for new accounts.",
      "official_url": "https://example.com/pricing",
      "deadline": "2027-01-31T23:59:00+01:00",
      "requires_card": false,
      "new_users_only": true
    }
  ]
}
```

## Safety rules

- A forum or social post is only a lead. Verify the offer on the provider's official page before trusting it.
- Never invent a price, deadline, condition, or official link. Unknown fields stay unknown.
- Drop phishing sites, fake offers, leaked credentials, and redemption codes of unknown origin.
- Claiming an offer is always a human decision. This tool never signs up, pays, links a card, or transmits personal information.

## Development

```bash
python -m unittest discover -s tests
```

## Roadmap

- More search providers and community-maintained query packs.
- Provider-page verification helpers and expiry monitoring.
- A small web dashboard for favorites, claimed offers, and archived offers.
- Community-maintained category and trap-detection rules.

## Licence

MIT. See [LICENSE](LICENSE).
