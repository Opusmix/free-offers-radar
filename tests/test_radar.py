import unittest
from datetime import datetime, timedelta, timezone

from free_offers_radar.classify import classify_offer, deduplicate, expiring_soon
from free_offers_radar.models import Offer


class ClassifyTests(unittest.TestCase):
    def test_free_server_is_tier_s(self):
        offer = classify_offer(Offer(title="Always Free server", category="Servers"))
        self.assertEqual(offer.tier, "S")

    def test_free_credit_is_tier_a(self):
        offer = classify_offer(Offer(title="200 USD free credit", category="AI & API"))
        self.assertEqual(offer.tier, "A")

    def test_free_game_is_tier_b(self):
        offer = classify_offer(Offer(title="Free game to keep", category="Games"))
        self.assertEqual(offer.tier, "B")

    def test_identity_and_geo_drop_one_tier(self):
        offer = classify_offer(
            Offer(
                title="Free server for one month",
                category="Servers",
                requires_identity=True,
                geo_restricted=True,
            )
        )
        self.assertEqual(offer.tier, "A")

    def test_deduplicate_by_provider_title_and_host(self):
        offers = [
            Offer(title="Free API credit", provider="Example", official_url="https://example.com/pricing"),
            Offer(title="Free API credit", provider="Example", official_url="https://example.com/pricing"),
        ]
        self.assertEqual(len(deduplicate(offers)), 1)

    def test_expiring_soon_only_important_tiers(self):
        now = datetime(2026, 12, 24, 12, 0, tzinfo=timezone.utc)
        soon = (now + timedelta(hours=5)).isoformat()
        offers = [
            Offer(title="200 USD free credit", deadline=soon),
            Offer(title="Free game", deadline=soon),
        ]
        result = expiring_soon(offers, now=now)
        self.assertEqual([offer.title for offer in result], ["200 USD free credit"])

    def test_trap_warnings(self):
        offer = Offer(title="Trial", requires_card=True, auto_renewal=True)
        self.assertEqual(offer.trap_warnings(), ["bank card required", "automatic renewal"])


if __name__ == "__main__":
    unittest.main()
