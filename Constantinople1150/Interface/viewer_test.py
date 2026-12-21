"""Optional browser proof of the local review. Requires Python Playwright and Chromium or Edge."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import tempfile

from catalogue import WORK, wire

def main():
    from playwright.sync_api import expect, sync_playwright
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

        page.add_init_script("""Object.defineProperty(navigator,'clipboard',{
            value:{writeText:async text=>{window.copied=text}},configurable:true});""")
        page.goto(url)
        data = json.loads(page.locator("#data").text_content())
        count = len(data["rows"])
        if args.media:
            assets = {item["file"]: data["size"] for row in data["rows"] for item in row["views"].values()}
            assets.update({item["file"]: [item["width"], item["height"]] for item in data["art"]["pages"]})
            # The 3072 x 3552 reading sheets expand to 42 MiB each. Limit
            # concurrent decoded pixels when the editor is also importing.
            pending = list(assets.items())
            while pending:
                group, pixels = [], 0
                while pending and len(group) < 6:
                    w, h = pending[-1][1]
                    if group and pixels + w*h > 12_000_000:
                        break
                    pixels += w*h
                    group.append(pending.pop())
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
        active = next(r for r in data["rows"] if r["id"] == args.screen)
        if data.get("sourcebook"):
            location = args.page.resolve().parent
            source = location / data["sourcebook"]["folder"] / "source/Constantinople1150/District"
            names = {p for row in data["rows"] for p in row["sources"]}
            for name in names:
                check((source / "Source/Regia" / (name + ".txt")).is_file(), "Missing offline owner " + name)
            files = page.locator('#owners a:not([href^="https:"])').evaluate_all("els=>els.map(el=>el.getAttribute('href'))")
            extra = {"Tools/grove_map.py", "Tools/campaign_guide.py"}
            recipes = 3 + len(extra & {p["owner"] for p in data["art"]["pages"]})
            count_files = len(active["sources"]) + (recipes if "Guide.cpp" in active["sources"] else 0)
            check(len(files) == count_files, "Not all owner links appear")
            for name in files:
                path = (location / name).resolve(strict=True)
                check(path.is_relative_to(source) and path.stat().st_size, "Broken local source link " + name)
            print(f"PASS {len(names)} linked source snapshots and {count_files} active screen links")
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
        check(page.locator("#region").is_hidden(), "Marking interferes with comparison")
        marked = "regia/en" in active["views"]
        page.click("#compare [data-compare=single]")
        check(page.locator("#region").is_visible() == marked, "Area availability differs from first PNG")
        if marked:
            page.click(".region-mark")
            page.keyboard.press("Escape")
            check(page.locator("#viewer").is_visible() and page.locator(".region-layer").is_hidden(), "Cancel lost the viewer")
            page.click(".region-mark")
            rect = page.locator(".region-layer").bounding_box()
            page.mouse.move(rect["x"]+.75*rect["width"], rect["y"]+.75*rect["height"])
            page.mouse.down()
            page.mouse.move(rect["x"]+.25*rect["width"], rect["y"]+.25*rect["height"])
            page.mouse.up()
            page.click(".region-mark")
            page.keyboard.press("ArrowRight")
            page.keyboard.press("Shift+ArrowDown")
            page.keyboard.press("Enter")
            check(page.locator(".region-toggle").is_visible(), "Keyboard did not save the marked area")
            page.click("#compare [data-compare=wipe]")
            check(not page.locator(".region-layer").count(), "Wipe has a marking layer")
        page.click("#vote button[data-vote=issue]")
        page.fill("#memo", "Check wrapping <b>again</b>.")
        page.click("#copy")
        handoff = page.evaluate("window.copied")
        check(args.screen in handoff and "Check wrapping <b>again</b>." in handoff, "Missing handoff context")
        check(("Area in source pixels" in handoff)==marked, "Handoff area missing or invented")
        if active.get("shot") or active.get("stop"):
            check("python -B atlas.py" in handoff and "--variant regia --lang en" in handoff, "Missing replay command")
        if "Guide.cpp" in active["sources"]:
            check("galata_guide.py" in handoff and "Guide.cpp" in handoff, "Missing print owner")
        if active.get("map_fields"):
            check("hill_overrides." + args.screen in handoff, "Missing First Hill edit location")
        for name in active["sources"]:
            generator = data.get("generators", {}).get(name)
            if generator:
                check("Tools/" + generator in handoff and name not in handoff.splitlines(), "Missing generator owner")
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
        level = data["system"].get("level", "HagiaSophia")
        check(doc.get("level") == level, "Lost the map on export")
        if marked:
            box = doc["notes"][0]["region"]
            check(set(box)==set("xywh") and all(abs(box[k]-v)<.02 for k,v in zip("xywh",(.25,.25,.5,.5))),
                  "The region moved or is relative to the viewer")
        page.once("dialog", lambda dialog:dialog.accept())
        page.click("[data-delete]")
        other_map = "FirstHill" if level == "HagiaSophia" else "HagiaSophia"
        page.set_input_files("#import", {"name":"wrong.json", "mimeType":"application/json",
                                           "buffer":json.dumps(dict(doc, level=other_map)).encode()})
        expect(page.locator("#notice")).to_contain_text("Choose review notes for")
        check(not page.locator(".note").count(), "Imported a review from another map")
        if marked:
            bad = dict(doc, notes=[dict(doc["notes"][0], region=dict(box, x=1))])
            page.set_input_files("#import", {"name":"bad.json", "mimeType":"application/json",
                                              "buffer":json.dumps(bad).encode()})
            expect(page.locator("#notice")).to_contain_text("Choose a Regia review")
            check(not page.locator(".note").count(), "Invalid region accepted")
        page.set_input_files("#import", saved)
        page.wait_for_selector(".note")
        page.reload()
        page.wait_for_selector(".note")
        if marked:
            page.click("[data-review]")
            page.wait_for_selector(".region-frame")
            page.click(".region-clear")
            check(page.locator(".region-layer").is_hidden() and "again" in page.input_value("#memo"),
                  "Clearing a region changed the note")
            page.click("#close")
        page.click("[data-page=journeys]")
        page.wait_for_selector(".tour")
        trips = data["system"]["journeys"]
        check(page.locator(".tour").count() == len(trips), "Missing journeys")
        proof("journeys")
        trip = trips[0]
        page.click(".tour>button")
        page.wait_for_selector("#journeyAction:not([hidden])")
        check(trip["steps"][0]["action"] in page.locator("#journeyAction").inner_text(), "Wrong first step")
        page.click("#journeyAction button")
        page.wait_for_url("**/" + trip["steps"][1]["screen"] + "/**")
        page.reload()
        page.wait_for_selector("#viewer[open]")
        check(trip["steps"][1]["action"] in page.locator("#journeyAction").inner_text(), "Journey link lost its step")
        proof("journey")
        page.keyboard.press("ArrowLeft")
        check(trip["steps"][0]["action"] in page.locator("#journeyAction").inner_text(), "Journey navigation escaped")
        page.click("#close")
        page.wait_for_selector("#journeys:not([hidden])")
        page.click("[data-page=system]")
        page.click("#system [data-style=cobalt]")
        proof("system")
        check(page.locator(".color").count()==14 and page.input_value("#variant")=="cobalt", "Variant controls diverged")
        page.click("a[href='#palette']")
        page.wait_for_selector("#workbench h1")
        check(page.locator("#workbench input[type=color]").count()==14, "Missing palette controls")
        check(page.input_value("#workbench select")=="cobalt", "Initial study has the wrong base")
        code = page.get_by_label("Gold hex")
        code.fill("efcda5")
        page.get_by_label("Stroke weight percent").fill("117")
        ident = page.get_by_label("New ID")
        ident.fill("regia")
        save = page.get_by_role("button", name="Download JSON").first
        check(save.is_disabled(), "Workshop would overwrite a baseline")
        ident.fill("review-test")
        page.get_by_label("Title", exact=True).fill("Harbour light")
        proof("palette")
        with page.expect_download() as pending:
            save.click()
        style_file = Path(scratch) / "review-test.json"
        pending.value.save_as(style_file)
        candidate = json.loads(style_file.read_text("utf-8"))
        check(candidate["id"]=="review-test" and candidate["palette"]["Gold"].lower()=="efcda5"
              and candidate["shape"]["stroke"]==117 and len(wire(candidate))==90, "Invalid native style export")
        if args.shots:
            # Keep the generated test data beside the screenshots, never in Variants.
            (args.shots/"review-test.json").write_bytes(style_file.read_bytes())
        page.click("[data-page=journeys]")
        page.wait_for_selector("#journeys:not([hidden])")
        page.goto(url+"#palette")
        page.wait_for_selector("#workbench h1")
        check(ident.input_value()=="review-test","Workshop draft disappeared when changing tabs")
        ident.fill("test-other")
        page.set_input_files("#workbench input[type=file]",style_file)
        expect(ident).to_have_value("review-test")
        print("PASS guided navigation, draft retention, style export, reimport and native encoding")
        page.click("[data-page=library]")
        page.wait_for_selector("#library h1")
        check(page.locator("#library .startup").count()==len(data["art"]["launcher"]["entries"]), "Launcher inventory mismatch")
        sheets = {p["id"]: p for p in data["art"]["pages"]}
        if {"PlanEN", "PlanPT"} <= sheets.keys():
            page.click("#langs [data-lang=en]")
            check(page.locator('.print[aria-current]').get_attribute("href")=="#library/PlanEN", "Wrong print")
            proof("library")
            page.click("#langs [data-lang=pt-BR]")
            check(page.locator('.print[aria-current]').get_attribute("href")=="#library/PlanPT", "Translation not selected")
            if {"FHPlanEN", "FHPlanPT"} <= sheets.keys():
                page.click("[data-map-pair]")
                page.wait_for_selector('.print[aria-current][href="#library/FHPlanPT"]')
                page.click("#langs [data-lang=en]")
                check("Checks/Campaign/Guide/FHPlanEN.png" in page.locator(".proof").inner_text(), "Wrong Hill map source")
                check(page.locator("[data-map-pair]").get_attribute("href")=="#library/PlanEN", "Lost map pair")
        if "CryptPlan" in sheets:
            page.click(".print[href='#library/CryptPlan']")
            page.wait_for_selector('.print[aria-current][href="#library/CryptPlan"]')
            check("Tools/grove_map.py" in page.locator(".proof").inner_text(), "Missing crypt recipe")
        page.click("#langs [data-lang=en]")
        if "Messages" in sheets and (not data["art"]["missing"] or sheets["Messages"].get("slices")):
            page.click(".print[href='#library/Messages']")
            page.wait_for_selector(".savedlines")
            check(page.locator(".savedlines li").count()==8, "Notice labels missing")
            proof("notices")
        page.click("[data-page=screens]")
        rows = data["rows"]
        areas = {row["area"] for row in rows}
        tabs = set(page.locator("#areas [data-area]").evaluate_all("els=>els.map(el=>el.dataset.area)"))
        check(tabs == areas | {"all"}, "Missing or empty categories")
        equipment = {row["piece"]["id"]: row["piece"] for row in rows if row.get("piece")}
        check(set(data["system"].get("pieces", [])) == set(equipment), "Wrong equipment filters")
        if equipment:
            page.click("#areas [data-area=collection]")
            check(page.locator(".tile").count()==len(equipment), "Missing equipment")
        if "kite" in equipment:
            page.click("#slots [data-slot=shield]")
            shields = sum(piece["slot"] == "shield" for piece in equipment.values())
            check(page.locator(".tile").count()==shields, "Shield slot is incomplete")
            proof("collection")
            page.click(".tile[data-id=piece-kite]")
            page.click("[data-turn='180']")
            check("324" in page.locator("#sourceid").inner_text(), "Wrong reverse view")
            proof("shield")
            page.fill("#memo", "Reverse grip")
            page.click("#vote button[data-vote=issue]")
            page.keyboard.press("]")
            check(not page.input_value("#memo"), "Note leaked to another angle")
            page.keyboard.press("[")
            check(page.input_value("#memo")=="Reverse grip", "Quarter-turn keys lost a decision")
            page.click("#copy")
            copied = page.evaluate("window.copied")
            check("180°" in copied and "324" in copied and "piece-kite" in copied, "Missing turntable evidence")
            page.reload()
            page.wait_for_selector("#viewer[open]")
            check(page.input_value("#memo")=="Reverse grip", "Angle did not survive reload")
            page.click("#close")
            page.click("#areas [data-area=collection]")
            page.click("#filters [data-filter=issue]")
            check(page.locator(".tile").count()==1, "Missing issue on a reverse view")
            page.click(".tile")
            check(page.input_value("#memo")=="Reverse grip", "Issue opened the wrong angle")
            page.click("#close")
            page.click("#filters [data-filter=issue]")
            print("PASS slot filtering, four gallery angles, separate reviews, handoffs and links")
        area = "armoury" if sum(r["area"]=="armoury" for r in rows) >= 2 else "all"
        page.click(f"#areas [data-area={area}]")
        page.click("#mode [data-mode=grid]")
        manual = [r for r in rows if (area=="all" or r["area"]==area) and not r.get("stop") and not r["shot"]]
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
        for width,height in [(1280,720),(960,730),(768,1024),(390,844),(360,740),(320,640)]:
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
            page.click("[data-page=journeys]")
            page.wait_for_selector(".tour")
            proof("journeys-"+str(width))
            page.goto(url+"#palette")
            page.wait_for_selector("#workbench h1")
            proof("palette-"+str(width))
        check(not logs, "Browser errors")
        print(f"PASS {count} screens, search, compare, zoom, controls, notes, import/export and seven sizes")
        browser.close()

if __name__=="__main__":
    main()
