# Market Intelligence Platform

> Enterprise-grade competitive intelligence for e-commerce. Generate strategic reports from any product category across Amazon, Flipkart, Shopify, and other platforms.

Built for brand managers, growth teams, and e-commerce founders who need actionable competitive insight without manually scrolling through 50 product pages and 10,000 reviews.

## What It Does

Run one command. Get a complete competitive intelligence package:

- **Interactive HTML dashboard** — Premium SaaS-grade visualization, opens in any browser
- **PDF executive report** — Print-ready strategic briefing
- **Excel data export** — 7 sheets of raw + analyzed data
- **AI-generated insights** — Plain-English strategic recommendations
- **Trust & integrity alerts** — Statistical detection of inflated/fake reviews

## Capabilities

### Pricing Intelligence
- Distribution analysis (mean, median, percentiles, std dev)
- Automatic segmentation into Budget / Mid-range / Premium
- Underserved price-band identification
- Outlier detection

### Voice of Customer
- Theme extraction from positive and negative reviews
- Keyword-based sentiment analysis (works offline)
- Cross-product aggregation: what does the *category* love and hate?
- Brand-level sentiment comparison

### Competitive Positioning
- Price × Rating quadrant analysis (Premium / Value / Overpriced / Low-end)
- Share-of-voice by brand (review volume weighted)
- Top performer ranking via composite score
- Market gap identification (emerging brands, vulnerable leaders, underserved niches)

### Trust & Integrity Detection
Statistical heuristics to flag suspicious products:
- Disproportionate 5-star ratings (>85%)
- Low verified-purchase ratios
- Review bursts (many reviews on the same day)
- Short generic 5-star clusters
- Rating-volume mismatches

### Strategic Insights
Auto-generated recommendations across:
- Pricing strategy
- Positioning
- Product quality priorities
- Marketing messaging
- Competitive landscape analysis
- Market opportunities

## Quick Start

```bash
git clone https://github.com/YOUR_USERNAME/market-intelligence-platform.git
cd market-intelligence-platform
pip install -r requirements.txt
python main.py --demo
```

The demo generates 50 synthetic products across Amazon + Flipkart in the Bluetooth Earbuds category and produces all three reports. Total run time: ~2 seconds.

## Usage

```bash
# Demo with different category
python main.py --demo --category "Smart Watches" --count 75

# Different platforms
python main.py --demo --platforms "Amazon,eBay,Shopify"

# Your own data (JSON)
python main.py --input products.json --output reports/

# HTML dashboard only
python main.py --demo --no-pdf --no-excel
```

## Input Data Format

For real-world use, provide a JSON file matching the `Product` model:

```json
[
  {
    "product_id": "B0XYZ123",
    "name": "Wireless Earbuds Pro",
    "brand": "SoundCore",
    "platform": "Amazon",
    "url": "https://amazon.com/...",
    "selling_price": 49.99,
    "list_price": 79.99,
    "rating": 4.3,
    "review_count": 1247,
    "category": "Bluetooth Earbuds",
    "reviews": [
      {"rating": 5, "title": "Great!", "body": "Loved it", "verified_purchase": true, "date": "2024-05-01"}
    ]
  }
]
```

## Optional: LLM Enhancement

The platform works fully offline with rule-based intelligence. For enhanced narrative insights, set an API key:

```bash
export ANTHROPIC_API_KEY="..."   # or OPENAI_API_KEY
python main.py --demo
```

When detected, the platform enriches strategic insights with LLM-generated narrative.

## Project Structure

```
market-intelligence-platform/
├── main.py
├── requirements.txt
├── README.md
├── src/
│   ├── models.py              # Product, Review, Report data classes
│   ├── analyzer.py            # Main orchestrator
│   ├── scrapers/
│   │   ├── base.py            # Abstract base scraper
│   │   └── demo.py            # Synthetic data generator
│   ├── intelligence/
│   │   ├── pricing.py         # Price segments, gaps, distribution
│   │   ├── reviews.py         # Theme extraction, sentiment, fake detection
│   │   ├── competition.py     # Positioning, brand share, gaps
│   │   └── ai_insights.py     # Strategic narrative generation
│   └── reports/
│       ├── dashboard.py       # Premium interactive HTML
│       ├── pdf_report.py      # PDF executive briefing
│       └── excel_export.py    # Multi-sheet Excel workbook
└── output/                    # Generated reports
```

## Extending: Real Scrapers

The `src/scrapers/base.py` provides an abstract `BaseScraper` with retry, rate limiting, and polite delays. Implement a platform-specific scraper:

```python
from src.scrapers.base import BaseScraper
from src.models import Product, Review

class AmazonScraper(BaseScraper):
    PLATFORM_NAME = "Amazon"

    def search(self, query, limit=50):
        # Implement search results scraping
        ...

    def get_product_details(self, url):
        # Implement detail page scraping
        ...

    def get_reviews(self, product_url, limit=50):
        # Implement review scraping
        ...
```

## Tech Stack

- **Python 3.10+**
- **Plotly.js** — Interactive charts (loaded from CDN)
- **openpyxl** — Excel generation
- **reportlab** — PDF generation
- **BeautifulSoup + requests** — Scraping primitives
- **Optional**: Anthropic / OpenAI API for LLM-enhanced insights

## License

MIT
