import { rainMix, rainNode } from './rain-voice.mjs'

// One registration per game AudioContext. Never make a context here or
// change master gain, suspend the game, or take ownership of its effects.
const installations = new WeakMap()
function install(context) {
  if (!installations.has(context)) {
    const url = new URL('./rain-voice.mjs', import.meta.url)
    installations.set(context, context.audioWorklet.addModule(url))
  }
  return installations.get(context)
}

const controls = ['rain', 'drop', 'wetness', 'shelter', 'eave', 'wind', 'pan']
function changed(a, b) {
  if (!a || a.duck !== b.duck || a.surface !== b.surface) return true
  for (const key of controls) if (Math.abs(a[key] - b[key]) > .003) return true
  return false
}

export class RainSound {
  constructor(context, master, { seed = 1150, page = globalThis.document } = {}) {
    this.context = context
    this.master = master
    this.seed = seed
    this.page = page
    this.node = this.weather = this.last = this.error = null
    this.nodes = new Set()
    this.loading = this.released = false
    this.enabled = true
    this.visibility = () => { if (this.page.hidden) this.silence() }
    page?.addEventListener('visibilitychange', this.visibility)
  }

  setEnabled(enabled) {
    this.enabled = !!enabled
    if (!this.enabled) this.silence()
  }

  update(weather, { paused = false } = {}) {
    if (this.released || this.error || !this.enabled || this.page?.hidden) return
    const next = rainMix(weather, paused)
    this.weather = next
    if (!next) {
      if (this.node) {
        // Let the last 60 ms fade naturally on a change of weather. A mute
        // or hidden tab always disconnects retired nodes immediately too.
        this.node.port.postMessage('fade')
        this.node = this.last = null
      }
      return
    }
    if (this.node) {
      if (changed(this.last, next)) {
        this.last = next
        this.node.port.postMessage(next)
      }
      return
    }
    if (this.loading) return
    this.ready = this.start()
  }

  async start() {
    this.loading = true
    try {
      if (!this.context.audioWorklet || !globalThis.AudioWorkletNode)
        throw Error('Weather audio requires an AudioWorklet on the local Chronicle server.')
      await install(this.context)
      if (!this.weather || this.released || !this.enabled || this.page?.hidden || this.context.state === 'closed') return
      const node = new AudioWorkletNode(this.context, rainNode, {
        numberOfInputs: 0, numberOfOutputs: 1, outputChannelCount: [2],
        processorOptions: { seed: this.seed++, initial: this.weather }
      })
      this.node = node
      this.nodes.add(node)
      this.last = this.weather
      node.port.onmessage = e => { if (e.data === 'ended') this.remove(node) }
      node.onprocessorerror = () => {
        this.error = Error('Rain synthesis stopped.')
        this.silence()
      }
      node.connect(this.master)
    } catch (error) {
      // Leave voices, footsteps, combat and the existing soundscape running.
      this.error = error
      this.silence()
    } finally {
      this.loading = false
    }
  }

  remove(node) {
    if (!this.nodes.delete(node)) return
    if (this.node === node) this.node = this.last = null
    node.disconnect()
    node.onprocessorerror = node.port.onmessage = null
    node.port.close()
  }

  silence() {
    this.weather = null
    for (const node of this.nodes) {
      node.port.postMessage('stop')
      this.remove(node)
    }
  }

  release() {
    this.released = true
    this.page?.removeEventListener('visibilitychange', this.visibility)
    this.silence()
  }
}
