"""
Interactive HTML Dashboard
===========================
Premium, SaaS-grade competitive intelligence dashboard.
Self-contained single file. Opens in any browser.
"""

import json
import os
import logging
from datetime import datetime
from dataclasses import asdict

logger = logging.getLogger(__name__)


class DashboardBuilder:
    """Build a premium HTML dashboard from a CompetitiveReport."""

    def __init__(self, output_dir: str = "output"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def build(self, report, filename: str = None) -> str:
        if filename is None:
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = os.path.join(self.output_dir, f"intelligence_dashboard_{ts}.html")

        html = self._render(report)
        with open(filename, "w", encoding="utf-8") as f:
            f.write(html)

        logger.info(f"Dashboard: {filename}")
        return filename

    def _prepare_chart_data(self, report):
        # Positioning matrix scatter
        matrix = report.positioning_matrix
        quadrants = {
            "Premium Quality": {"x": [], "y": [], "text": [], "size": []},
            "Value Champions": {"x": [], "y": [], "text": [], "size": []},
            "Overpriced": {"x": [], "y": [], "text": [], "size": []},
            "Low-end": {"x": [], "y": [], "text": [], "size": []},
        }
        for pt in matrix:
            q = pt["quadrant"]
            if q in quadrants:
                quadrants[q]["x"].append(pt["price"])
                quadrants[q]["y"].append(pt["rating"])
                quadrants[q]["text"].append(f"{pt['brand']}<br>{pt['product'][:40]}<br>${pt['price']} · {pt['rating']}★ · {pt['reviews']:,} reviews")
                quadrants[q]["size"].append(min(40, max(8, (pt["reviews"] or 1) ** 0.3)))

        # Price distribution
        prices = [p.selling_price for p in report.products if p.selling_price > 0]

        # Rating distribution
        rating_buckets = report.rating_distribution

        # Brand share
        brand_data = report.brand_share[:8]

        # Themes
        pos_themes = report.common_positive_themes[:8]
        neg_themes = report.common_complaints[:8]

        # Top performers chart
        top = report.top_performers[:10]

        return {
            "quadrants": quadrants,
            "prices": prices,
            "rating_buckets": rating_buckets,
            "brand_data": {
                "labels": [b["brand"] for b in brand_data],
                "review_share": [b["review_share_pct"] for b in brand_data],
                "ratings": [b["avg_rating"] for b in brand_data],
            },
            "pos_themes": {
                "labels": [t["theme"] for t in pos_themes],
                "values": [t["total_mentions"] for t in pos_themes],
            },
            "neg_themes": {
                "labels": [t["theme"] for t in neg_themes],
                "values": [t["total_mentions"] for t in neg_themes],
            },
            "top_performers": {
                "names": [t["name"][:30] for t in top],
                "scores": [t["composite_score"] for t in top],
                "ratings": [t["rating"] for t in top],
                "reviews": [t["reviews"] for t in top],
            },
        }

    def _render(self, report) -> str:
        data = self._prepare_chart_data(report)
        data_json = json.dumps(data)

        # Pre-compute display values
        n_products = report.products_analyzed
        n_reviews = report.reviews_analyzed
        n_platforms = len(report.platforms)
        n_brands = len(report.brand_share)

        ps = report.price_stats or {}
        avg_price = ps.get("mean", 0)
        median_price = ps.get("median", 0)
        price_range = f"${ps.get('min', 0):.0f}–${ps.get('max', 0):.0f}"

        ratings = [p.rating for p in report.products if p.rating > 0]
        avg_rating = round(sum(ratings) / len(ratings), 2) if ratings else 0

        n_fake_high = sum(1 for a in report.fake_review_alerts if a["risk"] == "high")
        n_fake_med = sum(1 for a in report.fake_review_alerts if a["risk"] == "medium")

        # Build segments cards
        segments_html = ""
        for seg in report.price_segments:
            segments_html += f"""
            <div class="segment-card">
                <div class="segment-label">{seg['segment']}</div>
                <div class="segment-price">${seg['price_range'][0]:.0f} – ${seg['price_range'][1]:.0f}</div>
                <div class="segment-stats">
                    <div><span class="num">{seg['count']}</span> products</div>
                    <div><span class="num">{seg['avg_rating']}</span>★ avg</div>
                    <div><span class="num">{seg['total_reviews']:,}</span> reviews</div>
                </div>
                <div class="segment-brands">{', '.join(seg['top_brands'])}</div>
            </div>"""

        # Insights cards
        insights_html = ""
        for ins in report.strategic_insights:
            actions_html = "".join(f'<li>{a}</li>' for a in ins.action_items)
            cat_class = ins.category.lower().replace(" ", "-")
            insights_html += f"""
            <div class="insight-card insight-{cat_class}">
                <div class="insight-meta">
                    <span class="insight-cat">{ins.category}</span>
                    <span class="insight-conf conf-{ins.confidence}">{ins.confidence} confidence</span>
                </div>
                <h3 class="insight-headline">{ins.headline}</h3>
                <p class="insight-detail">{ins.detail}</p>
                {f'<ul class="insight-actions">{actions_html}</ul>' if actions_html else ''}
            </div>"""

        # Fake review alerts
        fake_html = ""
        for alert in report.fake_review_alerts[:8]:
            signals_html = "".join(f'<li>{s}</li>' for s in alert["signals"])
            risk_color = {"high": "fake-high", "medium": "fake-medium"}[alert["risk"]]
            fake_html += f"""
            <div class="fake-row {risk_color}">
                <div class="fake-product">
                    <div class="fake-name">{alert['name']}</div>
                    <div class="fake-meta">{alert['brand']} · {alert['platform']} · {alert['rating']}★ · {alert['review_count']:,} reviews</div>
                </div>
                <div class="fake-risk">
                    <span class="risk-badge risk-{alert['risk']}">{alert['risk'].upper()} RISK</span>
                </div>
                <ul class="fake-signals">{signals_html}</ul>
            </div>"""

        if not fake_html:
            fake_html = '<div class="empty-state">No suspicious review patterns detected.</div>'

        # Top performers table
        top_html = ""
        for i, p in enumerate(report.top_performers[:10], 1):
            risk_cls = "ok" if p["fake_review_risk"] == "low" else "warn"
            risk_label = "✓" if p["fake_review_risk"] == "low" else "⚠"
            top_html += f"""
            <tr>
                <td class="rank">#{i}</td>
                <td class="prod-cell">
                    <div class="prod-name">{p['name']}</div>
                    <div class="prod-brand">{p['brand']} · {p['platform']}</div>
                </td>
                <td class="num">${p['price']:.2f}</td>
                <td class="num">{p['rating']}★</td>
                <td class="num">{p['reviews']:,}</td>
                <td class="num">{p['composite_score']}</td>
                <td><span class="trust-{risk_cls}">{risk_label}</span></td>
            </tr>"""

        # Market gaps
        gaps_html = ""
        for gap in report.market_gaps:
            ev_html = "".join(f'<li>{e}</li>' for e in gap.get("evidence", []))
            gaps_html += f"""
            <div class="gap-card">
                <div class="gap-type">{gap['type']}</div>
                <p class="gap-desc">{gap['description']}</p>
                {f'<ul class="gap-evidence">{ev_html}</ul>' if ev_html else ''}
                <div class="gap-opp">→ {gap.get('opportunity', '')}</div>
            </div>"""
        if not gaps_html:
            gaps_html = '<div class="empty-state">No significant market gaps identified.</div>'

        # Header meta
        generated = datetime.fromisoformat(report.generated_at).strftime("%B %d, %Y · %H:%M")
        platforms_str = " · ".join(report.platforms)

        html = self._html_template().format(
            data_json=data_json,
            category=report.category or "Competitive Analysis",
            generated=generated,
            platforms=platforms_str,
            n_products=n_products,
            n_reviews=f"{n_reviews:,}",
            n_brands=n_brands,
            n_platforms=n_platforms,
            avg_price=f"${avg_price:.2f}",
            median_price=f"${median_price:.2f}",
            price_range=price_range,
            avg_rating=avg_rating,
            n_fake_high=n_fake_high,
            n_fake_med=n_fake_med,
            insights_html=insights_html,
            segments_html=segments_html,
            fake_html=fake_html,
            top_html=top_html,
            gaps_html=gaps_html,
        )
        return html

    def _html_template(self) -> str:
        return r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Market Intelligence · {category}</title>
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:opsz,wght@9..144,300;9..144,400;9..144,600;9..144,700&family=Geist:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500;700&display=swap" rel="stylesheet">
<script src="https://cdn.plot.ly/plotly-2.27.0.min.js"></script>
<style>
:root {{
    --bg: #FAF8F3;
    --surface: #FFFFFF;
    --surface-2: #F4F1EA;
    --ink: #0F0F0F;
    --ink-2: #3F3F3F;
    --ink-3: #6F6F6F;
    --border: #E7E5E0;
    --border-strong: #CFCBC2;
    --accent: #B45309;
    --accent-dark: #92400E;
    --positive: #166534;
    --negative: #991B1B;
    --warning: #B45309;
    --info: #1E40AF;
    --shadow-sm: 0 1px 2px rgba(0,0,0,0.04);
    --shadow: 0 2px 8px rgba(15,15,15,0.06);
    --serif: 'Fraunces', Georgia, serif;
    --sans: 'Geist', -apple-system, system-ui, sans-serif;
    --mono: 'JetBrains Mono', ui-monospace, monospace;
}}

* {{ box-sizing: border-box; margin: 0; padding: 0; }}

body {{
    font-family: var(--sans);
    background: var(--bg);
    color: var(--ink);
    line-height: 1.5;
    -webkit-font-smoothing: antialiased;
    text-rendering: optimizeLegibility;
}}

.num {{ font-family: var(--mono); font-variant-numeric: tabular-nums; }}

/* ── Header ────────────────────────────────── */
.masthead {{
    border-bottom: 1px solid var(--border);
    background: var(--surface);
    padding: 32px 48px 28px;
}}
.masthead-top {{
    display: flex; justify-content: space-between; align-items: baseline;
    margin-bottom: 8px;
}}
.brand {{
    font-family: var(--serif);
    font-size: 14px;
    font-weight: 600;
    letter-spacing: 0.16em;
    text-transform: uppercase;
    color: var(--accent);
}}
.report-date {{
    font-family: var(--mono);
    font-size: 11px;
    color: var(--ink-3);
    letter-spacing: 0.05em;
}}
.title {{
    font-family: var(--serif);
    font-size: clamp(38px, 5vw, 56px);
    font-weight: 400;
    line-height: 1.05;
    letter-spacing: -0.02em;
    margin-bottom: 6px;
}}
.title em {{ font-style: italic; color: var(--accent); }}
.subtitle {{
    color: var(--ink-3);
    font-size: 14px;
    letter-spacing: 0.02em;
}}

/* ── Layout ────────────────────────────────── */
.container {{ max-width: 1440px; margin: 0 auto; padding: 32px 48px; }}
section + section {{ margin-top: 56px; }}

.section-header {{
    display: flex; align-items: baseline; gap: 16px;
    margin-bottom: 24px;
    padding-bottom: 12px;
    border-bottom: 1px solid var(--border);
}}
.section-number {{
    font-family: var(--mono); font-size: 11px;
    color: var(--accent); letter-spacing: 0.1em;
}}
.section-title {{
    font-family: var(--serif);
    font-size: 26px;
    font-weight: 500;
    letter-spacing: -0.01em;
}}

/* ── KPI Strip ─────────────────────────────── */
.kpi-strip {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(180px, 1fr));
    gap: 1px;
    background: var(--border);
    border: 1px solid var(--border);
    border-radius: 4px;
    overflow: hidden;
}}
.kpi {{
    background: var(--surface);
    padding: 22px 24px;
    display: flex; flex-direction: column;
}}
.kpi-label {{
    font-size: 10px; text-transform: uppercase; letter-spacing: 0.15em;
    color: var(--ink-3); margin-bottom: 12px;
}}
.kpi-value {{
    font-family: var(--serif);
    font-size: 34px; font-weight: 400;
    line-height: 1; letter-spacing: -0.02em;
    color: var(--ink);
    margin-bottom: 6px;
}}
.kpi-sub {{
    font-size: 12px;
    color: var(--ink-3);
    margin-top: auto;
}}
.kpi-sub.positive {{ color: var(--positive); }}
.kpi-sub.negative {{ color: var(--negative); }}
.kpi-sub.warning {{ color: var(--warning); }}

/* ── Cards / Panels ────────────────────────── */
.card {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 4px;
    padding: 24px;
}}
.card-title {{
    font-family: var(--serif);
    font-size: 18px;
    font-weight: 500;
    margin-bottom: 16px;
    padding-bottom: 10px;
    border-bottom: 1px solid var(--border);
}}
.grid-2 {{ display: grid; grid-template-columns: 1fr 1fr; gap: 24px; }}
.grid-3 {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 16px; }}

/* ── Insights ──────────────────────────────── */
.insights-grid {{
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(360px, 1fr));
    gap: 16px;
}}
.insight-card {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-left: 3px solid var(--accent);
    border-radius: 4px;
    padding: 20px;
}}
.insight-card.insight-pricing {{ border-left-color: #1E40AF; }}
.insight-card.insight-positioning {{ border-left-color: #166534; }}
.insight-card.insight-marketing {{ border-left-color: #B45309; }}
.insight-card.insight-product-quality {{ border-left-color: #991B1B; }}
.insight-card.insight-competitive-intelligence {{ border-left-color: #6B21A8; }}
.insight-card.insight-market-opportunity {{ border-left-color: #166534; }}
.insight-card.insight-competitive-landscape {{ border-left-color: #1E40AF; }}

.insight-meta {{
    display: flex; justify-content: space-between; align-items: center;
    margin-bottom: 10px;
}}
.insight-cat {{
    font-size: 10px;
    text-transform: uppercase;
    letter-spacing: 0.12em;
    font-weight: 600;
    color: var(--ink-3);
}}
.insight-conf {{
    font-size: 10px;
    padding: 2px 8px;
    border-radius: 10px;
    text-transform: uppercase;
    letter-spacing: 0.08em;
    font-weight: 500;
}}
.conf-high {{ background: #DCFCE7; color: #166534; }}
.conf-medium {{ background: #FEF3C7; color: #92400E; }}
.conf-low {{ background: #F3F4F6; color: #6B7280; }}

.insight-headline {{
    font-family: var(--serif);
    font-size: 18px;
    font-weight: 500;
    line-height: 1.3;
    margin-bottom: 10px;
}}
.insight-detail {{
    font-size: 13px;
    color: var(--ink-2);
    margin-bottom: 12px;
}}
.insight-actions {{
    list-style: none;
    border-top: 1px solid var(--border);
    padding-top: 12px;
}}
.insight-actions li {{
    font-size: 12px;
    color: var(--ink-2);
    padding: 4px 0 4px 18px;
    position: relative;
}}
.insight-actions li::before {{
    content: "→"; position: absolute; left: 0;
    color: var(--accent); font-weight: 600;
}}

/* ── Segments ──────────────────────────────── */
.segment-card {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 4px;
    padding: 22px;
}}
.segment-label {{
    font-family: var(--serif);
    font-size: 20px; font-weight: 500;
    margin-bottom: 4px;
}}
.segment-price {{
    font-family: var(--mono);
    font-size: 13px;
    color: var(--accent);
    margin-bottom: 16px;
}}
.segment-stats {{
    display: flex; gap: 16px;
    font-size: 12px;
    color: var(--ink-2);
    margin-bottom: 14px;
    padding-bottom: 14px;
    border-bottom: 1px solid var(--border);
}}
.segment-stats .num {{
    color: var(--ink);
    font-weight: 600;
}}
.segment-brands {{
    font-size: 12px;
    color: var(--ink-3);
}}

/* ── Charts ────────────────────────────────── */
.chart {{ height: 380px; }}

/* ── Top performers table ──────────────────── */
table.performers {{
    width: 100%;
    border-collapse: collapse;
}}
table.performers th {{
    text-align: left;
    padding: 10px 12px;
    font-size: 10px;
    text-transform: uppercase;
    letter-spacing: 0.1em;
    color: var(--ink-3);
    background: var(--surface-2);
    border-bottom: 1px solid var(--border);
    font-weight: 600;
}}
table.performers td {{
    padding: 14px 12px;
    border-bottom: 1px solid var(--border);
    font-size: 13px;
}}
table.performers td.num {{ text-align: right; }}
table.performers td.rank {{
    font-family: var(--mono);
    font-size: 11px;
    color: var(--ink-3);
    width: 40px;
}}
.prod-name {{ font-weight: 500; }}
.prod-brand {{ font-size: 11px; color: var(--ink-3); margin-top: 2px; }}
.trust-ok {{ color: var(--positive); font-size: 16px; }}
.trust-warn {{ color: var(--warning); font-size: 16px; }}

/* ── Fake review alerts ────────────────────── */
.fake-row {{
    display: grid;
    grid-template-columns: 1fr auto;
    gap: 16px;
    padding: 16px;
    border: 1px solid var(--border);
    border-radius: 4px;
    margin-bottom: 10px;
    background: var(--surface);
}}
.fake-row.fake-high {{ border-left: 3px solid var(--negative); }}
.fake-row.fake-medium {{ border-left: 3px solid var(--warning); }}
.fake-product .fake-name {{ font-weight: 500; }}
.fake-product .fake-meta {{ font-size: 11px; color: var(--ink-3); margin-top: 2px; }}
.risk-badge {{
    font-size: 10px;
    padding: 4px 10px;
    border-radius: 10px;
    font-weight: 700;
    letter-spacing: 0.05em;
}}
.risk-high {{ background: #FECACA; color: var(--negative); }}
.risk-medium {{ background: #FED7AA; color: var(--warning); }}
.fake-signals {{
    grid-column: 1 / -1;
    list-style: none;
    padding-top: 8px;
    margin-top: 8px;
    border-top: 1px solid var(--border);
}}
.fake-signals li {{
    font-size: 11px;
    color: var(--ink-3);
    padding: 2px 0 2px 16px;
    position: relative;
}}
.fake-signals li::before {{
    content: "·"; position: absolute; left: 4px;
    color: var(--negative); font-weight: 700;
}}

/* ── Market gaps ───────────────────────────── */
.gap-card {{
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: 4px;
    padding: 18px;
    margin-bottom: 12px;
}}
.gap-type {{
    font-family: var(--serif);
    font-size: 15px;
    font-weight: 500;
    margin-bottom: 6px;
}}
.gap-desc {{
    font-size: 12px;
    color: var(--ink-2);
    margin-bottom: 10px;
}}
.gap-evidence {{
    list-style: none;
    background: var(--surface-2);
    padding: 8px 12px;
    border-radius: 3px;
    margin-bottom: 10px;
}}
.gap-evidence li {{
    font-size: 11px;
    color: var(--ink-2);
    padding: 2px 0;
}}
.gap-opp {{
    font-size: 12px;
    color: var(--accent-dark);
    font-style: italic;
    padding-top: 8px;
    border-top: 1px solid var(--border);
}}

.empty-state {{
    text-align: center;
    padding: 40px;
    color: var(--ink-3);
    font-size: 13px;
    background: var(--surface);
    border: 1px dashed var(--border);
    border-radius: 4px;
}}

/* ── Footer ────────────────────────────────── */
.footer {{
    margin-top: 80px;
    padding: 32px 48px;
    border-top: 1px solid var(--border);
    background: var(--surface);
    text-align: center;
    font-size: 11px;
    color: var(--ink-3);
    letter-spacing: 0.05em;
}}

@media (max-width: 900px) {{
    .masthead, .container, .footer {{ padding-left: 24px; padding-right: 24px; }}
    .grid-2, .grid-3 {{ grid-template-columns: 1fr; }}
    .title {{ font-size: 36px; }}
}}
</style>
</head>
<body>

<header class="masthead">
    <div class="masthead-top">
        <div class="brand">Market Intelligence Report</div>
        <div class="report-date">{generated}</div>
    </div>
    <h1 class="title">Competitive landscape · <em>{category}</em></h1>
    <div class="subtitle">{platforms} · Analyzed {n_products} products and {n_reviews} reviews</div>
</header>

<div class="container">

    <!-- ── KPI STRIP ────────────────────────────────── -->
    <section>
        <div class="kpi-strip">
            <div class="kpi">
                <div class="kpi-label">Products Tracked</div>
                <div class="kpi-value num">{n_products}</div>
                <div class="kpi-sub">across {n_platforms} platforms</div>
            </div>
            <div class="kpi">
                <div class="kpi-label">Brands Analyzed</div>
                <div class="kpi-value num">{n_brands}</div>
                <div class="kpi-sub">unique competitors</div>
            </div>
            <div class="kpi">
                <div class="kpi-label">Reviews Mined</div>
                <div class="kpi-value num">{n_reviews}</div>
                <div class="kpi-sub">sentiment & themes extracted</div>
            </div>
            <div class="kpi">
                <div class="kpi-label">Median Price</div>
                <div class="kpi-value num">{median_price}</div>
                <div class="kpi-sub">range {price_range}</div>
            </div>
            <div class="kpi">
                <div class="kpi-label">Avg Rating</div>
                <div class="kpi-value num">{avg_rating}★</div>
                <div class="kpi-sub">weighted across products</div>
            </div>
            <div class="kpi">
                <div class="kpi-label">Fake Review Alerts</div>
                <div class="kpi-value num">{n_fake_high}</div>
                <div class="kpi-sub negative">+ {n_fake_med} medium-risk</div>
            </div>
        </div>
    </section>

    <!-- ── STRATEGIC INSIGHTS ───────────────────────── -->
    <section>
        <div class="section-header">
            <span class="section-number">01</span>
            <h2 class="section-title">Strategic Insights</h2>
        </div>
        <div class="insights-grid">
            {insights_html}
        </div>
    </section>

    <!-- ── COMPETITIVE POSITIONING ──────────────────── -->
    <section>
        <div class="section-header">
            <span class="section-number">02</span>
            <h2 class="section-title">Competitive Positioning</h2>
        </div>
        <div class="card">
            <div class="card-title">Price × Rating Quadrant</div>
            <div id="chart_positioning" class="chart"></div>
        </div>
    </section>

    <!-- ── PRICE SEGMENTS ───────────────────────────── -->
    <section>
        <div class="section-header">
            <span class="section-number">03</span>
            <h2 class="section-title">Price Segments</h2>
        </div>
        <div class="grid-3">
            {segments_html}
        </div>
    </section>

    <!-- ── BRAND LANDSCAPE ──────────────────────────── -->
    <section>
        <div class="section-header">
            <span class="section-number">04</span>
            <h2 class="section-title">Brand Landscape</h2>
        </div>
        <div class="grid-2">
            <div class="card">
                <div class="card-title">Share of Voice (by Review Volume)</div>
                <div id="chart_brand_share" class="chart"></div>
            </div>
            <div class="card">
                <div class="card-title">Brand Quality (Avg Rating)</div>
                <div id="chart_brand_quality" class="chart"></div>
            </div>
        </div>
    </section>

    <!-- ── REVIEW INTELLIGENCE ──────────────────────── -->
    <section>
        <div class="section-header">
            <span class="section-number">05</span>
            <h2 class="section-title">Voice of Customer</h2>
        </div>
        <div class="grid-2">
            <div class="card">
                <div class="card-title">What Customers Love</div>
                <div id="chart_positive" class="chart"></div>
            </div>
            <div class="card">
                <div class="card-title">What Customers Complain About</div>
                <div id="chart_negative" class="chart"></div>
            </div>
        </div>
    </section>

    <!-- ── TOP PERFORMERS ───────────────────────────── -->
    <section>
        <div class="section-header">
            <span class="section-number">06</span>
            <h2 class="section-title">Top Performers</h2>
        </div>
        <div class="card">
            <div class="card-title">Ranked by Composite Score (Rating × log(Reviews))</div>
            <table class="performers">
                <thead>
                    <tr>
                        <th></th>
                        <th>Product</th>
                        <th style="text-align:right">Price</th>
                        <th style="text-align:right">Rating</th>
                        <th style="text-align:right">Reviews</th>
                        <th style="text-align:right">Score</th>
                        <th>Trust</th>
                    </tr>
                </thead>
                <tbody>{top_html}</tbody>
            </table>
        </div>
    </section>

    <!-- ── MARKET GAPS ──────────────────────────────── -->
    <section>
        <div class="section-header">
            <span class="section-number">07</span>
            <h2 class="section-title">Market Opportunities</h2>
        </div>
        {gaps_html}
    </section>

    <!-- ── FAKE REVIEW ALERTS ───────────────────────── -->
    <section>
        <div class="section-header">
            <span class="section-number">08</span>
            <h2 class="section-title">Trust & Integrity Alerts</h2>
        </div>
        {fake_html}
    </section>

</div>

<footer class="footer">
    Generated {generated} · Market Intelligence Platform
</footer>

<script>
const data = {data_json};
const palette = ['#B45309', '#166534', '#1E40AF', '#991B1B', '#6B21A8', '#0F766E', '#92400E', '#374151'];
const baseLayout = {{
    margin: {{l: 60, r: 20, t: 20, b: 60}},
    paper_bgcolor: '#FFFFFF',
    plot_bgcolor: '#FFFFFF',
    font: {{family: 'Geist, sans-serif', size: 12, color: '#3F3F3F'}},
    showlegend: false,
    hoverlabel: {{bgcolor: '#0F0F0F', font: {{color: 'white', size: 11}}}},
}};
const config = {{responsive: true, displayModeBar: false}};

// Positioning matrix scatter
const quadColors = {{
    'Premium Quality': '#166534',
    'Value Champions': '#1E40AF',
    'Overpriced': '#991B1B',
    'Low-end': '#92400E',
}};
const positioningTraces = [];
for (const [q, qData] of Object.entries(data.quadrants)) {{
    if (qData.x.length === 0) continue;
    positioningTraces.push({{
        x: qData.x, y: qData.y, text: qData.text,
        mode: 'markers',
        marker: {{
            size: qData.size, color: quadColors[q],
            opacity: 0.65,
            line: {{width: 1, color: 'white'}},
        }},
        name: q,
        hovertemplate: '%{{text}}<extra></extra>',
    }});
}}
Plotly.newPlot('chart_positioning', positioningTraces, {{
    ...baseLayout,
    showlegend: true,
    legend: {{orientation: 'h', y: 1.12, x: 0.5, xanchor: 'center', font: {{size: 11}}}},
    xaxis: {{title: 'Price (USD)', gridcolor: '#F4F1EA', zeroline: false}},
    yaxis: {{title: 'Rating (★)', range: [1, 5.2], gridcolor: '#F4F1EA', zeroline: false}},
    margin: {{l: 60, r: 20, t: 60, b: 60}},
}}, config);

// Brand share
Plotly.newPlot('chart_brand_share', [{{
    y: data.brand_data.labels.slice().reverse(),
    x: data.brand_data.review_share.slice().reverse(),
    type: 'bar', orientation: 'h',
    marker: {{color: '#B45309'}},
    text: data.brand_data.review_share.slice().reverse().map(v => v + '%'),
    textposition: 'outside',
    hovertemplate: '%{{y}}<br>Review share: %{{x}}%<extra></extra>',
}}], {{
    ...baseLayout,
    margin: {{l: 110, r: 40, t: 10, b: 40}},
    xaxis: {{title: 'Share of Reviews (%)', gridcolor: '#F4F1EA'}},
}}, config);

// Brand quality
Plotly.newPlot('chart_brand_quality', [{{
    x: data.brand_data.labels,
    y: data.brand_data.ratings,
    type: 'bar',
    marker: {{
        color: data.brand_data.ratings.map(r => r >= 4.3 ? '#166534' : r >= 4.0 ? '#B45309' : '#991B1B'),
    }},
    text: data.brand_data.ratings.map(r => r + '★'),
    textposition: 'outside',
    hovertemplate: '%{{x}}<br>Avg rating: %{{y}}★<extra></extra>',
}}], {{
    ...baseLayout,
    yaxis: {{title: 'Avg Rating', range: [3, 5.2], gridcolor: '#F4F1EA'}},
    xaxis: {{tickangle: -30}},
}}, config);

// Positive themes
Plotly.newPlot('chart_positive', [{{
    y: data.pos_themes.labels.slice().reverse(),
    x: data.pos_themes.values.slice().reverse(),
    type: 'bar', orientation: 'h',
    marker: {{color: '#166534'}},
    hovertemplate: '%{{y}}<br>%{{x}} mentions<extra></extra>',
}}], {{
    ...baseLayout,
    margin: {{l: 130, r: 30, t: 10, b: 40}},
    xaxis: {{title: 'Mentions across reviews', gridcolor: '#F4F1EA'}},
}}, config);

// Negative themes
Plotly.newPlot('chart_negative', [{{
    y: data.neg_themes.labels.slice().reverse(),
    x: data.neg_themes.values.slice().reverse(),
    type: 'bar', orientation: 'h',
    marker: {{color: '#991B1B'}},
    hovertemplate: '%{{y}}<br>%{{x}} mentions<extra></extra>',
}}], {{
    ...baseLayout,
    margin: {{l: 160, r: 30, t: 10, b: 40}},
    xaxis: {{title: 'Mentions across reviews', gridcolor: '#F4F1EA'}},
}}, config);
</script>

</body>
</html>"""
