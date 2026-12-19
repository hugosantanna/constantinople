"""Check the staff desk, WAV downloads and game cues through memory-only sinks."""
import argparse
import json
from pathlib import Path
import wave
from urllib.parse import urlsplit

from playwright.sync_api import expect
from loom_sound import OFFLINE
from views import WORK, browser_page

# No device opens. Both the desk and Sound.event receive this constructor.
GAME = """async () => {
    const {Sound} = await import('/Engine/sound.mjs')
    const {staffPlan, preset} = await import('/Story/staff-score.mjs')
    const sound=new Sound(), ctx=sound.ctx=new AudioContext()
    await ctx.resume()
    sound.master=ctx.createGain()
    sound.master.connect(ctx.destination)
    sound.master.gain.value=.24
    sound.volume=.24
    sound.staff.update({},false)
    await sound.staff.prepare()
    const events=staffPlan(preset())
    const ok=await sound.event(events[1])
    sound.event({type:'staffRecord'})
    const cues=loomProbe.starts
    const [peak,seconds,channels]=await loomRender()
    sound.set(0)
    const muted=await sound.event(events[0])
    return {peak,seconds,channels,cues,ok,muted}
}"""

FIXTURE = """async () => {
    const {blow,mark,pairAt}=await import('/Engine/measure.mjs')
    const stroke=blow('leon','heavy',mark,0)
    const config={actor:'leon',weight:'heavy',target:'wood',first:false,
        speed:.4,yaw:72,guard:'early'}
    const stamps=Array.from({length:stroke.end+1},(_,tick)=>({
        tick,player:pairAt(stroke,tick,'player').motion,leon:pairAt(stroke,tick,'leon').motion
    }))
    return {version:1,hz:100,frame:stroke.contact,config,stroke,stamps,pan:.64}
}"""


def check_layout(page, width, height, name, output):
    page.set_viewport_size({'width': width, 'height': height})
    page.evaluate('document.fonts.ready')
    overflow = page.evaluate("""() => [document.documentElement,
      ...document.querySelectorAll('section, .field, .split, .head, .transport, .buttons, .readout')]
      .filter(n => n.scrollWidth > n.clientWidth+1)
      .map(n => [n.id || n.className,n.scrollWidth,n.clientWidth])""")
    assert not overflow, (width, overflow)
    if output:
        page.screenshot(path=output / f'{name}-{width}.png', full_page=True)


def download(page):
    with page.expect_download() as event:
        page.locator('#A .out').click()
    file = event.value
    assert file.suggested_filename == 'staff-A-wood.wav'
    with wave.open(str(file.path()), 'rb') as take:
        assert (take.getnchannels(), take.getframerate(), take.getsampwidth()) == (2, 48000, 2)
        assert take.getnframes() == 34080
        return take.readframes(take.getnframes())


def study(page, output, take):
    page.add_init_script(OFFLINE)
    page.set_default_timeout(7000)
    loc = page.locator
    outside = []
    page.on('request', lambda r: outside.append(r.url) if urlsplit(r.url).hostname not in (None, '127.0.0.1') else None)
    page.goto('/Story/staff-audio.html?lang=en')
    expect(loc('h1')).to_have_text('Ash and linen')
    expect(loc('.practice')).to_have_attribute('href', '/?practice=staff&lang=en')
    assert page.evaluate('loomProbe.contexts') == 0
    check_layout(page, 1440, 900, 'initial', output)
    before = download(page)
    loc('.compare').click()
    page.wait_for_function('loomProbe.starts.length===1')
    assert page.evaluate('loomProbe.starts[0]') == {'length': 74016, 'channels': 2}
    page.keyboard.press('Escape')
    expect(loc('.notice')).to_have_text('Stopped')
    assert page.evaluate('loomProbe.suspended') == 1
    loc('#volume').press('Home')
    loc('.compare').click()
    expect(loc('.notice')).to_contain_text('Raise')
    assert page.evaluate('loomProbe.starts.length') == 1 and before == download(page)
    loc('#volume').press('End')
    loc('#A .play').click()
    page.wait_for_function('loomProbe.starts.length===2')
    peak, duration, channels = page.evaluate('loomRender()')
    assert .13 < peak < .18 and duration == 1 and channels == 2, peak
    loc('.stop').click()
    loc('#A [data-field=kind]').select_option('air')
    loc('#A [data-field=actor]').select_option('leon')
    loc('#A .copy').click()
    expect(loc('#B [data-field=actor]')).to_have_value('leon')
    loc('#B [data-field=speed]').press('Home')
    expect(loc('#B [data-field=speed]')).to_have_value('0.1')
    loc('.lang').click()
    expect(loc('h1')).to_have_text('Freixo e linho')
    expect(loc('html')).to_have_attribute('lang', 'pt-BR')
    expect(loc('#B [data-field=speed]')).to_have_value('0.1')
    expect(loc('#B [data-field=kind]')).to_have_value('air')
    expect(loc('.practice')).to_have_attribute('href', '/?practice=staff&lang=pt')
    loc('#pairs').select_option('4')
    expect(loc('#A [data-field=weight]')).to_be_disabled()
    expect(loc('#B [data-field=pan]')).to_be_disabled()
    assert page.evaluate('loomProbe.contexts') == 0
    for width, height in ((1280, 720), (844, 500), (390, 844), (320, 650)):
        check_layout(page, width, height, 'lesson-pt', output)
    page.emulate_media(reduced_motion='reduce')
    data = page.evaluate(FIXTURE)

    def load(value):
        loc('#A input[type=file]').set_input_files({
            'name': 'local.json', 'mimeType': 'application/json',
            'buffer': json.dumps(value).encode('utf-8')})

    load(data)
    expect(loc('#A .tag')).to_contain_text('posição da câmera')
    expect(loc('#A [data-field=pan]')).to_have_value('0.64')
    expect(loc('#A [data-field=weight]')).to_have_value('heavy')
    del data['pan']
    load(data)
    expect(loc('#A .tag')).to_contain_text('posição estimada')
    check_layout(page, 320, 650, 'import-pt', output)
    data['stamps'][3]['player']['elapsed'] += .01
    load(data)
    expect(loc('.notice')).to_contain_text('inválido')
    expect(loc('#A [data-field=weight]')).to_have_value('heavy')
    if take:
        loc('#A input[type=file]').set_input_files(take)
        expect(loc('.notice')).to_contain_text('quadros verificados')
        check_layout(page, 1152, 720, 'f4-pt', output)
    assert page.evaluate('loomProbe.contexts') == 0
    result = page.evaluate(GAME)
    assert result['ok'] and not result['muted'] and len(result['cues']) == 1
    assert result['channels'] == 2 and .03 < result['peak'] < .055, result
    assert not outside, outside
    print(f"Both languages, layout, import and PCM passed. Desk peak {peak:.4f}, game peak {result['peak']:.4f}.")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--captures', action='store_true')
    parser.add_argument('--output', type=Path, default=WORK / 'Story' / 'QA' / 'StaffSound')
    parser.add_argument('--take', type=Path, help='Check a real export in addition to the built-in fixture.')
    args = parser.parse_args()
    if args.captures:
        args.output.mkdir(exist_ok=True, parents=True)
    errors = []
    with browser_page(1280, 720, software=True, errors=errors) as page:
        study(page, args.output if args.captures else None, args.take)
    assert not errors, errors
