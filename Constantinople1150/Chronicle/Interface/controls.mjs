import { clamp } from '../Engine/ground.mjs'

const editable = node => ['INPUT', 'SELECT', 'TEXTAREA'].includes(node?.tagName) || node?.isContentEditable

export class Controls {
  constructor(app, canvas) {
    this.app = app
    this.canvas = canvas
    this.keys = new Set()
    this.joy = {}
    this.pointer = null
    this.padPrior = []
    window.addEventListener('keydown', e => this.key(e))
    window.addEventListener('keyup', e => {
      this.keys.delete(e.code)
      if (e.code === 'KeyX') app.guard(false)
    })
    window.addEventListener('blur', () => {
      this.clear()
      if (app.screen === 'play' && !app.modal()) app.open('pause')
    })
    document.addEventListener('visibilitychange', () => {
      if (document.hidden) {
        this.clear()
        app.persist()
        app.sound.set(0)
        if (app.screen === 'play' && !app.modal()) app.open('pause')
      } else app.updateAudio()
    })
    window.addEventListener('pagehide', () => app.persist())
    canvas.oncontextmenu = event => event.preventDefault()
    canvas.onpointerdown = e => {
      if (app.screen !== 'play' || this.pointer || app.modal()) return
      canvas.focus({ preventScroll: true })
      canvas.setPointerCapture(e.pointerId)
      const guard = e.button === 2 && (app.c.fighting || ['rush','courier','lesson'].includes(app.c.encounter?.type))
      this.pointer = { id: e.pointerId, x: e.clientX, y: e.clientY, moved: 0, guard, button: e.button }
      if (guard) app.guard(true)
    }
    canvas.onpointermove = e => {
      if (e.pointerId !== this.pointer?.id || app.screen !== 'play') return
      const dx = e.clientX - this.pointer.x, dy = e.clientY - this.pointer.y
      this.pointer.moved += Math.hypot(dx, dy)
      this.pointer.x = e.clientX
      this.pointer.y = e.clientY
      if (!this.pointer.guard) this.look(dx * .0035, -dy * .0035)
    }
    canvas.onpointerup = e => {
      const start = this.pointer
      if (e.pointerId !== start?.id) return
      if (start.guard) app.guard(false)
      if (start.moved < 8 && app.screen === 'play' && e.button === 0) {
        if (app.c.fighting) app.command({ type: 'attack' })
        else if (app.c.lesson) app.c.lesson.hit(e.shiftKey?'heavy':'light')
        else if (['chase','courier'].includes(app.c.encounter?.type) || app.c.nearby()) app.interact()
      }
      this.pointer = null
    }
    canvas.onlostpointercapture = e => {
      if (this.pointer?.id === e.pointerId) {
        if (this.pointer.guard) app.guard(false)
        this.pointer = null
      }
    }
    canvas.onwheel = e => {
      if (app.screen !== 'play' || app.c.fighting || !app.stage) return
      const options = app.stage.options
      if (app.c.view.first && e.deltaY > 0) {
        options.distance = 1.55
        app.view()
      } else if (!app.c.view.first) {
        options.distance = clamp(options.distance + Math.sign(e.deltaY) * .32, 1, 5.2)
        if (options.distance < 1.2) app.view()
      }
    }
  }

  clear() {
    this.keys.clear()
    this.pointer = null
    this.joy = {}
    this.assist = false
    this.app.guard(false)
  }

  look(dx, dy) {
    const { c, prefs } = this.app
    if (!c || c.encounter?.type==='rush' || c.lesson) return
    if (!c.fighting) c.view.a = (c.view.a + dx * prefs.sensitivity) % (2 * Math.PI)
    c.view.pitch = clamp(c.view.pitch + dy * prefs.sensitivity * (prefs.invert ? -1 : 1), -1.05, 1.13)
  }

  key(e) {
    const a = this.app
    if (e.altKey || e.metaKey || e.ctrlKey || a.modal() || a.screen === 'loading' || e.isComposing) return
    const code = e.code
    if (code === 'Escape') {
      e.preventDefault()
      if (!e.repeat) a.back()
      return
    }
    // The workshop's return shortcut must still work just after editing a
    // slider or choosing a preset. Keep text entry and dialog keys native.
    if (editable(e.target) && !(code === 'F3' && a.screen === 'dev')) return
    const playing = a.screen === 'play'
    if (playing) this.keys.add(code)
    if (code === 'F3' || code === 'F6' || (playing && ['Space', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'ArrowUp'].includes(code))) e.preventDefault()
    if (e.repeat) return
    const digit = Number(e.key)
    if (digit && digit < 10 && !playing) {
      const target = a.ui.querySelector('[data-reply="' + digit + '"]')
      if (target) target.click()
      return
    }
    if (code === 'KeyP') return a.language()
    if (!a.c || !a.stage || a.screen === 'result' || a.screen === 'ending') return
    if (code==='F4' && a.practice && playing) { e.preventDefault(); return a.fieldDesk?.(a) }
    if (code === 'F3' && ['play', 'dev'].includes(a.screen)) return playing ? a.open('dev') : a.play()
    if (code === 'KeyG' && a.screen === 'dev' && a.devTab === 'camera') {
      const inspect = a.ui.querySelector('[data-action="probe"]')
      inspect?.focus({ preventScroll:true })
      inspect?.click()
      return
    }
    if (code === 'F6' && playing) { a.hiddenHud = !a.hiddenHud; return }
    if (code === 'KeyR' && (playing || a.screen === 'journal')) return a.study()
    const screen = { KeyI: 'pack', KeyK: 'character', KeyM: 'map', KeyJ: 'journal', KeyH: 'help' }[code]
    if (screen && a.screen === screen) { a.play(); return }
    if (screen && (playing || ['pack', 'map', 'journal', 'character', 'lessons'].includes(a.screen))) {
      if (!a.c.fighting && (!a.c.encounter || a.c.knock?.active && ['journal','map'].includes(screen))) a.open(screen)
      else if (screen === 'help') a.open('help')
      return
    }
    if (!playing) return
    if (code === 'KeyV') return a.view()
    if (a.c.encounter) {
      if (a.c.lesson) {
        if (code==='KeyZ' || code==='KeyC') a.c.lesson.hit(code==='KeyC'?'heavy':'light')
        if (code==='KeyW' || code==='KeyS') a.c.lesson.move(code==='KeyW'?1:-1)
        if (code==='KeyL') a.cycleHour()
      }
      if (code==='KeyX') a.guard(true)
      if (code==='KeyE') a.interact()
      if (code==='KeyQ') a.c.encounter.check?.()
      return
    }
    if (a.c.fighting) {
      switch (code) {
        case 'KeyZ': a.command({ type: 'attack' }); break
        case 'KeyC': a.command({ type: 'heavy' }); break
        case 'KeyX': a.guard(true); break
        case 'Space': a.command({ type: 'dodge' }); break
      }
      return
    }
    switch (code) {
      case 'KeyE': a.interact(); break
      case 'KeyF': a.follow(); break
      case 'KeyQ': a.drawWeapon(); break
      case 'KeyL': a.cycleHour(); break
    }
  }

  poll(dt) {
    const pressed = code => this.keys.has(code) ? 1 : 0
    const app = this.app
    let right = pressed('KeyD') - pressed('KeyA') + (this.joy.right || 0)
    let ahead = pressed('KeyW') - pressed('KeyS') + (this.joy.ahead || 0)
    let sprint = !!(pressed('ShiftLeft') || pressed('ShiftRight') || this.joy.sprint)
    let help = Boolean(this.assist || pressed('KeyF'))
    let dx = pressed('ArrowRight') - pressed('ArrowLeft')
    let dy = pressed('ArrowUp') - pressed('ArrowDown')
    const pad = navigator.getGamepads?.()?.[0]
    if (pad?.connected && pad.mapping === 'standard') {
      const axis = n => Math.abs(pad.axes[n]) > .16 ? pad.axes[n] : 0
      const down = n => pad.buttons[n]?.pressed
      const start = n => down(n) && !this.padPrior[n]
      right += axis(0)
      ahead -= axis(1)
      dx += axis(2)
      dy -= axis(3)
      sprint ||= !!down(10)
      if (start(9)) app.open('pause')
      else if (app.c.knock?.active && start(8)) app.open('map')
      else if (app.c.knock?.active && start(12)) app.open('journal')
      else if (start(3)) app.view()
      else if (app.c.encounter) {
        if (app.c.lesson && (start(7) || start(5))) app.c.lesson.hit(start(5)?'heavy':'light')
        if (start(0)) app.interact()
        if (start(1)) app.c.encounter.check?.()
        if (down(6) !== this.padPrior[6]) app.guard(!!down(6))
        help ||= !!down(2)
      } else if (app.c.fighting) {
        if (start(7)) app.command({ type: 'attack' })
        if (start(5)) app.command({ type: 'heavy' })
        if (start(1)) app.command({ type: 'dodge' })
        if (down(6) !== this.padPrior[6]) app.guard(!!down(6))
      } else {
        if (start(0)) app.interact()
        if (start(2)) app.follow()
      }
      this.padPrior = pad.buttons.map(b => b.pressed)
    }
    if (dx || dy) this.look(dx * 2.25 * dt, dy * 1.62 * dt)
    return { right, ahead, sprint, help }
  }
}
