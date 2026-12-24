from __future__ import annotations

from dataclasses import asdict, dataclass, field
from datetime import datetime
from typing import Any


@dataclass
class Offer:
    title: str
    provider: str = ""
    category: str = "Other"
    description: str = ""
    official_url: str = ""
    original_price: str | None = None
    conditions: str = ""
    deadline: str | None = None
    tier: str | None = None
    requires_card: bool | None = None
    requires_identity: bool | None = None
    auto_renewal: bool | None = None
    geo_restricted: bool | None = None
    new_users_only: bool | None = None
    source_url: str = ""
    last_verified_at: str | None = None
    extra: dict[str, Any] = field(default_factory=dict)

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Offer":
        known = {name for name in cls.__dataclass_fields__ if name != "extra"}
        values = {key: value for key, value in data.items() if key in known}
        values["extra"] = {key: value for key, value in data.items() if key not in known}
        if not values.get("title"):
            raise ValueError("each offer needs a title")
        return cls(**values)

    def to_dict(self) -> dict[str, Any]:
        data = asdict(self)
        extra = data.pop("extra")
        data.update(extra)
        return {key: value for key, value in data.items() if value not in (None, "", {})}

    def deadline_dt(self) -> datetime | None:
        if not self.deadline:
            return None
        try:
            return datetime.fromisoformat(self.deadline.replace("Z", "+00:00"))
        except ValueError:
            return None

    def trap_warnings(self) -> list[str]:
        warnings = []
        if self.requires_card:
            warnings.append("bank card required")
        if self.requires_identity:
            warnings.append("identity verification required")
        if self.auto_renewal:
            warnings.append("automatic renewal")
        if self.geo_restricted:
            warnings.append("geographic restriction")
        if self.new_users_only:
            warnings.append("new users only")
        return warnings
