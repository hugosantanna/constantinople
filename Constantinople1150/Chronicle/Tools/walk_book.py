"""Build a self-contained walk comparison in Work with two numeric Regia recordings."""
import argparse
import base64
import gzip
from html import escape
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FONTS = ROOT / 'Constantinople1150/District/Art/Reference/Fonts'
COLUMNS = set(('seconds sim_ms frame_ms game_ms render_ms rhi_ms gpu_ms draws prims used_mib budget_mib '
               'streamed_mib nonstreamed_mib pool_mib resident_mib wanting pending_psos x y z yaw leg '
               'night walking arm_cm side_cm body focus view_pitch').split())


def encode(value):
    return base64.b64encode(value).decode('ascii')


def pack(path):
    if path.stat().st_size >= 48 * 1024 * 1024:
        raise ValueError('Expected a Regia recording under 48 MiB')
    text = path.read_text('utf-8-sig').strip()
    header, _, numbers = text.partition('\n')
    fields = set(header.split(','))
    if not {'seconds','leg','frame_ms','x','y','z'} <= fields <= COLUMNS:
        raise ValueError('Expected the headers of a Regia frames.csv')
    if not re.fullmatch('[0-9.,eE+\\-\\n]+', numbers):
        raise ValueError('Only numeric samples can be embedded')
    return encode(gzip.compress(text.encode('ascii'), compresslevel=5, mtime=0))


def source(name):
    return (HERE / name).read_text('utf8')


def book(first, second):
    # Embed the same editor. Preserve font credits and keep paths, labels
    # and diagnostics from the machine out of a portable report.
    doc = source('walk.html')
    css = source('walk.css')
    licenses = []
    for family in ('SourceSans3','CormorantGaramond'):
        name = f'{family}/{family}[wght].ttf'
        css = css.replace('/assets/fonts/'+name,'data:font/ttf;base64,'+encode((FONTS/name).read_bytes()))
        licenses.append(escape((FONTS/family/'OFL.txt').read_text('utf-8-sig')))
    seal = encode((HERE.parent/'Interface/seal.svg').read_bytes())
    doc = doc.replace('/Interface/seal.svg','data:image/svg+xml;base64,'+seal)
    doc = doc.replace('<a href="/" data-t="play"></a>', '')
    doc = doc.replace('<link rel="stylesheet" href="walk.css">','<style>'+css+'</style>')
    code = []
    for name in ('walk-data.mjs','walk-trace.mjs','walk-desk.mjs'):
        text = re.sub(r"^import .* from './walk-(?:data|trace).mjs'$", '',source(name),flags=re.M)
        code.append(re.sub('^export ', '',text,flags=re.M))
    code.append("""
async function recording(data) {
  const bytes=Uint8Array.from(atob(data),c=>c.charCodeAt(0))
  return new Response(new Blob([bytes]).stream().pipeThrough(new DecompressionStream('gzip'))).blob()
}
await load(await Promise.all([...document.querySelectorAll('script[type="application/gzip"]')]
  .map(node=>recording(node.textContent))))
""")
    data = ''.join('<script type="application/gzip">'+pack(csv)+'</script>' for csv in (first,second))
    script = data+'<script type="module">'+'\n'.join(code)+'</script>'
    doc = doc.replace('<script type="module" src="walk-desk.mjs"></script>',script)
    return doc.replace('</body>','<aside hidden>'+'\n'.join(licenses)+'</aside></body>')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('first',type=Path)
    parser.add_argument('second',type=Path)
    parser.add_argument('--label',default='TwoWalks')
    args = parser.parse_args()
    if not re.fullmatch('[A-Za-z0-9_-]{1,48}',args.label):
        parser.error('Use a short label with letters, digits, hyphens or underscores')
    folder = ROOT / 'Work/Chronicle/Walk'
    folder.mkdir(parents=True,exist_ok=True)
    path = folder / (args.label+'.html')
    path.write_text(book(args.first,args.second),encoding='utf8')
    print(path)


if __name__=='__main__':
    main()
