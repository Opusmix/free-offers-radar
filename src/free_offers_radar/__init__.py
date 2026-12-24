"""Free Offers Radar: discover, classify, and track genuinely free offers."""

from .models import Offer
from .classify import classify_offer, deduplicate, expiring_soon
from .queries import query_pack
from .verify import verify_offer

__all__ = ["Offer", "classify_offer", "deduplicate", "expiring_soon", "query_pack", "verify_offer"]
__version__ = "0.2.0"
