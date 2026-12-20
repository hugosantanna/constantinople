"""Optional browser proof of the local review. Requires Python Playwright and Chromium or Edge."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import tempfile

from catalogue import WORK

def main():
    from playwright.sync_api import sync_playwright
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("page", type=Path, nargs="?", default=WORK / "Review" / "index.html")
    parser.add_argument("--screen", default="city-quest-map")
    parser.add_argument("--shots", type=Path, help="Local scratch directory for layout checks")
    parser.add_argument("--media", action="store_true", help="Decode every included capture and guide sheet")
    parser.add_argument("--edge", action="store_true")
    parser.add_argument("--chromium", type=Path, help="Existing Chromium or headless shell executable")
    args = parser.parse_args()
    url = args.page.resolve(strict=True).as_uri()
    with sync_playwright() as pw, tempfile.TemporaryDirectory() as scratch:
        browser = pw.chromium.launch(headless=True, channel="msedge" if args.edge else None,
                                     executable_path=str(args.chromium) if args.chromium else None)
        context = browser.new_context(viewport={"width":1440,"height":945}, accept_downloads=True,
                                      reduced_motion="reduce", offline=True)
        page = context.new_page()
        page.set_default_timeout(6500)
        logs = []
        page.on("pageerror", lambda error: logs.append(str(error)))
        page.on("requestfailed", lambda request: logs.append("Request failed for " + request.url))
        page.on("console", lambda message: logs.append(message.text) if message.type == "error" else None)
        def check(condition, message):
            if not condition:
                raise AssertionError(message + " " + " ".join(logs[-5:]))

        def proof(name):
            page.evaluate("document.fonts.ready")
            page.evaluate("""async()=>{const visible=[...document.images].filter(i=>{
                const r=i.getBoundingClientRect();
                return r.width && r.height && r.top<innerHeight && r.bottom>0 && r.left<innerWidth && r.right>0
            });
            await Promise.race([Promise.all(visible.map(i=>{i.loading="eager";return i.decode().catch(()=>{})})),
                                new Promise(resolve=>setTimeout(resolve,3000))])}""")
            if args.shots:
                args.shots.mkdir(parents=True, exist_ok=True)
                page.screenshot(path=str(args.shots / (name + ".png")))
            check(page.evaluate("document.documentElement.scrollWidth <= innerWidth"), "Horizontal overflow on " + name)

        page.goto(url)
        data = json.loads(page.locator("#data").text_content())
        count = len(data["rows"])
        if args.media:
            assets = {item["file"]: data["size"] for row in data["rows"] for item in row["views"].values()}
            assets.update({item["file"]: [item["width"], item["height"]] for item in data["art"]["pages"]})
            for i in range(0, len(assets), 6):
                group = list(assets.items())[i:i+6]
                broken = page.evaluate("""async files=>Promise.all(files.map(async ([file,[w,h]])=>{
                    const image=new Image();
                    image.src=file;
                    try{await image.decode()}catch(e){return file}
                    return image.naturalWidth===w && image.naturalHeight===h ? null : file;
                }))""",group)
                check(not any(broken), "Broken gallery images " + str(broken))
            print(f"PASS {len(assets)} decoded images and dimensions")
        proof("wall")
        check(page.locator(".tile").count() == count, "Missing tiles")
        check(page.evaluate("document.fonts.check('600 35px RegiaDisplay') && document.fonts.check('16px RegiaText')"),
              "Font fallback")
        page.click("#mode [data-mode=list]")
        page.fill("#search", args.screen)
        check(page.locator(".tile").count() == 1, "Wrong search result")
        page.click(".tile")
        check(page.locator("#viewer").is_visible(), "Viewer did not open")
        proof("screen")
        page.click("#compare [data-compare=wipe]")
        slider = page.locator("#canvas input")
        if slider.count():
            slider.fill("37")
            check(page.locator(".capture").evaluate("(el)=>el.style.getPropertyValue('--cut')")=="37%", "Wipe did not move")
        proof("wipe")
        page.click("#compare [data-compare=pair]")
        check(page.locator(".capture").count()==2, "Missing comparison")
        page.click("#zoom")
        proof("pair")
        page.keyboard.press("Escape")
        check(page.locator("#inspector").is_visible(), "Escape did not leave zoom")
        page.click("#vote button[data-vote=issue]")
        page.fill("#memo", "Check wrapping <b>again</b>.")
        page.click("#detailLang [data-lang='pt-BR']")
        check(not page.input_value("#memo"), "Note leaked between languages")
        page.click("#detailLang [data-lang='en']")
        check("again" in page.input_value("#memo"), "Original note lost")
        page.click("#close")
        page.click("[data-page=notes]")
        proof("notes")
        check(page.locator(".note").count()==1 and page.locator(".note b").count()==0, "Unsafe note")
        with page.expect_download() as pending:
            page.click("#export")
        saved = Path(scratch)/"test.json"
        pending.value.save_as(saved)
        doc = json.loads(saved.read_text("utf-8"))
        check(doc["notes"][0]["vote"]=="issue" and doc["notes"][0]["id"]==args.screen,"Invalid export")
        page.once("dialog", lambda dialog:dialog.accept())
        page.click("[data-delete]")
        page.set_input_files("#import", saved)
        page.wait_for_selector(".note")
        page.reload()
        page.wait_for_selector(".note")
        page.click("[data-page=system]")
        page.click("#system [data-style=cobalt]")
        proof("system")
        check(page.locator(".color").count()==14 and page.input_value("#variant")=="cobalt", "Variant controls diverged")
        page.click("[data-page=library]")
        page.wait_for_selector("#library h1")
        check(page.locator("#library .startup").count()==len(data["art"]["launcher"]["entries"]), "Launcher inventory mismatch")
        if len(data["art"]["pages"]) == 22:
            page.click("#langs [data-lang=en]")
            check(page.locator('.print[aria-current]').get_attribute("href")=="#library/PlanEN", "Wrong print")
            proof("library")
            page.click("#langs [data-lang=pt-BR]")
            check(page.locator('.print[aria-current]').get_attribute("href")=="#library/PlanPT", "Translation not selected")
            page.click("a[href='#library/Messages']")
            page.wait_for_selector(".savedlines")
            check(page.locator(".savedlines li").count()==8, "Notice labels missing")
            page.click("#langs [data-lang=en]")
            proof("notices")
        page.click("[data-page=screens]")
        page.click("#areas [data-area=armoury]")
        page.click("#mode [data-mode=grid]")
        manual = [r for r in data["rows"] if r["area"]=="armoury" and not r.get("stop") and not r["shot"]]
        if manual:
            page.click("#filters [data-filter=manual]")
            page.wait_for_selector(".tile")
            check(page.locator(".tile").count()==len(manual), "Manual review count differs")
            page.click("#filters [data-filter=manual]")
        page.click(".tile")
        old = page.locator("#detailTitle").inner_text()
        page.keyboard.press("ArrowRight")
        check(page.locator("#detailTitle").inner_text()!=old,"Next shortcut failed")
        page.click("#close")
        for width,height in [(1280,720),(960,730),(768,1024),(390,844),(360,740)]:
            page.set_viewport_size({"width":width,"height":height})
            page.goto(url+"#screen/"+args.screen+"/regia/en")
            page.wait_for_selector("#viewer[open]")
            proof("detail-"+str(width))
            extra=page.locator("#viewer").evaluate("""(el)=>el.scrollWidth<=el.clientWidth?[]:
                [el.scrollWidth, el.clientWidth, ...[...el.querySelectorAll("*")].filter(n=>n.getBoundingClientRect().right>innerWidth)
                  .map(n=>n.id || n.tagName).slice(0,12)]""")
            check(not extra, "Viewer overflow at "+str(width)+" "+str(extra))
            page.click("#close")
            page.evaluate("window.scrollTo(0,0)")
            proof("grid-"+str(width))
            page.click("[data-page=library]")
            proof("library-"+str(width))
        check(not logs, "Browser errors")
        print(f"PASS {count} screens, search, compare, zoom, controls, notes, import/export and six sizes")
        browser.close()

if __name__=="__main__":
    main()
