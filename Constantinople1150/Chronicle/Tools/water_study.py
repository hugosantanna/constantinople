"""Inspect the six in-engine pottery studies, including a GLB round trip."""
import argparse
import json
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from views import browser_page, WORK

# Compare decoded scene data, including the first and last row of each map.
# A valid GLB with vertically mirrored slip still passes a schema validator.
ROUND_TRIP = """async ([id])=>{
  const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js')
  const input=document.getElementById('round-trip')
  const bytes=await input.files[0].arrayBuffer()
  const {scene}=await new GLTFLoader().parseAsync(bytes,'')
  const original=chronicle.stage.water.ware.models[id]
  const received=scene.children[0]
  if(received.userData.id!==id || received.userData.units!=='metres' ||
     received.children.length!==original.children.length) throw Error('Model identity')
  let maps=0,vertices=0,probes=0
  const checked=new Set()
  for(const [i,source] of original.children.entries()){
    const mesh=received.children[i]
    for(const key of ['position','normal','uv','tangent']){
      const a=mesh.geometry.attributes[key],b=source.geometry.attributes[key]
      if(a.count!==b.count || a.array.some((value,n)=>Math.abs(value-b.array[n])>1e-5))
        throw Error(id+' '+key)
    }
    vertices+=mesh.geometry.attributes.position.count
    const material=mesh.material
    if(!material.normalScale.equals(source.material.normalScale)) throw Error('Normal convention')
    for(const key of ['map','normalMap','roughnessMap','aoMap']){
      if(checked.has(material[key])) continue
      checked.add(material[key])
      maps++
      const img=material[key].image,ref=source.material[key].image
      if(img.width!==ref.width || img.height!==ref.height || material[key].flipY) throw Error('Dimensions or V')
      const canvas=new OffscreenCanvas(img.width,img.height),ctx=canvas.getContext('2d')
      ctx.drawImage(img,0,0)
      const out=ctx.getImageData(0,0,img.width,img.height).data
      for(let p=0;p<out.length;p+=4*127){
        for(let k=0;k<4;k++) if(out[p+k]!==ref.data[p+k]) throw Error(id+' '+key+' '+p)
        probes++
      }
      for(const y of [0,img.height-1]){
        const a=y*img.width*4
        if(out.slice(a,a+img.width*4).some((v,j)=>v!==ref.data[a+j])) throw Error('Edge of '+key)
      }
    }
  }
  return {vertices,maps,probes}
}"""


def check_page(page, out, lang, full):
    page.set_default_timeout(45000)
    page.add_init_script("""Object.defineProperty(navigator,'clipboard',{
        value:{writeText:async s=>{window.savedURL=s}}})""")
    page.goto('/?inspect=1&practice=water&at=lift&desk=1&cue=left&hour=day&lang='+lang)
    page.wait_for_selector('.vessel-desk[open]')
    page.evaluate('chronicle.stage.water.ready')
    page.evaluate("""()=>{
        const el=document.createElement('input')
        el.type='file'
        el.hidden=true
        el.id='round-trip'
        document.body.append(el)
    }""")
    select = page.locator('.vessel-row select')
    clock = page.locator('.vessel-clock')

    def action(key):
        return page.locator(f'[data-action="vessel-{key}"]')

    def capture(tag):
        page.wait_for_timeout(160)
        frame = page.locator('.vessel-console').evaluate("""el=>({
          overflowing:el.scrollWidth>el.clientWidth+2,
          inside: el.getBoundingClientRect().top>=0 && el.getBoundingClientRect().bottom<=innerHeight+1
        })""")
        assert frame == dict(overflowing=False, inside=True), (tag, frame)
        page.screenshot(path=out/f'{lang}-{tag}.png')

    def download(key, expected):
        with page.expect_download() as result:
            action(key).click()
        assert result.value.suggested_filename == expected
        result.value.save_as(out/expected)
        return out/expected

    for take in ('left','right','tap','look','pour','fish'):
        select.first.select_option(take)
        assert action('play').is_disabled() == (take == 'fish')
        capture(take)
        if not full:
            continue
        sheet = json.loads(download('data', f'water-{take}.json').read_text('utf8'))
        rows = sheet['samples']
        assert sheet['study'] == take and sheet['intervalMs'] == 10
        assert all(abs(r['seconds']-i*.01) < 1e-7 for i,r in enumerate(rows))
        assert any(r['seamWet'] for r in rows) == (take == 'left')
        if take in ('left','right'):
            assert len(rows)==281 and ((rows[0]['jarMl']-rows[-1]['jarMl']>.49)==(take=='left'))
        if take == 'pour':
            assert 347 < rows[-1]['cupMl'] < 348
        for name in {'left':['jar','pan'],'fish':['cup']}.get(take,()):
            path = download('pan' if name=='pan' else 'glb', f'well-{name}.glb')
            page.locator('#round-trip').set_input_files(path)
            detail = page.evaluate(ROUND_TRIP, [name])
            print(name,path.stat().st_size,detail,flush=True)
    select.first.select_option('left')
    for hour in ('dawn','dusk','night'):
        select.last.select_option(hour)
        capture(hour)
    action('play').click()
    page.wait_for_function("""()=>document.querySelector('.vessel-clock').valueAsNumber>.15""")
    action('play').click()
    action('key').click()
    clock.press('ArrowRight')
    assert abs(float(clock.input_value())-1.39)<.001
    sliders = page.locator('.vessel-camera input')
    for i in range(3):
        sliders.nth(i).press('ArrowLeft')
    action('link').click()
    page.wait_for_function('window.savedURL !== undefined')
    params = parse_qs(urlsplit(page.evaluate('window.savedURL')).query)
    assert [params[x][0] for x in ('cue','hour','turn','pitch','zoom','when','lang')] == [
        'left','night','12','20','0.99','1.39',lang], params
    for width,height in ((390,844),(320,640),(812,375),(1024,640)):
        page.set_viewport_size(dict(width=width,height=height))
        capture(str(width))
    page.keyboard.press('F4')
    page.wait_for_selector('.vessel-desk',state='detached')
    page.wait_for_function('!chronicle.stage.waterView && !chronicle.stage.camera.view?.enabled')
    page.keyboard.press('e')
    page.wait_for_selector('[data-action=water-left]')
    page.screenshot(path=out/f'{lang}-street.png')
    print(lang,'all studies, four lights, share, exit and street passed',flush=True)


def main():
    options=argparse.ArgumentParser(description=__doc__)
    options.add_argument('--output',type=Path,default=WORK/'Chronicle'/'Water'/'Study')
    options.add_argument('--lang',choices=['en','pt'])
    options.add_argument('--skip-files',action='store_true')
    args=options.parse_args()
    out=args.output.resolve()
    out.mkdir(exist_ok=True,parents=True)
    for i,lang in enumerate([args.lang] if args.lang else ['en','pt']):
        errors=[]
        with browser_page(1440,900,errors=errors) as page:
            try:
                check_page(page,out,lang,not i and not args.skip_files)
            except Exception:
                page.screenshot(path=out/f'{lang}-failure.png')
                raise
        if errors:
            raise RuntimeError(errors[:3])


if __name__=='__main__':
    main()
