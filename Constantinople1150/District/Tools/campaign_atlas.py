"""A north-up level design sheet and a longitudinal section of the vault."""
from pathlib import Path
import argparse
import json
import math
from xml.sax.saxutils import escape
import numpy as np
from campaign import SOURCE, DEST
from campaign_plan import path, read, north, shoreline
from campaign_mesh import load, EAST_EXIT
from campaign_lanes import PORT, DYES, CLOSE, TITLES, paths
from campaign_walk import ward_walk
from grove_site import X, Y
from campaign_garden import canopy, SPRING
from grove_crypt import floor, FLOOR, _START, _END, _TREAD, _LOWER, _COUNT
from shapely.geometry import box

COLOURS={PORT:'#f4b46d',DYES:'#75d1db',CLOSE:'#a1d197'}
SEA='#10232f'
INK='#efe9d6'


def section():
    # Intersect the actual walls, steps, vault and carving meshes with a
    # plane 11 cm off the centreline. Avoid coincident vertices on the seam.
    sections=[]
    for key in ('Entry','Flight','Vaults'):
        for finish in ('','Carving'):
            v,f=load(SOURCE/('GroveCrypt'+key+finish+'.regia'))
            a=v['pos'][f[:,:3]]
            a=a[(a[:,:,0].min(1)<.11)&(a[:,:,0].max(1)>.11)]
            b=np.roll(a,1,axis=1)
            crossing=(a[:,:,0]>.11)!=(b[:,:,0]>.11)
            p,q=a[crossing],b[crossing]
            t=(.11-p[:,0])/(q[:,0]-p[:,0])
            ends=(p[:,1:]+(q[:,1:]-p[:,1:])*t[:,None]).reshape(-1,4)
            line=''.join('M%.3f,%.3fL%.3f,%.3f'%tuple(pair) for pair in ends)
            sections.append(f'<path d="{line}" stroke="{("#bcd2c4" if not finish else "#e2af72")}" stroke-width=".06" fill="none"/>')
    trace=[(-3,0.),(_START,0.)]
    for start in (_START,_LOWER):
        for j in range(_COUNT):
            y=start+j*_TREAD
            trace.extend(((y,trace[-1][1]),(y,floor(y+.01))))
    trace.extend(((_END,FLOOR),(35.8,FLOOR)))
    line='M'+' '.join('%.3f,%.3f'%p for p in trace)
    back=f'<path d="{line}V-8H-3Z" fill="#233e43"/><path d="M9.74,0H38" stroke="#899c82" stroke-width=".13"/>'
    return back+''.join(sections)+f'<path d="{line}" fill="none" stroke="#f1b46a" stroke-width=".109"/>'


def atlas():
    from grove_houses import HOMES
    from campaign_area import RIM
    records=read('Campaign/Courts')
    scene=json.loads((DEST/'world.json').read_text('utf8'))
    keyholes={tuple(a[1:3]) for a in scene['actors'] if a[0].removeprefix('FH_').startswith(('QuarterHome','QuarterHill'))}
    houses=[a['footprint'] for a in read('Quarters')['lots'] if tuple(a['pose'][:2]) in keyholes]
    grove=read('Grove')
    trees=[(*north(x,y),2.41*size) for k,x,y,z,a,size,*_ in scene['actors'] if k.startswith(('GroveCypress','GroveOak','YardSetCypress','FigBark','OrchardBark'))]
    items=['<svg xmlns="http://www.w3.org/2000/svg" width="1690" height="1490" viewBox="0 0 1690 1490">',
           '<title>First Hill • The quay, the dyers and the crypt</title>',
           '<style>text{font-family:Segoe UI,Arial,sans-serif;fill:#f3ecd9;font-weight:500}.place{font-size:25px;font-weight:600;paint-order:stroke;stroke:#142733;stroke-width:7px;stroke-linejoin:round}.tag{font-size:20px;letter-spacing:2px;fill:#bbd0ce}.big{font-size:32px;font-weight:700}.caption{font-size:23px;fill:#d2dedb}</style>',
           f'<rect width="1690" height="1490" fill="{SEA}"/>',
           '<defs><clipPath id="panel"><path d="M0 110H1690V1164H0Z"/></clipPath></defs>',
           '<g clip-path="url(#panel)"><g transform="translate(-112 646) scale(2.63)">']
    put=items.append
    def shape(d,fill,stroke='none',w=.4,attrs=''):
        put(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" {attrs}/>')
    def draw(pts,colour,width):
        shape(path(pts,False),'none',colour,width,'stroke-linejoin="round" stroke-linecap="round"')
    shape(path(shoreline().exterior.coords),'#2b4347','#6c9693',.8)
    shape(path(RIM),'none','#58968f',1.13)
    shape(''.join(path(h) for h in houses),'#646e68')
    from shore_plan import shore, ROAD
    draw([(x,y) for x,y,z in ROAD],'#63716d',10)
    for a,b,c,d in [(-30.7,-16.,32.8,21.),(-30.7,21.,32.8,27.),(16.,25.,23.,47.),(-4.,25.,4.,58.)]:
        shape(path([shore(*xy) for xy in box(a,b,c,d).exterior.coords]),'#838372','#516561')
    draw([(389.12,-486.62),(432.69,-364.53),(439.48,-324.29),(445.78,-288.73),
          (500.94,-139.83),(508.71,-68.21),(478.,45.74),(418.8,289.41)],'#a6a58b',3.87)
    shape(path(canopy()),'#203b36')
    x,y=north(*SPRING)
    put(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="3.58" fill="#6cbbca" stroke="#f0cd9c" stroke-width=".65"/>')
    for x,y,r in trees:
        put(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="{r:.1f}" fill="#3d6046" stroke="#6b9061" stroke-width=".26"/>')
    for h in HOMES:
        verts=[(X+x,Y+y) for x,y in (h.local(u,v) for u,v in ((-4.5,0),(4.5,0),(4.5,-7.064),(-4.5,-7.064)))]
        shape(path(verts),'#d4d59c','#20363a',.5)
    for x,y,a in grove['graves']:
        shape(path(box(X+x-.59,Y+y-1.21,X+x+.59,Y+y+1.21).exterior.coords),'#b2b89f')
    for key,lanes in paths().items():
        colour=COLOURS[key]
        for w,line in lanes:
            draw(line,'#728077',w)
        for x,y,w,d in records['courts'][key]:
            shape(path(box(x-w*.5,y-d*.5,x+w*.5,y+d*.5).exterior.coords),'#84877b')
        for a in records['plots']:
            if a['ward']==key:
                shape(path(a['plan']),colour,'#1c3139',.5,
                      'fill-opacity=".91"' if a['street'] else 'fill-opacity=".48"')
    # The two approaches share the original jetty.
    direct=[(x,y) for n,x,y,z in read('GroveLoop')['path']]
    circuit=[(x,y) for n,x,y,z in ward_walk()]
    draw(direct,'#18313d',4.8)
    draw(direct,'#be9b73',2.48)
    draw(circuit,'#10232f',4.62)
    draw(circuit,'#f6eabd',2.08)
    shape(path(box(X-12.,Y+14.,X+12.,Y+36.).exterior.coords),'none','#d3cca7',.77,'stroke-dasharray="1.6 1.4"')
    shape(path(box(X-3.,Y,X+3.,Y+14.).exterior.coords),'#e7bd78','#564834',.56)
    for x in range(288,310,2):
        draw([(x,EAST_EXIT-1.77),(x,EAST_EXIT+1.77)],'#726047',.47)
    put('</g>')
    def label(x,y,tx,ty,name,end=False,key=None):
        a,b=north(x,y)
        u,v=-112+2.63*a,646+2.63*b
        c=COLOURS.get(key,INK)
        edge=tx+9 if end else tx-9
        L=f'M{u:.1f} {v:.1f}L{edge} {ty-8}'
        shape(L,'none','#152734',4.8)
        shape(L,'none',c,1.86)
        put(f'<circle cx="{u:.1f}" cy="{v:.1f}" r="6.2" fill="{c}" stroke="#10232f" stroke-width="2.3"/>')
        cls='place big' if key else 'place'
        orient='end' if end else 'start'
        put(f'<text x="{tx}" y="{ty}" text-anchor="{orient}" class="{cls}" style="fill:{c}">{escape(name)}</text>')
    label(461,-427,1603,304,'Pier',True)
    label(424.87,-398.9,1417,224,'Sea gate',True)
    label(100,-203.55,308,263,'Upper market',True)
    label(224,-309,760,189,'Main road',True)
    label(410,-263,1295,633,TITLES[PORT][0],key=PORT)
    label(337,EAST_EXIT,1020,858,TITLES[DYES][0],key=DYES)
    label(224,-23,298,1032,TITLES[CLOSE][0],True,key=CLOSE)
    label(224,-123,272,637,'Crypt entrance',True)
    label(224,-98,267,732,'Burial vaults',True)
    label(*SPRING,282,841,'Garden fountain',True)
    label(297,EAST_EXIT,881,606,'52 steps')
    label(347,-107,901,1064,'Drying yards')
    put('<text x="1463" y="826" font-size="23" class="tag" style="font-style:italic">BOSPORUS</text>')
    put('<path d="M82 287V211l-12 25m12-25 12 25" fill="none" stroke="#dfe8d4" stroke-width="3"/><text x="82" y="188" text-anchor="middle" font-size="23">N</text>')
    put('<path d="M1395 1099v12h131.5v-12" fill="none" stroke="#e7eadb" stroke-width="3"/><text x="1461" y="1082" font-size="23" text-anchor="middle">50 m</text></g>')
    put('<text x="52" y="69" font-size="43" style="font-weight:620">The streets above the crypt</text>')
    put('<path d="M955 55h55" stroke="#f6eabd" stroke-width="5"/><text x="1027" y="64" font-size="23">New circuit</text>')
    put('<path d="M1246 55h55" stroke="#be9b73" stroke-width="5"/><text x="1319" y="64" font-size="23">Original uphill route</text>')
    put('<path d="M0 110H1690M0 1164H1690" stroke="#5b7b7e" stroke-width="1.7"/>')
    put('<text class="tag" x="52" y="1226">SECTION  /  BURIAL GROVE</text>')
    put(f'<text x="52" y="1299" font-size="41" style="font-weight:600">{2*_COUNT} steps underground</text>')
    put('<text class="caption" x="53" y="1350">Two flights lead to the vaulted burial chambers.</text>')
    put('<text class="caption" x="53" y="1394">At dusk, 16 households lock their doors.</text>')
    put('<text class="tag" x="53" y="1456">FIRST HILL  /  FICTIONAL GAME DISTRICTS</text>')
    put('<g transform="translate(743 1317) scale(20 -20)">'+section()+'</g>')
    put('<text class="caption" x="1105" y="1275">Burial ground</text>')
    put('<path d="M1480 1317h32m-16 0v129.6m-16 0h32" stroke="#aad0c5" stroke-width="2" fill="none"/>')
    put(f'<text x="1523" y="1390" font-size="25">{abs(FLOOR):.2f} m</text>')
    return ''.join(items)+'</svg>'


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=DEST.parent)
    dest=parser.parse_args().output
    dest.mkdir(parents=True,exist_ok=True)
    (dest/'Mangana-Courts.svg').write_text(atlas(),'utf8')
