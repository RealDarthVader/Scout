"""Each line describes a department, product family, brands, features, variants and price range."""

import random

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


class Product(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        str_min_length=1,
        str_max_length=1500,
        allow_inf_nan=False,
    )
    id: int = Field(gt=0, le=2**63 - 1, strict=True)
    name: str
    brand: str
    category: str
    subcategory: str
    description: str = ""
    price: int = Field(gt=0, le=10**9, strict=True)
    original_price: int = Field(gt=0, le=10**9, strict=True)
    rating: float = Field(ge=0, le=5)
    review_count: int = Field(ge=0, le=10**9)
    image_url: HttpUrl | None = None
    tags: list[str] = Field(max_length=40)
    in_stock: bool = Field(strict=True)


FAMILIES = """Electronics|Smartphone|Apple Samsung OnePlus Xiaomi|5G,AMOLED,Dual SIM,OLED|128GB,256GB,512GB|12000 92000
Electronics|Laptop|Dell Lenovo Acer Asus|Gaming,Business,Ultralight,Convertible|Ryzen 7,Intel i5,Intel i7|35000 125000
Audio|Headphones|Sony Bose JBL Sennheiser|Wireless,Wireless Gaming,Studio,Wired|Over-Ear,Noise Cancelling,Foldable|1299 19999
Audio|Earphones|Sony JBL boAt Nothing|Wireless,Sports,Wired|In-Ear,Noise Isolation,Microphone|599 5999
Electronics|Smartwatch|Apple Noise Garmin Samsung|Fitness,GPS,Sports|AMOLED,Heart Rate,Sleep Tracking|1599 25999
Computing|Mouse|Logitech Dell Razer HP|Wireless Gaming,Wireless,Ergonomic,Wired|Optical,Silent,Adjustable DPI|399 4599
Photography|Camera|Sony Canon Nikon Fujifilm|Mirrorless,Compact,Travel|4K,24MP,Wide Angle|19999 99999
Computing|Keyboard|Logitech Razer Asus HP|Wireless Gaming,Wireless,Mechanical,Compact|RGB,Backlit,Low Profile|999 7999
Home|Fan|Havells Bajaj Orient Usha|Table,Ceiling,Pedestal|Silent,Turbo,Energy Saving|999 4999
Kitchen|Blender|Philips Prestige Bajaj Bosch|Hand,Portable,Smoothie|Stainless Steel,Two Speed,Compact|899 4599
Books|Guide|Pearson Oxford McGraw Penguin|Python,Algorithms,Statistics,Data Structures|Workbook,Handbook,Illustrated|249 1499
Footwear|Shoes|Nike Adidas Asics Puma|Running,Walking,Casual,Sports|Mesh,Lightweight,Cushioned|1299 7999
Clothing|T-Shirt|Puma Levis Adidas Jockey|Cotton,Sports,Relaxed Fit|Crew Neck,Polo,Striped|399 2499
Bags|Backpack|Skybags Wildcraft Puma Safari|Travel,Laptop,Hiking,School|20L,25L,30L|699 3999
Sports|Racket|Yonex Wilson Head Cosco|Tennis,Badminton,Squash|Carbon,Lightweight,Graphite|999 6999
Office|Notebook|Classmate Paperkraft Navneet Camlin|Ruled,Spiral,Plain|A4,A5,B5|79 499"""
SEED = 42


def generate(size: int = 10000):
    """Cycle through families for stable, balanced samples."""
    rng = random.Random(SEED)
    rows = [line.split("|") for line in FAMILIES.splitlines()]
    for i in range(size):
        category, kind, brands, styles, variants, prices = rows[i % len(rows)]
        brand = rng.choice(brands.split())
        style = rng.choice(styles.split(","))
        variant = rng.choice(variants.split(","))
        series = rng.choice(
            ["Nova", "Arc", "Pulse", "Vista", "Edge", "Air", "Core", "Terra"]
        )
        model = f"{series} {i // len(rows) + 1}"
        colour = rng.choice(["Graphite", "Ivory", "Blue", "Olive", "Coral", "Silver"])
        extra = {
            "Laptop": "16GB RAM, 512GB SSD, Windows 11",
            "Smartphone": "8GB RAM, USB-C",
            "Shoes": "breathable lining, rubber sole",
            "Notebook": "180 pages",
            "Guide": "Practice exercises and worked examples",
        }.get(kind, variant)
        tags = [style + " " + kind, variant, colour]
        if "Wireless" in style:
            tags += ["Bluetooth 5.3", "Wireless " + kind]
            extra += " with rechargeable battery"
        if "Gaming" in style:
            tags.append("Gaming " + kind)
        if kind == "Earphones":
            tags.append("Earbuds")
        if kind == "Smartphone":
            tags.append("Mobile")
        price = rng.randint(*map(int, prices.split()))
        yield Product(
            id=i + 1,
            name=f"{brand} {model} {style} {kind} · {variant}",
            brand=brand,
            category=category,
            subcategory=kind,
            description=f"{colour} {style.lower()} {kind.lower()} from the {brand} {series} range. Features {extra}.",
            price=price,
            original_price=int(price * rng.choice([1, 1.1, 1.25, 1.4])),
            rating=round(rng.triangular(2.5, 5, 4.4), 1),
            review_count=rng.randrange(5000),
            tags=tags,
            in_stock=rng.random() > 0.09,
        ).model_dump(mode="json")
