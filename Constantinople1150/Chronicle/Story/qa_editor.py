"""Exercise the writing desk in a temporary local browser profile.

Run this script from the project virtual environment with Playwright and Chrome.
Use --captures to write optional review stills under ignored Work/Story/QA.
"""

import argparse
import json
from pathlib import Path
import sys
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
    page.set_default_timeout(8000)
    page.goto(root + "/Story/editor.html", wait_until="networkidle")
    page.evaluate("document.fonts.ready")
    field = page.locator("#form textarea")
    modal = page.locator("#modal")
    scene = lambda key: page.locator(f'[data-scene="{key}"]')
    select = lambda key: page.locator(f'[data-vertex="{key}"]')
    reply = lambda key: page.locator(f'[data-reply="{key}"]')
    practice = lambda key: page.locator(f'[data-try="{key}"]')
    ui = lambda name: page.get_by_role("button", name=name, exact=True)

    def shot(name):
        checks = page.evaluate("""() => {
            const items = ['body', '#toolbar', '.sheet', '#banner', '#flow', '#panels', '.resources'];
            return items.filter(q => {
                const a = document.querySelector(q);
                return a && a.scrollWidth > a.clientWidth + 2;
            });
        }""")
        assert not checks, (name, checks)
        if captures:
            QA.mkdir(parents=True, exist_ok=True)
            page.screenshot(path=QA / (name + ".png"), animations="disabled")

    def idle():
        expect(page.locator("#export")).to_have_attribute("aria-busy", "false")

    def reset():
        page.locator("#condition button").click()
        ui("Restore original").click()
        idle()

    for width, height in [(1440, 900), (1280, 720), (1024, 768), (390, 844)]:
        page.set_viewport_size({"width": width, "height": height})
        shot("opening-" + str(width))
    page.set_viewport_size({"width": 1280, "height": 720})
    old_en = field.first.input_value()
    old_pt = field.nth(1).input_value()
    field.first.fill("Hear the crust crackle?")
    field.nth(1).fill("Ouviu a casca estalar?")
    idle()
    expect(page.locator("#flow .words")).to_have_text("Hear the crust crackle?")
    page.reload(wait_until="networkidle")
    expect(field.first).to_have_value("Hear the crust crackle?")
    field.first.fill("")
    idle()
    expect(page.locator("#play")).to_be_disabled()
    expect(page.locator("#export")).to_be_disabled()
    page.locator("#undo").click()
    expect(field.first).to_have_value("Hear the crust crackle?")
    page.locator("#redo").click()
    expect(field.first).to_have_value("")
    page.locator("#undo").click()
    page.locator(".locale button").last.click()
    expect(page.locator("#flow .words")).to_have_text("Ouviu a casca estalar?")
    scene("staff").click()
    shot("market-pt")
    select("price").click()
    reply("fray").click()
    shot("price-pt")
    page.locator(".locale button").first.click()
    reset()
    expect(field.first).to_have_value(old_en)
    expect(field.nth(1)).to_have_value(old_pt)

    # Localized search also jumps directly to a named alternate line.
    page.keyboard.press("Control+k")
    page.locator("#find").fill("cortina")
    page.locator("#find").press("Enter")
    expect(page.locator("#flow .words")).to_contain_text("curtain")
    page.locator("#find").fill("")
    scene("oven").click()
    page.locator("#new-question").click()
    for index, text in enumerate(["Who bakes?", "Quem assa?", "My brother.", "Meu irmão."]):
        modal.locator("textarea").nth(index).fill(text)
    ui("Add to scene").click()
    expect(page.locator("#flow .words")).to_have_text("My brother.")
    page.locator("#rehearse").click()
    practice("back").click()
    expect(page.locator("#flow .words")).to_have_text(old_en)
    practice("oven_1").click()
    expect(page.locator("#flow .words")).to_have_text("My brother.")
    shot("aside")
    page.locator("#graph").click()
    select("oven").click()
    reply("claims").click()
    page.locator("#form .wide").first.click()
    for index, text in enumerate(["Look there.", "Olhe ali.", "Go on.", "Continue."]):
        modal.locator("textarea").nth(index).fill(text)
    ui("Add to scene").click()
    expect(page.locator("#flow .words")).to_have_text("Look there.")
    with page.expect_download() as info:
        page.locator("#export").click()
    text = info.value.path().read_text(encoding="utf-8")
    data = json.loads(text)
    assert data["nodes"]["oven_1"]["text"]["pt"] == "Meu irmão."
    assert data["nodes"]["oven_2"]["choices"][0]["next"] == "strip"
    reset()
    page.locator("#import").set_input_files({"name": "bad.json", "mimeType": "application/json", "buffer": b"{}"})
    expect(page.locator("#notice")).to_contain_text("Could not open")
    expect(page.locator('[data-vertex="oven_1"]')).to_have_count(0)
    page.locator("#import").set_input_files({"name": "draft.json", "mimeType": "application/json",
                                             "buffer": text.encode("utf-8")})
    expect(page.locator('[data-vertex="oven_1"]')).to_have_count(1)
    reset()
    scene("staff").click()
    ui("Direction").click()
    page.get_by_label("Gesture").select_option("inspect")
    page.get_by_label("Prop", exact=True).select_option("selvedge_a")
    expect(page.locator("#flow .prop")).to_have_text("Leon’s strip")
    ui("Journal").click()
    shot("journal")
    reset()

    # Force the fight's outcomes, verify that the skill gate and bread costs work.
    for name, node in [("Win", "won"), ("Lose", "lost"), ("Yield", "yielded")]:
        scene("staff").click()
        page.locator("#rehearse").click()
        practice("bout").click()
        ui(name).click()
        expect(page.locator("#flow .key").first).to_have_text(node)
    scene("counter").click()
    page.locator("#rehearse").click()
    practice("extra").click()
    page.get_by_label("Start coins").fill("0")
    page.get_by_label("Start coins").press("Tab")
    expect(practice("coin")).to_be_disabled()
    expect(practice("bread")).to_be_disabled()
    shot("empty-purse")
    practice("back").click()
    practice("divide").click()
    for action in ["well", "bread", "people", "read", "game", "sum", "catch", "take", "thirteen", "proof",
                   "thread", "reply", "hire"]:
        practice(action).click()
    expect(page.locator("#flow .objective")).to_have_text("A fair hire")
    expect(page.locator("#flow .words")).to_contain_text("Irene laughs")
    shot("ending")
    scene("shutter").click()
    select("rope").click()
    page.locator("#rehearse").click()
    page.get_by_label("Background", exact=True).select_option("scribe")
    expect(practice("catch")).to_be_disabled()
    shot("well")

    # Check narrow keyboard and touch-size layouts in both languages.
    page.set_viewport_size({"width": 390, "height": 844})
    shot("mobile-test")
    ui("Edit").click()
    shot("mobile-edit")
    ui("Scenes").click()
    scene("counter").click()
    reply("divide").click()
    page.locator(".locale button").last.click()
    shot("mobile-pt")
    ui("Caminhos").last.click()
    shot("mobile-counter")
    for width, height in [(320, 640), (768, 1024), (1024, 600), (1920, 1080)]:
        page.set_viewport_size({"width": width, "height": height})
        shot("pt-" + str(width))
    page.locator(".locale button").first.click()
    page.set_viewport_size({"width": 1280, "height": 720})
    scene("oven").click()
    field.first.fill("Play this draft.")
    idle()
    page.locator("#condition button").click()
    shot("diagnostics")
    page.keyboard.press("Escape")
    expect(modal).to_be_hidden()

    # Test the handoff without requiring a district bake. The game's own
    # tests are responsible for opening this payload in the 3D district.
    destination = root + "/?draft=1"
    page.route(destination, lambda r: r.fulfill(status=200, content_type="text/html", body="<title>Draft</title>"))
    page.locator("#play").click()
    page.wait_for_url(destination)
    played = page.evaluate("JSON.parse(localStorage.getItem('chronicle.story.draft.v1'))")
    assert played["nodes"]["oven"]["text"]["en"] == "Play this draft."
    page.goto(root + "/Story/editor.html?lang=pt", wait_until="networkidle")
    expect(page.locator("html")).to_have_attribute("lang", "pt-BR")
    expect(page.locator("#flow .words")).to_have_text(old_pt)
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
                    page = browser.new_page(locale="en-US")
                    exercise(page, f"http://127.0.0.1:{server.server_port}", options.captures)
                finally:
                    browser.close()
        finally:
            server.shutdown()
    print("Story desk passed. Bilingual editing, playtests, save and draft handoff verified.")


if __name__ == "__main__":
    main()
