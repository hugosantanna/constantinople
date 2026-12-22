"""Rebuild issue 2 in place. Use an independent folder for future issues."""
import os
os.environ['OPENBLAS_NUM_THREADS']='1'
os.environ['OMP_NUM_THREADS']='1'
from verify import *
def checkfiles():
 plates=sorted(root.glob('[0-9][0-9]-*.svg'))
 assert len(plates)==11
 for path in plates:
  nd=ET.parse(path).getroot()
  assert nd.attrib['viewBox']=='0 0 2400 1680'
  for p0,dims in [(path.with_suffix('.png'),(3000,2100)),(root/'proof'/path.with_suffix('.png').name,(1500,1050))]:
   with Image.open(p0)as f:assert f.size==dims;f.verify()
 h=json.loads(datafile('HarbourSetout.json').read_text(encoding='utf8'))
 assert len(h['buildings'])==14 and len(h['rigid_transforms'])==14
 ref={'HorseTurn.csv': 'ec01dc048ef8720af47f9ef17c1c1b617ee992f53bdc62b32d23c75a5bec2dfa', 'PackLane.csv': '34ab1c12760e9b74f3d72f8afe59c2f333b7ffe556cc8cab84e483a51a82221c', 'PackSetout.csv': '728eb86d21f0ea7d049a43a9ee37f64944516c25f4f0e9afbfc90526d3519014', 'StairLevels.csv': '6e29722d23cf84a715fe3bbf653fdde3e30e2d5ca83cc4562aac76d06dafb039'}
 for n,v in ref.items():assert fileref(datafile(n))==v,n
 hashes={p0.name:fileref(p0)for p0 in sorted(root.iterdir())if p0.suffix in('.svg','.png','.csv','.json','.py')and p0.name!='Verification.json'}
 jsonout('Verification.json',dict(issue=2,svg_png_pairs=len(plates),original_route_sha256=ref,output_sha256=hashes))
 print(len(plates),'editable plates and rendered pairs verified. Pack and turn tables byte-identical to issue 1.')
def run():
 from plans import one,two
 from market import three
 from elevations import elevations
 from levels import five
 from oblique import six
 from details import seven
 from register import eight
 from compare import nine
 from streetviews import ten
 from circulation import eleven
 for fn in (exports,one,two,three,elevations,five,six,seven,eight,nine,ten,eleven,checkfiles):fn()
if __name__=='__main__':run()
