"""Offline clock and sound checks for the opening. No player save is read."""
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
import wave

import numpy as np

import yard_landfall_film as film


STAMP = 'Landfall\t120\t1140\n'
SUCCESS = """PASS arrival skiff and reader
PASS 0 aboard the skiff in an isolated profile
PASS 614 reader asks the passenger
PASS 669 calling 0 Warden
PASS 726 calling 1 Breaker
PASS 783 calling 2 Scout
PASS 840 calling 3 Lancer
PASS 897 calling 4 Sage
PASS 954 calling 5 Duelist
PASS 970 confirmed identity
PASS 970 read back equipment and origin
landing X=46098.22 Y=-42745.01 Z=-3202 wardrobe=8
PASS 1067 on foot at the pier wearing the chosen kit
PASS landfall
mixed=1
complete=1
"""
FLAGS = """-YardFilm=Landfall
-YardGroup=Pier
-YardFrames=1140
-YardStep=1
-UseFixedTimeStep
-fps=30
-ResX=1920
-ResY=1080
-ForceSound
-DeterministicAudio
-ReviewMix
"""


def table(root):
    path=root/'Arrival.tsv'
    text='frame\tsample\tcue\tvariant\n'
    def record(sample,cue,i=0):
        return f'{sample//1600}\t{sample}\t{cue}\t{i}\n'
    for i in range(6):
        text+=record(27840+i*96000,'catch',i)
        text+=record(65760+i*96000,'lift',i)
    for stamp,cue,index in [(644640,'step',0),(717600,'step',1),(782400,'throw',0),
                            (824640,'check',0),(862400,'tablet',0)]:
        text+=record(stamp,cue,index)
    for i in range(6):
        text+=record((618+57*i)*1600,'choice',i)
    text+=record(958*1600,'seal')
    path.write_text(text,encoding='utf-8')
    return path


def waveform(path,data,rate=48000):
    with wave.open(str(path),'wb') as raw:
        raw.setparams((2,2,rate,0,'NONE',''))
        raw.writeframes(data.astype('<i2').tobytes())


class Matching(unittest.TestCase):
    def setUp(self):
        cache=TemporaryDirectory()
        self.addCleanup(cache.cleanup)
        self.root=Path(cache.name)
        self.tsv=table(self.root)

    def test_completed(self):
        r=film.marks(SUCCESS,STAMP)
        self.assertEqual(r['street_pieces'],8)

    def test_incomplete_wardrobe(self):
        with self.assertRaises(ValueError):
            film.marks(SUCCESS.replace('wardrobe=8','wardrobe=4'),STAMP)

    def test_order_and_load(self):
        for edit in ['PASS 614 reader asks the passenger','PASS 970 read back equipment and origin',
                     'PASS 783 calling 2 Scout','PASS 954 calling 5 Duelist','PASS landfall','mixed=1']:
            with self.assertRaises(ValueError):
                film.marks(SUCCESS.replace(edit,''),STAMP)
        with self.assertRaises(ValueError):
            film.marks('FAILED muted\n'+SUCCESS,STAMP)
        with self.assertRaises(ValueError):
            film.marks(SUCCESS,STAMP.replace('1140','300'))

    def test_group_audio_aspect(self):
        self.assertEqual(film.flags('Pier',FLAGS.encode()),'en')
        self.assertEqual(film.flags('Pier',(FLAGS+'-YardPT\n').encode('utf-16')),'pt')
        for bad in ['-NoSound','-YardClean','-YardView=Contact','-YardGroup=Other','-YardFrames=300','-ResX=1280']:
            with self.assertRaises(ValueError):
                film.flags('Pier',(FLAGS+bad).encode())

    def test_events(self):
        events=film.cues(self.tsv)
        self.assertEqual(len(events),24)
        self.assertEqual(events[-1]['frame'],958)
        _,marks=film.headings(dict(audio=dict(events=events),language='en'))
        self.assertEqual([item[0] for item in marks],[0,539,618,958,1040])
        self.assertEqual(marks[-1][1],1140)
        self.assertEqual(marks[2][2],'Choose your character')
        _,pt=film.headings(dict(audio=dict(events=events),language='pt'))
        self.assertEqual(pt[2][2],'Escolha seu personagem')

    def test_controller_edges_on_next_tick(self):
        events=film.cues(self.tsv)
        for event in events:
            if event['kind'] in ('choice','seal'):
                event['frame']+=1
                event['sample']+=1600
        _,marks=film.headings(dict(audio=dict(events=events),language='en'))
        self.assertEqual([item[0] for item in marks],[0,539,619,959,1041])

    def test_missing_or_shifted_cues(self):
        data=self.tsv.read_text(encoding='utf-8')
        for before,after in [('27840','57840'),('catch','lift'),('choice\t4','choice\t2'),
                             ('17\t27840','18\t27840'),('seal','n/a'),('tablet','step'),
                             ('618\t988800','621\t993600')]:
            self.assertIn(before,data)
            self.tsv.write_text(data.replace(before,after),encoding='utf-8')
            with self.assertRaises(ValueError):
                film.cues(self.tsv)

    def test_rate_and_duration(self):
        data=np.full((1000,2),7,dtype='i2')
        path=self.root/'sample.wav'
        waveform(path,data,32000)
        with self.assertRaises(ValueError):
            film.stereo(path,True)
        waveform(path,data)
        with self.assertRaises(ValueError):
            film.stereo(path,False)

    def test_clock_and_balance(self):
        n=film.SAMPLES
        off=4*48000+1536
        rng=np.random.default_rng(84)
        dry=rng.integers(-1000,1000,(n,2),dtype='i2')
        env=rng.integers(-800,800,(n+off,2),dtype='i2')
        waveform(self.root/'Arrival.wav',dry)
        waveform(self.root/'Room.wav',env)
        mix,r=film.stereo_mix(self.root,film.cues(self.tsv))
        self.assertEqual(r['room_trim'],off)
        self.assertEqual(r['master_gain'],1.)
        self.assertEqual(len(mix),1824000)
        self.assertTrue(np.allclose(mix,(dry.astype('f')*.91+env[off:])/32768.,atol=1e-8,rtol=0.))
        film.write_wav(self.root/'dry.wav',mix)
        decoded,_=film.stereo(self.root/'dry.wav',True)
        self.assertLess(np.max(abs(decoded-mix)),1.1/32768.)

    def test_duplicate_bus(self):
        n=film.SAMPLES
        x=np.random.default_rng(19).integers(-1000,1000,(n,2),dtype='i2')
        waveform(self.root/'Arrival.wav',x)
        waveform(self.root/'Room.wav',np.pad(x,((4*48000,0),(0,0))))
        with self.assertRaisesRegex(ValueError,'duplicate'):
            film.stereo_mix(self.root,film.cues(self.tsv))

if __name__=='__main__':
    unittest.main()
