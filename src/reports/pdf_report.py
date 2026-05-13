"""
PDF Executive Report
=====================
Generates a print-ready executive intelligence report.
"""

import os
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class PDFReportBuilder:
    def __init__(self, output_dir: str = "output"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def build(self, report, filename: str = None) -> str:
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.lib.units import mm
            from reportlab.lib import colors
            from reportlab.platypus import (
                SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak
            )
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
        except ImportError:
            logger.error("reportlab not installed")
            return ""

        if filename is None:
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = os.path.join(self.output_dir, f"executive_report_{ts}.pdf")

        doc = SimpleDocTemplate(filename, pagesize=A4,
                              topMargin=18*mm, bottomMargin=18*mm,
                              leftMargin=18*mm, rightMargin=18*mm)
        styles = getSampleStyleSheet()
        ink = colors.HexColor("#0F0F0F")
        accent = colors.HexColor("#B45309")
        muted = colors.HexColor("#6F6F6F")
        bg = colors.HexColor("#FAF8F3")

        title_style = ParagraphStyle('Title', parent=styles['Heading1'],
            fontSize=26, textColor=ink, spaceAfter=4, fontName="Helvetica-Bold", leading=30)
        subtitle_style = ParagraphStyle('Subtitle', parent=styles['Normal'],
            fontSize=10, textColor=muted, spaceAfter=18)
        h2_style = ParagraphStyle('H2', parent=styles['Heading2'],
            fontSize=14, textColor=accent, spaceBefore=14, spaceAfter=8,
            fontName="Helvetica-Bold")
        body_style = ParagraphStyle('Body', parent=styles['Normal'],
            fontSize=10, leading=14, textColor=ink, spaceAfter=4)
        small_style = ParagraphStyle('Small', parent=styles['Normal'],
            fontSize=9, leading=12, textColor=muted)

        elements = []

        # ── Cover ──────────────────────────────────────────────
        elements.append(Paragraph("MARKET INTELLIGENCE REPORT", subtitle_style))
        elements.append(Paragraph(f"Competitive Landscape: {report.category}", title_style))
        elements.append(Paragraph(
            f"{' · '.join(report.platforms)} · {report.products_analyzed} products · "
            f"{report.reviews_analyzed:,} reviews analyzed<br/>"
            f"Generated {datetime.fromisoformat(report.generated_at).strftime('%B %d, %Y')}",
            subtitle_style))

        # ── KPI Table ──────────────────────────────────────────
        elements.append(Paragraph("Executive Summary", h2_style))
        ps = report.price_stats or {}
        ratings = [p.rating for p in report.products if p.rating > 0]
        avg_rating = round(sum(ratings) / len(ratings), 2) if ratings else 0
        n_fake = sum(1 for a in report.fake_review_alerts if a["risk"] == "high")

        kpi_data = [
            ["Metric", "Value"],
            ["Products Tracked", f"{report.products_analyzed}"],
            ["Brands Analyzed", f"{len(report.brand_share)}"],
            ["Reviews Mined", f"{report.reviews_analyzed:,}"],
            ["Price Range", f"${ps.get('min', 0):.0f} – ${ps.get('max', 0):.0f}"],
            ["Median Price", f"${ps.get('median', 0):.2f}"],
            ["Average Rating", f"{avg_rating}★"],
            ["High-Risk Trust Alerts", f"{n_fake}"],
        ]
        t = Table(kpi_data, colWidths=[80*mm, 90*mm])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), ink),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('GRID', (0, 0), (-1, -1), 0.3, colors.HexColor("#CFCBC2")),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, bg]),
            ('TOPPADDING', (0, 0), (-1, -1), 7),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 7),
            ('LEFTPADDING', (0, 0), (-1, -1), 10),
        ]))
        elements.append(t)

        # ── Strategic Insights ─────────────────────────────────
        elements.append(Paragraph("Strategic Insights", h2_style))
        for i, ins in enumerate(report.strategic_insights, 1):
            elements.append(Paragraph(
                f"<b>{i}. {ins.headline}</b> "
                f"<font color='#6F6F6F' size='8'>({ins.category} · {ins.confidence} confidence)</font>",
                body_style))
            elements.append(Paragraph(ins.detail, small_style))
            for action in ins.action_items[:3]:
                elements.append(Paragraph(f"→ {action}", small_style))
            elements.append(Spacer(1, 8))

        # ── Top Performers ─────────────────────────────────────
        elements.append(PageBreak())
        elements.append(Paragraph("Top Performers", h2_style))
        perf_data = [["#", "Product", "Brand", "Price", "Rating", "Reviews"]]
        for i, p in enumerate(report.top_performers[:10], 1):
            perf_data.append([
                str(i), p["name"][:40], p["brand"],
                f"${p['price']:.2f}", f"{p['rating']}★", f"{p['reviews']:,}",
            ])
        t = Table(perf_data, colWidths=[10*mm, 70*mm, 30*mm, 20*mm, 18*mm, 22*mm])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), ink),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 0.3, colors.HexColor("#CFCBC2")),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, bg]),
            ('ALIGN', (3, 1), (-1, -1), 'RIGHT'),
        ]))
        elements.append(t)

        # ── Brand Share ────────────────────────────────────────
        elements.append(Paragraph("Brand Landscape", h2_style))
        brand_data = [["Brand", "Products", "Reviews", "Share %", "Avg Rating"]]
        for b in report.brand_share[:10]:
            brand_data.append([
                b["brand"], str(b["products"]), f"{b['total_reviews']:,}",
                f"{b['review_share_pct']}%", f"{b['avg_rating']}★",
            ])
        t = Table(brand_data, colWidths=[50*mm, 25*mm, 30*mm, 25*mm, 30*mm])
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), ink),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('GRID', (0, 0), (-1, -1), 0.3, colors.HexColor("#CFCBC2")),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, bg]),
            ('ALIGN', (1, 1), (-1, -1), 'RIGHT'),
        ]))
        elements.append(t)

        # ── Voice of Customer ──────────────────────────────────
        elements.append(Paragraph("Voice of Customer", h2_style))
        elements.append(Paragraph("<b>Top Praise Themes</b>", body_style))
        for t_data in report.common_positive_themes[:5]:
            elements.append(Paragraph(
                f"• {t_data['theme']} — {t_data['total_mentions']} mentions across {t_data['products_affected']} products",
                small_style))
        elements.append(Spacer(1, 8))
        elements.append(Paragraph("<b>Top Complaint Themes</b>", body_style))
        for t_data in report.common_complaints[:5]:
            elements.append(Paragraph(
                f"• {t_data['theme']} — {t_data['total_mentions']} mentions across {t_data['products_affected']} products",
                small_style))

        # ── Market Gaps ────────────────────────────────────────
        if report.market_gaps:
            elements.append(Paragraph("Market Opportunities", h2_style))
            for gap in report.market_gaps:
                elements.append(Paragraph(f"<b>{gap['type']}</b>", body_style))
                elements.append(Paragraph(gap["description"], small_style))
                elements.append(Paragraph(
                    f"<i>→ {gap.get('opportunity', '')}</i>", small_style))
                elements.append(Spacer(1, 6))

        # ── Trust Alerts ───────────────────────────────────────
        if report.fake_review_alerts:
            elements.append(PageBreak())
            elements.append(Paragraph("Trust & Integrity Alerts", h2_style))
            elements.append(Paragraph(
                "Products flagged for suspicious review patterns (statistical anomalies "
                "in rating distribution, verified purchase ratios, posting cadence, "
                "or review brevity).",
                small_style))
            elements.append(Spacer(1, 8))
            for a in report.fake_review_alerts[:8]:
                risk_color = "#991B1B" if a["risk"] == "high" else "#B45309"
                elements.append(Paragraph(
                    f"<font color='{risk_color}'><b>[{a['risk'].upper()}]</b></font> "
                    f"<b>{a['name'][:60]}</b><br/>"
                    f"<font color='#6F6F6F' size='8'>{a['brand']} · {a['platform']} · "
                    f"{a['rating']}★ · {a['review_count']:,} reviews</font>",
                    body_style))
                for sig in a["signals"]:
                    elements.append(Paragraph(f"  · {sig}", small_style))
                elements.append(Spacer(1, 6))

        # ── Footer ─────────────────────────────────────────────
        elements.append(Spacer(1, 16))
        footer = ParagraphStyle('Footer', parent=styles['Normal'],
            fontSize=8, textColor=muted, alignment=1)
        elements.append(Paragraph(
            "This report was generated by the Market Intelligence Platform. "
            "For interactive exploration, open the accompanying HTML dashboard.",
            footer))

        doc.build(elements)
        logger.info(f"PDF report: {filename}")
        return filename
