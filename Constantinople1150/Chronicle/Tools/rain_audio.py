"""Offline-only rain analysis using the same AudioWorklet as the district."""
import argparse
import base64
import math
import wave

from views import WORK, browser_page


# A private document and an OfflineAudioContext. The test deliberately never
# creates a real-time context, requests a microphone or touches device volume.
RENDER = """
async capture => {
  const { RainSound } = await import('/Engine/rain-sound.mjs')
  const { RainVoice, rainMix } = await import('/Engine/rain-voice.mjs')
  const street = {rain:1, wetness:1, drop:.6, wind:.5, surface:'stone'}
  const edge = {...street, shelter:1, eave:1, surface:'tile', pan:.95}
  const cover = {...street, shelter:1, eave:.035, surface:'cloth'}
  const drops = {...edge, rain:0, drop:1, pan:-.88}
  const hz = 48000
  const report = {}
  function inspect(buffer, from, to) {
    const l = buffer.getChannelData(0), r = buffer.getChannelData(1)
    let peak = 0, a = 0, b = 0, c = 0
    const start = Math.floor(from*hz), end = Math.floor(to*hz)
    for (let i = start; i < end; i++) {
      a += l[i] ** 2
      b += r[i] ** 2
      c += (l[i] - (l[i-1] ?? 0)) ** 2 + (r[i] - (r[i-1] ?? 0)) ** 2
      peak = Math.max(peak, Math.abs(l[i]), Math.abs(r[i]))
    }
    const db = x => Math.round(100 * 10 * Math.log10(1e-18 + x)) / 100
    return {rms: db((a+b) / (2*(end-start))), peak:db(peak * peak),
      pan:db(b / Math.max(a,1e-18)), brightness:db(c / Math.max(1e-18,a+b))}
  }
  async function scene(name, weather, duration=2.25, changes=[]) {
    const context = new OfflineAudioContext(2, Math.floor(duration*hz), hz)
    const master = context.createGain()
    master.gain.value = .55
    master.connect(context.destination)
    const page = new EventTarget()
    page.hidden = false
    const receiver = new RainSound(context, master, {page})
    receiver.update(weather, {paused:name==='pause'})
    await receiver.ready
    if (receiver.error) throw receiver.error
    if (!weather && receiver.node) throw Error('A dry day created a voice')
    const events = changes.map(([at, update]) => context.suspend(at).then(async () => {
      if (update === 'mute') receiver.setEnabled(false)
      else if (update === 'hide') {
        page.hidden = true
        page.dispatchEvent(new Event('visibilitychange'))
      } else if (update === 'release') receiver.release()
      else {
        receiver.update(update)
        await receiver.ready
      }
      await context.resume()
    }))
    const audio = await context.startRendering()
    await Promise.all(events)
    const failure = receiver.error
    receiver.release()
    if (failure) throw failure
    if (receiver.nodes.size || Math.abs(master.gain.value - .55) > 1e-6) throw Error('Audio ownership')
    report[name] = inspect(audio, .32, duration)
    if (changes.length) report[name + '.last'] = inspect(audio, duration - .5, duration)
    return audio
  }
  await scene('dry', null)
  const outdoor = await scene('street', street)
  await scene('roof', cover)
  await scene('door', edge)
  await scene('pause', street)
  for (const action of ['mute','hide','release','dryUp'])
    await scene(action, street, 1.25, [[.35, action === 'dryUp' ? null : action]])
  // Offline and render-thread samples agree even at the game's master level.
  const voice = new RainVoice(hz, rainMix(street))
  const l = new Float32Array(outdoor.length), r = l.slice()
  voice.render(l, r)
  let diff = 0
  for (let ch=0; ch<2; ch++) {
    const channel = outdoor.getChannelData(ch), expected = ch ? r : l
    for (let i=0; i<channel.length; i++)
      diff = Math.max(diff, Math.abs(channel[i] - .55 * expected[i]))
  }
  if (diff > .000001) throw Error('Different renderer samples ' + diff)
  const journey = await scene('walk', street, 18, [[3, edge], [6, cover], [9, {...edge,pan:-.95}],
    [12, drops], [16, null]])
  report.arcade = inspect(journey, 6.5, 8.5)
  report.right = inspect(journey, 3.5, 5.5)
  report.left = inspect(journey, 9.5, 11.5)
  report.lastDrops = inspect(journey, 12.5, 15.75)
  if (capture) {
    const pcm = new Int16Array(journey.length * 2)
    for (let ch=0; ch<2; ch++) {
      const samples = journey.getChannelData(ch)
      for (let i=0; i<samples.length; i++) pcm[2*i+ch] = Math.round(samples[i] * 32767)
    }
    const block = new Uint8Array(pcm.buffer)
    window.chunk = at => btoa(String.fromCharCode(...block.subarray(at,at+32768)))
    report.size = block.length
  }
  return report
}
"""

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', action='store_true', help='Write an offline stereo walk to Work')
    args = parser.parse_args()
    errors = []
    with browser_page(errors=errors) as page:
        page.route('**/Tools/rain_offline.html', lambda route: route.fulfill(
            content_type='text/html', body='<!doctype html><link rel="icon" href="data:,"><title>Rain</title>'))
        page.goto('/Tools/rain_offline.html')
        report = page.evaluate(RENDER, args.capture)
        if args.capture:
            target = WORK / 'Chronicle' / 'Sound' / 'arcade-rain.wav'
            target.parent.mkdir(exist_ok=True, parents=True)
            with wave.open(str(target), 'wb') as stream:
                stream.setparams((2, 2, 48000, 0, 'NONE', 'NONE'))
                for i in range(0, report.pop('size'), 32768):
                    stream.writeframesraw(base64.b64decode(page.evaluate('i => window.chunk(i)', i)))
        print('48 kHz stereo, volume .55. Levels in dBFS. Pan in dB right over left.')
        for k, s in report.items():
            assert all(v is not None and math.isfinite(v) for v in s.values())
            assert s['peak'] < -20
            print(f"{k:16} RMS {s['rms']:7.2f}  Peak {s['peak']:7.2f}  Pan {s['pan']:7.2f}")
        for k in ['dry', 'hide.last', 'mute.last', 'release.last', 'dryUp.last', 'walk.last']:
            assert report[k]['peak'] < -150, (k, report[k])
        assert -38 < report['street']['rms'] < -33
        assert report['street']['rms'] - report['roof']['rms'] > 6
        assert report['street']['brightness'] - report['arcade']['brightness'] > 5
        assert abs(report['pause']['rms'] - report['street']['rms'] - 20*math.log10(.44)) < .1
        assert report['right']['pan'] > 2 and report['left']['pan'] < -2
        assert -60 < report['lastDrops']['rms'] < -40
    if errors:
        raise RuntimeError(errors)


if __name__ == '__main__':
    main()
