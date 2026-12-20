"""Find baked Regia placements without importing the generators or launching Unreal.

    python -B -X utf8 scene_lookup.py --mesh TimberPier
    python -B -X utf8 scene_lookup.py --actor "Jar x 2" --instance 0
    python -B -X utf8 scene_lookup.py --tag ChainPairs --limit 3 --json
    python -B -X utf8 scene_lookup.py --near-m 481 -412 -32 --radius-m 2
    python -B -X utf8 scene_lookup.py --near-cm -17301 15356 --radius-m 4

Names match exactly, ignoring case. Combine selectors to narrow a query.
Rows and instance ordinals are zero-based and specific to the indicated bake.
Exit 0 for matches, 1 for none or unresolved selection, 2 for invalid input.
"""

import argparse
import ast
from collections import Counter
from hashlib import sha256
import heapq
import json
import math
from pathlib import Path
import re
import sys

TOOLS = Path(__file__).resolve().parent
WORLD = TOOLS.parent / 'Art/Scene/world.json'
AXES = 'Metres from the dome axis at floor level. +X towards the apse, +Y south aisle, +Z up.'
SCOPE = ('Baked architecture, point lights, arrival, market homes and the resident ensemble. '
         'Excludes live movement, helper actors and editor-only changes.')
CLASSES = dict(single='StaticMeshActor', instance='RegiaRow', point_light='PointLight',
               player_start='PlayerStart', ware_home='RegiaProps', ensemble='Passers')


def arguments(argv):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                                     allow_abbrev=False, epilog=AXES + '\n' + SCOPE)
    parser.add_argument('--world', type=Path, default=WORLD, help='world.json (default District/Art/Scene/world.json)')
    parser.add_argument('--mesh', help='mesh key or /Game/Architecture asset path')
    parser.add_argument('--actor', help='Outliner label, e.g. "KastellionPair x 72"')
    parser.add_argument('--tag', help='installed actor tag, e.g. ChurchGlass or StraitWater')
    parser.add_argument('--row', type=int, help='zero-based index in world.actors')
    parser.add_argument('--instance', type=int, help='zero-based ordinal inside each matching RegiaRow')
    parser.add_argument('--selection', metavar='FILE', help='selection JSON with actors[] (use - for stdin)')
    near = parser.add_mutually_exclusive_group()
    near.add_argument('--near-m', type=float, nargs='+', metavar='M', help='district X Y [Z] in metres')
    near.add_argument('--near-cm', type=float, nargs='+', metavar='CM', help='Unreal X Y [Z] in centimetres')
    parser.add_argument('--radius-m', type=float, help='search radius in metres (default 5)')
    parser.add_argument('--limit', type=int, default=8, help='1 to 50 results (default 8)')
    parser.add_argument('--json', action='store_true')
    args = parser.parse_args(argv)
    point = args.near_m or args.near_cm
    if point and (len(point) not in (2, 3) or not all(map(math.isfinite, point))):
        parser.error('give two or three finite coordinates, X Y [Z]')
    if args.radius_m is not None and (not point or not math.isfinite(args.radius_m) or args.radius_m < 0):
        parser.error('--radius-m requires a point and a finite, nonnegative radius')
    if not 1 <= args.limit <= 50:
        parser.error('--limit must be in 1..50')
    if any(i is not None and i < 0 for i in (args.row, args.instance)):
        parser.error('indices start at zero')
    if any(v is not None and not v.strip() for v in (args.mesh, args.actor, args.tag)):
        parser.error('names cannot be empty')
    if not (args.mesh or args.actor or args.selection or args.tag or point or args.row is not None):
        parser.error('give --actor, --mesh, --tag, --row, --selection or a point')
    if args.instance is not None and not (args.actor or args.mesh or args.row is not None):
        parser.error('qualify --instance with --mesh, --actor or --row')
    return args


def mesh_key(value):
    name = value.strip().rstrip("'").rsplit('/', 1)[-1]
    return name.split('.', 1)[0].casefold()


def label(value):
    return re.sub(r'\s+[x×]\s+(\d+)$', r' × \1', value.strip().casefold())


def selection(path, warnings):
    """Unreal object names are not Outliner labels. Never infer a row from a suffix."""
    data = json.load(sys.stdin) if path == '-' else json.loads(Path(path).read_bytes())
    if not isinstance(data, dict) or not isinstance(data.get('actors'), list):
        raise ValueError('expected editor JSON with an actors array')
    if data.get('project', 'Regia') != 'Regia':
        raise ValueError('selection belongs to a different project')
    names, meshes = set(), set()
    unresolved = 0
    for actor in data['actors']:
        if isinstance(actor, dict) and actor.get('label'):
            names.add(label(actor['label']))
        elif isinstance(actor, dict) and actor.get('mesh'):
            meshes.add(mesh_key(actor['mesh']))
        else:
            unresolved += 1
    if unresolved:
        warnings.append(f'{unresolved} editor path(s) lack a stable label or mesh. '
                        'Use --actor with the Outliner label or --mesh with the asset path. '
                        'RegiaRow_N and StaticMeshActor_N suffixes are not row indices.')
    if not data['actors']:
        warnings.append('No actors selected.')
    return names, meshes


def placements(scene):
    """Mirror install.py. An instanced actor groups only unstyled static rows of equal draw distance."""
    meshes, actors = scene['meshes'], scene['actors']
    if not isinstance(meshes, dict) or not isinstance(actors, list):
        raise ValueError('expected meshes as an object and actors as an array')
    counts, first, seen = Counter(), {}, Counter()
    for i, row in enumerate(actors):
        if (not isinstance(row, list) or len(row) != 11 or row[0] not in meshes
                or not isinstance(row[9], bool) or not isinstance(row[10], str)
                or not all(map(math.isfinite, row[1:9]))):
            raise ValueError(f'bad mesh key or placement layout at actors[{i}]')
        if row[9] and not row[10]:
            key = row[0], row[8]
            counts[key] += 1
            first.setdefault(key, i)
    glass = {name for name, spec in meshes.items()
             if any(m.startswith('Panel_') for m in spec['materials'])}
    for i, row in enumerate(actors):
        name, x, y, z, yaw, sx, sy, sz, limit, static, style = row
        key = name, limit
        item = dict(source=f'actors[{i}]', row=i, mesh=name, position_m=[x, y, z],
                    yaw_deg=yaw, scale=[sx, sy, sz], tags=['Regia'], cull_m=limit)
        if static and not style and counts[key] > 1:
            item.update(kind='instance', actor=f'{name} × {counts[key]}', group_first_row=first[key],
                        instance=seen[key], instances=counts[key])
            seen[key] += 1
            if name == 'KastellionPair':
                item['tags'].append('ChainPairs')
        else:
            item.update(kind='single', actor=name, movable=not static)
            if name == 'Propontis':
                style = 'StraitWater'
            if name in glass:
                item['tags'].append('ChurchGlass')
            if style:
                item['tags'].append(style)
            if style in ('Wick', 'DoorWick', 'HouseGlow') and limit:
                item['cull_m'] = max(112, limit)
        yield item
    for i, (x, y, z, tag, lumens, radius, kelvin) in enumerate(scene.get('lights', [])):
        yield dict(kind='point_light', source=f'lights[{i}]', actor=tag, tags=['Regia', tag],
                   position_m=[x, y, z], lumens=lumens, attenuation_input_cm=radius, kelvin=kelvin)
    if 'start' in scene:
        x, y, z = scene['start']
        yield dict(kind='player_start', source='start', actor='Arrival', tags=['Regia'],
                   position_m=[x, y, z + .94], yaw_deg=scene['aim'][1])
    book = scene.get('wares', {})
    for i, place in enumerate(book.get('places', [])):
        yield dict(kind='ware_home', source=f'wares.places[{i}]', actor='Market wares', tags=['Regia'],
                   mesh=book['types'][place['kind']]['mesh'], ware=place['id'], position_m=place['at'],
                   yaw_deg=place['yaw'], scale=[1, 1, 1])
    if scene.get('people'):
        yield dict(kind='ensemble', source='people', actor='Inhabitants', tags=['Regia'],
                   models=len(scene['people']), population=scene['population'])


def distance(point, item, box):
    """Distance to the transformed local bounds, including yaw and negative scale."""
    if len(item['position_m']) != 3:
        raise ValueError('expected three placement coordinates')
    delta = [q - o for q, o in zip(point, item['position_m'])]
    if box is None:
        return math.hypot(*delta), 0.
    if len(box) != 2 or any(len(v) != 3 for v in box):
        raise ValueError(f"bad bbox for {item['mesh']}")
    angle = math.radians(item['yaw_deg'])
    c, s = math.cos(angle), math.sin(angle)
    x, y = delta[:2]
    delta[:2] = c*x + s*y, -s*x + c*y
    gaps, centres = [], []
    for value, factor, a, b in zip(delta, item['scale'], *box):
        low, high = sorted((factor*a, factor*b))
        gaps.append(max(low-value, value-high, 0.))
        centres.append(value - (low+high)*.5)
    return math.hypot(*gaps), math.hypot(*centres)


def bounds_centre(item, box):
    """Some buildings are baked far from their pivot at (0, 0, 0)."""
    x, y, z = item['position_m']
    a, b, h = ((lo + hi) * scale / 2 for lo, hi, scale in zip(*box, item['scale']))
    yaw = math.radians(item['yaw_deg'])
    c, s = math.cos(yaw), math.sin(yaw)
    return [round(n, 5) for n in (x + c*a - s*b, y + s*a + c*b, z + h)]


def recipe_hints(names, tools):
    """Find literal references in the tool checkout. Never execute a recipe."""
    hits = {name: [] for name in names}
    if not names:
        return hits

    bases = {key[:-9]: key for key in names if key.endswith('Collision')}
    paired = ('exposed_pair', 'point_pair', 'yardframe')

    def walk(node, function=''):
        if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            function = (function + '.' + node.name).lstrip('.')
        if isinstance(node, ast.Call) and node.args:
            key = node.args[0]
            if isinstance(key, ast.Constant) and isinstance(key.value, str):
                call = getattr(node.func, 'id', None) or getattr(node.func, 'attr', '')
                if key.value in hits and call in ('Piece', 'Exposed', 'place', 'instance', *paired):
                    rank = 2 if call in ('place', 'instance') else 0
                    hits[key.value].append((rank, file.name, node.lineno, function, call))
                if key.value in bases and call in paired:
                    # The paired builders in tidewear, marble and lanes create name + 'Collision'.
                    hits[bases[key.value]].append((0, file.name, node.lineno, function, call + ' proxy'))
        if isinstance(node, ast.List):
            # Stock columns and pottery are driven by tables of keyed tuples.
            for entry in node.elts:
                if isinstance(entry, ast.Tuple) and entry.elts:
                    key = entry.elts[0]
                    if isinstance(key, ast.Constant) and key.value in hits:
                        hits[key.value].append((1, file.name, key.lineno, function, 'table key'))
        if isinstance(node, ast.Constant) and node.value in hits:
            hits[node.value].append((3, file.name, node.lineno, function, 'literal'))
        for child in ast.iter_child_nodes(node):
            walk(child, function)

    needles = names | bases.keys()
    for file in sorted(tools.glob('*.py')):
        if file.stem.endswith(('check', '_test')) or file.stem in ('scene_lookup', 'masters', 'install'):
            continue
        source = file.read_text('utf-8-sig')
        if not any(name in source for name in needles):
            continue
        try:
            tree = ast.parse(source, filename=file.name)
        except SyntaxError:
            continue
        walk(tree)
    for name, refs in hits.items():
        sites = []
        for rank, filename, line, func, call in sorted(refs):
            if len(sites) == 4 or (rank == 3 and sites):
                break
            sites.append(dict(file='Tools/' + filename, line=line, function=func, reference=call))
        hits[name] = sites
    return hits


def lookup(scene, args, tools=TOOLS):
    warnings = []
    selected = selection(args.selection, warnings) if args.selection else None
    actor = label(args.actor) if args.actor else None
    if actor and ('persistentlevel.' in actor or re.fullmatch(r'(regiarow|staticmeshactor)_\d+', actor)):
        warnings.append('Internal object path. Use the Outliner label. Numeric suffixes are not placement indices.')
    mesh = mesh_key(args.mesh) if args.mesh else None
    tag = args.tag.casefold() if args.tag else None
    point = args.near_m or ([n/100 for n in args.near_cm] if args.near_cm else None)
    radius = args.radius_m if args.radius_m is not None else 5.
    matches = 0
    parents = set()

    def candidates():
        nonlocal matches
        for item in placements(scene):
            name = item.get('mesh', '')
            if mesh is not None and name.casefold() != mesh:
                continue
            if actor is not None and label(item['actor']) != actor:
                continue
            if tag is not None and all(t.casefold() != tag for t in item['tags']):
                continue
            if selected and label(item['actor']) not in selected[0] and name.casefold() not in selected[1]:
                continue
            if args.row is not None and item.get('row') != args.row:
                continue
            if args.instance is not None and item.get('instance') != args.instance:
                continue
            gap = offset = 0.
            if point:
                if 'position_m' not in item:
                    continue
                box = scene['meshes'][name].get('bbox') if name else None
                gap, offset = distance(point, item, box)
                if gap > radius:
                    continue
                item.update(distance_m=round(gap, 5), distance_to='bounds' if box else 'origin')
            matches += 1
            parents.add(item.get('group_first_row', 'wares' if item['kind'] == 'ware_home' else item['source']))
            yield (gap, offset), item

    pairs = heapq.nsmallest(args.limit, candidates(), key=lambda p: p[0])
    results = [item for _, item in pairs]
    for item in results:
        item['actor_class'] = CLASSES[item['kind']]
        if 'mesh' in item:
            box = scene['meshes'][item['mesh']].get('bbox')
            if box:
                item['bounds_centre_m'] = bounds_centre(item, box)
    if not matches and mesh and not (point or selected or actor or tag or args.row is not None or args.instance is not None):
        for name in scene['meshes']:
            if name.casefold() == mesh:
                matches += 1
                results.append(dict(kind='catalogue', source=f'meshes.{name}', mesh=name))
                warnings.append('Mesh exists without a baked placement. It may be used by a runtime system.')
                break
    if len(parents) > 1:
        warnings.append(f'Ambiguous across {len(parents)} generated actors. Narrow with --tag, a point or --row.')
    elif matches > 1:
        warnings.append('Several placements belong to one actor. Use the source row or instance ordinal.')
    if point:
        warnings.append('Distances use transformed bounds or point origins, not surfaces, visibility or walking routes.')
    if not matches:
        warnings.append('No baked matches.')
    names = {r['mesh'] for r in results if 'mesh' in r}
    hints = recipe_hints(names, tools)
    details = {}
    for name in sorted(names):
        spec = scene['meshes'][name]
        detail = {k: spec[k] for k in ('triangles', 'collision', 'proxy', 'nanite', 'cast', 'df', 'hash') if k in spec}
        detail.update(asset='/Game/Architecture/' + name, payload='Art/Scene/' + name + '.regia',
                      local_bounds_m=spec.get('bbox'), materials=spec['materials'][:16],
                      material_count=len(spec['materials']), references=hints[name])
        details[name] = detail
    answer = dict(schema=1, scope=SCOPE, coordinates=AXES, matched=matches, generated_actors=len(parents),
                  truncated=matches > len(results), warnings=warnings, results=results, meshes=details)
    if names:
        answer['provenance'] = ('References are literal source leads from this Tools checkout, not proof of origin. '
                                'Generated names may have no literal match. See stonework.py, world.py and install.py.')
    if point:
        answer.update(point_m=point, radius_m=radius)
    return answer


def describe(report):
    print(f"Bake {report['world_sha256'][:12]} | {report['generated_actors']} generated actors | "
          f"showing {len(report['results'])} of {report['matched']} matches")
    if 'point_m' in report:
        print(f"Near {report['point_m']} m within {report['radius_m']:g} m")
    for warning in report['warnings']:
        print('! ' + warning)
    for row in report['results']:
        line = f"{row['source']} | {row['kind']} | {row.get('actor', '')}"
        if 'instance' in row:
            line += f" | index {row['instance']} of {row['instances']} (RegiaRow starts at row {row['group_first_row']})"
        if 'ware' in row:
            line += f" | {row['ware']} ({row['mesh']})"
        if 'position_m' in row:
            xyz = ', '.join(f'{v:.3f}' for v in row['position_m'])
            line += f" | pivot ({xyz}) m"
            if 'bounds_centre_m' in row and math.dist(row['position_m'], row['bounds_centre_m']) > 2:
                centre = ', '.join(f'{v:.3f}' for v in row['bounds_centre_m'])
                line += f" | bounds centre ({centre}) m"
        if 'distance_m' in row:
            line += f" | {row['distance_m']:.3f} m to {row['distance_to']}"
        if 'cull_m' in row:
            line += f" | cull {row['cull_m']:g} m" if row['cull_m'] else ' | no cull limit'
        if 'tags' in row:
            line += ' | ' + ', '.join(row['tags'])
        print(line)
    for name, spec in report['meshes'].items():
        refs = [f"{r['file']}:{r['line']} {r['function']} ({r['reference']})" for r in spec['references']]
        role = 'proxy' if spec.get('proxy') else 'art'
        print(f"{name} | {spec['asset']} | {role} | {spec['material_count']} materials")
        print('  Source leads  ' + (' | '.join(refs) if refs else 'no literal match in Tools'))


def main(argv=None):
    args = arguments(argv)
    try:
        data = args.world.read_bytes()
        report = lookup(json.loads(data), args)
        report['world_sha256'] = sha256(data).hexdigest()
        if args.json:
            print(json.dumps(report, allow_nan=False))
        else:
            describe(report)
    except (OSError, ValueError, KeyError, IndexError, TypeError, AttributeError, OverflowError) as error:
        message = f'Check the bake or selection input. {error}'
        if isinstance(error, FileNotFoundError) and error.filename == str(args.world):
            message = 'No bake found. Pass --world with the path to an existing Art/Scene/world.json.'
        if args.json:
            print(json.dumps({'error': message}))
        else:
            print(message, file=sys.stderr)
        return 2
    return 0 if report['matched'] else 1


if __name__ == '__main__':
    sys.exit(main())
