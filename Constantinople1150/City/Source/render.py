"""Local, network-blocked browser previews at fixed viewpoints."""
from pathlib import Path
from playwright.sync_api import sync_playwright as start
import sys,json
from PIL import Image
from time import perf_counter
root=Path(__file__).resolve().parent.parent
views={
 'gate':[-4987,58,1715,-4848,18,1697,'evening',39],
 'bridge':[-1856,82,-1055,-2046,48,-839,'morning',44],
 'sea':[792,91,27,459,20,-52,'morning',43],
 'aspar':[-2714,173,-1856,-2535,46,-1956,'noon',42],
 'month':[88,109,34,-19,58,-7,'morning',44],
 'e':[93,86,93,0,58,0],
 'w':[-127,97,24,-20,55,0,'evening'],
 'n':[-20,100,-137,-12,56,-9,'noon'],
 's':[-93,53,104,1,58,4,'noon'],
 'dome':[39,88,35,4,76,5,'morning',43],
 'dusk':[-112,110,54,-12,58,-2,'twilight'],
 'pier':[-24,54,65,-12,54,20,'morning',52],
 'imperial':[790,354,294,-142,44,90,'morning',43],
 'high':[850,1180,-40,-1530,18,-394,'morning',45],
 'core':[-707,305,535,-269,34,198,'evening',42],
 'wall':[-5280,122,2093,-4870,23,1590,'evening',41],
 'horn':[70,289,-1487,-1040,20,-811,'morning',42],
 'apostles':[-2410,139,-1182,-2548,79,-1265,'morning',44],
 'hip':[-644,151,545,-368,40,218,'evening',46],
 'western':[-4533,488,-769,-3120,29,-1320,'evening',42],
 'forum':[-659,112,57,-747,68,-30,'morning',46],
 'overview':[-2166,6890,1014,-2166,38,-716,'noon',52]
}
def render(keys,width=1280):
    with start() as s:
        b=s.chromium.launch(channel='chrome',args=['--enable-unsafe-swiftshader'])
        ctx=b.new_context(viewport={'width':width,'height':round(width*9/16)},offline=True)
        page=ctx.new_page()
        errors=[]
        def console(msg):
            print(msg.type,msg.text[:1800],flush=True)
            if msg.type=='error': errors.append(msg.text)
        page.on('console',console)
        page.on('pageerror',lambda e:(errors.append(str(e)),print('page error',e,flush=True)))
        begins=perf_counter()
        page.goto((root/'Source'/'test.html').as_uri(),timeout=40000)
        if errors:raise ValueError(errors[0])
        page.wait_for_function('()=>window.loaded===1',timeout=30000)
        print('Loaded in',round(perf_counter()-begins,2),'s')
        for key in keys:
            params=views[key] if key in views else json.loads(key)
            result=page.evaluate('(p)=>frame(...p)',params)
            print(key,result,flush=True)
            page.screenshot(path=str(root/'QA'/f'{key}.jpg'),type='jpeg',quality=95)
            if errors:raise ValueError(errors[0])
        b.close()
if __name__=='__main__':
    render(sys.argv[1:] or ['e','s','n','w'])
