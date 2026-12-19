"""Check motion and crowd streaming on the same WebGL path as the campaign."""
import argparse
from views import WORK, browser_page

SHOT = """async ({name, hour, seconds, first}) => {
  const {stage: s, game: c} = window.blocking
  const [route, stop] = name.split('.')
  const p = c.ground.stop(c.data.routes, route, stop)
  c.hour = hour
  c.view = { a: p.a, pitch: p.pitch, first }
  Object.assign(c.player, p)
  s.lighting.adapted = null
  s.lighting.setHour(hour)
  s.lighting.select = 0
  c.street.reset()
  c.street.advance(seconds, c)
  s.frame(c, 0)
  await Promise.all([s.crowd.warm(c, s.camera), s.district.warm(s.camera)])
  const wait = () => new Promise(resolve => requestAnimationFrame(resolve))
  for (let k=0; k<4; ++k) { s.paint(c,0); await wait() }
  await Promise.all([...s.crowd.jobs])
  s.paint(c,0)
  return { ...s.crowd.stats, active:c.street.people.filter(p => p.enabled).length,
           ready: s.district.stats.missing === 0, first: s.first,
           errors:[...s.crowd.errors], total:c.street.people.length }
}"""

MOTION = """async frames => {
  const {stage: s, game: c} = window.blocking
  const wait = () => new Promise(resolve => requestAnimationFrame(resolve))
  const times = []
  for (let i=0; i<frames+8; i++) {
    const t0 = performance.now()
    c.step(1/60)
    s.paint(c,1/60,{playing:true})
    await wait()
    if (i >= 8) times.push(performance.now() - t0)
  }
  times.sort((a,b) => a-b)
  return {frames, medianMs:times[Math.floor(.5*frames)], p95Ms:times[Math.floor(.95*frames)],
    elapsed:c.street.clock, errors:s.crowd.errors, missing:s.crowd.stats.missing}
}"""


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--profile', choices=['high', 'light', 'study'], default='high')
    parser.add_argument('--width', type=int, default=1280)
    parser.add_argument('--height', type=int, default=720)
    parser.add_argument('--frames', type=int, default=72)
    args = parser.parse_args()
    output = WORK / 'Chronicle' / 'Residents' / args.profile
    output.mkdir(parents=True, exist_ok=True)
    errors = []
    with browser_page(args.width, args.height, errors=errors) as page:
        page.goto('/Tools/blocking.html?profile=' + args.profile, wait_until='domcontentloaded')
        page.wait_for_function('window.initial !== undefined')
        for name, hour, seconds, first in [
            ('WalkFilm.Road', 'dawn', 0, False), ('Bread.Knead', 'day', 1.22, True),
            ('Bread.Peel', 'day', 3.82, True), ('Bread.Sale', 'day', 0, True),
            ('Bread.Sale', 'day', 5.7, True), ('Exchange.Stalls', 'day', 22, False),
            ('WalkFilm.Road', 'night', 24, False), ('Headway.Mile', 'dusk', 32, True)
        ]:
            report = page.evaluate(SHOT, dict(name=name, hour=hour, seconds=seconds, first=first))
            print(name, hour, seconds, report, flush=True)
            assert not report['errors'] and not report['missing'] and report['first'] == first
            assert report['visible'] > 0 and report['triangles'] > 0 and report['calls'] > 0
            assert (report['active'] < report['total']) == (hour == 'night')
            page.screenshot(path=output / f'{name}-{hour}-{seconds:g}.png')
            if name == 'WalkFilm.Road' and hour == 'dawn' and args.frames:
                stats = page.evaluate(MOTION, args.frames)
                print('Walk timing', stats, flush=True)
                assert not stats['errors']
                assert abs(stats['elapsed'] - (args.frames + 8) / 60) < .034
        if errors:
            raise RuntimeError(errors[0])


if __name__ == '__main__':
    main()
