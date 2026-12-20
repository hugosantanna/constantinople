"""Audit a native Unreal TestCampaign from Yard.ps1.

Run "python campaign_board.py GROUP --route map" after a normal rehearsal.
Use "--opening well" for a TestCampaign recorded with -MeetAtWell.
Add "--output DIRECTORY" for the annotated JPEG sheets and timing ledger.
By default, also accept older survey takes and identify them explicitly.
"""
import argparse
from hashlib import sha256
from io import BytesIO
import json
import math
from pathlib import Path
import re
import wave

from PIL import Image, ImageDraw
import numpy as np
import yard_reel as reel
from yard_hunt_film import ARTIST, arguments
from yard_chapter_film import cues, timeline, TITLES
from yard_reel_audio import RATE, SPF

SHOT='TestCampaign'
PORT=300
VERDICT=1680
START=1800
COUNT=5400
FPS=30
CHECKS=[
    (-120,'start with an empty passenger record'),
    (300,'passenger and worn gear reached the street'),
    (328,'accepted the Blue Knot in the journal'),
    (446,'heard the first witness'),
    (1030,'paid once for the loaf, ate it and received the receipt'),
    (1073,'chose the warden drill in the training menu without changing build'),
    (1090,'started a fresh drill with the normal countdown'),
    (1580,'earned the drill result with five live parries'),
    (1592,'left the drill with the same equipment'),
    (1677,'returned to the witness before any verdict'),
    (1706,'confirmed a verdict and placed its street sign'),
    (1816,'equipped the awarded seal from inventory'),
    (1824,'street gear retained the seal'),
    (1857,"valley entered with the passenger's fitted seal"),
    (5398,'chapter returned control with the verdict and outfit intact')]
SURVEY=[(328,'well'),(446,'bakery'),(1592,'well')]
# World frames, end exclusive. Map keys name locations in the district guide.
LEGS=[(328,440,'m 0'),(446,1020,'m 3'),(1592,1670,'m 0')]
MAP_CHECKS=sorted(CHECKS+[
    (start+delta,text) for start,_,_ in LEGS
    for delta,text in [(2,'opened the district map'),(4,'landed at the selected district stop')]])
WELL_OPENING='followed the marker without opening the journal'
SELECTED='the tracked stop is selected on opening the map'
GUIDANCE=[
    (301,'the well is visible before any journal input'),
    (330,SELECTED),
    (393,'a greeting alone did not advance the case'),
    (405,'personal question and language change preserved the stage'),
    (448,SELECTED),
    (558,'seller waits for a purchase decision'),
    (570,'asking about price cannot spend a coin'),
    (1594,SELECTED),
    (1650,'return marker on the witness'),
    (1660,'evidence leaves both verdicts open')]
SAMPLE=re.compile(
    r'travel frame=(\d+) (m [03]|well|door|counter|greet|order) '
    r'xy=(-?\d+\.\d),(-?\d+\.\d) yaw=(-?\d+\.\d) speed=(\d+\.\d) reach=([01])')
JOURNAL=[(0,'live evidence from the district'),(15,'consider bakery verdict'),
         (22,'bakery unlocks upper valley'),(34,'main campaign tracked'),
         (40,'optional page is separate'),(54,'approach the church with residents'),
         (64,'daylight street'),(402,'valley closes at dusk and the dead emerge'),
         (3598,'finish all eight chapter beats'),(3598,'recover all three names'),
         (3598,'chapter exit or held epilogue')]


def launch(raw,group):
    flags=arguments(raw)
    def one(key):
        options=[arg for arg in flags if arg.partition('=')[0]==key]
        if len(options)!=1:raise ValueError('Expected one '+key)
        return options[0]
    for tag in ('-yardfilm=testcampaign','-yardgroup='+group.lower(),'-yardframes=5400',
                '-usefixedtimestep','-fps=30','-nosound'):
        if one(tag.partition('=')[0])!=tag:raise ValueError('Expected '+tag)
    if any(arg.partition('=')[0] in ('-nullrhi','-yardview','-yardclean','-reviewmix') for arg in flags):
        raise ValueError('Use the normal HUD and render the separate stems')
    width,height,step=(int(one(key).partition('=')[2]) for key in ('-resx','-resy','-yardstep'))
    if not 1<=step<=3600 or not 640<=width<=7680 or not 360<=height<=4320:
        raise ValueError('Capture size or interval outside the Yard.ps1 range')
    if flags.count('-yardpt')>1 or ('-pt' in flags and '-yardpt' not in flags):
        raise ValueError('Ambiguous language flags')
    meet=[f for f in flags if f.partition('=')[0]=='-meetatwell']
    if meet and meet!=['-meetatwell']:raise ValueError('Ambiguous -MeetAtWell flag')
    return dict(size=[width,height],sample_interval=step,language='pt' if '-yardpt' in flags else 'en',
                opening='well' if meet else 'journal')


def approaches(lines):
    """Separate the three map landings from the distance actually walked.

    The driver reports its location on landing, every 20 frames on foot
    and at each attempted interaction. A periodic sample can coincide with E.
    """
    samples=[]
    for line in lines:
        match=SAMPLE.fullmatch(line)
        if not match:
            raise ValueError('Invalid travel marker '+line)
        sample=dict(frame=int(match[1]),action=match[2],xy_cm=[float(match[3]),float(match[4])],
                    yaw=float(match[5]),speed_cm_s=float(match[6]),in_reach=match[7]=='1')
        if samples and sample['frame']<samples[-1]['frame']:
            raise ValueError('Unordered travel markers')
        if not all(math.isfinite(x) for x in sample['xy_cm']) or abs(sample['yaw'])>180 or sample['speed_cm_s']>500:
            raise ValueError('Implausible travel marker '+line)
        samples.append(sample)
    routes=[]
    for start,stop,key in LEGS:
        points=[p for p in samples if start+4<=p['frame']<stop]
        bakery=key=='m 3'
        target='order' if bakery else 'greet'
        allowed={'door','counter'} if bakery else {'well'}
        if not points or (points[0]['frame'],points[0]['action'])!=(start+4,key):
            raise ValueError(f'Missing {key.upper()} landing at {start+4}')
        actions=[p for p in points if p['action']==target]
        walks=[p for p in points if p['action'] in allowed]
        if len(actions)+len(walks)+1!=len(points) or not actions or not walks:
            raise ValueError('Expected one map landing, movement and '+target)
        # A checked E edge may be retried. Preserve every sample through
        # the first attempt, including its own 20-tick boundary if present.
        expected=range((start+23)//20*20,actions[0]['frame']+1,20)
        actual=[p['frame'] for p in walks if p['frame']<=actions[0]['frame']]
        if actual!=list(expected) or len({(p['frame'],p['action']) for p in points})!=len(points):
            raise ValueError('Missing or repeated travel sample')
        if any(p['frame']%3 or p['speed_cm_s']>25 or (bakery and not p['in_reach']) for p in actions):
            raise ValueError('Interaction without stopping in reach')
        if any(p['frame']%20 for p in walks) or max(p['speed_cm_s'] for p in walks)<80:
            raise ValueError('No movement evidence on the approach')
        if bakery and not ('door' in [p['action'] for p in walks] and walks[-1]['action']=='counter'):
            raise ValueError('Expected the doorway before the counter')
        if any(math.dist(a['xy_cm'],b['xy_cm'])>500*(b['frame']-a['frame'])/FPS+1
               for a,b in zip(points,points[1:])):
            raise ValueError('Impossible displacement between walking samples')
        end=actions[-1]
        if points[-1]['frame']!=end['frame']:
            raise ValueError('Approach continued after the interaction')
        distance=math.dist(end['xy_cm'],points[0]['xy_cm'])
        if not 245<distance<600:
            raise ValueError('Check the displacement between map landing and '+target)
        routes.append(dict(key=key.upper(),landing=start+4,interaction=end['frame'],action=target,
                           displacement_cm=round(distance,1),samples=points))
    if sum(len(leg['samples']) for leg in routes)!=len(samples):
        raise ValueError('Unexpected travel outside a player approach')
    return routes


def sequence(log,stamps,language,required_route=None,opening='journal'):
    if stamps.split()!=[SHOT,'120',str(COUNT)]:raise ValueError('Wrong campaign clock')
    if language not in ('en','pt'):raise ValueError('Unknown language')
    if opening not in ('journal','well'):raise ValueError('Unknown campaign opening')
    lines=[s.strip().lower() for s in log.splitlines() if s.strip()]
    gates=['pass arrival controls','pass the bell below','pass campaign continuity','complete=1']
    if any(lines.count(item)!=1 for item in gates) or lines[-1]!=gates[-1] or any(s.startswith('failed') for s in lines):
        raise ValueError('Campaign did not finish all three tests')
    tests=[(int(f),label) for f,label in re.findall(r'^pass campaign frame=(-?\d+) (.+)$','\n'.join(lines),re.M)]
    fast=[s for s in lines if s.startswith('survey fast travel')]
    travel=[s for s in lines if s.startswith('travel ')]
    if bool(fast)==bool(travel):raise ValueError('Expected exactly one route, map or survey')
    route='survey' if fast else 'map'
    if required_route and required_route!=route:
        raise ValueError(f'Expected {required_route} travel, found {route}')
    checks=CHECKS if fast else MAP_CHECKS
    if opening=='well':
        checks=[(frame,WELL_OPENING if frame==328 else text) for frame,text in checks]
    if tests!=[(i,s.lower()) for i,s in checks]:raise ValueError('Controller checks changed')
    # Old map and survey takes have neither a version nor a single guidance
    # marker. A partial new result must never pass via that legacy path.
    versions=[s for s in lines if s.startswith('guidance')]
    markers=[s for s in lines if s.startswith('pass guidance')]
    if versions or markers or opening=='well':
        if fast or versions!=['guidance v1'] or lines.index('guidance v1')>lines.index('pass arrival controls'):
            raise ValueError('Expected one Guidance v1 map preamble')
        if markers!=[f'pass guidance frame={frame} {text}' for frame,text in GUIDANCE]:
            raise ValueError('Missing, altered or unordered guidance checks')
    if fast and fast!=[f'survey fast travel frame={f} stop={place}' for f,place in SURVEY]:
        raise ValueError('Check survey travel')
    legs=approaches(travel) if travel else []
    events=[int(m[1]) for line in lines
            if (m:=re.match(r'(?:pass campaign|pass guidance|survey fast travel|travel) frame=(-?\d+)',line))]
    if travel and events!=sorted(events):raise ValueError('Campaign and travel clocks disagree')
    evidence=re.findall(r'^evidence first=(\w+) return=(\w+) method=drill$','\n'.join(lines),re.M)
    if len(evidence)!=1 or not set(evidence[0])<={'anna','leontios'}:raise ValueError('Missing witness or return')
    synced=[]
    for frame,text in JOURNAL:
        marker=f'pass {frame} {text}'
        if lines.count(marker)!=1:raise ValueError('Missing '+marker)
        synced.append((frame+(VERDICT if frame<26 else START),text))
    # Chapter test numbers use the local timeline. Scene frame tags are
    # emitted by EnterScene on the main world clock after the driver returns.
    report=timeline(log,f'TheBell 120 {COUNT}',COUNT)
    night=re.findall(r'^night doors=(\d+) outside=(\d+) dead=(\d+) detailed=(\d+)$','\n'.join(lines),re.M)
    if len(night)!=1 or not int(night[0][0]) or int(night[0][1]) or int(night[0][2])<24:
        raise ValueError('Check the valley transition at dusk')
    report['night']=dict(zip(('doors','outside','dead','detailed'),map(int,night[0])))
    if [battle['kills'] for battle in report['battles']]!=[2,5,1]:
        raise ValueError('Unexpected chapter encounters')
    if report['verdict']!=(2 if language=='pt' else 1) or report['rescued_mask']!=7:
        raise ValueError('Unexpected verdict or missing names')
    if not START+402<report['scenes'][0]['frame']<report['scenes'][-1]['frame']<COUNT:
        raise ValueError('Scene clock must be absolute')
    if not re.search(r'^bell frame=3510 step=8 active=0 word=\d+ talk=0 .*tags=7$','\n'.join(lines),re.M):
        raise ValueError('Did not return from the crypt')
    for leg in legs:
        # M 0 and M 3 in the position log identify the stop even when the
        # driver confirms the highlighted row with Enter or gamepad A.
        leg['input']=('M A' if leg['key']=='M 3' else 'M Enter') if opening=='well' else leg['key']
    report.update(controller_checks=tests,route=route,opening=opening,survey=SURVEY if fast else [],
                  guidance_version=1 if versions else None,guidance_checks=GUIDANCE if versions else [],
                  approaches=legs,witness=evidence[0],journal_checks=synced)
    return report


def sound(folder,data):
    stems={}
    for name,origin,n in (('Arrival',0,PORT),('Crypt',START,COUNT-START)):
        events=cues(folder/(name+'.tsv'),n)
        with wave.open(str(folder/(name+'.wav')),'rb') as w:
            if w.getparams()[:5]!=(2,2,RATE,n*SPF,'NONE'):raise ValueError(name+' clock')
            track=w.readframes(n*SPF)
        if len(track)!=n*SPF*4:raise ValueError(name+' truncated')
        stereo=np.frombuffer(track,'<i2').reshape(-1,2)
        if np.array_equal(stereo[:,0],stereo[:,1]):raise ValueError(name+' stereo')
        peak=max(abs(int(stereo.min())),abs(int(stereo.max())))
        stem=dict(start_frame=origin,frames=n,peak=peak,cues=[])
        for event in events:
            event=dict(event,world_frame=event['frame']+origin)
            stem['cues'].append(event)
        stems[name]=stem
    events=stems['Arrival']['cues']
    picks=[e['variant'] for e in events if e['kind']=='choice']
    if picks[-6:]!=list(range(6)) or [e['kind'] for e in events].count('seal')!=1:
        raise ValueError('Check six choices and seal in the skiff rehearsal')
    events=stems['Crypt']['cues']
    def hits(key):return [e for e in events if e['kind']==key]
    steps={s['step']:s['frame'] for s in data['scenes']}
    markers=[e for e in hits('chapter') if e['variant'] in range(2,9)]
    if [e['variant'] for e in markers]!=list(range(2,9)):raise ValueError('Missing chapter cues')
    if any(abs(steps[e['variant']]-e['world_frame'])>1 for e in markers):raise ValueError('Chapter clock drift')
    if not any(abs(e['world_frame']-steps[1])<=1 and e['variant']==1 for e in hits('speech')):
        raise ValueError('First dialogue drifted')
    for index,key in [(4,'seal'),(6,'bell'),(8,'resolve')]:
        rows=hits(key)
        if len(rows)!=1 or abs(rows[0]['world_frame']-steps[index])>1:raise ValueError(key+' drifted')
    if ([e['variant'] for e in hits('tag')]!=[1,2,3] or
            any(not steps[3]<=e['world_frame']<steps[4] for e in hits('tag'))):
        raise ValueError('Name recovery sequence')
    for reward in data['battles']:
        i=reward['step']
        attempts=[e['world_frame'] for e in hits('loss') if steps[i]<=e['world_frame']<steps[i+1]]
        start=attempts[-1]+1 if attempts else steps[i]
        wins=[e['world_frame'] for e in hits('win') if start<=e['world_frame']<=steps[i+1]+1]
        if len(wins)!=reward['kills'] or abs(wins[-1]-steps[i+1])>1:raise ValueError('Victory cues')
    exit_mark=[e for e in hits('chapter') if e['variant']==1 and e['world_frame']>steps[8]]
    if len(exit_mark)!=1:raise ValueError('No audio handoff on return')
    data.update(stems=stems,returned=exit_mark[0]['world_frame'],
                recovered=[e['world_frame'] for e in hits('tag')])


def labels(data):
    """World-clock captions. Only announce an interaction once E was pressed."""
    pt=data['language']=='pt'
    first,buy,again=([leg['interaction'] for leg in data['approaches']]
                     if data['route']=='map' else [370,468,1624])
    rows=[
        (0,'The skiff','O barco'),(9,'The quay clerk','O escrivão do cais'),
        (19,'Choosing a calling','Escolha do ofício'),(183,'The seal','O selo'),
        (208,'Mangana landing','Cais de Mangana'),(258,'Starting gear','Equipamento inicial'),
        (287,'Mangana landing','Cais de Mangana'),(300,'The Blue Knot','O nó azul'),
        (328,'Lane by the well','Rua do poço'),(first,'The witness','A testemunha'),
        (446,'Mese bakery','Padaria da Mese'),(buy,'Buying bread','Compra de pão'),
        (1034,'Training','Treino'),(1075,'Warden drill','Treino com o guardião'),
        (1592,'Return to the well','Volta ao poço'),(again,'Second account','Segundo relato'),
        (VERDICT,'The verdict','A decisão'),(1712,'Equipment','Equipamento'),
        (1826,'Campaign','Campanha'),(1849,*TITLES[0]),(data['returned'],'Back in the city','De volta à cidade')]
    rows.extend((s['frame'],*TITLES[s['step']]) for s in data['scenes'])
    return sorted((row[0],row[1+pt]) for row in rows)


def selection(data,numbers):
    """Pick only screenshots inside each event. Sparse takes can miss a beat."""
    count=min(len(numbers),45)
    contact=[numbers[round(i*(len(numbers)-1)/max(1,count-1))] for i in range(count)]
    step={s['step']:s['frame'] for s in data['scenes']}
    returned=data['returned']
    first,buy=([leg['interaction'] for leg in data['approaches'][:2]]
               if data['route']=='map' else [370,468])
    slots=[
        (0,9,0,'The skiff','O barco'),
        (72,183,120,'Choosing a calling','Escolha do ofício'),
        (233,258,240,'Mangana landing','Cais de Mangana'),
        (332,446,first+12,'Lane by the well','Rua do poço'),
        (buy,1030,buy+210,'Mese bakery','Padaria da Mese'),
        (1090,1580,1320,'Parry drill','Treino de defesa'),
        (1712,1818,1800,'The awarded seal','O selo recebido'),
        (1857,START+402,2160,*TITLES[0]),
        (step[1],step[3],step[2]+65,'The nave','A nave'),
        (step[3],step[4],data['recovered'][-1]+5,'The three names','Os três nomes'),
        (step[6],step[7],(step[6]+step[7])//2,*TITLES[6]),
        (returned,COUNT,returned+140,'Back in the city','De volta à cidade')]
    journey={}
    for start,stop,target,en,pt in slots:
        choices=[n for n in numbers if start<=n<stop]
        if choices:
            frame=min(choices,key=lambda n:abs(n-target))
            journey[frame]=pt if data['language']=='pt' else en
    return contact,journey


def pictures(folder,data,render):
    numbers=list(range(0,COUNT,data['sample_interval']))
    if sorted(p.name for p in folder.glob(SHOT+'_*.png'))!=[f'{SHOT}_{n:05d}.png' for n in numbers]:
        raise ValueError('Screenshot sequence differs from the capture interval')
    contact,journey=selection(data,numbers)
    captions=labels(data)
    frames,thumbs={},{}
    for n in sorted(set(contact).union(journey)):
        name=f'{SHOT}_{n:05d}.png'
        raw=(folder/name).read_bytes()
        with Image.open(BytesIO(raw)) as image:
            if list(image.size)!=data['size'] or image.format!='PNG':
                raise ValueError('Unexpected image format or size in '+name)
            image.load()
            if render:
                image.thumbnail((576,324) if n in journey else (400,225),Image.Resampling.LANCZOS)
                thumbs[n]=image.convert('RGB')
        section=next(text for start,text in reversed(captions) if start<=n)
        frames[n]=dict(frame=n,file=name,section=section,sha256=sha256(raw).hexdigest())
    data.update(total_images=len(numbers),frames=[frames[n] for n in contact],
                journey=[dict(frames[n],section=text) for n,text in journey.items()])
    return thumbs


def sheet(data,images,journey):
    """Keep the complete game view. Captions and timecodes sit below it."""
    pt=int(data['language']=='pt')
    rows=data['journey' if journey else 'frames']
    w,h,cols,gap=(576,324,3,16) if journey else (400,225,5,12)
    left,top,stride=26,116,h+(52 if journey else 39)
    width=2*left+cols*w+(cols-1)*gap
    bottom=top+math.ceil(len(rows)/cols)*stride
    paper,brass,muted,rule='#fff1d5','#e5b778','#afc7c8','#395359'
    page=Image.new('RGB',(width,bottom+54),'#08181e')
    draw=ImageDraw.Draw(page)
    title=reel.face(49,600,True)
    body=reel.face(21,510)
    name=reel.face(23 if journey else 19,610)
    small=reel.face(20 if journey else 16,490)
    heading=(('From the skiff to the crypt','Do barco à cripta') if journey else
             ('Campaign continuity','Continuidade da campanha'))[pt]
    brand=('CONSTANTINOPLE 1150','CONSTANTINOPLA 1150')[pt]
    draw.text((left,34),heading,font=title,anchor='lm',fill=paper)
    draw.text((width-left,36),f'{brand}    /    REGIA    /    {data["language"].upper()}',
              font=name,anchor='rm',fill=brass)
    if data['route']=='map':
        route=(('First meeting at the well','Primeiro encontro no poço') if data['opening']=='well' else
               ('Start in the journal','Início pelo diário'))[pt]
        keys='   ·   '+'  /  '.join('M A (gamepad)' if leg['input']=='M A' else leg['input'] for leg in data['approaches'])
    else:
        route=('Survey jumps between the pier, well and bakery',
               'Saltos de teste entre o cais, o poço e a padaria')[pt]
        keys=''
    count=('native frames','quadros do jogo')[pt]
    details=f'{len(rows)} {count}   ·   180 s   ·   30 Hz   ·   {route}{keys}'
    draw.text((left,78),details,font=body,anchor='lm',fill=muted)
    group=data['group']
    if body.getlength(group)>width-2*left-body.getlength(details)-40:
        group=group[:24]+'…'
    draw.text((width-left,78),group,font=body,anchor='rm',fill=muted)
    for y in [100,bottom+1]:
        draw.line((left,y,width-left,y),fill=rule)
    for i,row in enumerate(rows):
        frame=row['frame']
        x,y=left+(i%cols)*(w+gap),top+(i//cols)*stride
        image=images[frame].copy()
        image.thumbnail((w,h),Image.Resampling.LANCZOS)
        page.paste(image,(x+(w-image.width)//2,y+(h-image.height)//2))
        baseline=y+h+(19 if journey else 14)
        draw.text((x+1,baseline),row['section'],font=name,anchor='lm',fill=paper)
        seconds=frame//FPS
        time=f'{seconds//60}:{seconds%60:02d}'
        if frame%FPS:time+=f'{(frame%FPS)/FPS:.2f}'[1:]
        if not journey:time=f'f{frame:04}   ·   '+time
        draw.text((x+w-1,baseline),time,font=small,anchor='rm',fill=brass)
    footer=('Unreal Engine   /   Development capture','Unreal Engine   /   Versão em desenvolvimento')[pt]
    draw.text((left,bottom+24),footer,font=body,fill=muted,anchor='lm')
    draw.text((width-left,bottom+24),ARTIST,font=body,fill=muted,anchor='rm')
    return page


def make(group,output=None,required_route=None,required_opening=None):
    root,log=reel.find_group([group],SHOT)
    folder=root/SHOT
    source=log.with_name('arguments.txt')
    data=launch(source.read_bytes(),group)
    if required_opening and required_opening!=data['opening']:
        raise ValueError(f'Expected {required_opening} opening, found {data["opening"]}')
    manifest=(folder/'result.txt').read_text(encoding='utf-8-sig')
    stamps=(folder/'stamps.tsv').read_text(encoding='utf-8-sig')
    report=sequence(manifest,stamps,data['language'],required_route,data['opening'])
    data.update(group=group,shot=SHOT,**report)
    sound(folder,data)
    sources=[source]+[folder/n for n in ['result.txt','stamps.tsv','Crypt.tsv','Crypt.wav','Arrival.tsv','Arrival.wav']]
    data['files']={p.name:reel.digest(p) for p in sources}
    images=pictures(folder,data,output is not None)
    if output is not None:
        output=Path(output)
        contact=output/(group+'-Continuity.jpg')
        journey=output/(group+'-Journey.jpg')
        ledger=contact.with_suffix('.json')
        if any(p.exists() for p in (contact,journey,ledger)):
            raise ValueError('Choose a new output directory for this group')
        output.mkdir(parents=True,exist_ok=True)
        for path,is_journey in [(contact,False),(journey,True)]:
            with path.open('xb') as f:
                sheet(data,images,is_journey).save(f,format='JPEG',quality=95,subsampling=0)
            data['journey_sha256' if is_journey else 'sheet_sha256']=reel.digest(path)
        with ledger.open('x',encoding='utf-8') as f:
            json.dump(data,f,ensure_ascii=False,indent=2)
            f.write('\n')
    return data


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('group',help='Yard.ps1 capture group')
    ap.add_argument('--route',choices=['map','survey'],help='Reject captures made with the other route')
    ap.add_argument('--opening',choices=['journal','well'],help='Check the journal or -MeetAtWell opening')
    ap.add_argument('--output',type=Path,help='Directory for journey, contact sheet and JSON evidence')
    args=ap.parse_args()
    try:
        data=make(args.group,args.output,args.route,args.opening)
    except (OSError,EOFError,ValueError,wave.Error) as exc:
        ap.error(str(exc))
    print(f'{args.group}  {data["language"].upper()}  {data["route"]}  {data["opening"]}  '
          f'{len(data["guidance_checks"])} guidance checks  '
          f'{len(data["controller_checks"])} controller checks  {len(data["frames"])} review frames  '
          f'verdict {data["verdict"]}  return frame {data["returned"]}')
    if args.output:print(args.output)


if __name__=='__main__':
    main()
