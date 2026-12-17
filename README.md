# Export Guard — TypeInPic assessment prototype

**Problem:** an edited headline can be clipped while the app reports that the image is ready for export. This independent prototype validates glyph bounds before permitting a PNG export, then offers a readable repair rather than silently cropping text.

## Try it without installing anything

Open `index.html` in Chrome, Edge or Firefox. The complete poster and font are embedded; no internet access is required.

1. Start with the long headline. The guard should block export.
2. Click **Wrap to two lines** to repair the headline and enable the PNG download.
3. Try **Medium edit**, then **Fit one line**. Try **Original** for a valid baseline.
4. Change text or font size to see the check run again.

The dashed guide and glyph boxes disappear from the exported image because the guide overlay is separate. The browser demo uses Canvas actual glyph metrics; its exact pixel measurements may differ slightly from the Pillow reference. The browser JS passed a syntax check; the optional browser integration test is included but was not executed here because a Chromium executable was unavailable.

## Tested reference implementation

Requires Python 3.10+ and Pillow. The font is bundled so tests do not depend on system fonts.

```bash
python -m venv .venv
# Activate .venv (Windows: .venv\Scripts\activate; macOS/Linux: source .venv/bin/activate)
python -m pip install -r requirements.txt
python -m unittest -v test_preflight test_export
```

The default long edit fails with a nonzero exit status and writes no output:

```bash
python render_poster.py --output blocked.png
```

Repair and export a valid PNG:

```bash
python render_poster.py --repair wrap --output validated.png
python render_poster.py --text "SAVE 35% ON ALL ITEMS" --size 88 --repair fit --output fitted.png
```

`example-validated.png` is the actual generated long-edit repair: two lines at 72 px, no overflow into other poster content.

### Results

14/14 Python tests passed: 8 original geometry regression cases and 6 export integration tests. Tests assert precise expected overflow and largest fit; no unsafe file is written, all words survive wrapping, empty input fails, and a generated 1200×800 PNG changes no pixels outside the permitted edit region.

Optional UI integration test:
```bash
python -m pip install playwright
python -m playwright install chromium
python browser_demo_check.py
```

### Files

- `index.html`: self-contained interactive browser demo.
- `preflight.py`: reference glyph-bound and fit checks.
- `render_poster.py`: fail-closed fixture exporter with fit and wrap.
- `test_preflight.py`, `test_export.py`: deterministic Python regression/integration tests.
- `browser_demo_check.py`: optional end-to-end browser tests.
- `poster-background.png`, `example-validated.png`: synthetic fixture and actual validated output.
- `DejaVuSans-Bold.ttf`, `FONT-LICENSE.txt`: bundled font and licensing information.

### Scope and production integration

The prototype validates a single unrotated headline on a known synthetic background and a reserved edit area. It is not deployed to the TypeInPic service. A production guard should consume immutable render snapshots from the real compositor, account for rotation, shaping, outline, shadow, layer collisions and asynchronously loaded fonts, and check final output before charging or downloading. The browser demo uses Canvas and the reference uses Pillow; each validates its own renderer. No OCR, inpainting or font matching is implemented.

Success metrics: zero unacknowledged clipping on a fixture regression corpus; target <100 ms p95 local preflight (not yet measured); fewer failed first exports. No production metric or conversion uplift is claimed.
