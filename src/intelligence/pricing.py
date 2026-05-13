"""
Pricing Intelligence
=====================
Analyze competitor pricing: distribution, segments, gaps, and outliers.
"""

import logging
import statistics
from collections import Counter

logger = logging.getLogger(__name__)


def analyze_pricing(products: list) -> dict:
    """Comprehensive pricing analysis."""
    prices = [p.selling_price for p in products if p.selling_price > 0]
    if not prices:
        return {}

    n = len(prices)
    sorted_prices = sorted(prices)

    return {
        "count": n,
        "mean": round(statistics.mean(prices), 2),
        "median": round(statistics.median(prices), 2),
        "std_dev": round(statistics.stdev(prices), 2) if n > 1 else 0,
        "min": round(min(prices), 2),
        "max": round(max(prices), 2),
        "p25": round(sorted_prices[n // 4], 2),
        "p75": round(sorted_prices[3 * n // 4], 2),
    }


def identify_price_segments(products: list) -> list:
    """Group products into price segments (budget / mid / premium)."""
    prices = sorted([p.selling_price for p in products if p.selling_price > 0])
    if not prices:
        return []

    n = len(prices)
    p33 = prices[n // 3]
    p66 = prices[2 * n // 3]

    segments = {"Budget": [], "Mid-range": [], "Premium": []}
    for p in products:
        if p.selling_price <= p33:
            segments["Budget"].append(p)
        elif p.selling_price <= p66:
            segments["Mid-range"].append(p)
        else:
            segments["Premium"].append(p)

    result = []
    for seg_name, seg_products in segments.items():
        if not seg_products:
            continue
        seg_prices = [p.selling_price for p in seg_products]
        seg_ratings = [p.rating for p in seg_products if p.rating > 0]
        result.append({
            "segment": seg_name,
            "count": len(seg_products),
            "price_range": [round(min(seg_prices), 2), round(max(seg_prices), 2)],
            "avg_price": round(statistics.mean(seg_prices), 2),
            "avg_rating": round(statistics.mean(seg_ratings), 2) if seg_ratings else 0,
            "total_reviews": sum(p.review_count for p in seg_products),
            "top_brands": [b for b, _ in Counter([p.brand for p in seg_products]).most_common(3)],
        })

    return result


def find_price_gaps(products: list) -> list:
    """Find price bands with low competition."""
    prices = sorted([p.selling_price for p in products if p.selling_price > 0])
    if len(prices) < 5:
        return []

    # Create 10 buckets across the price range
    p_min, p_max = min(prices), max(prices)
    bucket_size = (p_max - p_min) / 10
    if bucket_size <= 0:
        return []

    buckets = [0] * 10
    for p in prices:
        idx = min(int((p - p_min) / bucket_size), 9)
        buckets[idx] += 1

    avg_density = len(prices) / 10
    gaps = []
    for i, count in enumerate(buckets):
        if count < avg_density * 0.5 and count <= 2:
            low = p_min + i * bucket_size
            high = low + bucket_size
            gaps.append({
                "price_band": [round(low, 2), round(high, 2)],
                "competitors_in_band": count,
                "opportunity": "Low competition in this price range",
            })

    return gaps[:5]
