#!/usr/bin/env python3
"""Render the link-preview image static/images/og.jpg (1200x630) from tools/og/og.html.
Needs Python Playwright with a Chromium and Pillow: pip install playwright pillow && playwright install chromium"""
from pathlib import Path
from playwright.sync_api import sync_playwright
here = Path(__file__).resolve().parent
with sync_playwright() as p:
    b = p.chromium.launch(); pg = b.new_page(viewport={"width": 1200, "height": 630})
    pg.goto((here / "og.html").as_uri()); pg.wait_for_timeout(500)
    pg.screenshot(path=str(here / "og.png")); from PIL import Image; Image.open(here / "og.png").convert("RGB").save(here.parent.parent / "static/images/og.jpg", quality=86, optimize=True, progressive=True); (here / "og.png").unlink(); b.close()
print("wrote static/images/og.jpg")
