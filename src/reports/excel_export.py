"""
Excel Multi-Sheet Export
=========================
Generates a comprehensive Excel workbook with multiple sheets:
- Products (full data)
- Reviews (sample)
- Pricing Analysis
- Brand Analysis
- Insights & Recommendations
- Fake Review Alerts
"""

import os
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class ExcelExporter:
    def __init__(self, output_dir: str = "output"):
        self.output_dir = output_dir
        os.makedirs(output_dir, exist_ok=True)

    def export(self, report, filename: str = None) -> str:
        try:
            import openpyxl
            from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
            from openpyxl.utils import get_column_letter
        except ImportError:
            logger.error("openpyxl not installed")
            return ""

        if filename is None:
            ts = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = os.path.join(self.output_dir, f"intelligence_report_{ts}.xlsx")

        wb = openpyxl.Workbook()
        wb.remove(wb.active)

        # Styles
        header_font = Font(name="Calibri", bold=True, color="FFFFFF", size=11)
        header_fill = PatternFill(start_color="0F0F0F", end_color="0F0F0F", fill_type="solid")
        accent_fill = PatternFill(start_color="B45309", end_color="B45309", fill_type="solid")
        thin = Side(style="thin", color="E7E5E0")
        border = Border(left=thin, right=thin, top=thin, bottom=thin)

        def style_header_row(ws, row_num, n_cols, accent=False):
            fill = accent_fill if accent else header_fill
            for c in range(1, n_cols + 1):
                cell = ws.cell(row=row_num, column=c)
                cell.font = header_font
                cell.fill = fill
                cell.alignment = Alignment(horizontal="left", vertical="center")
                cell.border = border

        # ── Sheet 1: Products ──────────────────────────────────
        ws = wb.create_sheet("Products")
        headers = ["Rank", "Product", "Brand", "Platform", "Price", "List Price",
                   "Discount %", "Rating", "Reviews", "Category", "Fake Risk",
                   "Top Positive", "Top Negative", "URL"]
        for c, h in enumerate(headers, 1):
            ws.cell(row=1, column=c, value=h)
        style_header_row(ws, 1, len(headers))

        sorted_products = sorted(report.products, key=lambda p: -p.review_count)
        for i, p in enumerate(sorted_products, 2):
            top_pos = "; ".join(t["theme"] for t in p.positive_themes[:3]) if p.positive_themes else ""
            top_neg = "; ".join(t["theme"] for t in p.negative_themes[:3]) if p.negative_themes else ""
            vals = [
                i - 1, p.name, p.brand, p.platform, p.selling_price, p.list_price,
                p.discount_pct, p.rating, p.review_count, p.category,
                p.fake_review_risk, top_pos, top_neg, p.url,
            ]
            for c, v in enumerate(vals, 1):
                cell = ws.cell(row=i, column=c, value=v)
                cell.border = border
                if c in (5, 6):
                    cell.number_format = "#,##0.00"
                if c == 11 and v == "high":
                    cell.fill = PatternFill(start_color="FECACA", fill_type="solid")
                elif c == 11 and v == "medium":
                    cell.fill = PatternFill(start_color="FED7AA", fill_type="solid")
            if i % 2 == 0:
                for c in range(1, len(vals) + 1):
                    if ws.cell(row=i, column=c).fill.fgColor.rgb in (None, "00000000"):
                        ws.cell(row=i, column=c).fill = PatternFill(start_color="FAF8F3", fill_type="solid")

        widths = [6, 50, 18, 12, 10, 12, 10, 8, 10, 18, 10, 50, 50, 50]
        for i, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(i)].width = w
        ws.freeze_panes = "A2"
        ws.auto_filter.ref = ws.dimensions

        # ── Sheet 2: Reviews sample ────────────────────────────
        ws2 = wb.create_sheet("Reviews Sample")
        ws2.append(["Product", "Brand", "Rating", "Title", "Body", "Verified", "Helpful", "Date"])
        style_header_row(ws2, 1, 8)
        row_idx = 2
        for p in sorted_products[:30]:
            for r in p.reviews[:5]:
                ws2.cell(row=row_idx, column=1, value=p.name)
                ws2.cell(row=row_idx, column=2, value=p.brand)
                ws2.cell(row=row_idx, column=3, value=r.rating)
                ws2.cell(row=row_idx, column=4, value=r.title)
                ws2.cell(row=row_idx, column=5, value=r.body)
                ws2.cell(row=row_idx, column=6, value="Yes" if r.verified_purchase else "No")
                ws2.cell(row=row_idx, column=7, value=r.helpful_votes)
                ws2.cell(row=row_idx, column=8, value=r.date)
                for c in range(1, 9):
                    ws2.cell(row=row_idx, column=c).border = border
                row_idx += 1
        for i, w in enumerate([45, 18, 8, 30, 80, 10, 10, 12], 1):
            ws2.column_dimensions[get_column_letter(i)].width = w
        ws2.freeze_panes = "A2"

        # ── Sheet 3: Pricing Analysis ──────────────────────────
        ws3 = wb.create_sheet("Pricing Analysis")
        ws3.append(["Price Statistics", ""])
        style_header_row(ws3, 1, 2, accent=True)
        row = 2
        for k, v in report.price_stats.items():
            ws3.cell(row=row, column=1, value=k.replace("_", " ").title())
            ws3.cell(row=row, column=2, value=v)
            ws3.cell(row=row, column=2).number_format = "#,##0.00"
            row += 1

        row += 2
        ws3.cell(row=row, column=1, value="Price Segments").font = Font(bold=True, size=12)
        row += 1
        ws3.append(["Segment", "Count", "Price Range", "Avg Price", "Avg Rating", "Total Reviews", "Top Brands"])
        style_header_row(ws3, row, 7)
        row += 1
        for seg in report.price_segments:
            vals = [
                seg["segment"], seg["count"],
                f"${seg['price_range'][0]:.2f}–${seg['price_range'][1]:.2f}",
                seg["avg_price"], seg["avg_rating"], seg["total_reviews"],
                ", ".join(seg["top_brands"]),
            ]
            for c, v in enumerate(vals, 1):
                ws3.cell(row=row, column=c, value=v).border = border
            row += 1
        for i, w in enumerate([16, 10, 22, 12, 12, 14, 40], 1):
            ws3.column_dimensions[get_column_letter(i)].width = w

        # ── Sheet 4: Brand Analysis ────────────────────────────
        ws4 = wb.create_sheet("Brand Analysis")
        ws4.append(["Brand", "Products", "Product Share %", "Total Reviews", "Review Share %", "Avg Rating"])
        style_header_row(ws4, 1, 6)
        for i, b in enumerate(report.brand_share, 2):
            ws4.cell(row=i, column=1, value=b["brand"])
            ws4.cell(row=i, column=2, value=b["products"])
            ws4.cell(row=i, column=3, value=b["product_share_pct"])
            ws4.cell(row=i, column=4, value=b["total_reviews"])
            ws4.cell(row=i, column=5, value=b["review_share_pct"])
            ws4.cell(row=i, column=6, value=b["avg_rating"])
            for c in range(1, 7):
                ws4.cell(row=i, column=c).border = border
        for i, w in enumerate([20, 10, 16, 14, 16, 12], 1):
            ws4.column_dimensions[get_column_letter(i)].width = w
        ws4.freeze_panes = "A2"

        # ── Sheet 5: Insights ──────────────────────────────────
        ws5 = wb.create_sheet("Insights")
        ws5.append(["Category", "Headline", "Detail", "Confidence", "Action Items"])
        style_header_row(ws5, 1, 5, accent=True)
        for i, ins in enumerate(report.strategic_insights, 2):
            ws5.cell(row=i, column=1, value=ins.category)
            ws5.cell(row=i, column=2, value=ins.headline)
            ws5.cell(row=i, column=3, value=ins.detail)
            ws5.cell(row=i, column=4, value=ins.confidence)
            ws5.cell(row=i, column=5, value="\n".join(ins.action_items))
            for c in range(1, 6):
                cell = ws5.cell(row=i, column=c)
                cell.alignment = Alignment(vertical="top", wrap_text=True)
                cell.border = border
            ws5.row_dimensions[i].height = 80
        for i, w in enumerate([18, 50, 60, 12, 60], 1):
            ws5.column_dimensions[get_column_letter(i)].width = w

        # ── Sheet 6: Fake Review Alerts ────────────────────────
        ws6 = wb.create_sheet("Trust Alerts")
        ws6.append(["Product", "Brand", "Platform", "Rating", "Reviews", "Risk", "Signals"])
        style_header_row(ws6, 1, 7)
        for i, a in enumerate(report.fake_review_alerts, 2):
            vals = [a["name"], a["brand"], a["platform"], a["rating"],
                    a["review_count"], a["risk"], "\n".join(a["signals"])]
            for c, v in enumerate(vals, 1):
                cell = ws6.cell(row=i, column=c, value=v)
                cell.alignment = Alignment(vertical="top", wrap_text=True)
                cell.border = border
            ws6.row_dimensions[i].height = 60
        for i, w in enumerate([45, 18, 12, 8, 10, 10, 60], 1):
            ws6.column_dimensions[get_column_letter(i)].width = w
        ws6.freeze_panes = "A2"

        # ── Sheet 7: Recommendations ───────────────────────────
        ws7 = wb.create_sheet("Recommendations")
        ws7.append(["Category", "Recommendation", "Rationale"])
        style_header_row(ws7, 1, 3, accent=True)
        for i, r in enumerate(report.recommendations, 2):
            ws7.cell(row=i, column=1, value=r["category"])
            ws7.cell(row=i, column=2, value=r["recommendation"])
            ws7.cell(row=i, column=3, value=r["rationale"])
            for c in range(1, 4):
                cell = ws7.cell(row=i, column=c)
                cell.alignment = Alignment(vertical="top", wrap_text=True)
                cell.border = border
            ws7.row_dimensions[i].height = 50
        for i, w in enumerate([22, 60, 60], 1):
            ws7.column_dimensions[get_column_letter(i)].width = w

        wb.save(filename)
        logger.info(f"Excel report: {filename}")
        return filename
