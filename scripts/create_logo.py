"""Generate a colourful logo for the app. Run once: python scripts/create_logo.py"""
from pathlib import Path

try:
    from PIL import Image, ImageDraw
except ImportError:
    print("Install Pillow: pip install Pillow")
    exit(1)

assets = Path(__file__).resolve().parent.parent / "assets"
assets.mkdir(parents=True, exist_ok=True)
out = assets / "logo.png"

# 64x64 colourful logo: gradient-style circle (blue to teal) with a simple face
w, h = 64, 64
img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
draw = ImageDraw.Draw(img)

# Outer ring - teal/cyan accent
draw.ellipse([0, 0, w, h], outline=(6, 182, 212, 255), width=3)
# Main circle - blue gradient effect (solid blue with slight highlight)
draw.ellipse([3, 3, w - 3, h - 3], fill=(37, 99, 235, 255), outline=(59, 130, 246, 255))
# Inner highlight (top-left) for depth
draw.ellipse([8, 8, 28, 28], fill=(96, 165, 250, 180))
# Eyes - white with dark centre
draw.ellipse([18, 24, 26, 32], fill=(255, 255, 255, 255))
draw.ellipse([38, 24, 46, 32], fill=(255, 255, 255, 255))
draw.ellipse([21, 26, 24, 29], fill=(37, 99, 235, 255))
draw.ellipse([41, 26, 44, 29], fill=(37, 99, 235, 255))
# Smile - orange/amber accent
draw.arc([20, 30, 44, 50], start=0, end=180, fill=(245, 158, 11, 255), width=2)

img.save(out)
print(f"Logo saved to {out}")
