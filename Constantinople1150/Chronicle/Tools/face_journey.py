"""Operate the portrait controls, then verify the saved animated GLB against its original."""
import argparse
import json
import struct
from hashlib import sha256
from pathlib import Path

import numpy as np
from PIL import Image
from trial_cast import trial_cast, cast_argument, capture_argument
from views import browser_page, WORK


def unpack(path):
    data=path.read_bytes()
    magic,version,size,header,kind=struct.unpack_from('<5I',data)
    assert magic==0x46546c67 and version==2 and size==len(data) and kind==0x4e4f534a
    desc=json.loads(data[20:20+header])
    length,chunk=struct.unpack_from('<II',data,20+header)
    binary=data[28+header:]
    assert chunk==0x004e4942 and len(binary)==length
    return desc,binary


def verify(original,result,values):
    stock,before=unpack(original)
    doc,after=unpack(result)
    meta=doc['asset']['extras']
    assert meta['study']['sourceSha256']==sha256(original.read_bytes()).hexdigest()
    assert meta['face']['values']==values
    for k in ('nodes','skins','meshes','materials','animations','images','bufferViews','textures'):
        assert stock.get(k)==doc.get(k)
    assert len(after)==len(before)
    exact=bytearray(before)
    mm=0
    for n in doc['nodes']:
        tag=n.get('extras',{})
        finish=tag.get('finish','')
        if tag.get('view')!='head' or not (finish in ['Lock','Mouth'] or finish.startswith('Portrait')):
            continue
        ids=doc['meshes'][n['mesh']]['primitives'][0]['attributes']
        for key in ('POSITION','NORMAL','TANGENT'):
            if key not in ids:
                continue
            a=doc['accessors'][ids[key]]
            v=doc['bufferViews'][a['bufferView']]
            start=v.get('byteOffset',0)+a.get('byteOffset',0)
            width=4 if key=='TANGENT' else 3
            end=start+a['count']*4*width
            exact[start:end]=after[start:end]
            data=np.frombuffer(after[start:end],dtype='<f4').reshape(-1,width)
            assert np.isfinite(data).all()
            if key=='POSITION':
                assert np.allclose(data.min(axis=0),a['min']) and np.allclose(data.max(axis=0),a['max'])
                ref=np.frombuffer(before[start:end],dtype='<f4').reshape(-1,width)
                mm=max(mm,np.max(np.linalg.norm(data-ref,axis=1))*1000.)
            else:
                assert np.max(abs(np.linalg.norm(data[:,:3],axis=1)-1))<.0001
                if width==4:
                    assert np.all(np.abs(data[:,3])==1)
    assert bytes(exact)==after
    assert .1<mm<15,mm
    print(original.stem,len(doc['animations']),'unchanged animations. Largest move',round(mm,4),'mm')


def check(page,args):
    out=args.output
    page.set_default_timeout(25000)
    def wait():
        page.wait_for_function('document.querySelector("#loading").hidden')
    def snap(label):
        page.screenshot(path=out/(label+'.png'),full_page=True)
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth+1'),label
    def click(key):
        page.locator('#'+key).click()
    def save(key,name):
        with page.expect_download() as task:
            click(key)
        task.value.save_as(out/name)
    def select(key,value):
        page.locator('#'+key).select_option(value)
    def value(key):
        return page.locator('#'+key).input_value()
    page.goto(f'/Characters/face.html?actor={args.actor}&lang={args.lang}&light={args.light}')
    wait()
    page.evaluate('document.fonts.ready')
    snap('open')
    if args.short:
        return
    base=value('f-tip')
    change='-0.85' if float(base)>0 else '0.85'
    page.locator('#f-tip').fill(change)
    click('undo')
    assert value('f-tip')==base
    click('redo')
    assert value('f-tip')==change
    click('mark')
    page.locator('#pin').wait_for(state='visible')
    pin=page.locator('#pin').bounding_box()
    page.mouse.move(pin['x']+pin['width']*.5,pin['y']+pin['height']*.5)
    page.mouse.down()
    page.mouse.move(pin['x']+(60 if change[0]=='-' else -20),pin['y']+pin['height']*.5,steps=5)
    page.mouse.up()
    page.wait_for_timeout(120)
    assert value('f-tip')!=change
    snap('pin')
    click('undo')
    assert value('f-tip')==change
    click('mark')
    select('reference','plain')
    select('motion','talk')
    page.locator('#time').fill('0.45')
    page.locator('[data-angle="90"]').click()
    page.locator('[data-lamp="form"]').click()
    snap('side')
    click('flip')
    page.locator('[data-angle="0"]').click()
    click('blink')
    snap('closed')
    click('play')
    page.wait_for_timeout(260)
    click('play')
    click('summary')
    page.wait_for_selector('#details[open]')
    snap('stats')
    click('done')
    select('reference','none')
    page.locator('#time').fill('0.35')
    save('photo','pose.png')
    pic=Image.open(out/'pose.png')
    assert pic.getbbox() and pic.width>200
    click('files')
    snap('files')
    save('save','faces.json')
    saved=json.loads((out/'faces.json').read_text(encoding='utf8'))
    assert saved['faces'][args.actor]['tip']==float(change)
    save('export','actor.glb')
    verify((args.library or WORK/'Characters')/(args.actor+'.glb'),out/'actor.glb',saved['faces'][args.actor])
    # Capture the share URL without touching the system clipboard.
    page.evaluate("Object.defineProperty(navigator,'clipboard',{value:{writeText:async url=>window.studyLink=url}})")
    click('copy')
    link=page.evaluate('window.studyLink')
    assert link.startswith(page.url.split('?')[0]+'?') and 'values=' in link
    click('dismiss')
    click('restore')
    assert value('f-tip')==base
    click('files')
    page.locator('#recipe').set_input_files({'name':'bad.json','mimeType':'application/json','buffer':b'{"version":4}'})
    page.wait_for_selector('#response.error')
    assert value('f-tip')==base
    page.locator('#recipe').set_input_files(out/'faces.json')
    page.wait_for_selector('#dialog',state='hidden')
    assert value('f-tip')==change
    click('lang')
    assert value('f-tip')==change
    page.goto(link)
    wait()
    assert value('f-tip')==change and value('who')==args.actor
    assert value('motion')=='talk' and abs(float(value('time'))-.35)<.0011
    assert page.locator('body').get_attribute('data-light')=='form'
    snap('reopen')
    if args.all:
        for who in page.locator('#who option').evaluate_all('items=>items.map(n=>n.value)'):
            select('who',who)
            wait()
            click('zero')
            assert value('f-tip')=='0'
            click('restore')
            select('motion','idle')
            snap('cast-'+who)
    print('Verified',args.actor,args.width,args.lang,flush=True)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    cast_argument(p)
    capture_argument(p,WORK/'Chronicle'/'Faces')
    p.add_argument('--actor',default='anna')
    p.add_argument('--lang',choices=['en','pt'],default='en')
    p.add_argument('--light',default='silk')
    p.add_argument('--width',type=int,default=1350)
    p.add_argument('--height',type=int,default=880)
    p.add_argument('--all',action='store_true')
    p.add_argument('--short',action='store_true')
    args=p.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    errors=[]
    with trial_cast(args.library),browser_page(args.width,args.height,errors=errors) as page:
        try:
            check(page,args)
        except Exception:
            page.screenshot(path=args.output/'failure.png',full_page=True)
            print(page.locator('body').inner_text()[:380],errors[:3],flush=True)
            raise
    if errors:
        raise RuntimeError(errors[:3])


if __name__=='__main__':
    main()
