import { Vector3 } from 'three'
import { Campaign } from '../Engine/campaign.mjs'
import { ReviewTrack } from '../Engine/filter-track.mjs'
import { clamp } from '../Engine/ground.mjs'
import { hours } from '../Engine/lighting.mjs'
import { Stage } from '../Engine/stage.mjs'
import { readWeather } from '../Engine/weather.mjs'
import { language } from './filter-copy.mjs'
import { mountGrade } from './filter-panel.mjs'
import { applyGrade, gradeFor, looks } from './filter-state.mjs'

const query = new URLSearchParams(location.search)
const loading = document.querySelector('article')
const progress = loading.querySelector('progress')
const status = loading.querySelector('output')
const back = loading.querySelector('a')
const deg = Math.PI / 180
let lang = query.get('lang') === 'pt' ? 'pt' : 'en'

function localize(code) {
  lang = code
  document.documentElement.lang = code === 'pt' ? 'pt-BR' : 'en'
  const t = language(code)
  const start = code === 'pt' ? 'Carregando o bairro…' : 'Loading the district…'
  document.title = t.studio + ' · ' + t.year
  loading.querySelector('h1').textContent = t.studio
  status.textContent = start
  progress.setAttribute('aria-label', start)
  back.textContent = t.back
  back.href = '/?lang=' + code
}

const view = (id, en, pt) => ({ id, name: { en, pt } })
const views = [
  view('WalkFilm.Road', 'The Mese', 'A Mese'),
  view('walk', 'Walk · Street to oven', 'Passeio · Da rua ao forno'),
  view('WalkFilm.Light', 'Morning street', 'Rua pela manhã'),
  view('WalkFilm.Portico', 'Under the portico', 'Sob o pórtico'),
  view('Bread.Door', 'Bakery threshold', 'Porta da padaria'),
  view('Bread.Counter', 'Bread counter', 'Balcão de pães'),
  view('Bread.Inside', 'Inside the bakery', 'Dentro da padaria'),
  view('Bread.Fire', 'Oven mouth', 'Boca do forno'),
  view('Weavers.Yard', 'Weavers’ courtyard', 'Pátio dos tecelões'),
  view('Weavers.Loom', 'The loom', 'O tear'),
  view('Exchange.Stalls', 'Market stalls', 'Bancas do mercado'),
  view('WellHouse.Facade', 'House on the square', 'Casa na praça'),
  view('WellHouse.Window', 'Window light', 'Luz da janela'),
  view('Headway.Mile', 'The Milion', 'O Milion'),
  view('Zeuxippos.Work', 'Workshop', 'Oficina'),
  view('anna', 'Portrait · Anna', 'Retrato · Anna'),
  view('irene', 'Portrait · Irene', 'Retrato · Irene'),
  view('leon', 'Portrait · Leon', 'Retrato · Leão')
]

async function start() {
  localize(lang)
  const canvas = document.querySelector('canvas')
  const stage = new Stage(canvas, { profile: query.get('profile') })
  await stage.load(null, value => { progress.value = value })
  stage.lighting.setAtmosphere(query.get('atmosphere'))
  await stage.rain.set(readWeather(query))
  const { lighting, finish, district, cast, camera, renderer } = stage
  const campaign = new Campaign(stage.world)
  const setHour = hour => { campaign.hour = hour }
  const initialHour = query.get('hour')
  setHour(Object.hasOwn(hours, initialHour) ? initialHour : 'dawn')
  lighting.setHour(campaign.hour)
  const firstView = views.find(v => v.id === query.get('view')) || views[0]
  let speaker = null, lens = null, moved = false, track = null
  let yaw, pitch, fov

  function positionTrack(dt = 0) {
    const pose = track.advance(dt)
    Object.assign(campaign.player, pose)
    camera.position.set(pose.x, pose.z + 1.59, pose.y)
    stage.face(pose.a + yaw, clamp(pose.pitch + pitch, -86 * deg, 86 * deg), fov)
  }

  function pointCamera(id, resize = false) {
    const { focus, aperture } = finish.settings
    // A custom lens follows the viewer across camera cuts. Leave the ordinary
    // conversation lens in place only while using the portrait cameras.
    const custom = lens && (lens.focus !== focus || lens.aperture !== aperture)
    speaker = campaign.sites[id]
    track = id === 'walk' ? new ReviewTrack(stage.world) : null
    if (speaker) {
      if (!resize) campaign.travel(speaker)
      stage.conversation(campaign, speaker, camera.aspect < 1.15)
      const dir = camera.getWorldDirection(new Vector3())
      yaw = Math.atan2(dir.z, dir.x)
      pitch = Math.asin(dir.y)
      fov = camera.fov
    } else if (track) {
      yaw = pitch = 0
      fov = 67
      positionTrack()
      finish.tune({ focus: 1, aperture: 0 })
    } else {
      const [route, name] = id.split('.')
      const [x, y, z, tilt, angle] = stage.world.data.routes[route][name]
      Object.assign(campaign.player, { x, y, z })
      camera.position.set(x, z + 1.64, y)
      yaw = angle * deg
      pitch = tilt * deg
      fov = 61
      stage.face(yaw, pitch, fov)
      finish.tune({ focus: 1, aperture: 0 })
    }
    lens = { focus: finish.settings.focus, aperture: finish.settings.aperture }
    if (custom || resize) finish.tune({ focus, aperture })
    moved = false
  }

  async function onCamera(id) {
    finish.resetTemporal('camera')
    pointCamera(id)
    lighting.adapted = null
    status.textContent = language(lang).loading
    if (track) {
      // The street corner briefly exposes geometry between the named
      // stops. Include intermediate frusta before starting playback.
      const aspect = camera.aspect
      camera.aspect = Math.max(aspect, 16 / 9)
      camera.updateProjectionMatrix()
      try {
        const poses = new Set(track.stops.map(stop => stop.frame))
        for (let frame = track.end; frame > 0; frame -= 10) poses.add(frame)
        for (const frame of [...poses].sort((a, b) => b - a)) {
          track.seek(frame)
          positionTrack()
          await district.warm(camera)
        }
      } finally {
        camera.aspect = aspect
        camera.updateProjectionMatrix()
      }
      track.seek(0)
      positionTrack()
    }
    await district.warm(camera, n => { progress.value = .68 + .31 * n })
    for (let i = 0; i < 42; i++) cast.update(campaign, camera, 1 / 60, { speaker, first: true })
  }

  function onMove(dx, dy, zoom) {
    moved = true
    const radiansPerPixel = fov * deg / Math.max(1, canvas.clientHeight)
    yaw -= dx * radiansPerPixel
    pitch = clamp(pitch + dy * radiansPerPixel, -86 * deg, 86 * deg)
    fov = clamp(fov + zoom, 20, 85)
    if (track) positionTrack()
    else stage.face(yaw, pitch, fov)
  }

  let poll = 0
  function streamed() {
    poll = 0
    if (!panel.active || panel.busy || panel.playing) return
    if (district.dirty) panel.requestFrame(true)
    else if (district.pending) poll = setTimeout(streamed, 50)
  }

  function redraw(dt = 0, review) {
    renderer.info.reset()
    if (track) positionTrack(dt)
    cast.update(campaign, camera, dt, { speaker, first: true })
    stage.rain.update(camera, dt)
    stage.portraits.weather(cast.actors, stage.rain, campaign.player)
    district.update(camera, dt)
    finish.render(stage.scene, camera, review)
    // A paused camera pays for additional frames only when panning reveals
    // more geometry. Loading completes asynchronously at the district level.
    if (district.pending && !poll && !panel.playing) poll = setTimeout(streamed, 50)
  }

  await onCamera(firstView.id)
  const look = query.get('look')
  if (Object.hasOwn(looks, look)) {
    const preset = gradeFor(look, campaign.hour)
    preset.filters.layered = finish.settings.layered
    applyGrade(stage, preset, setHour)
  }
  const panel = mountGrade({
    stage, standalone: true, views, camera: firstView.id, onCamera, onMove, redraw,
    sampling: finish.temporalMode === 'motion' ? (query.get('compare') === '1' ? 'split-motion' : 'motion') : null,
    track: () => track,
    seek: frame => {
      finish.resetTemporal('seek')
      track.seek(frame)
      positionTrack()
      lighting.adapted = null
    },
    getLanguage: () => lang, onLanguage: localize, getHour: () => campaign.hour, setHour,
    onResize: () => {
      if (!moved && speaker) pointCamera(speaker.id, true)
    },
    onFocus: opened => {
      if (!opened) location.assign(back.href)
    }
  })
  const group = query.get('group')
  panel.open(group)
  if (finish.temporalMode === 'motion' && (!group || group === 'lens')) panel.switchGroup('lens')
  progress.value = 1
  loading.hidden = true
  if (query.get('inspect') === '1') window.gradeReview = { panel, stage, campaign }
}

start().catch(error => {
  progress.hidden = true
  status.textContent = lang === 'pt'
    ? 'Não foi possível abrir a cena. Verifique o WebGL 2 e execute Develop.cmd PrepareRPG.'
    : 'Could not open this scene. Check WebGL 2 and run Develop.cmd PrepareRPG.'
  console.error(error)
})
