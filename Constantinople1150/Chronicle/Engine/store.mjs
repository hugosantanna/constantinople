// Slots are local to this origin. Each write keeps the last readable record.
// Author experiments always have a separate namespace from the live script.
export const draftKey = 'chronicle.story.draft.v1'
export const preferencesKey = 'chronicle.preferences.v1'
export const slots = [0, 1, 2]

export function storage() {
  try { return globalThis.localStorage } catch { return null }
}

export function read(key) {
  try { return JSON.parse(storage()?.getItem(key) || 'null') } catch { return null }
}

export function write(key, record) {
  try {
    const medium = storage()
    if (!medium) return false
    medium.setItem(key, JSON.stringify(record))
    return true
  } catch { return false }
}

export class Archive {
  constructor(draft = false, medium = storage()) {
    this.prefix = draft ? 'chronicle.rehearsal.v1.' : 'chronicle.campaign.v1.'
    this.medium = medium
    this.latest = this.readLatest()
    this.current = null
    this.baseline = null
    this.conflict = false
  }

  readLatest() {
    try {
      const n = Number(this.medium?.getItem(this.prefix + 'latest'))
      return slots.includes(n) ? n : 0
    } catch { return 0 }
  }

  contents(slot, backup = false) {
    if (!slots.includes(slot)) throw Error('Unknown slot')
    try { return this.medium?.getItem(this.prefix + slot + (backup ? '.previous' : '')) || null }
    catch { return null }
  }

  list() {
    return slots.map(slot => {
      const raw = this.contents(slot)
      if (!raw) return { slot, empty: true }
      try {
        const data = JSON.parse(raw)
        if (data?.version !== 1 || !data.game || !data.story || !Number.isFinite(data.savedAt)) throw Error('Bad record')
        return { slot, level: data.game.level, build: data.game.build, time: data.time, savedAt: data.savedAt, ending: data.story.ending }
      } catch { return { slot, damaged: true } }
    })
  }

  open(slot) {
    this.current = slot
    this.conflict = false
    this.baseline = this.contents(slot)
    return this.baseline
  }

  put(raw, preserveBackup = false) {
    if (!this.medium || this.current === null || this.conflict) return false
    const key = this.prefix + this.current
    try {
      const last = this.medium.getItem(key)
      if (last !== this.baseline) {
        this.conflict = true
        return false
      }
      if (last && !preserveBackup) this.medium.setItem(key + '.previous', last)
      this.medium.setItem(key, raw)
      this.baseline = raw
      this.latest = this.current
      this.medium.setItem(this.prefix + 'latest', String(this.current))
      return true
    } catch { return false }
  }
}
