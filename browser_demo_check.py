"""Optional automated desktop/mobile browser checks for the standalone demo.
Run with Playwright installed: python browser_demo_check.py
Chromium may be supplied via CHROMIUM_PATH.
"""
import os
from pathlib import Path
from tempfile import TemporaryDirectory
from io import BytesIO
from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright, expect

INDEX = Path(__file__).with_name("index.html").resolve()
with sync_playwright() as p:
    opts = {"headless": True, "args": ["--no-sandbox"]}
    if os.environ.get("CHROMIUM_PATH"):
        opts["executable_path"] = os.environ["CHROMIUM_PATH"]
    browser = p.chromium.launch(**opts)
    page = browser.new_page(viewport={"width": 1360, "height": 960}, accept_downloads=True)
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.goto(INDEX.as_uri())
    expect(page.locator("#state")).to_have_text("Export blocked")
    expect(page.locator("#download")).to_be_disabled()
    expect(page.locator("#fit")).to_be_disabled()
    expect(page.locator("#wrap")).to_be_enabled()
    print("PASS 1: long headline blocked; one-line fit unavailable")
    page.screenshot(path="blocked-demo.png")
    page.locator("#wrap").click()
    expect(page.locator("#state")).to_have_text("Ready to export")
    expect(page.locator("#layout")).to_have_text("2 lines")
    expect(page.locator("#overflow")).to_have_text("0 px")
    print("PASS 2: wrap repairs the same headline")
    page.screenshot(path="repaired-demo.png")
    with page.expect_download() as info:
        page.locator("#download").click()
    with TemporaryDirectory() as tmp:
        file=Path(tmp)/"poster.png"
        info.value.save_as(file)
        with Image.open(file) as im:
            assert im.size == (1200,800)
            # Pixel-exact match to canvas contents, not to guide-overlay canvas.
            import base64
            canvas_url=page.locator("#art").evaluate("(c)=>c.toDataURL('image/png')")
            refer=Image.open(BytesIO(base64.b64decode(canvas_url.split(",")[1])))
            assert ImageChops.difference(im.convert("RGB"),refer.convert("RGB")).getbbox() is None
            bg=Image.open(INDEX.with_name("poster-background.png")).convert("RGB")
            assert ImageChops.difference(bg.crop((0,0,1200,268)),im.convert("RGB").crop((0,0,1200,268))).getbbox() is None
            assert ImageChops.difference(bg.crop((0,465,1200,800)),im.convert("RGB").crop((0,465,1200,800))).getbbox() is None
    print("PASS 3: actual PNG is 1200×800; equals preview pixels; preserves outside headline band")
    page.get_by_role("button",name="Medium edit").click()
    expect(page.locator("#download")).to_be_disabled()
    expect(page.locator("#fit")).to_be_enabled()
    page.locator("#fit").click()
    expect(page.locator("#download")).to_be_enabled()
    expect(page.locator("#layout")).to_have_text("1 line")
    print("PASS 4: medium headline fit repairs overflow")
    page.get_by_role("button",name="Original").click()
    expect(page.locator("#download")).to_be_enabled()
    print("PASS 5: original headline exports")
    page.locator("#copy").fill("  ")
    expect(page.locator("#download")).to_be_disabled()
    print("PASS 6: empty headline blocked")
    page.locator("#copy").fill("Café")
    expect(page.locator("#download")).to_be_enabled()
    print("PASS 7: accented text supported")
    page.set_viewport_size({"width":390,"height":844})
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
    expect(page.locator("#download")).to_be_enabled()
    assert not errors,errors
    page.screenshot(path="mobile-demo.png",full_page=True)
    print("PASS 8: responsive 390px viewport; no script errors")
    browser.close()
