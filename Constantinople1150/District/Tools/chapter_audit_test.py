"""Offline negative controls for the chapter audio inspector. No capture or device required."""
import tempfile
from pathlib import Path
import unittest
import wave
import numpy as np
import chapter_audit as qa

# Deliberately not divisible by three, to exercise the 32 kHz rounding.
COUNT=526
STARTS=[28,61,117,176,287,335,411,457]
CONTACTS=[85,104,208,235,262,390]
EVENTS=[
    (0,"chapter",1),(0,"space",0),(0,"reveal",0),(0,"speech",0),
    (28,"speech",1),(61,"chapter",2),(79,"speech",0),(99,"win",0),
    (117,"chapter",3),(117,"speech",1),(117,"space",1),(117,"win",0),
    (133,"speech",0),(140,"step",0),(152,"tag",1),(159,"tag",2),(167,"tag",3),
    (176,"chapter",4),(176,"reveal",1),(176,"seal",0),(176,"speech",1),
    (193,"speech",0),(223,"win",0),(248,"win",0),
    (287,"chapter",5),(287,"speech",1),(287,"win",0),(309,"speech",0),
    (335,"chapter",6),(335,"speech",1),(335,"bell",0),(357,"speech",0),
    (411,"chapter",7),(411,"speech",1),(411,"reveal",0),(411,"win",0),
    (457,"chapter",8),(457,"resolve",0)
]

def encode(path,x,rate):
    with wave.open(str(path),"wb") as w:
        w.setparams((x.shape[1],2,rate,0,"NONE",""))
        w.writeframes(x.astype("<i2").tobytes())

def data(folder):
    folder.mkdir(parents=True,exist_ok=True)
    lines=["PASS 13 approach the church with residents"]
    for i,start in enumerate(STARTS,1):
        lines.append(f"scene step={i} verdict=2 room={'crypt' if i>=3 else 'nave'} names={7 if i>=4 else 0} frame={start}")
        if i in (2,4,6):
            lines.append(f"PASS battle step={i} kills={ {2:2,4:3,6:1}[i]} hp=57.8")
    lines+=["PASS The Bell Below","complete=1"]
    (folder/"result.txt").write_text("\n".join(lines)+"\n",encoding="utf8")
    (folder/"stamps.tsv").write_text(f"TheBell\t120\t{COUNT}\n",encoding="utf8")
    crypt="frame\tsample\tcue\tvariant\n"+"".join(f"{f}\t{1600*f}\t{k}\t{v}\n" for f,k,v in EVENTS)
    (folder/"Crypt.tsv").write_text(crypt,encoding="utf8")
    yard="frame\tkind\tactor\tweapon\tspell\tframes\n"+"".join(f"{f}\timpact\t0\tsword\tNone\t8000\n" for f in CONTACTS)
    (folder/"Yard.tsv").write_text(yard,encoding="utf8")
    t=np.arange(qa.clock(COUNT,qa.RATE))/qa.RATE
    x=np.stack([np.sin(t*1222)*663+np.cos(t*513)*164,np.cos(t*1561)*395+np.sin(t*1222)*572],axis=1)
    x[:8*qa.SPF]=0
    x[8*qa.SPF:9*qa.SPF]*=np.linspace(0,1,qa.SPF)[:,None]
    x[-qa.SPF:]*=np.linspace(1,0,qa.SPF)[:,None]
    encode(folder/"Crypt.wav",x,48000)
    y=np.zeros((qa.clock(COUNT,32000),2))
    st=np.arange(8000)/32000
    hit=np.stack([np.sin(st*4755.3)*3780,np.sin(st*3971.8)*2040+np.sin(st*4755.3)*3012],axis=1)
    hit*=np.exp(-st*21)[:,None]
    for f in CONTACTS:
        i=qa.clock(f,32000);y[i:i+len(hit)]=hit
    encode(folder/"Yard.wav",y,32000)
    return x,y

class Audit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp=tempfile.TemporaryDirectory(dir=qa.HERE)
        cls.folder=Path(cls.tmp.name)
        cls.x,cls.y=data(cls.folder)
        cls.original={f.name:f.read_bytes() for f in cls.folder.iterdir()}
    @classmethod
    def tearDownClass(cls):cls.tmp.cleanup()
    def tearDown(self):
        for name,b in self.original.items():(self.folder/name).write_bytes(b)
    def inspect(self,quick=True):return qa.inspect(self.folder,quick)[0]
    def issue(self,match):
        result=self.inspect()
        self.assertEqual(result["status"],"fail")
        self.assertIn(match," ".join(result["errors"]))
    def replace(self,name,a,b):
        f=self.folder/name
        self.assertIn(a,qa.header(f))
        f.write_text(qa.header(f).replace(a,b,1),encoding="utf8")
    def test_pass(self):
        report=self.inspect(False)
        self.assertEqual(report["status"],"pass",report["errors"]+report["warnings"])
        self.assertEqual(report["first_sound_frame"],8)
        self.assertEqual(report["pauses"]["Crypt"][0]["kind"],"opening")
        self.assertEqual(report["scene_transitions"][3]["step"],4)
        self.assertEqual(len(report["battles"]),3)
        self.assertIsNotNone(report["stems"]["Sum"]["estimated_peak_4x_dbtp"])
        self.assertEqual(self.original,{f.name:f.read_bytes() for f in self.folder.iterdir()})
    def test_collapse(self):
        encode(self.folder/"Crypt.wav",np.stack([self.x[:,0],self.x[:,0]],axis=1),48000)
        self.issue("dual mono")
    def test_phase(self):
        encode(self.folder/"Crypt.wav",np.stack([self.x[:,0],-self.x[:,0]],axis=1),48000)
        self.issue("cancels in mono")
    def test_dropout(self):
        broken=self.x.copy();broken[179000:183200]=0
        encode(self.folder/"Crypt.wav",broken,48000)
        self.issue("dropout")
    def test_one_side(self):
        broken=self.x.copy();broken[360000:380000,0]=0
        encode(self.folder/"Crypt.wav",broken,48000)
        self.issue("channel L dropout")
    def test_no_contact(self):
        broken=self.y.copy();i=qa.clock(CONTACTS[-1],32000);broken[i:i+8000]=0
        encode(self.folder/"Yard.wav",broken,32000)
        self.issue("Yard impact at frame 390")
    def test_clip(self):
        broken=self.y.copy();broken[qa.clock(85,32000)+25:qa.clock(85,32000)+38]=-32768
        encode(self.folder/"Yard.wav",broken,32000)
        self.issue("full-scale")
    def test_hot_sum(self):
        x=self.x.copy();y=self.y.copy()
        x[85*1600+25:85*1600+140]+=18000
        y[qa.clock(85,32000):qa.clock(85,32000)+200]+=20000
        encode(self.folder/"Crypt.wav",x,48000);encode(self.folder/"Yard.wav",y,32000)
        result=self.inspect()
        self.assertGreater(result["stems"]["Sum"]["full_scale_samples"],0)
        self.assertLess(result["stems"]["Sum"]["gain_to_ceiling"],1)
        self.assertEqual(result["status"],"review")
    def test_displaced_bell(self):
        self.replace("Crypt.tsv","335\t536000\tbell","341\t545600\tbell")
        self.issue("Expected bell")
    def test_subframe(self):
        self.replace("Crypt.tsv","335\t536000\tbell","335\t536005\tbell")
        with self.assertRaisesRegex(ValueError,"5 samples off"):self.inspect()
    def test_reversed(self):
        self.replace("Crypt.tsv","335\t536000\tbell","331\t529600\tbell")
        with self.assertRaisesRegex(ValueError,"reversed sample"):self.inspect()
    def test_wrong_room(self):
        self.replace("result.txt","room=nave","room=crypt")
        self.issue("Unexpected room")
    def test_dialogue(self):
        self.replace("Crypt.tsv","176\t281600\tspeech\t1","176\t281600\tspeech\t0")
        self.issue("expects speech")
    def test_revealed(self):
        self.replace("Crypt.tsv","176\t281600\treveal\t1","176\t281600\treveal\t0")
        self.issue("expects reveal")
    def test_wrong_kills(self):
        self.replace("result.txt","kills=3","kills=2")
        self.issue("win cues")
    def test_truncated(self):
        path=self.folder/"Yard.wav"
        path.write_bytes(self.original["Yard.wav"][:-7])
        with self.assertRaisesRegex(ValueError,"truncated"):self.inspect()
    def test_stamp(self):
        self.replace("stamps.tsv","\t526","\t528")
        with self.assertRaisesRegex(ValueError,"expected PCM16"):self.inspect()
    def test_deferred_preroll(self):
        broken=self.x.copy();broken[:qa.SPF*61]=0
        encode(self.folder/"Crypt.wav",broken,48000)
        self.issue("starts late")
    def test_rehearsal_disallowed_for_movie(self):
        with self.assertRaisesRegex(ValueError,"testchapter"):qa.inspect(self.folder,True,True)
    def test_group_profiles(self):
        isolated=tempfile.TemporaryDirectory(dir=qa.HERE)
        self.addCleanup(isolated.cleanup)
        root=Path(isolated.name)/"Group1"
        nested=root/"TheBell"/"Saved"/"DistrictReview"/"Yard"/"Group1"/"TheBell"
        nested.mkdir(parents=True)
        self.assertEqual(qa.resolve_capture(root,False),nested)
        self.assertEqual(qa.resolve_capture(root/"TheBell",False),nested)
        self.assertEqual(qa.resolve_capture(root/"TheBell"/"Saved"/"DistrictReview"/"Yard"/"Group1",False),nested.parent)
        (nested/"stamps.tsv").write_bytes(b"TheBell\t120\t526\n")
        self.assertEqual(qa.resolve_capture(nested.parent,False),nested)
    def prepare_rehearsal(self):
        self.replace("stamps.tsv","TheBell","TestChapter")
        with (self.folder/"Crypt.tsv").open("a",encoding="utf8") as stream:
            for k,n in [("chapter",1),("speech",0),("space",0)]:
                stream.write(f"501\t{501*1600}\t{k}\t{n}\n")
    def test_rehearsal_tail(self):
        self.prepare_rehearsal()
        x=self.x.copy();x[501*1600:]=0
        encode(self.folder/"Crypt.wav",x,48000)
        result,series,dialog=qa.inspect(self.folder,True,True)
        self.assertEqual(result["status"],"pass",result["errors"])
        self.assertEqual(result["active_end_exclusive"],501)
        self.assertEqual(result["pauses"]["Crypt"][-1]["kind"],"city return")
        self.assertIn("Rehearsal only",qa.chart(result,series,dialog,"test"))
    def test_rehearsal_leak(self):
        self.prepare_rehearsal()
        result=qa.inspect(self.folder,True,True)[0]
        self.assertIn("leaked after return"," ".join(result["errors"]))
    def test_valley(self):
        self.replace("stamps.tsv","TheBell","Valley")
        (self.folder/"result.txt").write_text("PASS 13 approach the church with residents\nPASS 32 daylight street\nPASS 151 valley closes at dusk and the dead emerge\nPASS 432 dawn reopens the valley\nPASS valley cycle\ncomplete=1\n",encoding="utf8")
        rows=qa.header(self.folder/"Crypt.tsv").splitlines()[:5]
        rows.append("43\t68800\tstep\t0")
        (self.folder/"Crypt.tsv").write_text("\n".join(rows)+"\n",encoding="utf8")
        result,series,dialog=qa.inspect(self.folder,True,True)
        self.assertEqual(result["status"],"pass",result["errors"])
        self.assertEqual(result["scene_transitions"][1]["label"],"Dusk")
        self.assertIn("Dawn",qa.chart(result,series,dialog,"test"))
        self.replace("Crypt.tsv","\tstep\t0","\tbell\t0")
        result=qa.inspect(self.folder,True,True)[0]
        self.assertIn("leaked into the Valley"," ".join(result["errors"]))

if __name__=="__main__":unittest.main()
