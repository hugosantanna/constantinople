"""Exercise the loom through an isolated OfflineAudioContext in a fresh browser.

This test installs its own constructor before navigation. No device opens and
even the preview button can only address an in-memory destination.
"""
from playwright.sync_api import expect
from views import browser_page


OFFLINE = r"""
const records = window.loomProbe = { contexts:0, starts:[], suspended:0 }
const Offline = window.OfflineAudioContext
class Sink {
    constructor() {
        this.back = new Offline(2, 48000, 48000)
        this.sampleRate = 48000
        this.destination = this.back.destination
        this.currentTime = 0
        this.state = 'suspended'
        records.contexts++
        window.loomRender = async () => {
            const out=await this.back.startRendering()
            const left=out.getChannelData(0), right=out.getChannelData(1)
            let peak=0
            for (let i=0;i<left.length;i++) peak=Math.max(peak, Math.abs(left[i]), Math.abs(right[i]))
            return [peak,out.duration,out.numberOfChannels]
        }
    }
    async resume() { this.state='running' }
    async suspend() { records.suspended++; this.state='suspended' }
    createGain() { return this.back.createGain() }
    createBuffer(...args) { return this.back.createBuffer(...args) }
    createBufferSource() {
        const s = this.back.createBufferSource(), begin=s.start.bind(s)
        s.start = (...args) => {
            records.starts.push({ length:s.buffer.length, channels:s.buffer.numberOfChannels })
            return begin(...args)
        }
        return s
    }
}
Object.defineProperty(window, 'AudioContext', { value:Sink, configurable:false, writable:false })
"""


def study(page):
    page.add_init_script(OFFLINE)
    page.emulate_media(reduced_motion='reduce')
    page.set_default_timeout(7000)
    imported = []
    page.on('request', lambda request: imported.append(request.url) if request.url.endswith('/loom-voice.mjs') else None)
    page.goto('/Story/loom.html?mode=repair&lang=pt&ending=third')

    def item(name):
        return page.locator(f'[data-loom="{name}"]')

    expect(item('listen')).to_have_attribute('aria-pressed', 'false')
    page.set_viewport_size(dict(width=320, height=720))
    expect(item('listen')).to_have_text('Sem som')
    item('row-20').click()
    item('row-21').click()
    item('take-back').click()
    assert page.evaluate('loomProbe.contexts') == 0 and imported == []
    item('listen').click()
    expect(item('listen')).to_have_attribute('aria-pressed', 'true')
    item('row-20').click()
    item('clue').click()
    assert page.evaluate('loomProbe.starts') == []
    item('row-21').click()
    page.wait_for_function('loomProbe.starts.length===1')
    assert page.evaluate('loomProbe.contexts') == 1
    assert len(imported) == 1
    item('even').click()
    assert page.evaluate('loomProbe.starts.length') == 1
    for index, key in enumerate(('odd', 'pass', 'beat'), 2):
        item(key).click()
        page.wait_for_function('(n) => loomProbe.starts.length===n', arg=index)
    peak, duration, channels = page.evaluate('loomRender()')
    assert .02 <= peak <= .095 and channels == 2 and duration == 1, peak
    item('listen').click()
    expect(item('listen')).to_have_attribute('aria-pressed', 'false')
    item('even').click()
    assert page.evaluate('loomProbe.suspended===1 && loomProbe.starts.length===4')
    page.reload()
    expect(item('frame')).to_have_attribute('data-phase', 'pass')
    expect(item('listen')).to_have_attribute('aria-pressed', 'false')
    assert page.evaluate('loomProbe.contexts===0 && loomProbe.starts.length===0')
    item('language').click()
    expect(item('listen')).to_have_text('Sound off')
    assert page.evaluate('document.documentElement.scrollWidth <= innerWidth+1')

    # The embedded game version accepts only valid motions. Host controls
    # own its volume, and reopening a pending row does not re-sound it.
    actions = page.evaluate("""async () => {
        const {mountLoom}=await import('/Story/loom.mjs')
        const target=document.createElement('div')
        document.body.append(target)
        const log=[]
        const create=repair=>mountLoom(target,{ending:'third',repair,onGesture:e=>log.push(e)})
        const hit=id=>target.querySelector('[data-loom="'+id+'"]').click()
        const first=create()
        if (target.querySelector('[data-loom=listen]')) throw Error('Embedded audio control')
        for(const id of ['row-20','row-21','even','odd','pass']) hit(id)
        const saved=first.state()
        first.destroy()
        const second=create(saved.repair)
        hit('beat')
        second.destroy()
        target.remove()
        return log
    }""")
    assert [a['verb'] for a in actions] == ['find', 'lift', 'pass', 'stop', 'beat', 'stop'], actions
    assert all(a['verb'] == 'stop' or a['row'] == 20 and a['still'] and a['offset'] == 0 for a in actions)
    print('Verified muted desk, offline output, gesture gating, 320 px, PT/EN and silent resume. Peak', round(peak, 4))


def main():
    errors = []
    with browser_page(1280, 720, software=True, errors=errors) as page:
        study(page)
    if errors:
        raise RuntimeError(errors)


if __name__ == '__main__':
    main()
