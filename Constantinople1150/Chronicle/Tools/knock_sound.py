"""Exercise the letter motif with offline Web Audio, never a speaker device."""
import argparse
from urllib.parse import parse_qs, urlparse

from playwright.sync_api import expect

from trial_cast import capture_argument
from views import WORK, browser_page

# Use the real browser's offline audio nodes instead of a real-time output
# device. A preview needs an explicit button click to create even this graph.
OFFLINE = """
Object.defineProperty(navigator, 'clipboard', {value:{writeText: async text=>window.share=text}})
Object.defineProperty(window, 'AudioContext', {value: class Preview {
    constructor(){
        window.preview = this
        this.engine = new OfflineAudioContext(2, 48000*4, 48000)
        this.destination = this.engine.destination
        this.sampleRate = this.engine.sampleRate
        this.voices = []
    }
    get currentTime() { return this.engine.currentTime }
    createGain(){ return this.engine.createGain() }
    createBuffer(...a){ return this.engine.createBuffer(...a) }
    createBufferSource(){
        const voice = this.engine.createBufferSource()
        this.voices.push(voice)
        return voice
    }
}})
"""

RENDER = """async () => {
    const {KnockSound}=await import('/Engine/knock-sound.mjs')
    const {renderKnock,phrasing}=await import('/Engine/knock-voice.mjs')
    const report=[]
    for(const rate of [44100,48000,96000]) for(const id of Object.keys(phrasing)) {
        const raw=renderKnock(id,rate)
        const ctx=new OfflineAudioContext(2, raw.frames+Math.floor(rate*.12),rate)
        const master=ctx.createGain()
        master.gain.value=.25
        master.connect(ctx.destination)
        const cue=new KnockSound({ctx,master,volume:.25})
        if (!await cue.play(id)) throw cue.error || Error('Missing cue '+id)
        const result=await ctx.startRendering()
        let peak=0, error=0, pad=0
        for(const side of [0,1]) {
            const data=result.getChannelData(side)
            for(let i=0;i<data.length;i++){
                if(i>=raw.frames) pad=Math.max(pad,Math.abs(data[i]))
                else error=Math.max(error,Math.abs(data[i]-raw.channels[side][i]*.25))
                peak=Math.max(peak,Math.abs(data[i]))
            }
        }
        cue.silence()
        if(!(peak>0 && peak<=.075001 && error<1e-6 && pad===0))
            throw Error(JSON.stringify({id,rate,peak,error,pad}))
        report.push({id,rate,peak,error})
    }
    const ctx=new OfflineAudioContext(2,96000,48000)
    const master=ctx.createGain()
    master.connect(ctx.destination)
    const mix={ctx,master,volume:0}
    const muted=new KnockSound(mix)
    if(await muted.play('third')) throw Error('Muted playback')
    mix.volume=.5
    await muted.play('third')
    muted.silence()
    const out=await ctx.startRendering()
    for (const n of [0,1]) if(out.getChannelData(n).some(Boolean)) throw Error('Stopped answer')
    return report
}"""


def review(page, args):
    page.add_init_script(OFFLINE)
    page.set_default_timeout(14000)
    find = page.locator

    def check(tag, full=False):
        page.evaluate('async()=>{await document.fonts.ready; await new Promise(requestAnimationFrame)}')
        gaps = page.evaluate("""() => [document.documentElement.scrollWidth-innerWidth,
            ...Array.from(document.querySelectorAll('main button,main select,main h2,main label,.metrics,blockquote, #bar h1'))
            .filter(e=>e.offsetWidth>0).map(e=>e.scrollWidth-e.clientWidth)]""")
        assert max(gaps) <= 2, (tag, max(gaps))
        if args.captures:
            page.screenshot(path=args.output / f'knock-sound-{tag}.png', full_page=full, animations='disabled')

    page.goto('/Story/knock-lab.html?lang=en&ending=knots&iii=irene.public.public.share')
    find('#audio').click()
    expect(find('#pick-a')).to_have_value('chorus')
    expect(find('#pick-b')).to_have_value('third')
    expect(find('#space')).to_have_value('100')
    assert page.evaluate('!window.preview')
    check('en')
    find('#locale').click()
    expect(find('html')).to_have_attribute('lang', 'pt-BR')
    expect(find('#plot-a .trace .shutter')).to_have_count(8)
    expect(find('#plot-b .metrics')).to_contain_text('112 Hz')
    find('#match').click()
    expect(find('#pick-b')).to_have_value('chorus')
    assert find('#plot-a blockquote').inner_text() == find('#plot-b blockquote').inner_text()
    for key in ['damping', 'board', 'space', 'wait']:
        find('#' + key).focus()
        page.keyboard.press('End')
    tuned = find('#plot-b .metrics').inner_text()
    assert tuned != find('#plot-a .metrics').inner_text()
    assert page.evaluate('!window.preview')
    find('#copy').click()
    saved = page.evaluate('window.share')
    assert saved == page.url
    find('#reset').click()
    assert find('#plot-a .metrics').inner_text() == find('#plot-b .metrics').inner_text()
    page.goto(saved)
    expect(find('#plot-b .metrics')).to_have_text(tuned, use_inner_text=True)
    find('#pick-a').select_option('threshold')
    find('#level').focus()
    page.keyboard.press('Home')
    expect(find('#play-a')).to_be_disabled()
    expect(find('#play-b')).to_be_disabled()
    page.keyboard.press('End')
    assert page.evaluate('!window.preview')
    for width, height in [(1280, 720), (844, 390), (390, 844), (320, 640)]:
        page.set_viewport_size(dict(width=width, height=height))
        check('pt-' + str(width), True)
    page.set_viewport_size(dict(width=1280, height=720))
    find('#play-a').click()
    expect(find('#play-a')).to_have_attribute('aria-pressed', 'true')
    find('#play-b').click()
    expect(find('#play-a')).to_have_attribute('aria-pressed', 'false')
    expect(find('#play-b')).to_have_attribute('aria-pressed', 'true')
    assert page.evaluate('window.preview.voices.length') == 2
    assert page.evaluate("""async()=>{
        const data=await window.preview.engine.startRendering()
        const samples=data.getChannelData(0)
        return samples.some(Boolean) && samples.every(x=>Math.abs(x)<=.15001)
    }""")
    expect(find('#play-b')).to_have_attribute('aria-pressed', 'false')
    find('#return').click()
    query = parse_qs(urlparse(page.url).query)
    assert query['ending'] == ['knots'] and query['lang'] == ['pt']
    expect(find('#left article')).to_have_attribute('data-outcome', 'chorus')
    report = page.evaluate(RENDER)
    print(len(report), 'offline stereo renders with sample-for-sample comparison, mute, stop and preview')
    print('Peak after 25% gain', round(max(row['peak'] for row in report), 6),
          'largest absolute error', max(row['error'] for row in report))
    assert page.evaluate('localStorage.length') == 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--captures', action='store_true')
    capture_argument(parser, WORK / 'Story' / 'QA' / 'KnockSound')
    args = parser.parse_args()
    args.output.mkdir(exist_ok=True, parents=True)
    errors = []
    with browser_page(1280, 720, software=True, errors=errors) as page:
        review(page, args)
    if errors:
        raise RuntimeError(errors)


if __name__ == '__main__':
    main()
