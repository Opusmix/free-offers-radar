"""Free Offers Radar: discover, classify, and track genuinely free offers."""

from .models import Offer
from .classify import classify_offer, deduplicate, expiring_soon

__all__ = ["Offer", "classify_offer", "deduplicate", "expiring_soon"]
__version__ = "0.1.0"
