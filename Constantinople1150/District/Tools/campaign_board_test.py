"""Synthetic fixtures for campaign_board. No game, machine-local takes or output directories required."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
import wave

from PIL import Image

import campaign_board as board


STAMPS='TestCampaign\t120\t5400'
FLAGS='\n'.join(('-fps=30','-UseFixedTimeStep','-YardGroup=Journey','-YardFilm=TestCampaign',
                 '-ResX=640','-ResY=360','-NoSound','-YardStep=120','-YardFrames=5400'))
SCENES=[2273,2290,2618,2981,3747,3818,4138,4155]
WINS={2:[2474,2618],4:[3164,3308,3455,3608,3747],6:[4138]}


def markers(route='map',language='en',opening=None):
    """Model the order produced by CampaignProof, including positions sampled before E."""
    rows=[]
    for frame,text in (board.MAP_CHECKS if route=='map' else board.CHECKS):
        if frame==328 and opening=='well':text='followed the marker without opening the journal'
        rows.append((frame,f'PASS campaign frame={frame} {text}'))
    if opening:
        rows.append((-121,'Guidance v1'))
        for frame,text in board.GUIDANCE:
            rows.append((frame,f'PASS guidance frame={frame} {text}'))
    if route=='survey':
        for frame,place in board.SURVEY:
            rows.append((frame,f'survey fast travel frame={frame} stop={place}'))
    else:
        def travel(frame,key,x,y,yaw,speed=0,reach=0):
            marker=f'travel frame={frame} {key} xy={x:.1f},{y:.1f} yaw={yaw:.1f} speed={speed:.1f} reach={reach}'
            rows.append((frame,marker))
        for start,stop in [(332,384),(1596,1641)]:
            travel(start,'M 0',-17301,15356,117)
            for frame in range(start//20*20+20,stop,20):
                t=(frame-start)/(stop-start)
                travel(frame,'well',-17301+t*370,15356-t*150,117-t*60,267)
            travel(stop,'greet',-16931,15206,57)
        travel(450,'M 3',-14162,12872,73)
        travel(460,'door',-14150,12910,73,176)
        travel(480,'door',-14117,13022,73,176)
        travel(500,'counter',-14067,13117,73,176)
        travel(520,'counter',-13951,13113,42,176)
        travel(534,'order',-13879,13115,54,reach=1)
    for frame,text in board.JOURNAL:
        rows.append((frame+(1680 if frame<26 else 1800),f'PASS {frame} {text}'))
    rows.extend([(299,'PASS arrival controls'),(1677,'evidence first=Anna return=Leontios method=drill'),
                 (2202,'night doors=4 outside=0 dead=108 detailed=3')])
    for step,frame in enumerate(SCENES,1):
        room='nave' if step<3 else 'crypt'
        verdict=2 if language=='pt' else 1
        rows.append((frame,f'scene step={step} verdict={verdict} room={room} names={7 if step>=4 else 0} frame={frame}'))
        if step in WINS:
            rows.append((WINS[step][-1]-1,f'PASS battle step={step} kills={len(WINS[step])} hp=80.5'))
    tail=['bell frame=3510 step=8 active=0 word=1 talk=0 kills=1 tags=7',
          'PASS the bell below','PASS campaign continuity','complete=1']
    return '\n'.join([text for _,text in sorted(rows,key=lambda row:row[0])]+tail)


def write_audio(folder):
    arrival=[(i*10,'choice',i) for i in range(6)]+[(183,'seal',0)]
    crypt=[(0,'chapter',1),(473,'speech',1),(1181,'seal',0),(2018,'bell',0),
           (2355,'resolve',0),(2403,'chapter',1)]
    crypt.extend((frame-1800,'chapter',step) for step,frame in enumerate(SCENES,1) if step>=2)
    crypt.extend((frame-1800,'win',0) for times in WINS.values() for frame in times)
    crypt.extend((frame,'tag',i) for i,frame in enumerate((877,977,1075),1))
    for name,count,events in [('Arrival',300,arrival),('Crypt',3600,crypt)]:
        marker=['frame\tsample\tcue\tvariant']
        marker.extend(f'{n}\t{n*1600}\t{key}\t{variant}' for n,key,variant in sorted(events))
        (folder/(name+'.tsv')).write_text('\n'.join(marker)+'\n',encoding='utf-8')
        with wave.open(str(folder/(name+'.wav')),'wb') as audio:
            audio.setparams((2,2,48000,0,'NONE',''))
            audio.writeframes(b'\x00\x80\x01\x00'*(count*1600))


class CampaignTests(unittest.TestCase):
    def test_flags(self):
        self.assertEqual(board.launch(FLAGS.encode('utf-16'),'Journey')['sample_interval'],120)
        self.assertEqual(board.launch((FLAGS+'\n-PT\n-YardPT').encode(),'Journey')['language'],'pt')
        self.assertEqual(board.launch(FLAGS.encode(),'Journey')['opening'],'journal')
        self.assertEqual(board.launch((FLAGS+'\n-MeetAtWell').encode('utf-16'),'Journey')['opening'],'well')
        for flag in ('-ReviewMix','-nullrhi','-YardClean','-YardStep=50','-YardView=Contact','-PT',
                     '-MeetAtWell=false','-MeetAtWell\n-meetatwell'):
            with self.subTest(flag=flag),self.assertRaises(ValueError):
                board.launch((FLAGS+'\n'+flag).encode(),'Journey')

    def test_old_survey_and_new_map(self):
        for route,count in [('survey',15),('map',21)]:
            for lang,verdict in [('en',1),('pt',2)]:
                source=markers(route,lang)
                data=board.sequence(source,STAMPS,lang)
                self.assertEqual((data['route'],data['verdict']),(route,verdict))
                self.assertEqual(len(data['controller_checks']),count)
                self.assertIsNone(data['guidance_version'])
                self.assertEqual(data['guidance_checks'],[])
                self.assertEqual(data['scenes'][0]['frame'],2273)
                self.assertEqual(data['journal_checks'][1][0],1695)
                self.assertEqual(data['journal_checks'][3][0],1834)
                self.assertEqual(data['witness'],('anna','leontios'))
                self.assertEqual(data['night']['outside'],0)
                other='survey' if route=='map' else 'map'
                with self.assertRaises(ValueError):board.sequence(source,STAMPS,lang,other)
                with self.assertRaises(ValueError):board.sequence(source,STAMPS,'pt' if lang=='en' else 'en')
        map_data=board.sequence(markers(),STAMPS,'en')
        self.assertEqual([a['interaction'] for a in map_data['approaches']],[384,534,1641])
        self.assertEqual([a['key'] for a in map_data['approaches']],['M 0','M 3','M 0'])

    def test_both_guided_openings(self):
        for opening,keys in [('journal',['M 0','M 3','M 0']),('well',['M Enter','M A','M Enter'])]:
            for lang in ('en','pt'):
                source=markers(language=lang,opening=opening)
                data=board.sequence(source,STAMPS,lang,'map',opening)
                self.assertEqual((data['opening'],data['guidance_version']),(opening,1))
                self.assertEqual([f for f,_ in data['guidance_checks']],
                                 [301,330,393,405,448,558,570,1594,1650,1660])
                self.assertEqual([a['input'] for a in data['approaches']],keys)
                self.assertEqual([a['key'] for a in data['approaches']],['M 0','M 3','M 0'])
                other='well' if opening=='journal' else 'journal'
                with self.assertRaises(ValueError):board.sequence(source,STAMPS,lang,'map',other)

    def test_reject_partial_or_unordered_guidance(self):
        source=markers(opening='journal')
        lines=source.splitlines()
        checks=[s for s in lines if s.startswith('PASS guidance ')]
        for check in checks:
            for replacement in ('',check+'\n'+check):
                with self.subTest(check=check,replacement=replacement),self.assertRaises(ValueError):
                    board.sequence(source.replace(check,replacement),STAMPS,'en')
        for bad in [source.replace('Guidance v1',''),source.replace('Guidance v1','Guidance v2'),
                    'Guidance v1\n'+source,'Guidance v1\n'+markers(),markers('survey',opening='journal'),
                    source.replace('PASS guidance frame=393','PASS guidance frame=394'),
                    source.replace('seller waits for a purchase decision','seller traded'),
                    source.replace(checks[2],'').replace(checks[3],checks[3]+'\n'+checks[2]),
                    source.replace(checks[0],'').replace(checks[1],checks[0]+'\n'+checks[1])]:
            with self.assertRaises(ValueError):board.sequence(bad,STAMPS,'en')
        # The Well route never existed on a pre-guidance build.
        well=markers().replace('accepted the Blue Knot in the journal','followed the marker without opening the journal')
        with self.assertRaises(ValueError):board.sequence(well,STAMPS,'en',opening='well')

    def test_reject_gaps_changed_clocks_and_invalid_evidence(self):
        source=markers()
        with self.assertRaises(ValueError):board.sequence(source,'TestCampaign 120 5300','en')
        for before,after in [
            ('PASS campaign continuity','FAILED campaign continuity'),('frame=1580','frame=1581'),
            ('frame=5398','frame=5400'),('frame=2273','frame=473'),('bell frame=3510','bell frame=1710'),
            ('method=drill','method=practice'),('live evidence from the district','changed'),
            ('return=Leontios','return=None'),('outside=0','outside=2'),('kills=5','kills=3'),
            ('frame=332 M 0','frame=332 M 3'),('frame=448','frame=447'),
            ('frame=460 door','frame=461 door'),('frame=534 order','frame=534 greet'),
            ('reach=1','reach=0'),('yaw=54.0 speed=0.0','yaw=54.0 speed=124.0'),
            ('xy=-13951.0','xy=-12951.0'),('frame=1641 greet','frame=1683 greet')]:
            with self.subTest(before=before),self.assertRaises(ValueError):
                self.assertIn(before,source)
                board.sequence(source.replace(before,after,1),STAMPS,'en')
        with self.assertRaises(ValueError):
            board.sequence('survey fast travel frame=328 stop=well\n'+source,STAMPS,'en')
        with self.assertRaises(ValueError):
            board.sequence(markers('survey').replace('stop=bakery','stop=well'),STAMPS,'en')

    def test_localized_selection_and_sparse_screenshots(self):
        data=board.sequence(markers(language='pt'),STAMPS,'pt')
        data.update(language='pt',returned=4203,recovered=[2677,2777,2875])
        labels=dict(board.labels(data))
        self.assertEqual(labels[328],'Rua do poço')
        self.assertEqual(labels[534],'Compra de pão')
        self.assertEqual(labels[4203],'De volta à cidade')
        contact,journey=board.selection(data,list(range(0,5400,120)))
        self.assertEqual(len(contact),45)
        self.assertEqual(len(journey),12)
        self.assertEqual(journey[2880],'Os três nomes')
        for interval in [1,17,180,3600]:
            source=list(range(0,5400,interval))
            picks,beats=board.selection(data,source)
            self.assertEqual(picks,sorted(set(picks)))
            self.assertLessEqual(len(picks),45)
            self.assertTrue(set(picks).union(beats).issubset(source))
            self.assertFalse(any(4138<=n<4203 for n in beats))

    def test_both_audio_clocks_and_review_output(self):
        with tempfile.TemporaryDirectory() as temp,patch.object(board.reel,'DISTRICT',Path(temp)):
            root=Path(temp)/'Checks/Yard/Journey/TestCampaign'
            folder=root/'Saved/DistrictReview/Yard/Journey/TestCampaign'
            folder.mkdir(parents=True)
            (root/'arguments.txt').write_text(FLAGS+'\n-MeetAtWell',encoding='utf-16')
            (folder/'result.txt').write_text(markers(opening='well'),encoding='utf-8')
            (folder/'stamps.tsv').write_text(STAMPS,encoding='utf-8')
            write_audio(folder)
            for frame in range(0,5400,120):
                Image.new('RGB',(640,360),(45,frame%256,60)).save(folder/f'TestCampaign_{frame:05d}.png')
            output=Path(temp)/'boards'
            with self.assertRaises(ValueError):board.make('Journey',required_opening='journal')
            data=board.make('Journey',output,'map','well')
            self.assertEqual(data['returned'],4203)
            self.assertEqual(data['recovered'],[2677,2777,2875])
            self.assertEqual(data['stems']['Arrival']['frames'],300)
            self.assertEqual(data['stems']['Crypt']['peak'],32768)
            ledger=json.loads((output/'Journey-Continuity.json').read_text(encoding='utf-8'))
            self.assertNotIn(temp,json.dumps(ledger))
            self.assertEqual((ledger['opening'],ledger['guidance_version']),('well',1))
            self.assertEqual(len(ledger['guidance_checks']),10)
            self.assertEqual([a['input'] for a in ledger['approaches']],['M Enter','M A','M Enter'])
            for key,stem in [('sheet_sha256','Continuity'),('journey_sha256','Journey')]:
                self.assertEqual(ledger[key],board.reel.digest(output/f'Journey-{stem}.jpg'))
            with self.assertRaises(ValueError):board.make('Journey',output)
            data['scenes'][3]['frame']+=2
            with self.assertRaises(ValueError):board.sound(folder,data)
            (folder/'TestCampaign_00000.png').rename(folder/'absent.png')
            with self.assertRaises(ValueError):board.pictures(folder,data,False)


if __name__=='__main__':
    unittest.main()
