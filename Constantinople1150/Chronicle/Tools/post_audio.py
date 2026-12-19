"""Render a short encounter in the district rain without opening an audio output."""
import argparse
import base64
import math
import wave

from views import WORK, browser_page

RENDER = """
async capture => {
  const {Sound}=await import('/Engine/sound.mjs')
  const {RainSound}=await import('/Engine/rain-sound.mjs')
  const rate=48000, seconds=6
  async function scene(foley,weather) {
    const sound=new Sound()
    const ctx=sound.ctx=new OfflineAudioContext(2,seconds*rate,rate)
    const master=sound.master=ctx.createGain()
    master.gain.value=sound.volume=.55
    master.connect(ctx.destination)
    const receiver=new RainSound(ctx,master)
    if (weather) {
      const state={rain:1,wetness:1,drop:.5,wind:.4,surface:'stone'}
      receiver.update(state)
      sound.post.weather(state)
      await receiver.ready
      if (receiver.error) throw receiver.error
      const road=await sound.buffer('Road0')
      if (!road) throw Error('Missing footstep')
      const cloth=await sound.buffer('OtherStep3')
      if (!cloth) throw Error('Missing signal')
    }
    const timeline=[[.48,'pass',0],[1.11,'throw',.3],[1.8,'bait',.84],[2.65,'read',0],
      [3.22,'signal',-.76],[3.8,'reach',-.78],[4.22,'blocked',-.79],[5.15,'broken',.18]]
    const moments=timeline.map(([time,result,pan])=>ctx.suspend(time).then(async()=>{
      if (foley && (result!=='signal' || weather)) sound.event({type:'dispatch',result,pan})
      if (weather && result==='throw') await sound.play('Road0',.29,-.16)
      await ctx.resume()
    }))
    const buffer=await ctx.startRendering()
    await Promise.all(moments)
    receiver.release()
    return [buffer.getChannelData(0),buffer.getChannelData(1)]
  }
  const clean=await scene(true,false)
  const mix=await scene(true,true)
  const wet=await scene(false,true)
  function read(channels,from,to) {
    let l=0,r=0,peak=0
    for(let i=Math.floor(from*rate);i<Math.floor(to*rate);i++) {
      const a=channels[0][i],b=channels[1][i]
      l+=a*a; r+=b*b
      peak=Math.max(peak,Math.abs(a),Math.abs(b))
    }
    const db=v=>10*Math.log10(v+1e-18)
    return [db((l+r)/(2*(to-from)*rate)),db(peak*peak),db(r/Math.max(l,1e-18))]
  }
  const stats={dry:read(clean,.48,5.7), drop:read(clean,1.8,1.99), guard:read(clean,4.22,4.42),
    tear:read(clean,5.15,5.55),wet:read(wet,.48,5.7),mixed:read(mix,.48,5.7),end:read(clean,5.8,6)}
  if (capture) {
    const a=new Int16Array(seconds*rate*2)
    for(let i=0;i<seconds*rate;i++) for(let k=0;k<2;k++) {
      const fade=Math.min(1,(seconds*rate-i-1)/7200,i/4800)
      a[i*2+k]=Math.round(mix[k][i]*32767*fade)
    }
    const data=new Uint8Array(a.buffer)
    window.slice=at=>btoa(String.fromCharCode(...data.subarray(at,at+32768)))
  }
  return stats
}
"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--capture', action='store_true')
    args = parser.parse_args()
    errors = []
    with browser_page(errors=errors) as page:
        page.route('**/Tools/post_audio.html', lambda route: route.fulfill(
            content_type='text/html', body='<!doctype html><link rel="icon" href="data:,"><title>Post</title>'))
        page.goto('/Tools/post_audio.html')
        stats = page.evaluate(RENDER, args.capture)
        print('48 kHz stereo · RMS and peak in dBFS · right over left in dB')
        for name, values in stats.items():
            print(name, *(round(v, 2) for v in values))
            assert all(math.isfinite(v) for v in values)
            assert values[1] < -3, name
        assert stats['drop'][2] > 3 and stats['guard'][2] < -3
        assert stats['end'][1] < -150
        assert stats['mixed'][0] > stats['wet'][0]
        if args.capture:
            path = WORK/'Chronicle'/'Sound'/'letters-in-rain.wav'
            path.parent.mkdir(exist_ok=True, parents=True)
            with wave.open(str(path), 'wb') as stream:
                stream.setparams((2, 2, 48000, 0, 'NONE', 'NONE'))
                for i in range(0, 6*48000*4, 32768):
                    stream.writeframesraw(base64.b64decode(page.evaluate('at=>window.slice(at)', i)))
    if errors:
        raise RuntimeError(errors)


if __name__ == '__main__':
    main()
