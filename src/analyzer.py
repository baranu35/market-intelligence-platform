"""
Market Intelligence Analyzer
=============================
Orchestrates all intelligence modules to produce a complete
competitive intelligence report.
"""

import logging
import statistics
from collections import Counter

from .models import CompetitiveReport
from .intelligence import pricing, reviews, competition, ai_insights

logger = logging.getLogger(__name__)


class MarketAnalyzer:
    """
    Run a complete competitive analysis on a list of products.

    Usage:
        analyzer = MarketAnalyzer(products, category="Bluetooth Earbuds")
        report = analyzer.analyze()
    """

    def __init__(self, products: list, category: str = ""):
        self.products = products
        self.category = category
        self.report = CompetitiveReport(
            category=category,
            platforms=list(set(p.platform for p in products)),
        )

    def analyze(self) -> CompetitiveReport:
        logger.info(f"Analyzing {len(self.products)} products in {self.category}")

        # Step 1: Per-product review analysis
        for product in self.products:
            reviews.analyze_product_reviews(product)
            reviews.detect_fake_reviews(product)

        # Step 2: Aggregate metadata
        self.report.products = self.products
        self.report.products_analyzed = len(self.products)
        self.report.reviews_analyzed = sum(len(p.reviews) for p in self.products)

        # Step 3: Pricing intelligence
        self.report.price_stats = pricing.analyze_pricing(self.products)
        self.report.price_segments = pricing.identify_price_segments(self.products)

        # Step 4: Quality/rating analysis
        self._compute_rating_distribution()
        self._compute_top_rated()

        # Step 5: Review intelligence aggregation
        self.report.common_positive_themes = reviews.aggregate_themes(self.products, "positive")
        self.report.common_complaints = reviews.aggregate_themes(self.products, "negative")
        self.report.sentiment_by_brand = reviews.sentiment_by_brand(self.products)
        self._compute_fake_alerts()

        # Step 6: Competitive positioning
        self.report.positioning_matrix = competition.positioning_matrix(self.products)
        self.report.brand_share = competition.brand_share(self.products)
        self.report.top_performers = competition.top_performers(self.products)
        self.report.market_gaps = competition.find_market_gaps(self.products)

        # Step 7: Strategic insights (rule-based, optional LLM enhancement)
        self.report.strategic_insights = ai_insights.generate_strategic_insights(self.report)
        self.report.strategic_insights = ai_insights.try_llm_enhancement(
            self.report.strategic_insights, self.report
        )
        self.report.recommendations = self._summarize_recommendations()

        logger.info(f"Analysis complete: {len(self.report.strategic_insights)} insights generated")
        return self.report

    def _compute_rating_distribution(self):
        buckets = {"5.0": 0, "4.0-4.9": 0, "3.0-3.9": 0, "2.0-2.9": 0, "1.0-1.9": 0}
        for p in self.products:
            if p.rating >= 5.0:
                buckets["5.0"] += 1
            elif p.rating >= 4.0:
                buckets["4.0-4.9"] += 1
            elif p.rating >= 3.0:
                buckets["3.0-3.9"] += 1
            elif p.rating >= 2.0:
                buckets["2.0-2.9"] += 1
            elif p.rating >= 1.0:
                buckets["1.0-1.9"] += 1
        self.report.rating_distribution = buckets

    def _compute_top_rated(self):
        rated = [p for p in self.products if p.rating > 0 and p.review_count >= 50]
        rated.sort(key=lambda p: (-p.rating, -p.review_count))
        self.report.top_rated = [
            {"name": p.name, "brand": p.brand, "rating": p.rating,
             "reviews": p.review_count, "price": p.selling_price}
            for p in rated[:10]
        ]
        rated.sort(key=lambda p: (p.rating, -p.review_count))
        self.report.poorly_rated = [
            {"name": p.name, "brand": p.brand, "rating": p.rating,
             "reviews": p.review_count, "price": p.selling_price}
            for p in rated[:5]
        ]

    def _compute_fake_alerts(self):
        alerts = []
        for p in self.products:
            if p.fake_review_risk in ("high", "medium"):
                alerts.append({
                    "name": p.name,
                    "brand": p.brand,
                    "platform": p.platform,
                    "rating": p.rating,
                    "review_count": p.review_count,
                    "risk": p.fake_review_risk,
                    "signals": p.fake_review_signals,
                })
        alerts.sort(key=lambda x: (-1 if x["risk"] == "high" else 0, -x["review_count"]))
        self.report.fake_review_alerts = alerts

    def _summarize_recommendations(self) -> list:
        recs = []
        for insight in self.report.strategic_insights:
            for action in insight.action_items[:1]:
                recs.append({
                    "category": insight.category,
                    "recommendation": action,
                    "rationale": insight.headline,
                })
        return recs[:8]
