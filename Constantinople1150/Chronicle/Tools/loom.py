"""Play the loom with pointer and keyboard, then verify a real downloaded pack.

Runs against the local server with isolated Chrome storage and software
rendering. No scene, player archive, network assets or generated city needed.
"""
import argparse
import io
import json
import struct
import zipfile
from pathlib import Path
from urllib.parse import urlsplit

import numpy as np
from PIL import Image
from playwright.sync_api import expect

from trial_cast import capture_argument
from views import WORK, browser_page


def import_card(page, path, size):
    """Resolve all resources directly from the real ZIP, without extraction."""
    host = urlsplit(page.url)
    test = page.context.browser.new_page(base_url=f'{host.scheme}://{host.netloc}')
    types = {'.gltf': 'model/gltf+json', '.png': 'image/png', '.bin': 'application/octet-stream'}
    try:
        with zipfile.ZipFile(path) as package:
            def serve(route):
                name = urlsplit(route.request.url).path.rsplit('/', 1)[1]
                if name == 'index.html':
                    route.fulfill(content_type='text/html', body="""<!doctype html>
                        <link rel="icon" href="data:,">
                        <script type="importmap">{"imports":{
                            "three":"/node_modules/three/build/three.module.js",
                            "three/addons/":"/node_modules/three/examples/jsm/"
                        }}</script>""")
                elif name in package.namelist():
                    route.fulfill(body=package.read(name), content_type=types[Path(name).suffix])
                else:
                    route.fulfill(status=404)

            test.route('**/LoomSample/*', serve)
            test.goto('/LoomSample/index.html')
            facts = test.evaluate("""async () => {
                const {GLTFLoader}=await import('three/addons/loaders/GLTFLoader.js')
                const {RepeatWrapping,SRGBColorSpace,NoColorSpace}=await import('three')
                const {scene}=await new GLTFLoader().loadAsync('./Cloth.gltf')
                const mesh=scene.children[0], m=mesh.material, g=mesh.geometry
                const maps=[m.map,m.normalMap,m.aoMap,m.roughnessMap,m.metalnessMap]
                return [g.attributes.position.count,g.attributes.tangent.count,g.index.count,
                    maps.every((t,i)=>t.wrapS===RepeatWrapping && t.wrapT===RepeatWrapping &&
                        t.colorSpace===(i ? NoColorSpace : SRGBColorSpace)),
                    ...maps.map(map=>map.image.width)]
            }""")
            assert facts == [4, 4, 6, True] + [size] * 5, facts
            print('Loaded the exported card with the project GLTFLoader.', flush=True)
    finally:
        test.close()


def check_download(path, draft, size):
    with zipfile.ZipFile(path) as package:
        assert not package.testzip()
        assert json.loads(package.read('Pattern.json')) == draft
        assert 'PT-BR' in package.read('README.txt').decode()
        scene = json.loads(package.read('Cloth.gltf'))
        geometry = package.read(scene['buffers'][0]['uri'])
        assert len(geometry) == scene['buffers'][0]['byteLength']
        assert all(image['uri'] in package.namelist() for image in scene['images'])
        corners = np.array(struct.unpack_from('<12f', geometry)).reshape((4, 3))
        assert abs(np.ptp(corners[:, 0]) - 8 * 24 * draft['pitch'] * .0001) < 1e-6
        assert tuple(struct.unpack_from('<6H', geometry, scene['bufferViews'][-1]['byteOffset'])) == (0, 1, 2, 0, 2, 3)

        def pixels(name, mode='RGB'):
            with Image.open(io.BytesIO(package.read(name + '.png'))) as image:
                assert image.size == (size, size) and image.mode == mode, name
                return np.asarray(image)

        # The maps must survive PNG and ZIP encoding without a transfer curve.
        normal = pixels('NormalGL')
        dx = pixels('NormalDX')
        assert np.array_equal(normal[..., ::2], dx[..., ::2])
        assert np.array_equal(normal[..., 1], 255 - dx[..., 1])
        assert not pixels('ORM')[..., 2].any()
        assert np.ptp(pixels('Height', 'L')) > 110
        assert set(np.unique(pixels('Grain', 'L'))) == {0, 255}
        dye = pixels('Dye')
        detail = pixels('Detail', 'L')
        base = pixels('BaseColor')
        rgb = np.array([list(bytes.fromhex(value[1:])) for value in draft['palette']]) / 255
        linear = np.where(rgb <= .04045, rgb / 12.92, ((rgb + .055) / 1.055) ** 2.4)
        # Check every pixel in small batches, including the fourth residual dye.
        for i in range(0, size, 64):
            model = dye[i:i + 64] / 255
            fourth = 1 - model.sum(axis=2, keepdims=True)
            assert fourth.min() >= -1e-6
            tint = np.concatenate((model, fourth), axis=2) @ linear
            tint *= detail[i:i + 64, :, None] / 255
            encoded = np.where(tint <= .0031308, tint * 12.92, 1.055 * tint ** (1 / 2.4) - .055)
            assert np.max(np.abs(base[i:i + 64] - encoded * 255)) < 1.1
    print('Verified', size, 'px maps, sample size, indices and tint reconstruction.', flush=True)


def review(page, args):
    page.set_default_timeout(7500)
    page.emulate_media(reduced_motion='reduce')
    external = []
    page.on('request', lambda r: external.append(r.url)
            if not r.url.startswith(('http://127.0.0.1:', 'blob:', 'data:')) or '/assets/characters/' in r.url else None)
    find = page.locator
    key = page.keyboard.press

    def item(id):
        return find(f'[data-loom="{id}"]')

    def click(id):
        item(id).click()

    def phase(which):
        expect(item('frame')).to_have_attribute('data-phase', which)

    def pixel_ready():
        expect(item('swatch')).to_have_attribute('aria-busy', 'false')

    def draft():
        return page.evaluate("JSON.parse(localStorage.getItem('chronicle.loom.v1')).draft")

    def layout(name, full=False):
        page.evaluate('async()=>{await document.fonts.ready; await new Promise(requestAnimationFrame)}')
        gaps = page.evaluate("""() => {
            const elements = [...document.querySelectorAll('.loom-page, p, h1, h2, button, blockquote, main, label, select, .loom-box')]
            return elements.filter(el=>el.offsetWidth && el.scrollWidth-el.clientWidth>2)
                .map(el=>[el.className,el.textContent.slice(0,44),el.clientWidth,el.scrollWidth])
        }""")
        if args.captures:
            page.screenshot(path=args.output / ('desk-' + name + '.png'), full_page=full, animations='disabled')
        assert not gaps, (name, gaps)

    def drag(start, end):
        where = item('frame').bounding_box()

        def move(pt, steps=1):
            x = where['x'] + pt[0] / 760 * where['width']
            y = where['y'] + pt[1] / 558 * where['height']
            page.mouse.move(x, y, steps=steps)

        move(start)
        page.mouse.down()
        move(end, 9)
        page.mouse.up()

    page.goto('/Story/loom.html?lang=en&ending=third')
    phase('locate')
    page.wait_for_timeout(400)
    layout('start')
    click('row-19')
    phase('locate')
    click('clue')
    expect(find('.loom-hint')).to_contain_text('21')
    item('row-21').focus()
    key('Enter')
    phase('lift')
    click('even')
    phase('lift')
    click('odd')
    phase('pass')
    layout('shuttle')
    drag((81, 147), (220, 147))
    phase('pass')
    drag((81, 147), (666, 145))
    phase('beat')
    page.reload()
    phase('beat')
    layout('comb')
    click('take-back')
    phase('pass')
    click('pass')
    drag((367, 100), (380, 290))
    phase('lift')
    click('even')
    drag((686, 150), (74, 150))
    phase('beat')
    click('beat')
    click('odd')
    key('Space')
    phase('beat')
    key('Enter')
    phase('choose')
    click('sign')
    click('even')
    click('pass')
    click('beat')
    phase('finished')
    layout('finish')
    expect(find('blockquote')).to_contain_text('Eudokia')
    click('open-band')
    pixel_ready()
    assert draft()['weft'][-1] == '3'
    layout('band')
    item('preset').select_option('quay')
    item('dyes').select_option('madder')
    item('hex-1').fill('#d6d1b9')
    item('hex-1').press('Enter')
    item('pitch').press('ArrowLeft')
    item('relief').press('ArrowRight')
    assert draft()['palette'][0] == '#d6d1b9'
    assert draft()['pitch'] == 11 and draft()['relief'] == 101
    click('grain')
    assert draft()['seed'] != 1150
    item('grid').focus()
    key('ArrowLeft')
    key('ArrowDown')
    expect(item('warp')).to_have_value('23')
    expect(item('pick')).to_have_value('23')
    click('groups-1')
    click('warp-4')
    click('weft-3')
    assert draft()['groups'][-1] == '0' and draft()['warp'][-1] == '3' and draft()['weft'][-1] == '2'
    item('pick').select_option('0')
    click('lifts-1')
    click('lifts-2')
    expect(item('zip')).to_be_disabled()
    click('find-span')
    expect(item('grid')).to_be_focused()
    expect(item('pick')).to_have_value('0')
    click('bind')
    expect(item('zip')).to_be_enabled()
    click('undo')
    expect(item('zip')).to_be_disabled()
    click('redo')
    expect(item('zip')).to_be_enabled()
    item('preset').select_option('eyes')
    item('dyes').select_option('smoke')
    item('view').select_option('normal')
    click('repeat-4')
    pixel_ready()
    layout('normals')
    click('repeat-1')
    item('view').select_option('lamp')
    item('angle').press('ArrowRight')
    pixel_ready()
    layout('silk')

    file = draft()
    with page.expect_download() as download:
        click('save')
    data = Path(download.value.path()).read_bytes()
    assert json.loads(data) == file
    with page.expect_download(timeout=60000) as pack:
        item('size').select_option(str(args.size))
        click('zip')
    check_download(pack.value.path(), file, args.size)
    import_card(page, pack.value.path(), args.size)
    if args.captures:
        pack.value.save_as(args.output / 'Example.zip')
    item('preset').select_option('dusk')
    old = draft()
    for bad in (b'[]', b'x' * 4097, b'{"palette":["url(bad)"]}'):
        item('source').set_input_files(dict(name='wrong.json', mimeType='application/json', buffer=bad))
        expect(find('.loom-feedback')).to_contain_text('Pattern.json')
        assert draft() == old
    item('source').set_input_files(dict(name='Pattern.json', mimeType='application/json', buffer=data))
    expect(find('.loom-feedback')).to_contain_text('Draft loaded')
    assert draft() == file
    click('language')
    expect(find('html')).to_have_attribute('lang', 'pt-BR')
    expect(find('h1')).to_have_text('Um palmo de pano')
    page.reload()
    pixel_ready()
    assert draft() == file
    layout('pt')
    for width, height in [(320, 640), (390, 844), (844, 390), (1024, 768), (1440, 900)]:
        page.set_viewport_size(dict(width=width, height=height))
        layout('pt-design-' + str(width), True)
    click('repair')
    phase('finished')
    click('again')
    item('ending').select_option('seven')
    phase('locate')
    expect(find('blockquote')).to_contain_text('Sete partes')
    for width, height in [(320, 640), (390, 844), (844, 390), (1440, 900)]:
        page.set_viewport_size(dict(width=width, height=height))
        layout('pt-start-' + str(width), True)
    page.emulate_media(reduced_motion='no-preference')
    click('row-20')
    click('even')
    click('pass')
    page.wait_for_timeout(600)
    phase('beat')
    click('beat')
    phase('lift')
    page.reload()
    phase('lift')
    click('design')
    pixel_ready()
    assert draft() == file
    # Exercise the host callback without any dependency on the game or a saved journey.
    events = page.evaluate("""async () => {
        const {mountLoom}=await import('/Story/loom.mjs')
        const host=document.createElement('section')
        document.body.append(host)
        const calls=[]
        const run=(repair,draft)=>mountLoom(host,{
            ending:'third', repair, draft,
            onFinish:({mark})=>calls.push(mark), onLeave:()=>calls.push('leave')
        })
        const store=localStorage.getItem('chronicle.loom.v1')
        const a=run({v:1,phase:'beat',fault:20,row:23,mark:'match'})
        const hit=id=>host.querySelector('[data-loom="'+id+'"]').click()
        hit('beat')
        const saved=a.state()
        a.destroy()
        const b=run(saved.repair,saved.draft)
        b.focus()
        document.activeElement.dispatchEvent(new KeyboardEvent('keydown',{key:'Escape',bubbles:true}))
        b.destroy()
        const c=run({phase:'finished'}, {palette:[]})
        const result=[calls,c.recovered,c.state().repair.phase,store===localStorage.getItem('chronicle.loom.v1')]
        c.destroy()
        host.remove()
        return result
    }""")
    assert events == [['match', 'leave'], True, 'locate', True], events
    assert not external, external
    print('Loom verified in EN and PT with pointer, keyboard, reloading, undo, file recovery, callback and layout checks.')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--captures', action='store_true')
    parser.add_argument('--size', type=int, choices=[256, 512, 1024, 2048], default=512)
    capture_argument(parser, WORK / 'Story' / 'QA' / 'Loom')
    args = parser.parse_args()
    args.output.mkdir(exist_ok=True, parents=True)
    errors = []
    with browser_page(1280, 720, software=True, errors=errors) as page:
        try:
            review(page, args)
        except Exception:
            page.screenshot(path=args.output / 'failure.png', full_page=True)
            print(page.locator('body').inner_text()[:480])
            raise
    if errors:
        raise RuntimeError(errors)


if __name__ == '__main__':
    main()
