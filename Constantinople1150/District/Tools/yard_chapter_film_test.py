"""Portable timing and two-bus checks for The Bell Below. No game launch or save access."""
import json,shutil,subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest,wave
import numpy as np
from PIL import Image

import yard_chapter_film as film

COUNT=526
STAMP='TheBell\t120\t526\n'
COMMAND="""-YardFilm=TheBell
-YardGroup=ChapterProof
-YardFrames=526
-YardStep=1
-UseFixedTimeStep
-fps=30
-ResX=1920
-ResY=1080
"""
LOG="""lycos entry X=0 Y=0 Z=0
scene step=1 verdict=2 room=nave names=0 frame=22
scene step=2 verdict=2 room=nave names=0 frame=59
PASS battle step=2 kills=2 hp=110.1
scene step=3 verdict=2 room=crypt names=0 frame=117
scene step=4 verdict=2 room=crypt names=1 frame=176
PASS battle step=4 kills=3 hp=112.1
scene step=5 verdict=2 room=crypt names=1 frame=287
scene step=6 verdict=2 room=crypt names=7 frame=335
PASS battle step=6 kills=1 hp=11.0
scene step=7 verdict=2 room=crypt names=7 frame=411
scene step=8 verdict=2 room=crypt names=7 frame=457
PASS the bell below
complete=1
"""
STORY=[
    (0,'chapter',1),(0,'space',0),(0,'speech',0),(0,'reveal',0),
    (22,'speech',1),(59,'chapter',2),(80,'speech',0),(99,'win',0),
    (117,'chapter',3),(117,'speech',1),(117,'space',1),(117,'win',0),
    (136,'speech',0),(159,'tag',1),
    (176,'chapter',4),(176,'seal',0),(176,'speech',1),(176,'reveal',1),
    (193,'speech',0),(224,'win',0),(251,'win',0),(287,'chapter',5),(287,'win',0),
    (287,'speech',1),(309,'speech',0),(315,'tag',2),(320,'tag',3),
    (335,'chapter',6),(335,'bell',0),(335,'speech',1),(361,'speech',0),
    (411,'chapter',7),(411,'speech',1),(411,'reveal',0),(411,'win',0),
    (457,'chapter',8),(457,'resolve',0),
]
COMBAT=[(90,'impact'),(109,'parry'),(214,'impact'),(243,'impact'),(268,'impact'),(374,'block'),(391,'impact')]
CHECKS="""PASS 0 isolated campaign
PASS 1 consider bakery verdict
PASS 2 bakery unlocks upper valley
PASS 4 main campaign tracked
PASS 6 optional page is separate
PASS 8 approach the church with residents
PASS 11 daylight street
PASS 19 valley closes at dusk and the dead emerge
PASS 23 the nave is present
PASS 118 the stair reaches the crypt
PASS 524 finish all eight chapter beats
PASS 524 recover all three names
PASS 524 chapter exit or held epilogue
"""


def fixture(root):
    crypt='frame\tsample\tcue\tvariant\n'
    crypt+=''.join(f'{f}\t{f*1600}\t{k}\t{v}\n' for f,k,v in STORY)
    (root/'Crypt.tsv').write_text(crypt,encoding='utf-8')
    yard='frame\tkind\tactor\tweapon\tspell\tframes\n'
    yard+=''.join(f'{f}\t{k}\t0\tsword\tNone\t8000\n' for f,k in COMBAT)
    (root/'Yard.tsv').write_text(yard,encoding='utf-8')
    for name,hz,tone in [('Crypt',48000,247),('Yard',32000,659)]:
        n=round(COUNT*hz/30)
        x=np.arange(n)/hz
        # A time-varying pitch and non-repeating bandwidth distinguish
        # exact sample alignment from another period of the same tone.
        track=np.stack([np.sin(2*np.pi*(f*x+7.4*x*x))*2300 for f in [tone,tone+7]],axis=1)
        grain=np.random.default_rng(tone).standard_normal((n,2))
        track+=np.sum([np.roll(grain,shift,axis=0) for shift in range(7)],axis=0)*146.
        with wave.open(str(root/(name+'.wav')),'wb') as w:
            w.setparams((2,2,hz,0,'NONE',''))
            w.writeframes(track.astype('<i2').tobytes())


class TestChapter(unittest.TestCase):
    def setUp(self):
        self.record=film.timeline(LOG,STAMP,COUNT)
        self.events=[dict(frame=f,sample=f*1600,kind=k,variant=v) for f,k,v in STORY]
        self.combat=[dict(frame=str(f),kind=k) for f,k in COMBAT]

    def test_launcher(self):
        self.assertEqual(film.flags('ChapterProof',COMMAND.encode('utf-16')),(526,'en'))
        self.assertEqual(film.flags('ChapterProof',(COMMAND+'-YardPT\n').encode()),(526,'pt'))
        self.assertEqual(film.flags('ChapterProof',COMMAND.replace('526','3600').encode()),(3600,'en'))
        for data in [COMMAND.replace('526','3601'),COMMAND+'-YardClean\n',COMMAND+'-YardStep=1\n',COMMAND.replace('=30','=60')]:
            with self.assertRaises(ValueError):film.flags('ChapterProof',data.encode())

    def test_timeline(self):
        self.assertEqual(self.record['rescued_mask'],7)
        self.assertEqual([b['kills'] for b in self.record['battles']],[2,3,1])
        self.assertEqual(self.record['scenes'][5]['frame'],335)
        for a,b in [('frame=335','frame=286'),('verdict=2','verdict=1'),('room=nave','room=crypt'),
                    ('names=1 frame=287','names=0 frame=287'),('kills=2','kills=0'),('hp=11.0','hp=0'),
                    ('PASS the bell below',''),('complete=1','FAILED chapter\ncomplete=1')]:
            self.assertIn(a,LOG)
            with self.assertRaises(ValueError):film.timeline(LOG.replace(a,b,1),STAMP,COUNT)

    def test_credits_and_clocks(self):
        stop,marks,raw=film.edit(self.record,COUNT,'en',12,43)
        self.assertEqual(stop,500)
        self.assertEqual([a for a,_,_ in marks],[0,10,47,105,164,275,323,399,445])
        self.assertEqual(marks[-1],(445,488,"Yesterday’s fare"))
        self.assertEqual(raw.count('[CHAPTER]'),9)
        pt,marks,raw=film.edit(self.record,COUNT,'pt',22,0)
        self.assertEqual(pt,COUNT)
        self.assertEqual(marks[0][2],'A carroça sumida')
        self.assertEqual(marks[-1][2],'A passagem de ontem')
        self.assertIn('artist='+film.ARTIST,raw)
        with self.assertRaises(ValueError):film.edit(self.record,COUNT,'pt',23,0)

    def test_rehearsal(self):
        self.record['source_frames']=COUNT
        film.rehearsal(CHECKS,self.record,'pt')
        self.assertEqual(self.record['ending'],2)
        self.assertEqual(self.record['tests']['daylight street'],11)
        with self.assertRaises(ValueError):film.rehearsal(CHECKS,self.record,'en')
        with self.assertRaises(ValueError):film.rehearsal(CHECKS.replace('PASS 19','PASS 32'),self.record,'pt')
        with self.assertRaises(ValueError):film.rehearsal(CHECKS.replace('PASS 524 recover','SKIP 524 recover'),self.record,'pt')

    def test_first_exterior(self):
        with TemporaryDirectory() as tmp:
            folder=Path(tmp)
            pictures=[folder/f'frame-{i}.png' for i in range(19)]
            for i,path in enumerate(pictures):
                Image.new('RGB',(96,48),(i,i,i) if i<14 else (80,95,115)).save(path)
            self.assertEqual(film.valley(pictures,18),14)
            self.record['tests']={'approach the church with residents':18}
            self.record['valley_frame']=14
            _,marks,_=film.edit(self.record,COUNT,'en')
            self.assertEqual([m[0] for m in marks[:3]],[0,14,22])
            for last in (7,12,len(pictures)):
                with self.assertRaises(ValueError):film.valley(pictures,last)

    def test_chapter_keyframes(self):
        for name in ('ffmpeg','ffprobe'):
            tool=film.reel.tool(name)
            if not Path(tool).exists() and not shutil.which(str(tool)):
                self.skipTest('Requires FFmpeg and FFprobe')
        _,marks,_=film.edit(self.record,COUNT,'en',hold=0)
        with TemporaryDirectory() as tmp:
            output=Path(tmp)/'timing.mp4'
            film.reel.ffmpeg('-f','lavfi','-i','color=size=32x18:rate=30','-frames:v',COUNT,
                '-threads',1,'-c:v','libx264','-force_key_frames',film.keyframes(marks),'-forced-idr',1,output)
            raw=subprocess.check_output([film.reel.tool('ffprobe'),'-v','error','-threads','1','-skip_frame','nokey',
                '-select_streams','v:0','-show_frames','-show_entries','frame=pts_time','-of','json',str(output)])
            keys={round(float(row['pts_time'])*30) for row in json.loads(raw)['frames']}
            self.assertTrue({start for start,_,_ in marks} <= keys)

    def test_fight_retry(self):
        plus=self.events+[dict(frame=201,kind='win',variant=0),dict(frame=205,kind='loss',variant=0)]
        film.chronicle(self.record,sorted(plus,key=lambda e:e['frame']),self.combat)
        self.assertEqual(self.record['battles'][1]['defeats'],[205])
        self.assertEqual(self.record['battles'][1]['falls'],[224,251,287])

    def test_cues(self):
        check=film.chronicle(self.record,self.events,self.combat)
        self.assertEqual(check['chapter_offsets'],[-22,0,0,0,0,0,0,0])
        self.assertEqual(check['tags'],[159,315,320])
        for kind in ['win','bell','seal','resolve','space','tag','chapter','speech']:
            with self.assertRaises(ValueError):film.chronicle(self.record,[e for e in self.events if e['kind']!=kind],self.combat)
        with self.assertRaises(ValueError):film.chronicle(self.record,self.events,self.combat[:-2])
        with self.assertRaises(ValueError):film.chronicle(self.record,[dict(e,frame=330) if e['kind']=='bell' else e for e in self.events],self.combat)

    def test_mixer(self):
        with TemporaryDirectory() as folder:
            root=Path(folder)
            fixture(root)
            pcm,report=film.soundtrack(root,self.record,COUNT)
            self.assertEqual(pcm.shape,(COUNT*1600,2))
            self.assertEqual(report['combat']['native_mix'],'Yard.wav')
            mixed,stats=film.master(pcm,12,500)
            self.assertEqual(stats['samples'],488*1600)
            self.assertEqual(stats['master_gain'],1.)
            self.assertLess(float(np.max(np.abs(mixed[-1]))),1.e-6)
            self.assertTrue(np.array_equal(mixed[4800:9600],pcm[12*1600+4800:12*1600+9600]))
            with self.assertRaises(ValueError):film.crypt(root/'Yard.wav',COUNT)
            with self.assertRaises(ValueError):film.crypt(root/'Crypt.wav',COUNT-1)
            path=root/'Crypt.tsv'
            path.write_text(path.read_text(encoding='utf-8').replace('335\t536000','331\t536000'),encoding='utf-8')
            with self.assertRaises(ValueError):film.cues(path,COUNT)

    def test_peak_control(self):
        time=np.arange(1600*30)/48000
        data=np.stack([np.sin(2*np.pi*f*time)*1.5 for f in (346,170)],axis=1).astype('f')
        data[6000:]*=.15
        pcm,stats=film.master(data,0,30)
        self.assertLess(stats['master_gain'],.6)
        self.assertLess(float(np.max(np.abs(pcm))),.82)

    def test_journal_ambience_ends_before_either_game_bus(self):
        with TemporaryDirectory() as folder:
            root=Path(folder)
            n=30*1600
            stereo=np.full((n,2),.012,dtype='f')
            stereo[:16*1600+7]=0.
            expected=stereo.copy()
            record={'tests':{'approach the church with residents':20}}
            self.assertIsNone(film.journal(root,record,30,stereo))
            for delay in (0,120*1600+1792):
                room=np.full((n+delay,2),1350,dtype='<i2')
                room[:delay]=-10000
                with wave.open(str(root/'Room.wav'),'wb') as handle:
                    handle.setparams((2,2,48000,0,'NONE',''))
                    handle.writeframes(room.tobytes())
                stereo=expected.copy()
                markers=film.journal(root,record,30,stereo)
                self.assertEqual(markers['lead'],delay)
                self.assertEqual(markers['frames'],16)
                self.assertGreater(stereo[12000,0],.04)
                self.assertEqual(stereo[0,0],0.)
                self.assertEqual(stereo[16*1600-1,1],0.)
                np.testing.assert_array_equal(stereo[16*1600:],expected[16*1600:])
                self.assertIsNone(film.journal(root,record,30,stereo))

if __name__=='__main__':
    unittest.main()
