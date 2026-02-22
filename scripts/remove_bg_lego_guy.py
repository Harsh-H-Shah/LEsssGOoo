#!/usr/bin/env python3
"""Remove white and light grey background from Lego_guy.png and save with transparency."""
from pathlib import Path

try:
    from PIL import Image
    import numpy as np
except ImportError:
    print("Install: pip install Pillow numpy")
    raise

PROJECT_ROOT = Path(__file__).resolve().parent.parent
SRC = PROJECT_ROOT / "web" / "public" / "Lego_guy.png"
OUT = PROJECT_ROOT / "web" / "public" / "Lego_guy_nobg.png"

def main():
    if not SRC.exists():
        print(f"Source image not found: {SRC}")
        return
    img = Image.open(SRC).convert("RGBA")
    arr = np.array(img)
    r, g, b, a = np.rollaxis(arr, axis=-1)
    # Remove white and light grey (shadow): treat as transparent where R,G,B are all high
    threshold = 230
    mask = (r >= threshold) & (g >= threshold) & (b >= threshold)
    arr[mask, 3] = 0
    # Optional: soften edges by reducing alpha for near-white pixels
    soft = (r >= 210) & (g >= 210) & (b >= 210) & ~mask
    arr[soft, 3] = np.clip(arr[soft, 3] * 0.3, 0, 255).astype(np.uint8)
    out_img = Image.fromarray(arr, mode="RGBA")
    out_img.save(OUT, "PNG")
    print(f"Saved: {OUT}")

if __name__ == "__main__":
    main()
