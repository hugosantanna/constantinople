"""Verify a checkout locally. Uses only the Python standard library."""
import hashlib
import json
import re
import struct
import sys
from pathlib import Path

root=Path(__file__).resolve().parent
district=root/'District'
art=district/'Art'
errors=[]
def check(ok,message):
    if not ok:
        errors.append(str(message))
def read(path):
    return json.loads(path.read_text('utf-8-sig'))
def verify(path,expected):
    check(path.is_file() and hashlib.sha256(path.read_bytes()).hexdigest()==expected,path)
def check_sources():
    manifest=root/'SourceFiles.json'
    entries=read(manifest)
    total=0
    for item in entries:
        rel=item['file']
        src=root/rel
        if not src.is_file() or src.stat().st_size!=item['size']:
            check(False,rel+' missing or wrong size. Run git lfs pull at the repository root.')
            continue
        result=hashlib.sha256()
        with src.open('rb') as stream:
            for block in iter(lambda:stream.read(1024*1024),b''):
                result.update(block)
        check(result.hexdigest()==item['sha256'],rel+' checksum mismatch')
        total+=item['size']
    print(f'{len(entries)} input files checked, {total/1048576:.1f} MiB.')
    body=art/'PublicDomain'/'Body'
    for entry in read(body/'source.json')['files']:
        verify(body/Path(entry['name']).name,entry['sha256'])
    for name,data in read(body/'Portraits.json').items():
        verify(art/'Textures'/(name+'_C.png'),data['derived'])
    for name,data in read(art/'Inlays'/'sources.json').items():
        verify(art/'Inlays'/name/'source.jpg',data['sha256'])
    for font in (art/'Reference'/'Fonts').glob('*/Source.txt'):
        for code,name in re.findall(r'^([0-9a-f]{64})  (.+)$',font.read_text('utf8'),re.M):
            verify(font.parent/name.strip(),code)
    for folder in ('District/Tools','City/Source','Library','Furnishings/Lighting/Source','SouthAisleBay/Source','NaveArcade/Source','AisleVaults/Source','NarthexVaults/Source','Furnishings/Props/Source'):
        for script in (root/folder).glob('*.py'):
            compile(script.read_text('utf-8-sig'),str(script),'exec')

def check_scene():
    folder=art/'Scene'
    scene=read(folder/'world.json')
    materials=scene['materials']
    for key,record in scene['meshes'].items():
        item=folder/(key+'.regia')
        check(item.is_file(),item)
        for finish in record['materials']:
            check(not materials[finish].get('person'),key+' uses a skeletal-only material '+finish)
    for name,mat in materials.items():
        for field in ('colorMap','normalMap','armMap','mosaic','growth'):
            if field in mat:
                check((art/'Textures'/(mat[field]+'.png')).is_file(),name+' '+mat[field])
        if mat.get('patina'):
            check((art/'Textures'/'MossFace_N.png').is_file(),name+' moss relief')
        for field,stem in mat.get('marine',{}).items():
            check((art/'Textures'/(stem+'.png')).is_file(),name+' '+field)
    for row in scene['actors']:
        check(row[0] in scene['meshes'],row[0])
    people=scene['people']
    for entry in people:
        check((folder/(entry['key']+'.person')).is_file(),entry['key'])
    check({'Kneader','OvenHand','BreadBuyer','BreadSeller','Wayfarer'} <= {r['key'] for r in people},'Missing a bakery role')
    with (folder/scene['motions']).open('rb') as inp:
        token,count,first=struct.unpack('<iii',inp.read(12))
        check(token==115078 and count==len(people) and 0<first<count,'Resident clip count')
        households=[p['household'] for p in scene['parcels'] if p.get('household')]
        members=sum(len(q['members']) for q in households)
        check(members==count-first and sum(h['profile']=='SouthLane' for h in households)==15,
              'Roster and street plan disagree')
        for number,entry in enumerate(people):
            bones,stride=struct.unpack('<if',inp.read(8))
            check(bones==entry['bones'] and stride>0,entry['key']+' skeleton')
            for i in range(5 if number>=first else 6 if entry['key']=='Wayfarer' else 3):
                keys,seconds=struct.unpack('<if',inp.read(8))
                check(2<=keys<=1024 and 0<seconds<120,entry['key']+' clip')
                inp.seek(28*keys*bones,1)
        check(inp.tell()==(folder/scene['motions']).stat().st_size,'Motion stream length')
    with (folder/'Visits.regiapath').open('rb') as inp:
        token,count=struct.unpack('<2i',inp.read(8))
        check(token in (115080,115081) and count==scene['population'],'Visit header')
    shop=scene['wares']
    check(len(shop['types'])==29 and len(shop['places'])>0,'Empty inventory')
    check(len({p['id'] for p in shop['places']})==len(shop['places']),'Repeated object id')
    for key,item in shop['types'].items():
        check(scene['meshes'][item['mesh']].get('convex'),key+' missing collision')
    for cue in ['ClayBreak','WaterEntry','Discovery']+sorted({'Tap_'+item['sound'] for item in shop['types'].values()}):
        check((art/'Sound'/(cue+'.wav')).is_file(),cue+' missing sound')
    for surface in ('Road','StepStone','WoodStep','Nave'):
        for variant in range(8):
            name=f'{surface}{variant}.wav'
            check((art/'Sound'/name).is_file(),name)
    signs=sum(row.startswith('{') for row in (art.parent/'Source'/'Regia'/'GuideSites.inl').read_text('utf8').splitlines())
    check(signs>=20 and sum(a[-1]=='Interpretation' for a in scene['actors'])==signs,'Guide stand count')
    check(sum(a[0].startswith('StoaSupport') for a in scene['actors'])==32,'Exposed portico supports')
    check(sum(a[-1]=='ShadeCloth' for a in scene['actors'])==12,'Awning count')
    check(sum(a[-1]=='LiveHearth' for a in scene['actors'])==1,'Oven flame')
    # The seller and the quay clerk each have a detachable head section.
    # It must share its own costume's material, even when the rest of the
    # street uses the newer expression atlas.
    relief={k:q for k,q in scene['materials'].items() if q.get('relief')}
    heads={k:q for k,q in relief.items() if k.startswith('PortraitHead_')}
    expected={f'Portrait{i}_Near' for i in (0,2,4,6)}|{'Portrait0_Merchant_Near'}
    slots={p['key']:set(p['materials']) for p in scene['people']}
    street={f'Portrait{i}_Street_Near' for i in range(8)}
    separate={'BreadSeller':'Portrait0_Merchant_Near'}
    if any(k.endswith('_Street_Near') for rows in slots.values() for k in rows):
        expected|=street
        separate['Clerk']='Portrait0_Street_Near'
        check(street<=set().union(*slots.values()),'Street portrait coverage')
    check(relief.keys()-heads.keys()==expected,'Face charts')
    check(set(heads)=={'PortraitHead_'+k for k in separate.values()},'Separate portrait head slots')
    for actor,key in separate.items():
        head='PortraitHead_'+key
        check({key,head}<=slots.get(actor,set()) and key in relief and heads.get(head)==relief[key],
              actor+' separate head material')
    if any(q.get('streetRelief') for q in materials.values()):
        check(all(relief.get(k,{}).get('streetRelief')=='StreetExpression01' for k in street),
              'Street expression atlas bindings')
        check(all(k.endswith('_Street_Near') for k,q in materials.items() if q.get('streetRelief')),
              'Street expression atlas on a dedicated task')
        for suffix in ('M','N'):
            check((art/'Textures'/('StreetExpression01_'+suffix+'.png')).is_file(),'Street expression '+suffix)
    for surface in ('Visage_N','Visage_M','Expression_N','Expression_M','MeseDrainage03','Fine_Marble_N','Fine_Grain_N','Fine_Mask','Mottling'):
        check((art/'Textures'/(surface+'.png')).is_file(),surface)
    for page in ('Actions','KeysEN','KeysPT','SourcesEN','SourcesPT','GalataEN','GalataPT','PlanEN','PlanPT','Neighbourhood','AreaShade','ReadEN','ReadPT','PlaceEN','PlacePT'):
        check((art/'Guide'/(page+'.png')).is_file(),page)
    for key in ('Bread','BreadWalk','BreadTrade','Shoulder','BakeryFilm','Landmarks','Circuit','LightDesk','LightSweep','Plaques','PlaqueText','Minimap','MarketLight','StoneLight','Lantern','Sightline','Portrayal','WalkFilm','Witnesses','Smalt','AvatarRun','Flight','PorticoVault','CloakLight','RelicStudy','RenewalFlight','PorchFlight','PorchChecks','PierVaults','HallVaults','LimeFlight','CrownFlight','WellWalk','WellLane','WalkHouses','LaneWatch','Virgin','StudyLens'):
        path=district/'Saved'/'DistrictReview'/(key+'.json')
        check(path.is_file() and read(path)['stops'],key)
    plan=district/'Saved'/'DistrictReview'
    renewal=read(plan/'RenewalFlight.json')['stops']
    check(len(renewal)==29 and all(x[7] for x in renewal),'Architectural views')
    check(sum(a[0]=='DoubleArmRelic' for a in scene['actors'])==1,'Exaltation relic')
    check(len([a for a in scene['actors'] if a[0].startswith('SquarePost')])==8,'Revetted pier count')
    flight=read(plan/'Flight.json')['stops']
    check(len(flight)==4 and flight[1][1:6]==flight[3][1:6] and flight[1][9]==flight[3][9] and flight[2][8], 'Flight pair')
    take=read(plan/'WalkFilm.json')['stops']
    check(take[0][7] and not any(q[7] or q[8]!=take[0][8] for q in take[1:]),'Cut in walk')
    for route in ('Plaques','PlaqueText'):
        check(len(read(plan/(route+'.json'))['stops'])==signs,route+' count')
    print(len(scene['meshes']),'models,',len(scene['actors']),'placements,',scene['population'],'residents.')
if __name__=='__main__':
    check_sources()
    if '--scene' in sys.argv:
        check_scene()
    if errors:
        print(*errors[:22],sep='\n')
        raise SystemExit(f'{len(errors)} checks failed')
    print('Verified.')
