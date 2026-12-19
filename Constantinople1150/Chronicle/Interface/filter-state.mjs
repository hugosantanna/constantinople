import { filterDefaults, filterLimits } from '../Engine/finish.mjs'
import { hours, lightingDefaults, lightingLimits } from '../Engine/lighting.mjs'
import { period, waterKeys, weatherNames, weatherProfile } from '../Engine/weather.mjs'

const t = (en, pt) => ({ en, pt })
export const sunLimits = {
  azimuth: { name: t('Direction (°)', 'Direção (°)'), min: -180, max: 180, step: 1 },
  altitude: { name: t('Elevation (°)', 'Elevação (°)'), min: 5, max: 80, step: .5 }
}
export const banks = { sun: sunLimits, lighting: lightingLimits, filters: filterLimits }
export const groups = {
  sun: ['azimuth', 'altitude', 'exposure', 'adaptation', 'sunlight', 'ambient', 'softness', 'counter'],
  air: ['bounce', 'lamps', 'window', 'flame', 'fog', 'cloud', 'wind', 'dust'],
  lens: ['focus', 'aperture', 'layered', 'bloom', 'threshold', 'vignette', 'grain'],
  color: ['temperature', 'contrast', 'saturation', 'contact', 'radius', 'antialias', 'sharpness']
}

export const looks = {
  default: { title: t('District defaults', 'Padrão do bairro') },
  marble: {
    title: t('Morning marble', 'Mármore ao amanhecer'), hour: 'dawn',
    sun: { azimuth: -19, altitude: 19 },
    lighting: { sunlight: .98, ambient: 1.08, fog: 1.11, softness: 1.14 },
    filters: { temperature: .13, contrast: 1.02, saturation: .96, bloom: .12 }
  },
  weave: {
    title: t('Loom in the shade', 'Tear à sombra'), hour: 'day',
    lighting: { sunlight: .9, ambient: 1.11, bounce: 1.16, fog: .85, exposure: 1.04, wind: .63 },
    filters: { sharpness: .51, antialias: .75, contact: .88, saturation: 1.05, threshold: 1.15 }
  },
  raking: {
    title: t('Raking light', 'Luz rasante'), hour: 'dusk',
    sun: { azimuth: 154, altitude: 12 },
    lighting: { sunlight: 1.12, ambient: .95, fog: .87, exposure: 1.08, softness: .78 },
    filters: { temperature: .09, sharpness: .39, contrast: 1.03, radius: .31, contact: 1.22 }
  },
  hearth: {
    title: t('After the last batch', 'Depois da última fornada'), hour: 'night',
    lighting: { lamps: 1.12, flame: 1.19, ambient: 1.18, exposure: 1.11, dust: 1.24 },
    filters: { threshold: .68, bloom: .145, temperature: .13, contrast: .96, saturation: .95 }
  },
  portrait: {
    title: t('By the doorway', 'À soleira'),
    lighting: { ambient: 1.09, bounce: 1.05, softness: 1.22 },
    filters: { aperture: 3.4, focus: 1.39, contact: .75, sharpness: .2, temperature: .05, vignette: .22 }
  },
  clean: {
    title: t('Base image', 'Imagem base'),
    filters: { bloom: 0, contact: 0, antialias: 0, sharpness: 0, vignette: 0, grain: 0 }
  }
}

export const schema = 'chronicle.light.v4'
export function gradeFor(name, currentHour) {
  if (!Object.hasOwn(looks, name)) throw new RangeError('Unknown lighting study')
  const preset = looks[name]
  const hour = preset.hour || currentHour
  if (!Object.hasOwn(hours, hour)) throw new RangeError('Unknown hour')
  const { azimuth, altitude } = hours[hour]
  return {
    schema, hour, sun: { azimuth, altitude, ...preset.sun },
    lighting: { ...lightingDefaults, ...preset.lighting },
    filters: { ...filterDefaults, ...preset.filters },
    weather: weatherProfile('clear')
  }
}

export function readGrade(stage) {
  const l = stage.lighting
  const azimuth = ((l.azimuth + 180) % 360 + 360) % 360 - 180
  return {
    schema, hour: l.hour, sun: { azimuth, altitude: l.altitude },
    lighting: { ...l.options }, filters: { ...stage.finish.settings },
    weather: { ...(stage.rain?.requested ?? weatherProfile('clear')) }
  }
}

const matches = (value, keys) => value && typeof value === 'object' && !Array.isArray(value) &&
  keys.length === Object.keys(value).length && keys.every(k => Object.hasOwn(value, k))

// Validate the entire file before applying any field. A failed import keeps
// the current edit, pinned reference, undo history and game clock intact.
export function parseGrade(input) {
  if (typeof input === 'string' && input.length > 16384) throw new RangeError('Study too large')
  const data = typeof input === 'string' ? JSON.parse(input) : input
  const legacy = data?.schema === 'chronicle.light.v1'
  const previous = legacy || data?.schema === 'chronicle.light.v2'
  const noCounters = previous || data?.schema === 'chronicle.light.v3'
  if (!matches(data, ['schema', 'hour', ...Object.keys(banks), ...(legacy ? [] : ['weather'])]) ||
      !(noCounters || data.schema === schema) || typeof data.hour !== 'string' || !Object.hasOwn(hours, data.hour)) {
    throw new RangeError('Invalid lighting study')
  }
  const result = gradeFor('default', data.hour)
  if (!legacy) {
    const w = data.weather
    if (!matches(w, ['name', 'phase', ...waterKeys]) || !weatherNames.includes(w.name) ||
        !Number.isFinite(w.phase) || w.phase < 0 || w.phase > period ||
        waterKeys.some(k => !Number.isFinite(w[k]) || w[k] < 0 || w[k] > 1)) {
      throw new RangeError('Invalid weather')
    }
    result.weather = weatherProfile(w.name,w)
  }
  for (const [bank, rules] of Object.entries(banks)) {
    let values = data[bank]
    if (noCounters && bank === 'lighting' && matches(values, Object.keys(rules).filter(k => k !== 'counter'))) {
      values = { ...values, counter: 0 }
    }
    // Earlier studies used the original single-layer blur. Preserve it
    // when replaying them, regardless of the current scene URL.
    if (previous && bank === 'filters' && matches(values, Object.keys(rules).filter(k => k !== 'layered'))) {
      values = { ...values, layered: 0 }
    }
    if (!matches(values, Object.keys(rules))) throw new RangeError(bank)
    for (const [key, { min, max }] of Object.entries(rules)) {
      const value = values[key]
      if (!Number.isFinite(value) || value < min || value > max) throw new RangeError(key)
      if (key === 'layered' && !Number.isInteger(value)) throw new RangeError(key)
      result[bank][key] = value
    }
  }
  return result
}

// Keep the synchronous light pass separate. A comparison borrows the
// already loaded survey and a temporary clock for just its reference draw.
export function applyGrade(stage, config, setHour) {
  const { hour, lighting, sun, filters } = config
  const target = stage.lighting
  if (target.hour !== hour || target.transition) {
    setHour?.(hour)
    target.setHour(hour)
  }
  target.setSun(sun.azimuth, sun.altitude)
  target.tune(lighting)
  target.adapted = null
  stage.finish.tune(filters)
}
