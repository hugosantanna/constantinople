"""Frame-accurate Collection timing and chapter checks without Unreal."""
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
import unittest
import wave

import numpy as np

import yard_collection_film as film


class TestCollection(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root=film.reel.DISTRICT
        cls.ids=film.catalogue(cls.root)
        cls.names=film.labels(cls.root,cls.ids)
        cls.items=[dict(name=x,en=en,pt=pt) for x,(en,pt) in cls.names.items()]

    def test_items(self):
        self.assertEqual(len(self.names),44)
        self.assertEqual(self.names['bowcase'][0],'Quiver')
        self.assertEqual(self.names['emberblade'][0],'Ember blade')
        self.assertEqual(self.names['owl'][1],'Selo da coruja')
        with self.assertRaisesRegex(ValueError,'order'):
            film.labels(self.root,self.ids[::-1])

    def test_chapters(self):
        for lang in ['en','pt']:
            for study,span in [(False,24),(True,72)]:
                text,marks=film.headings(dict(language=lang,items=self.items),study)
                self.assertEqual(len(marks),44)
                self.assertEqual(text.count('TIMEBASE=1/30'),44)
                for i,(start,end,label) in enumerate(marks):
                    self.assertEqual((start,end),(i*span,(i+1)*span))
                    self.assertEqual(label,f'{i+1:02d} · '+self.items[i][lang])

    def test_holds(self):
        self.assertEqual(len(film.STUDY),72)
        self.assertEqual(film.STUDY[:20],(0,)*20)
        self.assertEqual(film.STUDY[42:50],(12,)*8)
        self.assertEqual(film.STUDY[-2:],(23,23))
        self.assertEqual(set(film.STUDY),set(range(24)))

    def test_chapter_keyframes(self):
        for name in ('ffmpeg','ffprobe'):
            tool=film.reel.tool(name)
            if not Path(tool).exists() and not shutil.which(str(tool)):
                self.skipTest('Requires FFmpeg and FFprobe')
        for study in (False,True):
            _,marks=film.headings(dict(language='en',items=self.items),study)
            with TemporaryDirectory() as tmp:
                output=Path(tmp)/'timing.mp4'
                film.reel.ffmpeg('-f','lavfi','-i','color=size=32x18:rate=30','-frames:v',marks[-1][1],
                    '-threads',1,'-c:v','libx264','-force_key_frames',film.keyframes(marks),'-forced-idr',1,output)
                raw=subprocess.check_output([film.reel.tool('ffprobe'),'-v','error','-threads','1','-skip_frame','nokey',
                    '-select_streams','v:0','-show_frames','-show_entries','frame=pts_time','-of','json',str(output)])
                keys={round(float(row['pts_time'])*30) for row in json.loads(raw)['frames']}
                self.assertTrue({start for start,_,_ in marks} <= keys)
            with self.assertRaises(ValueError):film.keyframes(marks[1:])

    def test_encoded_timing(self):
        exe=film.reel.tool('ffmpeg')
        if not Path(exe).exists() and not shutil.which(str(exe)):
            self.skipTest('Requires FFmpeg')
        items=len(self.items)
        counters=np.arange(items*24,dtype=np.uint16)
        # Two bytes identify each source frame across every turn.
        raw=np.repeat(counters[:,None].view('u1'),128,axis=1)
        result=subprocess.check_output([exe,'-hide_banner','-v','error','-nostdin','-xerror','-threads','1',
            '-filter_threads','1','-f','rawvideo','-pix_fmt','gray','-video_size','16x16','-framerate','30',
            '-i','pipe:0','-vf',film.timing(items),'-fps_mode','passthrough','-pix_fmt','gray',
            '-threads','1','-f','rawvideo','pipe:1'],input=raw.tobytes())
        indices=np.frombuffer(result,'u1').reshape(-1,256)[:,::128]
        decoded=indices[:,0]+indices[:,1].astype(np.uint16)*256
        expected=np.repeat(counters,film.HOLD*items)
        np.testing.assert_array_equal(decoded,expected)

    def test_track_length(self):
        with TemporaryDirectory() as temp:
            parent=Path(temp)
            path=parent/'short.wav'
            with wave.open(str(path),'wb') as sound:
                sound.setparams((2,2,48000,0,'NONE',''))
                sound.writeframes(b'\0'*3200)
            with self.assertRaisesRegex(ValueError,'stereo'):
                film.audio(parent,True,path,72,parent/'mix.wav')
            with self.assertRaisesRegex(ValueError,'native cut'):
                film.audio(parent,False,path,24,parent/'mix.wav')

if __name__=='__main__':
    unittest.main()
