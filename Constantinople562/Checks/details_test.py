"""Check the file-based gallery with the browser that ships with Windows."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import os
root=Path(__file__).resolve().parents[1]
with sync_playwright() as p:
    edge=Path(os.environ['ProgramFiles(x86)'])/'Microsoft/Edge/Application/msedge.exe'
    browser=p.chromium.launch(headless=True,executable_path=edge)
    page=browser.new_page(viewport=dict(width=1440,height=900))
    errors=[]
    page.on('pageerror',lambda exc:errors.append(str(exc)))
    page.goto((root/'Constantinople.html').as_uri())
    page.set_default_timeout(4500)
    for width,height in [(1440,900),(900,600),(390,844)]:
        page.set_viewport_size(dict(width=width,height=height))
        page.locator('#details').click()
        for key,file in [('j','Canopy'),('ArrowRight','Vault'),('l','Tower'),('m','Roof'),('ArrowLeft','Tower')]:
            page.keyboard.press(key)
            page.wait_for_function("file=>{const i=document.querySelector('#detail img'); return i.src.endsWith(file+'.png') && i.complete && i.naturalWidth===1280}",arg=file)
        assert page.evaluate("document.documentElement.scrollWidth<=innerWidth")
        page.keyboard.press('Escape')
        assert not page.locator('#detail').is_visible()
        page.keyboard.press('9')
        page.wait_for_function("document.querySelector('#view').src.endsWith('/Nave.png')")
        page.keyboard.press('k')
        assert page.locator('#detail').is_visible()
        page.locator('#dismiss').click()
    assert not errors,errors
    browser.close()
print('Detail views, playback of navigation keys and gallery return tested at three sizes.')
