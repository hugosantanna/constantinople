// The moving object is a fresh instance of coin_bowl. Keep the rest transforms
// outside userData so cloning, saving a take or resetting a rehearsal has no
// dependency on the frame at which the previous clip ended.
const mounts = new WeakMap()
const flights = [
  {duration: .173, dx: -.006, dz: .009, roll: -.36, pitch: .46},
  {duration: .214, dx: -.014, dz: -.008, roll: .47, pitch: -.31}
]

function restore(entry) {
  entry.coin.position.copy(entry.position)
  entry.coin.quaternion.copy(entry.rotation)
}

// Time in seconds from Leon's first contact. The arc is relative to the
// animated dish, not the street. A smaller second hop finishes the rattle.
// Returns the number airborne. No velocity state or timestep is required.
export function toss(bowl, clip, t) {
  if (!bowl) return 0
  let entries = mounts.get(bowl)
  if (entries) for (const entry of entries.values()) restore(entry)
  if (!Array.isArray(clip?.toss) || !Number.isFinite(t) || !Number.isFinite(clip.release)) return 0
  const elapsed = t - clip.release
  if (elapsed <= 0) return 0
  if (!entries) {
    entries = new Map()
    mounts.set(bowl, entries)
  }
  let airborne = 0
  for (let i = 0; i < flights.length; i++) {
    const name = clip.toss[i]
    if (!name) continue
    const flight = flights[i]
    const landed = elapsed >= flight.duration
    const duration = flight.duration * (landed ? .23 : 1)
    const seconds = elapsed - (landed ? flight.duration : 0)
    if (seconds <= 0 || seconds >= duration) continue
    let entry = entries.get(name)
    if (!entry) {
      const coin = bowl.getObjectByName(name)
      if (!coin) continue
      entry = {coin, position: coin.position.clone(), rotation: coin.quaternion.clone()}
      entries.set(name, entry)
    }
    const height = 4.905 * seconds * (duration - seconds)
    const u = seconds / duration
    const lift = 4 * u * (1 - u) * (landed ? -.12 : 1)
    const {coin} = entry
    coin.position.x += flight.dx * lift
    coin.position.y += height
    coin.position.z += flight.dz * lift
    coin.rotateZ(flight.roll * lift).rotateX(flight.pitch * lift)
    airborne++
  }
  return airborne
}
