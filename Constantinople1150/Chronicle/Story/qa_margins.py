"""Check the illustrated notebook with the desk and a small game host.

The game host uses the real game stylesheet and a tiny ground fixture. The
separate Node test walks the baked survey through all six locations.
"""

import argparse
import sys
from pathlib import Path
from threading import Thread

from playwright.sync_api import expect, sync_playwright

HERE = Path(__file__).resolve().parent
QA = HERE.parents[2] / "Work" / "Story" / "QA"
sys.path.insert(0, str(HERE.parent))
import serve  # noqa: E402


def exercise(page, root, captures):
    errors = []
    page.on("pageerror", lambda e: errors.append(str(e)))
    page.on("response", lambda r: errors.append(f"{r.status} {r.url}") if r.status >= 400 else None)
    page.set_default_timeout(6000)
    loc = page.locator
    page.goto(root + "/Story/editor.html?notes=1", wait_until="networkidle")
    page.evaluate("document.fonts.ready")
    host = loc("[data-chronicle-margins]")
    dialog = host.locator("dialog")

    def shot(name):
        expect(dialog).to_be_visible()
        bad = dialog.evaluate("""d => [d, ...d.querySelectorAll('.page, .book, header, footer, .text, .cards')]
                                 .filter(e => e.scrollWidth > e.clientWidth + 2).map(e => e.className || e.localName)""")
        assert not bad, (name, bad)
        if captures:
            QA.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=QA / ("notes-" + name + ".png"), animations="disabled")

    ids = ["note_loaf", "note_arch", "note_scales", "note_dice", "note_loom", "note_cords"]
    answers = [2, 3, 1, 2, 3, 1]
    expect(host.locator("[data-note]")).to_have_count(6)
    shot("desk")
    for n, (key, answer) in enumerate(zip(ids, answers)):
        host.locator(f'[data-note="{key}"]').click()
        expect(host.locator("h2")).to_be_focused()
        expect(host.locator("svg.illustration")).to_have_attribute("role", "img")
        shot(key)
        page.keyboard.press(str(1 + answer % 3))
        expect(host.locator(".feedback")).to_be_visible()
        expect(host.locator(".progress")).to_have_text(f"{n} / 6")
        page.keyboard.press(str(answer))
        expect(host.locator(".progress")).to_have_text(f"{n+1} / 6")
        expect(host.locator(".references a").first).to_be_visible()
        expect(host.locator(".complete")).to_have_count(int(n == 5))
        if n == 1:
            shot("pair")
        host.locator("footer .plain").click()
    expect(host.locator(".reflection")).to_have_count(3)
    expect(host.locator(".complete")).to_be_visible()
    shot("complete")
    page.keyboard.press("Escape")
    expect(dialog).to_be_hidden()
    page.locator(".locale button").last.click()
    page.locator("#margins").click()
    expect(dialog).to_have_attribute("lang", "pt-BR")
    expect(host.locator(".complete")).to_be_visible()
    host.locator("footer .plain").click()
    expect(host.locator(".progress")).to_have_text("0 / 6")
    page.set_viewport_size({"width": 390, "height": 844})
    shot("mobile-pt")
    host.locator('[data-note="note_loom"]').click()
    shot("mobile-loom")
    page.keyboard.press("3")
    shot("mobile-source")
    host.locator("footer .gold").click()
    expect(host.locator("[data-answer]")).to_have_count(3)
    page.set_viewport_size({"width": 320, "height": 640})
    shot("small-pt")
    page.keyboard.press("Escape")
    page.set_viewport_size({"width": 1280, "height": 720})

    # Isolate the notebook from any existing journey. The real map, surface
    # rendering, input loop and campaign are intentionally outside this host.
    url = root + "/Story/notes-fixture.html"
    page.route(url, lambda r: r.fulfill(status=200, content_type="text/html",
        body='<!doctype html><link rel="stylesheet" href="/Interface/game.css"><button id="open">Journal</button>'))
    page.goto(url, wait_until="networkidle")
    page.evaluate("""async () => {
        const {mountMargins} = await import('./margins.mjs');
        const {objects} = await import('./margin-data.mjs');
        const routes = Object.fromEntries(objects.map((o, i) => [o.route, { [o.stop]: [i*30, 0, 0, 0, 0] }]));
        const ground = {nearest: (x,y) => ({x, y, z:0}), trace: () => 1};
        const log = window.log = [];
        window.book = mountMargins({ground, routes,
            getLanguage: ()=>'en', getStory: () => ({flags:['shared']}),
            onFocus: open => log.push('focus:' + open),
            onSave: state => log.push('save:' + state.found.length),
            onMap: mark => log.push('map:' + mark.id)
        });
        document.querySelector('#open').onclick = () => book.openJournal();
    }""")
    page.locator("#open").click()
    host.locator('[data-note="note_loaf"]').click()
    expect(host.locator("[data-answer]")).to_have_count(0)
    shot("clue")
    host.locator("[data-map]").click()
    expect(dialog).to_be_hidden()
    expect(page.locator("#open")).to_be_focused()
    assert page.evaluate("window.log") == ["focus:true", "focus:false", "map:note_loaf"]
    assert not page.evaluate("window.book.open('missing')")
    for i, key in enumerate(ids[:2]):
        assert page.evaluate("i=>book.open(book.nearest(book.markers[i]).id)", i)
        # Tab and Shift-Tab cannot focus a background control in a modal.
        for keypress in ["Tab", "Tab", "Shift+Tab", "Tab", "Tab"]:
            page.keyboard.press(keypress)
            expect(page.locator("#open")).not_to_be_focused()
        host.locator(f'[data-answer="{answers[i]}"]').click()
        expect(host.locator(".references")).to_be_attached()
        expect(host.locator("a")).to_have_count(0)
        if i == 1:
            expect(host.locator(".joined")).to_contain_text("Anna’s knife")
            shot("game-pair")
        page.keyboard.press("Escape")
    assert page.evaluate("window.log.filter(x=>x.startsWith('save'))") == ["save:1", "save:2"]
    assert page.evaluate("book.restore(book.serialize())")
    assert not page.evaluate("book.restore({version:1,found:['ghost']})")
    assert page.evaluate("book.found") == 2
    page.evaluate("book.openJournal()")
    page.evaluate("book.dispose()")
    expect(host).to_have_count(0)
    assert page.evaluate("window.log.at(-1)") == "focus:false"
    assert not errors, errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--captures", action="store_true")
    parser.add_argument("--browser", default="chrome", choices=["chrome", "msedge", "chromium"])
    options = parser.parse_args()
    with serve.server() as server:
        Thread(target=server.serve_forever, daemon=True).start()
        try:
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(channel=options.browser, headless=True)
                try:
                    page = browser.new_page(locale="en-US", viewport={"width": 1280, "height": 720})
                    exercise(page, f"http://127.0.0.1:{server.server_port}", options.captures)
                finally:
                    browser.close()
        finally:
            server.shutdown()
    print("City notes passed. Six studies, three pairs, keyboard, map, save and desk sources.")


if __name__ == "__main__":
    main()
