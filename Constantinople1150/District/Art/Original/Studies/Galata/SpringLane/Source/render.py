"""Recreate the six review plates from their editable SVGs. Requires Python and Playwright."""
import argparse
import os
from pathlib import Path
import re
import shutil
import struct
import xml.etree.ElementTree as ET

from playwright.sync_api import sync_playwright


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
EXPECTED = (3200, 2320)
PARSER = argparse.ArgumentParser(description=__doc__)
PARSER.add_argument("--browser", help="Optional local Chrome or Chromium executable")
PARSER.add_argument("--proof", action="store_true", help="Also render half-size review images")
PARSER.add_argument("numbers", nargs="*", type=int, help="Optional sheet numbers")
ARGS = PARSER.parse_args()


def launch(playwright):
    executable = ARGS.browser or os.environ.get("BROWSER_PATH")
    executable = executable or shutil.which("google-chrome") or shutil.which("chromium")
    if executable:
        return playwright.chromium.launch(executable_path=executable, headless=True, args=["--disable-gpu"])
    for options in ({"channel": "chrome"}, {}):
        try:
            return playwright.chromium.launch(headless=True, args=["--disable-gpu"], **options)
        except Exception:
            if not options:
                raise


def check_vector(src):
    xml = src.read_text(encoding="utf-8")
    root = ET.fromstring(xml)
    ids = [e.attrib["id"] for e in root.iter() if "id" in e.attrib]
    assert len(ids) == len(set(ids)), "SVG contains duplicate IDs"
    assert set(re.findall(r"url\(#([^)]+)\)", xml)) <= set(ids)
    assert not any(k in xml for k in ("<image", "undefined", "NaN", "Infinity"))
    assert tuple(int(root.attrib[k]) for k in ["width", "height"]) == EXPECTED
    return xml


def check_text(page):
    labels = page.evaluate("""() => [...document.querySelectorAll("text")].map(n=>{
            let b=n.getBoundingClientRect()
            return {v:n.textContent,l:b.x,r:b.right,t:b.y,b:b.bottom}
          })""")
    for i, a in enumerate(labels):
        assert min(a["l"], 3200-a["r"], a["t"], 2320-a["b"]) >= 29, ("Frame", a)
        for b in labels[i+1:]:
            dx = min(a["r"], b["r"]) - max(a["l"], b["l"])
            dy = min(a["b"], b["b"]) - max(a["t"], b["t"])
            assert dx <= 1 or dy <= 1, ("Text overlap", a, b)
    return len(labels)


with sync_playwright() as api:
    browser = launch(api)
    pages = sorted(ROOT.glob("[0-9][0-9]-*.svg"))
    assert len(pages) == 6, "Run Farm.cjs first"
    for src in pages:
        if ARGS.numbers and int(src.name[:2]) not in ARGS.numbers:
            continue
        image = src.with_suffix(".png")
        svg = check_vector(src)
        view = browser.new_page(viewport={"width": 3200, "height": 2320}, device_scale_factor=1)
        view.set_content("<style>*{margin:0;padding:0}</style>"+svg, wait_until="domcontentloaded")
        view.evaluate("document.fonts.ready")
        count = check_text(view)
        view.screenshot(path=image, full_page=True)
        with image.open("rb") as f:
            assert struct.unpack(">II", f.read(24)[16:24]) == EXPECTED
        if ARGS.proof:
            view.set_viewport_size({"width": 1600, "height": 1160})
            view.evaluate("""() => {
                let s = document.querySelector('svg')
                s.setAttribute('width','1600')
                s.setAttribute('height','1160')
            }""")
            view.screenshot(path=ROOT / ("Review-" + image.name))
        view.close()
        print(image.name, count, "labels", flush=True)
    browser.close()
