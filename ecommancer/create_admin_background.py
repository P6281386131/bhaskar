import os
import math
from pathlib import Path
import django

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "ecommancer.settings")
django.setup()

from django.conf import settings
from store.models import Product
from PIL import Image, ImageOps

BASE_DIR = Path(__file__).resolve().parent
STATIC_IMAGES_DIR = BASE_DIR / "store" / "static" / "store" / "images"
STATIC_IMAGES_DIR.mkdir(parents=True, exist_ok=True)
OUT_PATH = STATIC_IMAGES_DIR / "products_bg.jpg"

# collect image file paths from products (or sample_images folder fallback)
media_root = Path(settings.MEDIA_ROOT or (settings.BASE_DIR / "media"))
sample_dir = BASE_DIR / "sample_images"

img_paths = []
for p in Product.objects.all():
    if p.image and getattr(p.image, "path", None):
        path = Path(p.image.path)
        if path.exists():
            img_paths.append(path)
# fallback: use any sample images if none found
if not img_paths and sample_dir.exists():
    for ext in ("jpg", "jpeg", "png", "webp"):
        img_paths.extend(sorted(sample_dir.glob(f"*.{ext}")))

if not img_paths:
    raise SystemExit("No product images or sample_images found to build background.")

# grid calculation
n = len(img_paths)
cols = math.ceil(math.sqrt(n))
rows = math.ceil(n / cols)

tile = 300  # tile size in px
spacing = 8
width = cols * tile + (cols - 1) * spacing
height = rows * tile + (rows - 1) * spacing

canvas = Image.new("RGB", (width, height), (240, 240, 240))

i = 0
for r in range(rows):
    for c in range(cols):
        if i >= n:
            break
        try:
            im = Image.open(img_paths[i]).convert("RGB")
            im = ImageOps.fit(im, (tile, tile), Image.LANCZOS)
            x = c * (tile + spacing)
            y = r * (tile + spacing)
            canvas.paste(im, (x, y))
        except Exception:
            pass
        i += 1

# soften with a semi-transparent white overlay to keep admin readable
overlay = Image.new("RGBA", canvas.size, (255, 255, 255, 120))
canvas = canvas.convert("RGBA")
canvas = Image.alpha_composite(canvas, overlay).convert("RGB")

canvas.save(OUT_PATH, quality=85)
print("Saved admin background to:", OUT_PATH)