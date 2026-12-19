"""Repeat the speaker camera at arm's length with the same sky and key light."""
import argparse
from pathlib import Path
from urllib.parse import urlencode

from views import browser_page, WORK
from serve import MOUNTS

MARKS = {
    'anna': ('anna', 'oven'),
    'irene': ('irene', 'loom'),
    'leon': ('leon', 'staff'),
    'zoe': ('well', 'message'),
    'stranger': ('milion', 'proof'),
}

FRAME = """async ([name, site, node, seconds, range]) => {
    const {missing, errors} = await window.shot(site, { node, time:seconds })
    if (missing || errors) throw Error('District assets missing')
    const {stage:s, game, state} = window.blocking
    const actor = s.cast.actors[name], cam = s.camera
    const skin = new Set()
    actor.object.traverse(o => { if (o.material?.name.startsWith('Portrait')) skin.add(o.material) })
    if (!actor.object.visible || !skin.size) throw Error('Missing speaker')
    const eyes = actor.eyes.getWorldPosition(cam.position.clone())
    const dir = cam.position.clone().sub(eyes).normalize()
    if (range) {
        cam.position.copy(eyes).addScaledVector(dir, range)
        const target = eyes.clone()
        target.y -= range < .85 ? .016 : .105
        cam.lookAt(target)
        cam.fov = 26
        cam.updateProjectionMatrix()
        cam.updateMatrixWorld()
        s.finish.tune({focus:range-.012, aperture:1.65})
    }
    await Promise.all([s.district.warm(cam), s.crowd?.warm(game,cam)])
    s.crowd?.update(game, cam, 0, state.speaker)
    s.lighting.update(cam, 0)
    s.district.update(cam, 0)
    s.finish.render(s.scene, cam)
    const p = eyes.clone().project(cam)
    const rest = s.cast.library.loaded.get(name).scene.getObjectByName('eyes')
    return {pose: actor.current, height:actor.actor.height,
        eyes:p.toArray(), rest:rest.getWorldPosition(eyes).toArray(),
        maps:s.crowd?.charts?.value?.image?.width, draws:s.renderer.info.render.calls,
        skin:[...skin].map(m=>m.name)}
}"""


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--profile', choices=['light', 'high', 'study'], default='high')
    p.add_argument('--hour', choices=['dawn', 'day', 'dusk', 'night'], default='dawn')
    p.add_argument('--range', type=float, default=.68, help='0 keeps the live dialogue camera')
    p.add_argument('--time', type=float, default=1.18)
    p.add_argument('--width', type=int, default=760)
    p.add_argument('--height', type=int, default=760)
    p.add_argument('--label', default='cast')
    p.add_argument('--library', type=Path, help='Use a trial library below Work/Characters in this temporary server')
    p.add_argument('--original', action='store_true', help='Use the plain glTF material response')
    p.add_argument('names', nargs='*')
    args = p.parse_args()
    if args.library:
        root = args.library.resolve()
        if not root.is_relative_to((WORK / 'Characters').resolve()) or not (root / 'manifest.json').is_file():
            p.error('Choose a prepared character library')
        MOUNTS['assets/characters/'] = root
    if not args.label.replace('-', '').replace('_','').isalnum():
        p.error('Choose a simple folder label')
    out = WORK / 'Chronicle' / 'Portrait' / args.label
    out.mkdir(parents=True, exist_ok=True)
    failures = []
    with browser_page(args.width, args.height, errors=failures) as page:
        query = urlencode(dict(profile=args.profile, hour=args.hour, complexion='original' if args.original else 'detail'))
        page.goto('/Tools/blocking.html?' + query, wait_until='domcontentloaded')
        page.wait_for_function('window.initial !== undefined')
        for name in args.names or MARKS:
            stats = page.evaluate(FRAME, [name, *MARKS[name], args.time, args.range])
            assert all(-1 < n < 1 for n in stats['eyes']), stats
            print(name, stats, flush=True)
            page.screenshot(path=out / f'{name}.png')
    if failures:
        raise RuntimeError(f'{len(failures)} browser errors')


if __name__ == '__main__':
    main()
