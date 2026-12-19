"""Check the optional physical cloth viewer and its self-contained GLB."""
import argparse
import io
import json
import struct
from pathlib import Path

import numpy as np
from PIL import Image
from playwright.sync_api import expect

from trial_cast import capture_argument
from views import WORK, browser_page


def import_pose(page, package, draft, size):
    magic, version, length, js_len, kind = struct.unpack_from('<4sIII4s', package)
    assert (magic, version, length, kind) == (b'glTF', 2, len(package), b'JSON')
    assert js_len % 4 == 0
    info = json.loads(package[20:20 + js_len])
    n, kind = struct.unpack_from('<I4s', package, 20 + js_len)
    assert n + js_len + 28 == len(package) and kind == b'BIN\0'
    assert n == info['buffers'][0]['byteLength']
    assert draft == info['materials'][0]['extras']['draft']
    data = memoryview(package)[28 + js_len:]

    def part(i):
        spec = info['bufferViews'][i]
        start = spec['byteOffset']
        assert start % 4 == 0 and start + spec['byteLength'] <= len(data)
        return data[start:start + spec['byteLength']]

    for image in info['images']:
        assert 'uri' not in image
        with Image.open(io.BytesIO(part(image['bufferView']))) as pixels:
            assert pixels.size == (size, size)
            pixels.verify()
    positions = np.frombuffer(part(0), dtype='<f4').reshape((-1, 3))
    assert np.isfinite(positions).all()
    assert .34 < np.ptp(positions[:, 1]) < .38 and np.ptp(positions[:, 2]) > .01
    page.route('**/drape-sample.glb', lambda r: r.fulfill(body=package, content_type='model/gltf-binary'))
    result = page.evaluate("""async () => {
        const {GLTFLoader} = await import('/node_modules/three/examples/jsm/loaders/GLTFLoader.js')
        const {scene} = await new GLTFLoader().loadAsync('/drape-sample.glb')
        const mesh = scene.children[0], m = mesh.material, g = mesh.geometry
        return [scene.children.length, g.attributes.position.count, g.attributes.tangent.count, g.index.count,
            m.map.image.width, m.normalMap.image.width, m.roughnessMap.image.width, m.userData.draft]
    }""")
    assert result == [1, 5913, 5913, 34560, size, size, size, draft], result[:7]
    print('Loaded the saved pose with GLTFLoader.', len(package), 'bytes', flush=True)


def inspect(page, args):
    page.set_default_timeout(20000)
    page.emulate_media(reduced_motion='no-preference')
    three = []
    page.on('request', lambda r: three.append(r.url) if '/node_modules/three/' in r.url else None)

    def item(id):
        return page.locator(f'[data-loom="{id}"]')

    def ready():
        expect(item('swatch')).to_have_attribute('aria-busy', 'false')
        expect(item('drape')).to_be_enabled()

    def shot(name):
        page.evaluate('async()=>{await document.fonts.ready;await new Promise(requestAnimationFrame)}')
        overflow = item('hanging').evaluate("""node=>[node, ...node.querySelectorAll('button,p,h2,.loom-fold-body')]
            .filter(el=>el.offsetWidth && el.scrollWidth>el.clientWidth+2)
            .map(el=>[el.className,el.clientWidth,el.scrollWidth])""")
        if args.captures:
            page.screenshot(path=args.output / f'drape-{name}.png', animations='disabled')
        assert not overflow, overflow

    page.goto('/Story/loom.html?lang=en&pattern=quay')
    ready()
    assert not three
    item('size').select_option(str(args.size))
    item('drape').click()
    viewport = item('folds')
    expect(viewport).to_be_focused()
    expect(viewport).to_have_attribute('data-moving', 'false')
    assert three
    shot('wool')
    viewport.press('ArrowLeft')
    expect(item('orbit')).to_have_value('-17')
    viewport.press('ArrowDown')
    expect(item('tilt')).to_have_value('5')
    viewport.press('+')
    expect(item('zoom')).to_have_value('15')
    rect = viewport.bounding_box()
    mx, my = rect['x'] + rect['width'] / 2, rect['y'] + rect['height'] / 2
    page.mouse.move(mx, my)
    page.mouse.down()
    page.mouse.move(mx - 165, my + 22, steps=4)
    page.mouse.up()
    assert int(item('orbit').input_value()) > 15
    shot('turn')
    item('centre').click()
    item('pull-left').click()
    expect(viewport).to_have_attribute('data-moving', 'true')
    shot('motion')
    expect(viewport).to_have_attribute('data-moving', 'false', timeout=45000)
    tick = viewport.get_attribute('data-tick')
    assert int(tick) > 140
    page.wait_for_timeout(310)
    assert viewport.get_attribute('data-tick') == tick
    item('strain').click()
    expect(page.locator('.loom-stress')).to_contain_text('Stretch')
    shot('strain')
    item('gather').press('End')
    expect(item('gather')).to_have_value('38')
    item('cloth').click()
    shot('full')
    item('pull-right').click()
    expect(viewport).to_have_attribute('data-moving', 'true')
    page.wait_for_function("Number(document.querySelector('[data-loom=folds]').dataset.tick)>108")
    page.emulate_media(reduced_motion='reduce')
    expect(item('still')).to_be_checked()
    expect(item('pull-right')).to_be_disabled()
    expect(viewport).to_have_attribute('data-moving', 'false')
    frozen = viewport.get_attribute('data-tick')
    assert int(frozen) > 108
    with page.expect_download(timeout=50000) as download:
        item('pose').click()
    data = Path(download.value.path()).read_bytes()
    if args.captures:
        download.value.save_as(args.output / 'Hanging.glb')
    source = page.evaluate("async()=> (await import('/Engine/loom.mjs')).sampleDraft('quay')")
    assert not page.evaluate("localStorage.getItem('chronicle.loom.v1')")
    import_pose(page, data, source, args.size)
    assert frozen == viewport.get_attribute('data-tick')
    page.keyboard.press('Escape')
    expect(item('drape')).to_be_focused()
    expect(item('hanging')).to_have_count(0)
    item('language').click()
    item('preset').select_option('bench')
    ready()
    item('drape').click()
    expect(item('still')).to_be_checked()
    expect(item('hanging')).to_contain_text('Pano suspenso')
    shot('linen')
    item('zoom').press('End')
    shot('close')
    item('centre').click()
    for width, height in [(390, 844), (320, 640), (844, 390)]:
        page.set_viewport_size(dict(width=width, height=height))
        shot('pt-' + str(width))
    item('back-to-draft').click()
    expect(item('drape')).to_be_focused()
    page.set_viewport_size(dict(width=1440, height=900))
    item('preset').select_option('eyes')
    item('dyes').select_option('myrtle')
    ready()
    item('drape').click()
    expect(item('still')).to_be_checked()
    shot('silk')
    item('back-to-draft').click()
    page.add_init_script("""const getContext = HTMLCanvasElement.prototype.getContext
        HTMLCanvasElement.prototype.getContext=function(type, opts) {
            return type==='webgl2' ? null : getContext.call(this,type,opts)
        }
    """)
    page.reload()
    ready()
    item('drape').click()
    expect(page.locator('.loom-feedback')).to_contain_text('3D')
    expect(item('zip')).to_be_enabled()
    expect(item('drape')).to_be_focused()
    expect(item('hanging')).to_have_count(0)
    print('Drape controls, reduced motion, sleep, GLB, PT layout and 2D fallback passed.')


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
            inspect(page, args)
        except Exception:
            page.screenshot(path=args.output / 'drape-failure.png', full_page=True)
            print(page.locator('body').inner_text()[-510:])
            raise
    if errors:
        raise RuntimeError(errors)


if __name__ == '__main__':
    main()
