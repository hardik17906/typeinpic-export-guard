"""Deterministic reference implementation of a single-line export preflight."""
from functools import lru_cache
from pathlib import Path
from PIL import ImageFont

FONT_PATH = Path(__file__).with_name("DejaVuSans-Bold.ttf")

@lru_cache(maxsize=128)
def font(size):
    return ImageFont.truetype(str(FONT_PATH), size)

def inspect(text, px, baseline, canvas, safe_right=None):
    """Return source-coordinate glyph bounds and maximum overflow in pixels."""
    if px <= 0 or canvas[0] <= 0 or canvas[1] <= 0:
        raise ValueError("Font size and canvas dimensions must be positive")
    l, t, r, b = font(px).getbbox(text, anchor="ls")
    x, y = baseline
    box = (x+l, y+t, x+r, y+b)
    w, h = canvas
    right = min(w, safe_right if safe_right is not None else w)
    return box, max(0, -box[0], -box[1], box[2]-right, box[3]-h)

def fit(text, px, baseline, canvas, min_px=48, safe_right=None):
    """Return the largest permitted size that fits, or None; never crop."""
    for size in range(px, min_px-1, -1):
        if inspect(text, size, baseline, canvas, safe_right)[1] == 0:
            return size
    return None

def preflight(text, px, baseline, canvas, safe_right=None):
    box, overflow = inspect(text, px, baseline, canvas, safe_right)
    return {"status": "BLOCK" if overflow else "PASS", "box": box,
            "overflow_px": overflow,
            "fit_px": fit(text, px, baseline, canvas, safe_right=safe_right)}
