"""
Review Intelligence
====================
Extract themes, detect sentiment, and identify suspicious review patterns.
Works with rule-based methods (no external API needed); upgrades to LLM
when available.
"""

import logging
import re
import statistics
from collections import Counter, defaultdict
from datetime import datetime

logger = logging.getLogger(__name__)


# Theme keywords for rule-based extraction
POSITIVE_KEYWORDS = {
    "sound_quality": ["sound", "audio", "bass", "clear", "crisp", "treble"],
    "battery_life": ["battery", "charge", "lasts", "hours", "all day", "long life"],
    "build_quality": ["build", "quality", "durable", "solid", "premium", "sturdy", "well made"],
    "comfort": ["comfortable", "fit", "snug", "lightweight", "soft"],
    "design": ["design", "stylish", "sleek", "beautiful", "elegant", "look"],
    "value": ["value", "money", "price", "worth", "affordable", "cheap"],
    "ease_of_use": ["easy", "simple", "intuitive", "user friendly", "pair", "setup"],
    "features": ["feature", "function", "noise cancel", "anc", "fast charging"],
    "connectivity": ["connect", "bluetooth", "stable", "pairing", "range"],
    "delivery": ["delivery", "packaging", "arrived", "fast shipping"],
}

NEGATIVE_KEYWORDS = {
    "battery_problems": ["battery dies", "no charge", "stopped charging", "drains fast",
                         "battery problem", "won't charge", "doesn't hold charge"],
    "build_issues": ["broke", "cracked", "cheap", "flimsy", "fragile", "fell apart",
                     "stopped working", "defective"],
    "connectivity_problems": ["disconnect", "drops connection", "won't pair",
                              "bluetooth issue", "wont connect"],
    "comfort_issues": ["uncomfortable", "hurts", "falls out", "too tight", "doesn't fit"],
    "sound_problems": ["distorted", "no bass", "tinny", "static", "muffled"],
    "fake_misleading": ["fake", "scam", "not as advertised", "misleading", "false"],
    "customer_service": ["customer service", "no response", "support", "warranty",
                         "refund", "no help"],
    "price_complaints": ["overpriced", "not worth", "waste of money", "ripoff"],
    "durability": ["broke after", "stopped after", "died after", "worked for"],
    "compatibility": ["doesn't work with", "incompatible", "compatibility"],
}


def _extract_themes(reviews: list, keyword_map: dict) -> dict:
    """Extract themes from review texts using keyword matching."""
    theme_counts = Counter()
    theme_quotes = defaultdict(list)

    for review in reviews:
        text = (review.body + " " + review.title).lower()
        for theme, keywords in keyword_map.items():
            for kw in keywords:
                if kw in text:
                    theme_counts[theme] += 1
                    if len(theme_quotes[theme]) < 3:
                        theme_quotes[theme].append(review.body[:140])
                    break

    return {theme: {"count": count, "examples": theme_quotes[theme]}
            for theme, count in theme_counts.most_common()}


def analyze_product_reviews(product) -> None:
    """Analyze a single product's reviews; mutates the product."""
    if not product.reviews:
        return

    pos_reviews = [r for r in product.reviews if r.rating >= 4]
    neg_reviews = [r for r in product.reviews if r.rating <= 2]

    pos_themes = _extract_themes(pos_reviews, POSITIVE_KEYWORDS)
    neg_themes = _extract_themes(neg_reviews, NEGATIVE_KEYWORDS)

    product.positive_themes = [
        {"theme": _humanize_theme(t), "mentions": data["count"],
         "examples": data["examples"]}
        for t, data in list(pos_themes.items())[:5]
    ]
    product.negative_themes = [
        {"theme": _humanize_theme(t), "mentions": data["count"],
         "examples": data["examples"]}
        for t, data in list(neg_themes.items())[:5]
    ]

    # Simple sentiment score: weighted average rating, normalized to -1..1
    ratings = [r.rating for r in product.reviews]
    avg = statistics.mean(ratings)
    product.sentiment_score = round((avg - 3) / 2, 2)


def _humanize_theme(theme_key: str) -> str:
    return theme_key.replace("_", " ").title()


def detect_fake_reviews(product) -> None:
    """Detect suspicious review patterns; mutates product.fake_review_risk."""
    if not product.reviews or len(product.reviews) < 5:
        product.fake_review_risk = "low"
        return

    signals = []
    score = 0

    # Signal 1: Disproportionate 5-star ratings (>80%)
    five_star = sum(1 for r in product.reviews if r.rating == 5)
    pct_5star = five_star / len(product.reviews) * 100
    if pct_5star > 85:
        signals.append(f"{pct_5star:.0f}% of reviews are 5-star (unusually high)")
        score += 2

    # Signal 2: Few unverified purchases
    unverified = sum(1 for r in product.reviews if not r.verified_purchase)
    pct_unverified = unverified / len(product.reviews) * 100
    if pct_unverified > 40:
        signals.append(f"{pct_unverified:.0f}% reviews lack verified purchase badge")
        score += 2

    # Signal 3: Review bursts (many reviews on same/adjacent days)
    date_counts = Counter(r.date for r in product.reviews if r.date)
    if date_counts:
        max_burst = date_counts.most_common(1)[0][1]
        if max_burst >= 5 and max_burst / len(product.reviews) > 0.20:
            signals.append(f"{max_burst} reviews posted on a single day")
            score += 3

    # Signal 4: Very short generic 5-star reviews
    short_generic = sum(
        1 for r in product.reviews
        if r.rating == 5 and len(r.body) < 60
    )
    if short_generic >= 5 and short_generic / len(product.reviews) > 0.30:
        signals.append(f"{short_generic} short, generic 5-star reviews")
        score += 2

    # Signal 5: Rating-review_count mismatch
    if product.review_count > 5000 and product.rating >= 4.7:
        signals.append("Very high rating with very high review count (rare combination)")
        score += 1

    if score >= 5:
        product.fake_review_risk = "high"
    elif score >= 3:
        product.fake_review_risk = "medium"
    else:
        product.fake_review_risk = "low"

    product.fake_review_signals = signals


def aggregate_themes(products: list, theme_type: str = "positive") -> list:
    """Aggregate themes across all products."""
    theme_counter = Counter()
    theme_products = defaultdict(set)

    attr = "positive_themes" if theme_type == "positive" else "negative_themes"

    for p in products:
        themes = getattr(p, attr, [])
        for t in themes:
            name = t["theme"] if isinstance(t, dict) else t
            mentions = t.get("mentions", 1) if isinstance(t, dict) else 1
            theme_counter[name] += mentions
            theme_products[name].add(p.name)

    return [
        {
            "theme": name,
            "total_mentions": count,
            "products_affected": len(theme_products[name]),
        }
        for name, count in theme_counter.most_common(10)
    ]


def sentiment_by_brand(products: list) -> dict:
    """Compute average sentiment score by brand."""
    brand_sentiments = defaultdict(list)
    brand_ratings = defaultdict(list)
    for p in products:
        if p.sentiment_score is not None:
            brand_sentiments[p.brand].append(p.sentiment_score)
        if p.rating > 0:
            brand_ratings[p.brand].append(p.rating)

    result = {}
    for brand, sentiments in brand_sentiments.items():
        if len(sentiments) >= 2:
            result[brand] = {
                "avg_sentiment": round(statistics.mean(sentiments), 2),
                "avg_rating": round(statistics.mean(brand_ratings[brand]), 2),
                "product_count": len(sentiments),
            }
    return dict(sorted(result.items(), key=lambda x: -x[1]["avg_sentiment"]))
