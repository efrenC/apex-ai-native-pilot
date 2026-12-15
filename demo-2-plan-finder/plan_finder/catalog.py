"""Plan catalog, serviceability and recommendation rules for the Apex Plan Finder.

Prices and eligibility come only from data files (standard SD-5), never from model text.
In the pilot, `load_addresses` is replaced by a read-only adapter over Apex's
serviceability system of record (standard AP-2).
"""

from __future__ import annotations

import hashlib
import json
import re
from dataclasses import dataclass
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parents[2] / "data"
CHECKOUT_BASE = "https://shop.apex.example/checkout"

NEED_TO_MIN_TIER = {
    "streaming": 1,
    "browsing": 1,
    "work_from_home": 2,
    "video_calls": 2,
    "gaming": 3,
    "large_files": 3,
    "creator": 3,
}

DISCLOSURE = (
    "Promotional price applies for 12 months, then the regular price applies. "
    "Prices exclude taxes and fees. Speeds are maximum wired speeds; actual speeds vary. "
    "See the broadband facts label for this address at checkout."
)


@dataclass(frozen=True)
class Plan:
    id: str
    name: str
    speed_mbps: int
    promo_price: float
    promo_months: int
    regular_price: float
    good_for: str
    max_household: int
    tier_rank: int

    def first_year_cost(self) -> float:
        return self.promo_price * self.promo_months

    def two_year_cost(self) -> float:
        return self.first_year_cost() + self.regular_price * (24 - self.promo_months)

    def to_dict(self) -> dict:
        return {
            "plan_id": self.id,
            "name": self.name,
            "speed_mbps": self.speed_mbps,
            "promo_price_per_month": self.promo_price,
            "promo_months": self.promo_months,
            "regular_price_per_month": self.regular_price,
            "good_for": self.good_for,
            "two_year_cost": self.two_year_cost(),
        }


def _load(name: str) -> dict:
    return json.loads((DATA_DIR / name).read_text(encoding="utf-8"))


def load_catalog() -> dict:
    """Return the raw plan catalog."""
    return _load("plans.json")


def load_plans() -> dict[str, Plan]:
    """Return internet plans keyed by plan id."""
    return {p["id"]: Plan(**p) for p in load_catalog()["internet_plans"]}


def load_addresses() -> list[dict]:
    """Return the sample serviceability records."""
    return _load("addresses.json")["addresses"]


def _norm(text: str) -> str:
    return re.sub(r"[^a-z0-9]", "", text.lower())


def address_key(line1: str, zip_code: str) -> str:
    """Hashed address key for logs (standard SD-1)."""
    return hashlib.sha256(f"{_norm(line1)}|{zip_code}".encode()).hexdigest()[:12]


def find_address(line1: str, zip_code: str) -> dict | None:
    """Match an address by street line and ZIP. Returns None if unknown.

    Matching ignores case, spaces and punctuation. The shopper's input may add
    detail after the known street line (e.g. a unit number), but may not be
    shorter than it: "12" must never match "12 Maple Ave".
    """
    target = _norm(line1)
    for rec in load_addresses():
        known = _norm(rec["line1"])
        if rec["zip"] == zip_code.strip() and target.startswith(known):
            return rec
    return None


def eligible_plans(tier: str) -> list[Plan]:
    """Plans orderable at an availability tier, slowest first."""
    plans = load_plans()
    ids = load_catalog()["availability_tiers"].get(tier, [])
    return sorted((plans[i] for i in ids), key=lambda p: p.tier_rank)


def required_rank(household_size: int, needs: list[str]) -> int:
    """Smallest plan tier that fits the household size and stated needs."""
    plans = sorted(load_plans().values(), key=lambda p: p.tier_rank)
    size_rank = next(p.tier_rank for p in plans if household_size <= p.max_household)
    need_rank = max([NEED_TO_MIN_TIER.get(n, 1) for n in needs] or [1])
    return max(size_rank, need_rank)


def recommend(tier: str, household_size: int, needs: list[str]) -> tuple[Plan | None, str]:
    """Pick the best-fit eligible plan and explain the choice.

    Rule: the cheapest plan that is fast enough for the household. If nothing
    offered at the address is fast enough, offer the fastest one and say so.
    """
    options = eligible_plans(tier)
    if not options:
        return None, "Apex does not serve this address yet."
    want = required_rank(household_size, needs)
    fits = [p for p in options if p.tier_rank >= want]
    if fits:
        pick = fits[0]
        uses = ", ".join(needs) or "everyday use"
        return pick, f"{pick.name} is the smallest plan that fits {household_size} people and {uses}."
    pick = options[-1]
    return pick, (
        f"The ideal plan for this household is not available at this address; "
        f"{pick.name} is the fastest plan offered here."
    )


def mobile_quote(lines: int) -> dict | None:
    """Price Apex Mobile lines; only valid alongside an internet plan."""
    if lines <= 0:
        return None
    mobile = load_catalog()["mobile"]
    return {
        "name": mobile["name"],
        "lines": lines,
        "price_per_line": mobile["price_per_line"],
        "monthly_total": mobile["price_per_line"] * lines,
        "rule": mobile["rule"],
    }


def checkout_url(plan_id: str, addr_key: str, mobile_lines: int, source: str) -> str:
    """Hand-off link into Apex's own checkout, cart pre-filled (no PII in the URL)."""
    return f"{CHECKOUT_BASE}?plan={plan_id}&addr={addr_key}&lines={mobile_lines}&src={source}"
