// The folded message and decoy share the same material. A quiet fold has
// sparse, high creases. A tear has a line of small pulls accelerating into
// one another. Generate each sound once at the output device's sample rate.
const shapes={
  fold:[.29,14,.28,.12], throw:[.188,7,.26,.14], drop:[.159,8,.21,.36],
  cuff:[.125,5,.16,.47], tear:[.352,38,.49,.22]
}

// A short brush of fibre against the palm. Use a separate friction band
// and a quiet low body as the fingers close. The twist goes faster in the
// middle of the stroke and slows down as the opposite hand takes over.
export function cordVoice(rate) {
  const length=.273, wave=new Float32Array(Math.ceil(length*rate))
  const cut=hz=>1-Math.exp(-2*Math.PI*hz/rate)
  const low=cut(570),high=cut(4820),base=cut(205)
  let seed=938271, dark=0, bright=0, body=0, twist=0
  for (let i=0;i<wave.length;i++) {
    const f=i/(wave.length-1)
    const t=f*length
    const draw=Math.sin(Math.PI*f)
    const pinch=Math.exp(-(((t-.029)/.021)**2))
    seed=(Math.imul(seed,1664525)+1013904223)>>>0
    const noise=seed/2147483648-1
    dark+=(noise-dark)*low
    bright+=(noise-bright)*high
    body+=(noise-body)*base
    twist+=2*Math.PI*(24+47*draw)/rate
    const fibres=(bright-dark)*(.68+.16*Math.sin(twist)+.14*Math.sin(2.19*twist))
    wave[i]=draw*(.24*fibres*draw+1.4*pinch*body)
  }
  return wave
}

export function paperVoice(name,rate) {
  const [length,crests,high,low]=shapes[name]
  const samples=new Float32Array(Math.ceil(rate*length))
  let seed=crests*1150, dark=0, bright=0, ridge=0, bump=0
  function random() {
    seed=(Math.imul(seed,1664525)+1013904223)>>>0
    return (seed/2147483648)-1
  }
  const smooth=1-Math.exp(-2*Math.PI*680/rate)
  const light=1-Math.exp(-2*Math.PI*5800/rate)
  const start=name==='drop' || name==='cuff' ? .045 : .22
  const hold=Math.exp(-1/(rate*(name==='tear'?.0038:.0085)))
  for (let i=0;i<samples.length;i++) {
    const f=i/(samples.length-1)
    const arc=Math.sin(Math.PI*.5*(f<start ? f/start : (1-f)/(1-start)))**2
    const t=length*f
    const r=random()
    dark+=(r-dark)*smooth
    bright+=(r-bright)*light
    if (f>=ridge) {
      ridge+=(1+random()*.48)*(name==='tear'?1.34-.83*f:1)/crests
      bump=.55+.42*random()
    } else bump*=hold
    const crackle=(bright-dark)*(high*bump+.027)
    const weight=low*dark
    const bed=name==='drop' ? .23*Math.sin(2*Math.PI*t*(215-100*t))*Math.exp(-58*t) : 0
    samples[i]=arc*(crackle+weight+bed)
  }
  return samples
}

export class PostSound {
  constructor(sound) {
    this.sound=sound
    this.samples=new Map()
    this.gait=new WeakMap()
    this.level=1.36
  }

  weather(rain) {
    // Preserve the dry balance under eaves. In the exposed street, add
    // presence only to the small sounds made by the courier's own hands.
    const amount=Math.max(0,Math.min(1,rain?.rain || 0))*(1-(rain?.shelter || 0))
    this.level=1.36+.79*amount
  }

  play(name,pan=0,amount=.8,pitch=1) {
    const {ctx,volume,master}=this.sound
    if (!ctx || !volume || document.hidden) return
    if (!this.samples.has(name)) {
      const samples=name==='cord' ? cordVoice(ctx.sampleRate) : paperVoice(name,ctx.sampleRate)
      const buffer=ctx.createBuffer(1,samples.length,ctx.sampleRate)
      buffer.copyToChannel(samples,0)
      this.samples.set(name,buffer)
    }
    const voice=ctx.createBufferSource(),direction=ctx.createStereoPanner(),gain=ctx.createGain()
    voice.buffer=this.samples.get(name)
    direction.pan.value=pan*.82
    gain.gain.value=amount*this.level
    voice.playbackRate.value=pitch
    voice.connect(gain).connect(direction).connect(master)
    voice.onended=()=>{voice.disconnect();gain.disconnect();direction.disconnect()}
    voice.start()
  }

  event({result,pan}) {
    if (result==='throw') this.play('throw',.36,.68)
    if (result==='bait' || result==='miss') this.play('drop',pan,.83)
    if (result==='read' || result==='pass') this.play('fold',.05,.86,result==='read'?1.11:.95)
    if (result==='reach') this.play('throw',pan,.65,.75)
    if (result==='broken') this.play('tear',pan)
    if (result==='blocked' || result==='turned') this.play('cuff',pan,.8,result==='turned'?1.16:.87)
    if (result==='signal') this.sound.play('OtherStep3',.28,pan,.83)
  }

  lift(beat) {
    const {time,cloth}=beat
    if (beat.walking || !cloth?.pulls) return
    const cursor=this.gait.get(beat) ?? {next:0,finished:false}
    this.gait.set(beat,cursor)
    // Read the actual animation times. A paused tab cannot schedule future
    // strokes. A dropped frame cannot queue a burst of old cues on resume.
    while (cursor.next<cloth.pulls.length && time>=cloth.pulls[cursor.next]) {
      const i=cursor.next++
      if (time-cloth.pulls[i]>.16) continue
      const pitch=[.92,1.03,1.08,.98,1.04,1,.96,.9][i] ?? 1
      this.play('cord',i%2 ? .075 : -.09,.24+.16*i/cloth.pulls.length,pitch)
    }
    if (!cursor.finished && time>=cloth.release) {
      cursor.finished=true
      if (time-cloth.release<=.16) this.play('fold',.04,.48,1.13)
    }
  }

  update(encounter,view) {
    if (encounter.pass?.gallery) this.lift(encounter.pass)
    for (const n of encounter.watchers) {
      const cursor=this.gait.get(n) ?? {foot:0,at:0}
      const interval=n.speed>2.55 ? 1.26 : n.speed>1.56 ? .8 : .67
      if (n.gait-cursor.at<interval) continue
      cursor.at=n.gait
      this.gait.set(n,cursor)
      if (n.gap>10.2 || n.speed<.1) continue
      const p=encounter.player
      const pan=Math.sin(Math.atan2(n.y-p.y,n.x-p.x)-view.a)
      const gain=(n.visible ? .40 : .13)*(1-n.gap/10.2)**1.35
      this.sound.play('OtherStep'+(cursor.foot++%4),gain,.8*pan,n.speed>2.55 ? 1.09 : .94)
    }
  }
}
