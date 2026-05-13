"""
Competitive Positioning Analysis
=================================
Maps the competitive landscape: positioning matrix, market gaps,
brand share, and identification of underserved segments.
"""

import logging
import statistics
from collections import Counter, defaultdict

logger = logging.getLogger(__name__)


def positioning_matrix(products: list) -> list:
    """
    Build a price-vs-rating positioning matrix.
    Returns each product as a point in the 2D space with quadrant labels.
    """
    if not products:
        return []

    prices = [p.selling_price for p in products if p.selling_price > 0]
    ratings = [p.rating for p in products if p.rating > 0]
    if not prices or not ratings:
        return []

    price_median = statistics.median(prices)
    rating_median = statistics.median(ratings)

    points = []
    for p in products:
        if p.selling_price <= 0 or p.rating <= 0:
            continue

        # Quadrant classification
        high_price = p.selling_price > price_median
        high_rating = p.rating > rating_median

        if high_price and high_rating:
            quadrant = "Premium Quality"
        elif high_price and not high_rating:
            quadrant = "Overpriced"
        elif not high_price and high_rating:
            quadrant = "Value Champions"
        else:
            quadrant = "Low-end"

        points.append({
            "product": p.name,
            "brand": p.brand,
            "platform": p.platform,
            "price": p.selling_price,
            "rating": p.rating,
            "reviews": p.review_count,
            "quadrant": quadrant,
        })

    return points


def brand_share(products: list) -> list:
    """Compute share of voice by brand (count + review volume)."""
    brand_data = defaultdict(lambda: {"products": 0, "reviews": 0, "avg_rating": []})

    for p in products:
        brand_data[p.brand]["products"] += 1
        brand_data[p.brand]["reviews"] += p.review_count
        if p.rating > 0:
            brand_data[p.brand]["avg_rating"].append(p.rating)

    total_reviews = sum(d["reviews"] for d in brand_data.values())
    total_products = sum(d["products"] for d in brand_data.values())

    result = []
    for brand, data in brand_data.items():
        result.append({
            "brand": brand,
            "products": data["products"],
            "product_share_pct": round(data["products"] / total_products * 100, 1) if total_products else 0,
            "total_reviews": data["reviews"],
            "review_share_pct": round(data["reviews"] / total_reviews * 100, 1) if total_reviews else 0,
            "avg_rating": round(statistics.mean(data["avg_rating"]), 2) if data["avg_rating"] else 0,
        })

    return sorted(result, key=lambda x: -x["review_share_pct"])


def top_performers(products: list, n: int = 10) -> list:
    """Top performers by composite score (rating × log(reviews))."""
    import math
    scored = []
    for p in products:
        if p.rating <= 0 or p.review_count <= 0:
            continue
        score = p.rating * math.log10(p.review_count + 1)
        scored.append({
            "name": p.name,
            "brand": p.brand,
            "platform": p.platform,
            "price": p.selling_price,
            "rating": p.rating,
            "reviews": p.review_count,
            "composite_score": round(score, 2),
            "fake_review_risk": p.fake_review_risk,
        })

    return sorted(scored, key=lambda x: -x["composite_score"])[:n]


def find_market_gaps(products: list) -> list:
    """
    Identify gaps in the competitive landscape:
    - Price-quality combinations underserved
    - Feature combinations rare/absent
    """
    gaps = []

    # Gap 1: High-rated products at premium prices but low review count = recent/new
    high_rated_low_volume = [
        p for p in products
        if p.rating >= 4.3 and p.review_count < 100
    ]
    if high_rated_low_volume:
        gaps.append({
            "type": "Emerging High-Quality Products",
            "description": f"{len(high_rated_low_volume)} products with strong ratings (4.3+) but low review volume",
            "evidence": [p.name for p in high_rated_low_volume[:3]],
            "opportunity": "These may be emerging competitors; monitor closely",
        })

    # Gap 2: Brands with consistently high ratings but few products
    brand_counts = Counter([p.brand for p in products])
    brand_ratings = defaultdict(list)
    for p in products:
        if p.rating > 0:
            brand_ratings[p.brand].append(p.rating)

    underserved_brands = []
    for brand, count in brand_counts.items():
        if count <= 2 and brand_ratings[brand]:
            avg_r = statistics.mean(brand_ratings[brand])
            if avg_r >= 4.4:
                underserved_brands.append((brand, avg_r))

    if underserved_brands:
        gaps.append({
            "type": "Niche Brand Excellence",
            "description": f"{len(underserved_brands)} brands have high ratings but limited presence",
            "evidence": [f"{b} ({r:.1f}★)" for b, r in underserved_brands[:3]],
            "opportunity": "Niche players outperforming on quality with limited reach",
        })

    # Gap 3: Low-rated category leaders (incumbent vulnerability)
    high_volume = sorted(products, key=lambda p: -p.review_count)[:10]
    vulnerable_leaders = [p for p in high_volume if p.rating < 4.0]
    if vulnerable_leaders:
        gaps.append({
            "type": "Vulnerable Market Leaders",
            "description": f"{len(vulnerable_leaders)} high-volume products with sub-par ratings",
            "evidence": [f"{p.name} ({p.rating}★, {p.review_count:,} reviews)" for p in vulnerable_leaders[:3]],
            "opportunity": "Established competitors with quality issues; opportunity to win their customers",
        })

    return gaps
