#!/usr/bin/env python3
"""
Market Intelligence Platform — Main Entry Point
=================================================
AI-powered competitive intelligence for e-commerce.

Usage:
    python main.py --demo                              # Demo run with synthetic data
    python main.py --demo --category "Smart Watches"   # Different category
    python main.py --demo --count 75                   # More products
    python main.py --input products.json               # Use your own data
"""

import argparse
import sys
import os
import logging
import json
from datetime import datetime

logging.basicConfig(level=logging.INFO,
                    format="%(asctime)s | %(levelname)-7s | %(message)s",
                    datefmt="%H:%M:%S")

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from src.scrapers import generate_demo_products
from src.analyzer import MarketAnalyzer
from src.reports import DashboardBuilder, PDFReportBuilder, ExcelExporter


def load_products_from_json(path: str):
    from src.models import Product, Review
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)
    products = []
    for item in data:
        reviews = [Review(**r) for r in item.pop("reviews", [])]
        p = Product(**item)
        p.reviews = reviews
        products.append(p)
    return products


def main():
    parser = argparse.ArgumentParser(
        description="Market Intelligence Platform — AI-powered competitive analysis",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py --demo
  python main.py --demo --category "Smart Watches" --count 60
  python main.py --input my_data.json --output reports/
  python main.py --demo --no-pdf --no-excel  # HTML dashboard only
        """,
    )
    parser.add_argument("--demo", action="store_true", help="Run with synthetic demo data")
    parser.add_argument("--input", help="JSON file with product data")
    parser.add_argument("--category", default="Bluetooth Earbuds",
                       help="Product category (demo mode)")
    parser.add_argument("--count", type=int, default=50,
                       help="Number of products to generate (demo mode)")
    parser.add_argument("--platforms", default="Amazon,Flipkart",
                       help="Comma-separated platforms (demo mode)")
    parser.add_argument("--output", default="output", help="Output directory")
    parser.add_argument("--no-html", action="store_true", help="Skip HTML dashboard")
    parser.add_argument("--no-pdf", action="store_true", help="Skip PDF report")
    parser.add_argument("--no-excel", action="store_true", help="Skip Excel export")
    args = parser.parse_args()

    if not args.demo and not args.input:
        parser.print_help()
        print("\nQuick start: python main.py --demo")
        sys.exit(0)

    # ── Load products ──────────────────────────────────────────
    if args.demo:
        print(f"\n→ Generating {args.count} synthetic products in '{args.category}'...")
        platforms = [p.strip() for p in args.platforms.split(",")]
        products = generate_demo_products(
            category=args.category,
            platforms=platforms,
            count=args.count,
        )
    else:
        print(f"\n→ Loading products from {args.input}...")
        products = load_products_from_json(args.input)

    print(f"✓ Loaded {len(products)} products")
    total_reviews = sum(len(p.reviews) for p in products)
    print(f"✓ {total_reviews:,} reviews to analyze")

    # ── Run analysis ───────────────────────────────────────────
    print(f"\n→ Running market intelligence analysis...")
    analyzer = MarketAnalyzer(products, category=args.category if args.demo else "")
    report = analyzer.analyze()

    # ── Generate outputs ───────────────────────────────────────
    outputs = []
    print(f"\n→ Generating reports...")
    if not args.no_html:
        html_path = DashboardBuilder(args.output).build(report)
        outputs.append(("Interactive Dashboard", html_path))
    if not args.no_pdf:
        pdf_path = PDFReportBuilder(args.output).build(report)
        if pdf_path:
            outputs.append(("PDF Executive Report", pdf_path))
    if not args.no_excel:
        xlsx_path = ExcelExporter(args.output).export(report)
        if xlsx_path:
            outputs.append(("Excel Data Export", xlsx_path))

    # ── Console summary ────────────────────────────────────────
    print(f"\n{'='*70}")
    print(f"  MARKET INTELLIGENCE REPORT")
    print(f"{'='*70}")
    print(f"  Category          : {report.category}")
    print(f"  Platforms         : {', '.join(report.platforms)}")
    print(f"  Products analyzed : {report.products_analyzed}")
    print(f"  Reviews analyzed  : {report.reviews_analyzed:,}")
    print(f"  Brands identified : {len(report.brand_share)}")
    print(f"  Insights generated: {len(report.strategic_insights)}")
    print(f"  Market gaps found : {len(report.market_gaps)}")
    print(f"  Trust alerts      : {len(report.fake_review_alerts)} "
          f"({sum(1 for a in report.fake_review_alerts if a['risk']=='high')} high-risk)")

    if report.price_stats:
        ps = report.price_stats
        print(f"\n  Price range       : ${ps['min']:.2f} – ${ps['max']:.2f}")
        print(f"  Median price      : ${ps['median']:.2f}")

    print(f"\n  Key insights:")
    for i, ins in enumerate(report.strategic_insights[:5], 1):
        print(f"    {i}. [{ins.category}] {ins.headline}")

    print(f"\n  Generated files:")
    for label, path in outputs:
        print(f"    {label:>24}: {path}")
    print(f"\n  Open the HTML dashboard in your browser for interactive exploration.")
    print()


if __name__ == "__main__":
    main()
