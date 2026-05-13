"""
Data Models
============
Core data structures for the Market Intelligence Platform.
"""

from dataclasses import dataclass, field, asdict
from datetime import datetime
from typing import Optional


@dataclass
class Review:
    """A single product review."""
    rating: int                    # 1-5
    title: str = ""
    body: str = ""
    date: str = ""                 # ISO format
    verified_purchase: bool = True
    helpful_votes: int = 0
    reviewer_id: str = ""

    def to_dict(self) -> dict:
        return asdict(self)


@dataclass
class Product:
    """A competitor product with all relevant data."""
    # Identification
    product_id: str
    name: str
    brand: str
    platform: str                  # "Amazon", "Flipkart", "Shopify", etc.
    url: str = ""
    image_url: str = ""

    # Pricing
    selling_price: float = 0.0
    list_price: float = 0.0        # MRP / Original price
    currency: str = "USD"
    discount_pct: float = 0.0

    # Performance
    rating: float = 0.0            # 0.0 - 5.0
    review_count: int = 0
    rank: Optional[int] = None     # category rank if available
    units_sold_estimate: Optional[int] = None

    # Content
    category: str = ""
    subcategory: str = ""
    description: str = ""
    bullet_points: list = field(default_factory=list)
    features: dict = field(default_factory=dict)

    # Reviews
    reviews: list = field(default_factory=list)  # list[Review]

    # Computed (set by analyzers)
    sentiment_score: float = 0.0   # -1.0 to 1.0
    positive_themes: list = field(default_factory=list)
    negative_themes: list = field(default_factory=list)
    fake_review_risk: str = "low"  # low / medium / high
    fake_review_signals: list = field(default_factory=list)

    # Metadata
    scraped_at: str = ""

    def __post_init__(self):
        if not self.scraped_at:
            self.scraped_at = datetime.now().isoformat()
        if self.list_price and self.selling_price and self.list_price > self.selling_price:
            self.discount_pct = round((self.list_price - self.selling_price) / self.list_price * 100, 1)

    def to_dict(self) -> dict:
        d = asdict(self)
        d["reviews"] = [r if isinstance(r, dict) else r.to_dict() for r in self.reviews]
        return d


@dataclass
class MarketGap:
    """An identified gap in the competitive landscape."""
    gap_type: str                  # "price_band", "feature", "rating", "quality"
    description: str
    opportunity_size: str          # "small", "medium", "large"
    evidence: list = field(default_factory=list)


@dataclass
class StrategicInsight:
    """An AI-generated strategic insight."""
    category: str                  # "pricing", "quality", "positioning", "marketing"
    headline: str
    detail: str
    confidence: str = "medium"     # low / medium / high
    action_items: list = field(default_factory=list)


@dataclass
class CompetitiveReport:
    """The complete competitive intelligence report."""
    # Metadata
    category: str = ""
    platforms: list = field(default_factory=list)
    generated_at: str = ""
    products_analyzed: int = 0
    reviews_analyzed: int = 0

    # Products
    products: list = field(default_factory=list)

    # Pricing analysis
    price_stats: dict = field(default_factory=dict)
    price_segments: list = field(default_factory=list)

    # Quality analysis
    rating_distribution: dict = field(default_factory=dict)
    top_rated: list = field(default_factory=list)
    poorly_rated: list = field(default_factory=list)

    # Review intelligence
    common_positive_themes: list = field(default_factory=list)
    common_complaints: list = field(default_factory=list)
    sentiment_by_brand: dict = field(default_factory=dict)
    fake_review_alerts: list = field(default_factory=list)

    # Competition
    brand_share: list = field(default_factory=list)
    top_performers: list = field(default_factory=list)
    market_gaps: list = field(default_factory=list)
    positioning_matrix: list = field(default_factory=list)

    # Strategy
    strategic_insights: list = field(default_factory=list)
    recommendations: list = field(default_factory=list)

    def __post_init__(self):
        if not self.generated_at:
            self.generated_at = datetime.now().isoformat()
