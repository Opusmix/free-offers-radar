import unittest
from datetime import datetime, timedelta, timezone

from free_offers_radar.classify import classify_offer, deduplicate, expiring_soon
from free_offers_radar.models import Offer
from free_offers_radar.queries import query_pack
from free_offers_radar.verify import verify_offer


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


class QueryAndVerifyTests(unittest.TestCase):
    def test_query_packs_cover_four_languages(self):
        for language in ("en", "fr", "zh", "ja"):
            self.assertGreaterEqual(len(query_pack(language)), 10)

    def test_query_pack_category(self):
        self.assertTrue(all("API" in query for query in query_pack("fr", "ai_api")))

    def test_complete_offer_scores_ready(self):
        offer = Offer(
            title="Example API credit",
            provider="Example",
            description="Free credit for new accounts.",
            conditions="Create an account and verify email.",
            official_url="https://example.com/pricing",
            deadline="2027-01-31T23:59:00+00:00",
            requires_card=False,
            requires_identity=False,
            auto_renewal=False,
            geo_restricted=False,
            new_users_only=True,
        )
        result = verify_offer(offer, now=datetime(2026, 12, 24, tzinfo=timezone.utc))
        self.assertEqual(result.status, "ready")
        self.assertGreaterEqual(result.score, 80)

    def test_expired_offer_is_flagged_for_archive(self):
        offer = Offer(
            title="Old offer",
            provider="Example",
            description="Expired.",
            conditions="None.",
            official_url="https://example.com/old",
            deadline="2026-12-20T00:00:00+00:00",
        )
        result = verify_offer(offer, now=datetime(2026, 12, 24, tzinfo=timezone.utc))
        self.assertIn("deadline has passed; archive this offer", result.issues)


if __name__ == "__main__":
    unittest.main()
