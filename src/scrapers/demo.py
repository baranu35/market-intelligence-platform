"""
Demo Data Generator
====================
Generates realistic competitor product data for demos and testing.
Produces data identical in structure to what real scrapers return,
including realistic reviews, pricing patterns, and fake review signals.
"""

import random
import logging
from datetime import datetime, timedelta

from ..models import Product, Review

logger = logging.getLogger(__name__)


# Product catalog templates by category
CATEGORIES = {
    "Bluetooth Earbuds": {
        "brands": ["SoundCore", "Jabra", "JBL", "Sony", "Bose", "OnePlus", "Realme",
                   "boAt", "Noise", "Boult", "Mivi", "AirDopes", "Skullcandy"],
        "name_patterns": [
            "{brand} {model} Wireless Earbuds",
            "{brand} {model} TWS Earphones",
            "{brand} {model} Active Noise Cancelling Earbuds",
            "{brand} {model} Sports Earbuds",
            "{brand} {model} Pro Wireless Earphones",
        ],
        "models": ["Pro", "Plus", "Air", "Lite", "Max", "Mini", "X1", "X2", "200",
                   "300", "500", "Core", "Boost", "Ultra", "Elite", "Sport"],
        "price_range": (15, 250),
        "positive_themes": [
            "Excellent sound quality with deep bass",
            "Comfortable fit for long hours",
            "Great battery life (6-8 hours)",
            "Clear call quality",
            "Easy pairing with phones",
            "Stylish design and premium build",
            "Good noise cancellation",
            "Value for money",
            "Quick charging feature",
            "Touch controls work well",
        ],
        "negative_themes": [
            "Battery degrades after a few months",
            "Charging case stops working",
            "One earbud stops connecting",
            "Call quality is poor in noisy environments",
            "Earbuds fall out during exercise",
            "Bluetooth connection drops frequently",
            "Sound has too much bass, no clarity",
            "Customer service unresponsive",
            "Build quality feels cheap",
            "Touch controls register accidentally",
        ],
    },
    "Smart Watches": {
        "brands": ["Apple", "Samsung", "Xiaomi", "Amazfit", "Fitbit", "boAt", "Noise",
                   "Fire-Boltt", "Garmin", "OnePlus", "Realme", "Fastrack"],
        "name_patterns": [
            "{brand} {model} Smartwatch",
            "{brand} {model} Fitness Tracker",
            "{brand} {model} Sport Watch",
            "{brand} {model} Health Monitor",
        ],
        "models": ["Watch 1", "Watch 2", "Watch 3", "GT", "GTR", "Stratos", "Bip",
                   "Pro", "Ultra", "Max", "Sport", "Active", "Classic"],
        "price_range": (25, 400),
        "positive_themes": [
            "Accurate heart rate monitoring",
            "Long battery life (5-7 days)",
            "Bright AMOLED display",
            "Comfortable strap material",
            "Many sports tracking modes",
            "Sleep tracking is detailed",
            "Easy to read notifications",
            "Good GPS accuracy",
            "Premium build quality",
            "Compatible with multiple apps",
        ],
        "negative_themes": [
            "Inaccurate step counter",
            "Heart rate readings are off",
            "Strap breaks within months",
            "App connectivity issues",
            "Battery drains quickly with always-on display",
            "GPS takes too long to lock",
            "Watch face options are limited",
            "Display scratches easily",
            "Touch responsiveness is poor",
            "Sleep tracking is unreliable",
        ],
    },
    "Phone Chargers": {
        "brands": ["Anker", "Belkin", "Samsung", "Xiaomi", "Mi", "Aukey", "Spigen",
                   "RAVPower", "Baseus", "UGREEN", "Portronics", "Ambrane"],
        "name_patterns": [
            "{brand} {wattage}W Fast Charger",
            "{brand} {wattage}W USB-C Power Adapter",
            "{brand} {wattage}W GaN Charger",
            "{brand} PowerDelivery {wattage}W Charger",
        ],
        "models": ["20", "25", "30", "33", "45", "65", "100", "120"],
        "price_range": (8, 80),
        "positive_themes": [
            "Charges phone really fast",
            "Compact and travel-friendly",
            "Good build quality",
            "Multiple device compatibility",
            "Does not heat up much",
            "Cable feels durable",
            "Power Delivery works as advertised",
            "Reliable brand reputation",
            "Reasonable price for the wattage",
            "Works with laptops too",
        ],
        "negative_themes": [
            "Stopped working after 2 months",
            "Heats up too much during use",
            "Not the advertised wattage",
            "Cable broke at the connector",
            "Doesn't support fast charging on my phone",
            "Bulky design",
            "Pins of plug are loose",
            "Charging is slower than original adapter",
            "Burning smell after few weeks",
            "Compatibility issues with some phones",
        ],
    },
}


REVIEW_TEMPLATES_POSITIVE = [
    "Absolutely love this product! {theme} I would definitely recommend to friends.",
    "Great purchase. {theme} Worth every penny.",
    "Been using for {duration} now. {theme} Very happy with this.",
    "{theme} Best in this price range, honestly.",
    "Bought after reading reviews. {theme} Not disappointed at all.",
    "Excellent value for money. {theme} Will buy again.",
    "5 stars! {theme} Exactly as described.",
    "Perfect for my needs. {theme} Highly recommended.",
]

REVIEW_TEMPLATES_NEGATIVE = [
    "Disappointed with this purchase. {theme} Returning it.",
    "Not as good as expected. {theme} Waste of money.",
    "Stopped working in {duration}. {theme} Avoid this brand.",
    "{theme} Customer support is useless. Don't buy.",
    "Build quality is terrible. {theme} Cheap materials.",
    "Bad experience. {theme} Should have spent more on a better brand.",
    "1 star is too generous. {theme} Total ripoff.",
    "Worse than the cheaper alternatives. {theme} Returning.",
]

REVIEW_TEMPLATES_NEUTRAL = [
    "It's okay. {pos_theme} but {neg_theme}",
    "Mixed feelings. On one hand, {pos_theme}. On the other, {neg_theme}",
    "Average product. {pos_theme} However, {neg_theme}",
    "3 stars because {pos_theme} but {neg_theme}",
]

DURATIONS = ["2 weeks", "1 month", "3 months", "6 months", "a year", "few days", "2 months"]


def _generate_review(product_data: dict, rating: int, days_ago: int) -> Review:
    """Generate a single realistic review."""
    pos_themes = product_data["positive_themes"]
    neg_themes = product_data["negative_themes"]

    if rating >= 4:
        template = random.choice(REVIEW_TEMPLATES_POSITIVE)
        body = template.format(
            theme=random.choice(pos_themes),
            duration=random.choice(DURATIONS),
        )
        title = random.choice([
            "Highly recommended!", "Great product", "Worth it",
            "Excellent quality", "Five stars", "Love it",
            "Best purchase", "Very satisfied",
        ])
    elif rating <= 2:
        template = random.choice(REVIEW_TEMPLATES_NEGATIVE)
        body = template.format(
            theme=random.choice(neg_themes),
            duration=random.choice(DURATIONS),
        )
        title = random.choice([
            "Disappointed", "Don't buy", "Waste of money",
            "Poor quality", "Defective", "Returning",
            "Not worth it", "Avoid",
        ])
    else:
        template = random.choice(REVIEW_TEMPLATES_NEUTRAL)
        body = template.format(
            pos_theme=random.choice(pos_themes),
            neg_theme=random.choice(neg_themes),
        )
        title = random.choice(["Mixed feelings", "It's okay", "Average", "Could be better"])

    date = (datetime.now() - timedelta(days=days_ago)).strftime("%Y-%m-%d")

    return Review(
        rating=rating,
        title=title,
        body=body,
        date=date,
        verified_purchase=random.random() > 0.15,
        helpful_votes=random.randint(0, 25) if rating != 3 else random.randint(0, 5),
        reviewer_id=f"R{random.randint(100000, 999999)}",
    )


def _inject_fake_review_pattern(reviews: list, intensity: str = "high") -> list:
    """Inject suspicious review patterns for fake review detection demo."""
    if intensity == "high":
        # Cluster of 5-star reviews on similar dates
        burst_date = datetime.now() - timedelta(days=random.randint(15, 60))
        for _ in range(random.randint(8, 15)):
            reviews.append(Review(
                rating=5,
                title=random.choice(["Amazing!", "Best ever!", "Love it!", "5 stars!"]),
                body="Great product, fast delivery, exactly as described. Highly recommend!",
                date=(burst_date + timedelta(days=random.randint(0, 2))).strftime("%Y-%m-%d"),
                verified_purchase=False,
                helpful_votes=0,
                reviewer_id=f"R{random.randint(100000, 999999)}",
            ))
    return reviews


def generate_demo_products(category: str = "Bluetooth Earbuds",
                          platforms: list = None,
                          count: int = 50,
                          inject_fakes: bool = True) -> list[Product]:
    """
    Generate realistic demo products for a category.

    Args:
        category: Product category to generate
        platforms: List of platforms (e.g., ["Amazon", "Flipkart"])
        count: Total products to generate
        inject_fakes: Whether to inject fake review patterns into some products
    """
    if platforms is None:
        platforms = ["Amazon", "Flipkart"]

    if category not in CATEGORIES:
        category = "Bluetooth Earbuds"

    cat_data = CATEGORIES[category]
    products = []

    for i in range(count):
        brand = random.choice(cat_data["brands"])
        model = random.choice(cat_data["models"])
        name_pattern = random.choice(cat_data["name_patterns"])
        platform = random.choices(platforms, weights=[6, 4] if len(platforms) == 2 else None)[0]

        # Build product name
        if "{wattage}" in name_pattern:
            name = name_pattern.format(brand=brand, wattage=model)
        else:
            name = name_pattern.format(brand=brand, model=model)

        # Pricing: bell curve around mid-range
        price_min, price_max = cat_data["price_range"]
        list_price = round(random.triangular(price_min, price_max, (price_min + price_max) / 2), 2)
        discount_pct = random.choices(
            [0, 5, 10, 15, 20, 30, 40, 50, 60],
            weights=[5, 10, 15, 20, 20, 15, 8, 5, 2]
        )[0]
        selling_price = round(list_price * (1 - discount_pct / 100), 2)

        # Rating distribution (most are 3.5-4.5)
        rating = round(random.choices(
            [2.5, 3.0, 3.5, 3.8, 4.0, 4.2, 4.4, 4.5, 4.7, 4.9],
            weights=[2, 5, 8, 12, 18, 20, 15, 12, 5, 3]
        )[0] + random.uniform(-0.1, 0.1), 1)
        rating = max(1.0, min(5.0, rating))

        # Review count (correlates with sales/popularity, but with noise)
        if random.random() < 0.15:
            # Best sellers
            review_count = random.randint(2000, 15000)
        elif random.random() < 0.4:
            review_count = random.randint(500, 2000)
        else:
            review_count = random.randint(20, 500)

        # Generate sample reviews (10-25 per product, fewer than total review_count)
        sample_size = min(random.randint(10, 25), review_count)
        reviews = []

        # Distribute review ratings based on overall rating
        for _ in range(sample_size):
            if rating >= 4.3:
                r = random.choices([5, 4, 3, 2, 1], weights=[60, 25, 8, 4, 3])[0]
            elif rating >= 3.8:
                r = random.choices([5, 4, 3, 2, 1], weights=[40, 30, 15, 10, 5])[0]
            elif rating >= 3.0:
                r = random.choices([5, 4, 3, 2, 1], weights=[25, 25, 25, 15, 10])[0]
            else:
                r = random.choices([5, 4, 3, 2, 1], weights=[10, 15, 20, 25, 30])[0]

            days_ago = random.randint(1, 365)
            reviews.append(_generate_review(cat_data, r, days_ago))

        # Inject fake review pattern for ~10% of products
        if inject_fakes and random.random() < 0.10:
            reviews = _inject_fake_review_pattern(reviews, "high")

        product = Product(
            product_id=f"{platform[:3].upper()}-{i+1:04d}",
            name=name,
            brand=brand,
            platform=platform,
            url=f"https://{platform.lower()}.com/product/{i+1:04d}",
            image_url=f"https://{platform.lower()}.com/img/{i+1}.jpg",
            selling_price=selling_price,
            list_price=list_price,
            currency="USD",
            rating=rating,
            review_count=review_count,
            category=category,
            description=f"{brand} {model} - High quality {category.lower()} with premium features",
            bullet_points=[
                "Premium build quality",
                "Advanced features",
                "Long lasting battery" if "Battery" in str(cat_data) else "Reliable performance",
                "Modern design",
                "Compatible with all devices",
            ],
            reviews=reviews,
        )
        products.append(product)

    logger.info(f"Generated {len(products)} demo products for category: {category}")
    return products
