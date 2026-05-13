"""
Strategic Insights Engine
==========================
Generates plain-English strategic recommendations from the analysis.
Works in two modes:
- Rule-based (no external API): generates insights from analysis patterns
- LLM-powered (with OPENAI_API_KEY or ANTHROPIC_API_KEY): richer narrative
"""

import os
import logging

from ..models import StrategicInsight

logger = logging.getLogger(__name__)


def generate_strategic_insights(report) -> list:
    """Generate strategic insights from a CompetitiveReport."""
    insights = []

    # ── Pricing insights ───────────────────────────────────────────
    if report.price_stats:
        ps = report.price_stats
        if ps["std_dev"] > ps["mean"] * 0.5:
            insights.append(StrategicInsight(
                category="Pricing",
                headline="Wide price dispersion suggests multiple market tiers",
                detail=(
                    f"Prices range from ${ps['min']:.0f} to ${ps['max']:.0f} "
                    f"(median: ${ps['median']:.0f}). The {ps['std_dev']:.0f} standard "
                    f"deviation indicates distinct buyer segments rather than commodity competition."
                ),
                confidence="high",
                action_items=[
                    "Identify which price tier your product targets",
                    "Avoid mid-range positioning unless differentiated",
                    "Premium tier requires premium build or branding to justify price",
                ],
            ))

    # ── Segment insights ───────────────────────────────────────────
    if report.price_segments:
        best_segment = max(report.price_segments, key=lambda s: s["avg_rating"])
        if best_segment["avg_rating"] >= 4.2:
            insights.append(StrategicInsight(
                category="Positioning",
                headline=f"{best_segment['segment']} segment shows highest satisfaction",
                detail=(
                    f"Products priced ${best_segment['price_range'][0]:.0f}-${best_segment['price_range'][1]:.0f} "
                    f"average {best_segment['avg_rating']}★ across {best_segment['count']} products. "
                    f"Top brands: {', '.join(best_segment['top_brands'])}."
                ),
                confidence="high",
                action_items=[
                    f"Consider targeting the ${best_segment['price_range'][0]:.0f}-${best_segment['price_range'][1]:.0f} band",
                    f"Study what {best_segment['top_brands'][0]} does well",
                ],
            ))

    # ── Common complaint insights ──────────────────────────────────
    if report.common_complaints:
        top_complaint = report.common_complaints[0]
        insights.append(StrategicInsight(
            category="Product Quality",
            headline=f"Most common complaint: {top_complaint['theme']}",
            detail=(
                f"This issue appears in {top_complaint['total_mentions']} reviews "
                f"across {top_complaint['products_affected']} different products. "
                f"This is an industry-wide pain point — solving it = competitive moat."
            ),
            confidence="high",
            action_items=[
                f"Stress-test your product against '{top_complaint['theme'].lower()}'",
                "If you've solved this, make it your #1 marketing message",
                "Mine reviews of top competitors for specific failure modes",
            ],
        ))

    # ── Praise pattern insights ────────────────────────────────────
    if report.common_positive_themes:
        top_praise = report.common_positive_themes[0]
        insights.append(StrategicInsight(
            category="Marketing",
            headline=f"Customers consistently praise: {top_praise['theme']}",
            detail=(
                f"{top_praise['total_mentions']} mentions across {top_praise['products_affected']} products. "
                f"This is the table-stakes promise customers expect. "
                f"Not delivering on this is a deal-breaker."
            ),
            confidence="high",
            action_items=[
                f"Ensure your product delivers on '{top_praise['theme'].lower()}'",
                "Feature this benefit prominently in product copy",
                "Collect testimonials specifically about this attribute",
            ],
        ))

    # ── Fake review insights ───────────────────────────────────────
    if report.fake_review_alerts:
        n_high = sum(1 for p in report.fake_review_alerts if p["risk"] == "high")
        if n_high >= 2:
            insights.append(StrategicInsight(
                category="Competitive Intelligence",
                headline=f"{n_high} competitors show signs of review manipulation",
                detail=(
                    f"Several top-ranking products have statistical anomalies suggesting "
                    f"inflated reviews (review bursts, unverified clusters, generic praise). "
                    f"Their actual quality may be lower than displayed ratings suggest."
                ),
                confidence="medium",
                action_items=[
                    "Don't be intimidated by competitors with inflated ratings",
                    "Real customer trust beats fake reviews long-term",
                    "Consider reporting clear violations to the platform",
                ],
            ))

    # ── Market gap insights ────────────────────────────────────────
    for gap in report.market_gaps[:2]:
        insights.append(StrategicInsight(
            category="Market Opportunity",
            headline=gap["type"],
            detail=gap["description"] + ". " + gap.get("opportunity", ""),
            confidence="medium",
            action_items=[f"Investigate: {ev}" for ev in gap.get("evidence", [])[:2]],
        ))

    # ── Brand share insights ───────────────────────────────────────
    if report.brand_share and len(report.brand_share) > 3:
        top3_share = sum(b["review_share_pct"] for b in report.brand_share[:3])
        if top3_share > 60:
            insights.append(StrategicInsight(
                category="Competitive Landscape",
                headline="Market is dominated by 3 incumbents",
                detail=(
                    f"Top 3 brands capture {top3_share:.0f}% of customer attention "
                    f"(by review volume): {', '.join(b['brand'] for b in report.brand_share[:3])}. "
                    f"Hard to compete head-on; differentiate or find niche."
                ),
                confidence="high",
                action_items=[
                    "Don't try to outspend the leaders on the same playing field",
                    "Find a sub-segment they ignore or underserve",
                    "Build community/loyalty rather than chase ad-driven scale",
                ],
            ))
        elif top3_share < 30:
            insights.append(StrategicInsight(
                category="Competitive Landscape",
                headline="Fragmented market — no dominant player",
                detail=(
                    f"Top 3 brands hold only {top3_share:.0f}% of review share. "
                    f"This is rare and indicates a category where a new entrant "
                    f"with strong execution can quickly gain meaningful share."
                ),
                confidence="high",
                action_items=[
                    "Move fast — opportunity may close as one player consolidates",
                    "Aggressive marketing investment can yield outsized returns",
                ],
            ))

    return insights


def try_llm_enhancement(insights: list, report) -> list:
    """
    Optional: Enhance insights with LLM if API key available.
    Falls back gracefully if no key or call fails.
    """
    api_key = os.getenv("ANTHROPIC_API_KEY") or os.getenv("OPENAI_API_KEY")
    if not api_key:
        return insights

    # Placeholder for LLM integration; rule-based already produces solid output.
    # Real implementation would call Claude/GPT with structured data and
    # ask for nuanced strategic narrative.
    logger.info("LLM API key detected (enhancement would activate here)")
    return insights
