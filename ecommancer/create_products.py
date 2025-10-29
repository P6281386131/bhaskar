import os
import django
import urllib.request
from django.core.files.base import ContentFile
from urllib.error import URLError, HTTPError
from urllib.request import Request, urlopen
from pathlib import Path
import uuid

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "ecommancer.settings")
django.setup()

from django.conf import settings
from store.models import Product

# ensure media dir exists
media_root = settings.MEDIA_ROOT or (settings.BASE_DIR / "media")
os.makedirs(str(media_root), exist_ok=True)

# base dir and local sample images dir (optional — put exact images named by slug here)
BASE_DIR = Path(__file__).resolve().parent
SAMPLE_IMAGES_DIR = BASE_DIR / "sample_images"
os.makedirs(str(SAMPLE_IMAGES_DIR), exist_ok=True)

def fetch_local_image(slug):
    """Return bytes of a local sample image if present, else None."""
    for ext in ("jpg", "jpeg", "png", "webp"):
        p = SAMPLE_IMAGES_DIR / f"{slug}.{ext}"
        if p.exists():
            with open(p, "rb") as f:
                return f.read()
    return None

# Items: you can set "image_url" exactly to force a specific image.
# If no image_url, the script will try multiple targeted queries (best-effort).
items = [
    {
        "name": "Leather Bag",
        "description": "Stylish leather bag",
        "price": "49.99",
        "slug": "leather-bag",
        "queries": ["leather bag", "handbag", "bag"],
        "image_url": "https://rukminim2.flixcart.com/image/612/612/xif0q/backpack/n/n/8/laptop-backpack-1010-medium-waterproof-school-bag-college-bag-original-imagyghvxjsaf7zs.jpeg?q=70.", 
    },
    {
        "name": "Travel Backpack",
        "description": "Durable travel backpack",
        "price": "59.99",
        "slug": "travel-backpack",
        "queries": ["travel backpack", "backpack", "rucksack"],
    },
    {
        "name": "Smartphone X",
        "description": "Latest smartphone model",
        "price": "699.00",
        "slug": "smartphone-x",
        "queries": ["smartphone", "phone", "mobile phone"],
    },
    {
        "name": "Wireless Earbuds",
        "description": "Noise-cancelling earbuds",
        "price": "129.00",
        "slug": "wireless-earbuds",
        "queries": ["earbuds", "wireless earbuds", "earphones"],
    },
    {
        "name": "Sports Watch",
        "description": "Waterproof sports watch",
        "price": "199.00",
        "slug": "sports-watch",
        "queries": ["sports watch", "smartwatch", "wrist watch"],
    },
    {
        "name": "Laptop Pro",
        "description": "High performance laptop",
        "price": "1299.00",
        "slug": "laptop-pro",
        "queries": ["laptop", "notebook", "computer laptop"],
    },
    {
        "name": "Camera DSLR",
        "description": "Professional DSLR camera",
        "price": "899.00",
        "slug": "camera-dslr",
        "queries": ["dslr camera", "camera", "photography camera"],
    },
]

def try_download(url):
    """Download bytes from url, return (bytes, final_url, content_type) or raise."""
    req = Request(url, headers={"User-Agent": "Mozilla/5.0"})
    resp = urlopen(req, timeout=20)
    data = resp.read()
    final = resp.geturl()
    content_type = resp.headers.get("Content-Type", "")
    return data, final, content_type

def fetch_image_for_item(it):
    # 1) try local exact image
    local = fetch_local_image(it["slug"])
    if local:
        return local

    # 2) try explicit image_url (force update). Validate it's an image.
    if it.get("image_url"):
        try:
            data, final, content_type = try_download(it["image_url"])
            if content_type and content_type.split(";")[0].startswith("image"):
                return data
            # sometimes servers redirect to a page — try fetching final url anyway if it looks like an image extension
            if final and any(final.lower().endswith(ext) for ext in (".jpg", ".jpeg", ".png", ".webp")):
                return data
            # otherwise treat as failure and fall through to queries
        except Exception:
            pass

    # 3) try targeted Unsplash queries (best-effort)
    for q in it.get("queries", []):
        try:
            q_enc = urllib.request.quote(q)
            unsplash_url = f"https://source.unsplash.com/800x600/?{q_enc}"
            data, final, content_type = try_download(unsplash_url)
            if data and len(data) > 1000:
                return data
        except Exception:
            continue

    # 4) fallback to deterministic picsum seed
    picsum_url = f"https://picsum.photos/seed/{it['slug']}/800/600"
    data, final, content_type = try_download(picsum_url)
    return data

# Create products and attach images
for it in items:
    prod, created = Product.objects.get_or_create(
        name=it["name"],
        defaults={"description": it["description"], "price": it["price"]},
    )

    # Force update if explicit image_url/local image exists or product has no image
    should_update = bool(it.get("image_url")) or (fetch_local_image(it["slug"]) is not None) or not bool(prod.image)

    if should_update:
        try:
            # remove old image file
            if prod.image:
                prod.image.delete(save=False)

            img_data = fetch_image_for_item(it)

            # create a unique filename to avoid browser caching of the old file
            ext = ".jpg"
            filename = f"{it['slug']}_{uuid.uuid4().hex[:8]}{ext}"
            prod.image.save(filename, ContentFile(img_data), save=True)
            prod.save()
            print("Saved image for:", prod.name, "->", filename)
        except Exception as e:
            print("Failed to save image for:", prod.name, "-", repr(e))
    else:
        print("Already has image and no update requested:", prod.name)

print("Total products:", Product.objects.count())