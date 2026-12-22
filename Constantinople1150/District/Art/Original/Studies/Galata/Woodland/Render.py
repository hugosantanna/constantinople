"""Render original vector sheets to PNG using a local Chromium installation, CPU only."""
from pathlib import Path
import sys, re, os, shutil
from playwright.sync_api import sync_playwright
D=Path(__file__).resolve().parent
if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(encoding='utf-8')
def check(path,p):
    p.goto(path.as_uri(),wait_until='load')
    p.evaluate('''() => {let svg=document.documentElement;svg.style.width='2376px';svg.style.height='1680px';return document.fonts.ready}''')
    if p.locator('parsererror').count(): raise ValueError(path.name)
    rects=p.evaluate("""()=>Array.from(document.querySelectorAll('text')).map(t=>{const a=t.getBoundingClientRect();return [t.textContent,a.left,a.top,a.right,a.bottom]})""")
    for j,(name,x,y,a,b) in enumerate(rects):
        if min(x,y)<20 or a>2356 or b>1660:print('BOUNDARY',name,(x,y,a,b))
        for name1,x1,y1,a1,b1 in rects[j+1:]:
            if min(a,a1)-max(x,x1)>2 and min(b,b1)-max(y,y1)>4: print('Text overlap?',name,name1)
    p.screenshot(path=str(path.with_suffix('.png')),animations='disabled')
    print(path.name,len(rects),'live text objects')
def render():
    custom=os.environ.get('CHROMIUM_PATH') or shutil.which('chrome') or shutil.which('chromium')
    if custom is None:
        for env,file in [('PROGRAMFILES','Google/Chrome/Application/chrome.exe'),('PROGRAMFILES(X86)','Microsoft/Edge/Application/msedge.exe')]:
            if Path(os.getenv(env,''),file).is_file():custom=str(Path(os.getenv(env,''),file));break
    with sync_playwright() as pw:
        b=pw.chromium.launch(executable_path=custom,headless=True,args=['--disable-gpu','--disable-background-networking','--disable-extensions'])
        p=b.new_page(viewport=dict(width=2376,height=1680),device_scale_factor=1)
        for path in sorted(D.glob('0?-*.svg')):
            if len(sys.argv)>1 and path.stem[:2] not in sys.argv[1:]:continue
            check(path,p)
        b.close()
if __name__=='__main__':render()
