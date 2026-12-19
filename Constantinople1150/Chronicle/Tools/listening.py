"""Verify real street loops and controls offline, never through a speaker."""
import argparse
import csv
import gzip
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

import numpy as np
from playwright.sync_api import expect
from street_sound import POINTS, screen
from views import WORK, browser_page


OFFLINE = r"""
const metrics = window.soundProbe = {contexts:0, started:0, suspended:0}
class MemorySink {
    constructor() {
        const machine = this.engine = new OfflineAudioContext(2, 96000, 48000)
        this.state = 'suspended'
        metrics.contexts++
        window.renderStreet = async () => {
            const out = await machine.startRendering()
            const rms = []
            let peak = 0
            for (let i=0; i<out.numberOfChannels; i++) {
                const channel=out.getChannelData(i)
                let energy=0
                for (const sample of channel) {
                    energy+=sample*sample
                    peak=Math.max(peak,Math.abs(sample))
                }
                rms.push(Math.sqrt(energy/channel.length))
            }
            return {rms,peak}
        }
    }
    get currentTime(){return this.engine.currentTime}
    get destination(){return this.engine.destination}
    get sampleRate(){return this.engine.sampleRate}
    createBufferSource(){
        const node = this.engine.createBufferSource(), start = node.start.bind(node)
        node.start=(...args)=>{metrics.started++;start(...args)}
        return node
    }
    decodeAudioData(...args){return this.engine.decodeAudioData(...args)}
    createBiquadFilter(){return this.engine.createBiquadFilter()}
    createGain(){return this.engine.createGain()}
    createStereoPanner(){return this.engine.createStereoPanner()}
    async resume(){this.state='running'}
    async suspend(){metrics.suspended++;this.state='suspended'}
}
Object.defineProperty(window, 'AudioContext', {value:MemorySink, configurable:false,writable:false})
"""

GAME = """async () => {
    const {Sound}=await import('/Engine/sound.mjs')
    const data=await (await fetch('/assets/district/district.json')).json()
    const c={player:{x:-139.69,y:132.97,z:-.4}, view:{a:0}, hour:'day', data}
    const sound=new Sound()
    sound.begin(.3)
    await Promise.all([...sound.pending.values()])
    const step=()=>sound.update(c,.1,false)
    step()
    await sound.street.pending
    step()
    const measured=!!sound.street.fields
    const count=sound.rooms.length
    const output=await window.renderStreet()
    sound.set(0)
    return {output, count, measured, volume:sound.volume,
        room:sound.street.last.room, oven:sound.street.last.rows.LoopOven}
}"""


def mount_pack(page, folder):
    """Optional private bake. The configured shared walk field stays in place."""
    data = gzip.decompress((folder / 'district.json.gz').read_bytes())
    key = json.loads(data)['acoustics']['path']
    assert re.fullmatch(r'ears-[0-9a-f]{24}\.bin', key)
    binary = gzip.decompress((folder / (key + '.gz')).read_bytes())
    page.route('**/assets/district/district.json',
               lambda r: r.fulfill(body=data, content_type='application/json'))
    page.route('**/assets/district/' + key,
               lambda r: r.fulfill(body=binary, content_type='application/octet-stream'))


def layout(page, width, height, label, folder):
    page.set_viewport_size(dict(width=width, height=height))
    page.evaluate('document.fonts.ready')
    problems = page.evaluate("""() => {
        const nodes = [document.documentElement,...document.querySelectorAll(
          '#mix, #survey, #walk, .field, .rail, .stops, .audio-readout, .split, .readout, .readout div')]
        return nodes.filter(n=>n.scrollWidth>n.clientWidth+2).map(n=>[n.id||n.className,n.scrollWidth,n.clientWidth])
    }""")
    assert not problems, (width, problems)
    if folder:
        page.screenshot(path=folder/f'{label}-{width}.png', full_page=True)


def audible(record):
    assert .002 < record['peak'] < .4 and len(record['rms']) == 2, record
    assert all(.0002 < q < .08 for q in record['rms']), record


def check_corner():
    """A slit in a thin wall must bend the path without leaking across it."""
    east = np.ones((51, 51), bool)
    south = east.copy()
    east[:, -1] = south[-1, :] = False
    room = np.zeros_like(east, dtype='f')
    room[:, 28:] = 1.
    direct = screen(east, south, room, POINTS[0])
    assert direct[:, :, 2].max() == 0
    east[:, 27] = False
    east[44:47, 27] = True
    indirect = screen(east, south, room, POINTS[0])
    assert indirect[25, 28, 2] > 120 and indirect[25, 28, 1] > 200
    assert indirect[25, 27, 2] == 0
    assert indirect[25, 27, 3] & 63 == 0 and indirect[25, 28, 3] & 63 == 63
    east[:, 27] = False
    sealed = screen(east, south, room, POINTS[0])
    assert list(sealed[25, 28]) == [0, 0, 255, 63]


def study(page, pack, output):
    page.set_default_timeout(12000)
    page.add_init_script(OFFLINE)
    if pack:
        mount_pack(page, pack)
    loc = page.locator
    fetched = []
    page.on('request', lambda req: fetched.append(req.url))
    page.goto('/Story/listening.html?lang=en')
    expect(loc('h1')).to_have_text('Round the corner')
    expect(loc('.measured')).to_have_text('Surveyed corners')
    expect(loc('.listen')).to_have_attribute('aria-pressed', 'false')
    assert page.evaluate('soundProbe.contexts') == 0 and not any('/sounds/' in url for url in fetched)
    layout(page, 1440, 900, 'oven', output)
    loc('#seek').press('End')
    expect(loc('.readout')).to_contain_text('Detour')
    with page.expect_download() as event:
        loc('.save-trace').click()
    file = event.value
    assert file.suggested_filename == 'street-bread-LoopVoices1.csv'
    with file.path().open(encoding='utf8', newline='') as stream:
        values = list(csv.DictReader(stream))
    assert len(values) > 150 and float(values[-1]['bend_m']) > .5
    assert float(values[-1]['level']) < float(values[0]['level'])
    loc('.straight').click()
    expect(loc('.straight')).to_have_attribute('aria-pressed', 'true')
    expect(loc('.readout')).to_contain_text('+0.00 m')
    loc('.measured').click()
    loc('.solo').click()
    loc('#source').select_option('LoopOven')
    loc('.stops button').nth(4).click()
    layout(page, 1280, 720, 'hearth', output)
    loc('.listen').click()
    expect(loc('.notice')).to_have_text('Listening')
    assert page.evaluate('soundProbe.started') == 4
    desk = page.evaluate('renderStreet()')
    audible(desk)
    loc('.listen').click()
    assert page.evaluate('soundProbe.suspended') == 1
    loc('#route').select_option('square')
    loc('.night').click()
    loc('#yaw').press('End')
    loc('.walk-button').click()
    page.wait_for_function('Number(document.querySelector("#seek").value)>3')
    page.keyboard.press('Escape')
    expect(loc('.walk-button')).to_have_attribute('aria-pressed', 'false')
    loc('.lang').click()
    expect(loc('html')).to_have_attribute('lang', 'pt-BR')
    expect(loc('.listen')).to_have_attribute('aria-pressed', 'false')
    expect(loc('#route')).to_have_value('square')
    expect(loc('#yaw')).to_have_value('180')
    expect(loc('.night')).to_have_attribute('aria-pressed', 'true')
    assert page.evaluate('soundProbe.contexts') == 0
    layout(page, 1280, 720, 'square-pt', output)
    loc('.field-map').click(position={'x': 220, 'y': 142})
    loc('.plot').click(position={'x': 331, 'y': 22})
    expect(loc('#seek')).not_to_have_value('0')
    loc('#route').select_option('well')
    loc('.stops button').last.click()
    layout(page, 844, 600, 'well-pt', output)
    page.emulate_media(reduced_motion='reduce')
    loc('#route').select_option('basin')
    for width in (390, 320):
        layout(page, width, 800, 'court-pt', output)
    loc('#level').press('Home')
    loc('.listen').click()
    assert page.evaluate('soundProbe.contexts') == 0
    game = page.evaluate(GAME)
    audible(game['output'])
    assert game['count'] == 7 and game['measured'] and game['volume'] == 0, game
    assert game['room'] > .7 and game['oven']['extra'] < .03
    # A stale geometry cache must keep the desk and playable fallback.
    page.route('**/assets/district/ears-*.bin', lambda r: r.fulfill(body=b''))
    page.goto('/Story/listening.html?lang=en&walk=bread')
    expect(loc('.measured')).to_have_text('Door estimate')
    expect(loc('.warning')).to_contain_text('Develop.cmd PrepareRPG')
    assert page.evaluate('soundProbe.contexts') == 0
    assert all(urlsplit(url).hostname in (None, '127.0.0.1') for url in fetched)
    print(f"Four walks, EN/PT, CSV and {len(values)} bakery samples checked. "
          f"Solo peak {desk['peak']:.5f}, game peak {game['output']['peak']:.5f}.")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--captures', action='store_true')
    parser.add_argument('--output', type=Path, default=WORK/'Story'/'QA'/'Listening')
    parser.add_argument('--survey', type=Path, help='Optional private directory with district and ear fields.')
    args = parser.parse_args()
    if args.captures:
        args.output.mkdir(parents=True, exist_ok=True)
    check_corner()
    notices = []
    with browser_page(1280, 720, software=True, errors=notices) as browser:
        study(browser, args.survey, args.output if args.captures else None)
    assert not notices, notices
