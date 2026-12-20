r"""Read-only two-stem inspection for The Bell Below, without a game process or sound device.

Run from the workspace with
    .venv\Scripts\python.exe -B Work\Creatures\PrologueSound\chapter_audit.py <folder>
The folder may be a group name, group directory or its TheBell subdirectory. Reports always stay
beside this tool in Audit/. Audio and capture files are never rewritten.
"""
from __future__ import annotations
import argparse
import csv
from hashlib import sha256
import html
import json
import math
import os
from pathlib import Path
import re
import sys
import wave

os.environ["OPENBLAS_NUM_THREADS"]="1"
os.environ["OMP_NUM_THREADS"]="1"
import numpy as np
from scipy.signal import resample_poly

FPS=30
RATE=48000
SPF=RATE//FPS
CUT=.818  # ceiling used by the chapter film master
ROOM_KEYS={"chapter","speech","reveal","space","distant","step","win","loss","seal","tag","bell","resolve"}
HITS={"impact","block","parry","break"}
FILES=["stamps.tsv","result.txt","Crypt.tsv","Yard.tsv","Crypt.wav","Yard.wav"]
HERE=Path(__file__).resolve().parent
OUT=HERE.parent/"Checks"/"ChapterAudio"

def db(value):
    return round(20*math.log10(max(1.e-6,float(value))),2)

def rms(a):
    if not len(a):return 0.
    return float(np.sqrt(np.mean(np.square(a),dtype=np.float64)))

def header(path):
    b=path.read_bytes()
    return b.decode("utf-16" if b[:2] in (b"\xff\xfe",b"\xfe\xff") else "utf-8-sig")

def checksum(path):
    h=sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda:f.read(1<<20),b""):h.update(chunk)
    return h.hexdigest()

def clock(frame,rate=RATE):
    return (frame*rate+FPS//2)//FPS

def spans(mask):
    edges=np.flatnonzero(np.diff(np.r_[False,mask,False]))
    return [(int(a),int(b)) for a,b in edges.reshape(-1,2)]

def average_db(a):
    return db(rms(a))

def native(path,count,rate):
    with wave.open(str(path),"rb") as f:
        expected=(2,2,rate,clock(count,rate),"NONE")
        if f.getparams()[:5]!=expected:
            raise ValueError(f"{path.name} expected PCM16 stereo at {rate} Hz, {expected[3]} samples. Read {f.getparams()[:5]}")
        data=f.readframes(expected[3])
    if len(data)!=4*expected[3]:
        raise ValueError(f"{path.name} has truncated sample data")
    return np.frombuffer(data,"<i2").reshape(-1,2).astype(np.float32)/32768.

def tsv(path,fields):
    rows=csv.DictReader(header(path).splitlines(),delimiter="\t")
    if rows.fieldnames!=fields.split():
        raise ValueError(f"Unexpected {path.name} fields {rows.fieldnames}")
    for j,r in enumerate(rows,2):
        if None in r or not all(r.values()):
            raise ValueError(f"Missing or surplus {path.name} field on line {j}")
        yield r

def markers(folder,count,room_only=False):
    previous=-1
    crypt=[]
    for r in tsv(folder/"Crypt.tsv","frame sample cue variant"):
        f,s,v=int(r["frame"]),int(r["sample"]),int(r["variant"])
        k=r["cue"].lower()
        if k not in ROOM_KEYS:raise ValueError(f"Unknown Crypt cue {k}")
        if not (0<=s<count*SPF and previous<=s and f==s//SPF):
            raise ValueError(f"Crypt marker {k} frame {f} has an invalid or reversed sample {s}")
        if k!="distant" and s!=f*SPF:
            raise ValueError(f"Crypt marker {k} frame {f} is {s-f*SPF} samples off its frame boundary")
        if (k in ("speech","space","reveal","step") and v not in (0,1)) or v<0:
            raise ValueError(f"Invalid {k} variant {v}")
        previous=s
        crypt.append(dict(frame=f,sample=s,kind=k,variant=v))
    if not crypt:raise ValueError("Empty Crypt marker table")
    if room_only:return crypt,[]
    yard=[]
    previous=-120
    for r in tsv(folder/"Yard.tsv","frame kind actor weapon spell frames"):
        f,n=int(r["frame"]),int(r["frames"])
        if not (previous<=f<count and 0<n<=320000):
            raise ValueError(f"Invalid or reversed Yard cue {r['kind']} frame {f}, duration {n}")
        if r["actor"] not in ("0","1"):raise ValueError(f"Invalid Yard actor {r['actor']} at frame {f}")
        previous=f
        yard.append(dict(frame=f,kind=r["kind"].lower(),samples=n,actor=int(r["actor"])))
    if not crypt or not yard:raise ValueError("Empty audio marker table")
    return crypt,yard

def timeline(log,count):
    rows=[s.strip().lower() for s in log.splitlines() if s.strip()]
    validation=[]
    if not rows or rows[-1]!="complete=1" or "pass the bell below" not in rows:
        validation.append("The chapter log lacks a successful ending")
    validation.extend(s for s in rows if s.startswith("failed"))
    scenes=[]
    victories={}
    approach=None
    for line in rows:
        if line.startswith("scene "):
            m=re.fullmatch(r"scene step=(\d+) verdict=(\d+) room=(\w+) names=(\d+) frame=(\d+)",line)
            if not m:raise ValueError("Malformed scene marker "+line)
            step,verdict,names,f=map(int,(m[1],m[2],m[4],m[5]))
            if step!=len(scenes)+1 or not (0<=f<count) or (scenes and scenes[-1]["frame"]>=f):
                raise ValueError("Unordered or missing scene "+line)
            if m[3]!=("nave" if step<=2 else "crypt"):validation.append("Unexpected room "+line)
            if not (0<=names<=7) or (scenes and scenes[-1]["names"]&names!=scenes[-1]["names"]):
                validation.append("Name count regressed "+line)
            if verdict not in (1,2) or (scenes and verdict!=scenes[0]["verdict"]):
                validation.append("Inconsistent verdict "+line)
            scenes.append(dict(step=step,frame=f,room=m[3],verdict=verdict,names=names))
        elif line.startswith("pass battle "):
            m=re.fullmatch(r"pass battle step=(\d+) kills=(\d+) hp=([0-9.]+)",line)
            if not m:raise ValueError("Malformed victory marker "+line)
            step=int(m[1])
            if step!=len(scenes) or step in victories or int(m[2])<1 or float(m[3])<=0.:
                validation.append("Unconfirmed victory "+line)
            victories[step]=int(m[2])
        else:
            m=re.fullmatch(r"pass (\d+) approach the church with residents",line)
            if m:approach=int(m[1])
    if len(scenes)!=8:raise ValueError(f"Expected eight chapter scenes, got {len(scenes)}")
    if set(victories)!={2,4,6}:validation.append("Expected three battle victories in scenes 2, 4 and 6")
    return scenes,victories,approach,validation

def cue_checks(rows,combat,scenes,kills,sound,fx,errors,warnings):
    by=lambda k:[x for x in rows if x["kind"]==k]
    def prior(k,f):
        return next((e["variant"] for e in reversed(by(k)) if e["frame"]<=f),None)
    starts={r["step"]:r["frame"] for r in scenes}
    chapters=[e for e in by("chapter") if e["variant"]>0]
    changes={e["variant"]:e["frame"] for e in chapters}
    if [e["variant"] for e in chapters]!=list(range(1,9)):
        errors.append("Crypt.tsv must change to chapters 1 through 8 in order")
    for r in scenes:
        step,f=r["step"],r["frame"]
        g=changes.get(step)
        r["audio_frame"]=g
        r["offset_frames"]=None if g is None else g-f
        # The first chapter already exists behind the muted ledger and valley.
        if g is None or (abs(g-f)>1 and not (step==1 and g<f)):
            errors.append(f"Scene {step} at {f} disagrees with its chapter marker {g}")
        for key,value in (("space",int(step>=3)),("reveal",int(4<=step<=6)),("speech",1)):
            if prior(key,f+1)!=value:
                errors.append(f"Scene {step} expects {key}={value} at frame {f}")
        if sum(e["frame"]<f for e in by("tag"))!=r["names"].bit_count():
            errors.append(f"Scene {step} name ledger and tag count disagree at frame {f}")
    if [e["variant"] for e in by("tag")]!=[1,2,3]:
        errors.append("Expected exactly three timber tag cues, numbered 1 to 3")
    for kind,step in (("seal",4),("bell",6),("resolve",8)):
        marks=by(kind)
        if len(marks)!=1 or abs(marks[0]["frame"]-starts[step])>1:
            errors.append(f"Expected {kind} at the transition to scene {step} near frame {starts[step]}")
    for k,v,step in (("space",1,3),("reveal",1,4),("reveal",0,7),("speech",1,1)):
        if not any(abs(e["frame"]-starts[step])<=1 and e["variant"]==v for e in by(k)):
            errors.append(f"Missing {k} transition to {v} in scene {step}")
    checks=[]
    for step in (2,4,6):
        a,b=starts[step],starts[step+1]
        lost=[e["frame"] for e in by("loss") if a<=e["frame"]<b]
        last=lost[-1]+1 if lost else a
        won=[e["frame"] for e in by("win") if last<=e["frame"]<=b+1]
        hits=[e["frame"] for e in combat if e["kind"] in HITS and a<=e["frame"]<=b]
        if len(won)!=kills.get(step,0) or not won or abs(won[-1]-b)>1:
            errors.append(f"Scene {step} win cues {won} do not match {kills.get(step)} kills ending at {b}")
        if fx is not None and not hits:errors.append(f"No Yard contacts in battle {step}")
        if not any(e["variant"]==0 and a<=e["frame"]<b for e in by("speech")):
            errors.append(f"Dialogue duck never released in battle {step}")
        checks.append(dict(scene=step,falls=won,losses=lost,contacts=hits))
    cues=[]
    for row in rows:
        if row["kind"] not in {"bell","tag","resolve","seal","win","loss","step"}:continue
        i=row["sample"];seg=sound[i:i+6*SPF]
        value=average_db(seg)
        if value<-76:errors.append(f"Crypt {row['kind']} at frame {row['frame']} has no audible signal")
        cues.append(dict(bus="Crypt",frame=row["frame"],event=row["kind"],post_rms_dbfs=value))
    for row in combat:
        f=row["frame"]
        if row["kind"] not in HITS or f<0:continue
        seg=fx[clock(f,32000):clock(f+5,32000)]
        value=average_db(seg)
        if value<-75:errors.append(f"Yard {row['kind']} at frame {f} has no audible signal")
        cues.append(dict(bus="Yard",frame=f,event=row["kind"],post_rms_dbfs=value))
    if not any(e["kind"]=="step" for e in rows):warnings.append("No walk step markers were captured")
    return checks,cues

def four_x_peak(x,rate):
    # FIR interpolation in overlapping blocks, never insert an artificial
    # zero at a scene edge or materialize a four-times copy of a whole film.
    best=0.;where=0
    for start in range(0,len(x),rate*2):
        end=min(len(x),start+rate*2)
        a,b=max(0,start-96),min(len(x),end+96)
        part=resample_poly(x[a:b],4,1,axis=0)
        wave4=np.abs(part[4*(start-a):4*(end-a)])
        highest=float(np.max(wave4))
        if highest>best:
            best=highest
            where=start+int(np.argmax(wave4))//2/4.
    return best,math.floor(where*FPS/rate)

def profile(x,rate,label,errors,warnings,quick=False):
    if not np.isfinite(x).all():raise ValueError("Invalid audio value in "+label)
    left,right=x[:,0],x[:,1]
    strength=rms(x);l,r=rms(left),rms(right)
    side=rms((left-right)*.5)
    mid=rms((left+right)*.5)
    corr=float(np.mean(left*right,dtype=np.float64))/max(1.e-16,l*r)
    mono_change=db(mid/max(1.e-10,strength))
    imbalance=db(max(l,r)/max(1.e-10,min(l,r)))
    p=np.abs(x)
    peak=float(p.max())
    peak_frame=(int(p.argmax())//2)*FPS//rate
    del p
    total=int(np.count_nonzero(x>=32767/32768.)+np.count_nonzero(x<=-1.))
    if not quick:tp,frame=four_x_peak(x,rate)
    else:tp,frame=peak,peak_frame
    dc=[float(np.mean(channel,dtype=np.float64)) for channel in (left,right)]
    if min(l,r)<.00002:errors.append(label+" has a missing or silent channel")
    if side<1.e-6:errors.append(label+" is dual mono")
    if strength>1.e-5 and mid<.00001:errors.append(label+" cancels in mono")
    elif mono_change<-3.5:warnings.append(f"{label} loses {-mono_change:.1f} dB in mono")
    if imbalance>6:warnings.append(f"{label} has {imbalance:.1f} dB channel imbalance")
    if max(map(abs,dc))>.005:warnings.append(label+" has significant DC offset")
    if total and label!="Sum":errors.append(f"{label} has {total} full-scale channel samples")
    if tp>=1.:
        warnings.append(f"{label} reaches {db(tp):+.2f} dB at frame {frame} before mastering")
    return dict(rate_hz=rate,samples_per_channel=len(x),rms_dbfs=db(strength),
                channel_rms_dbfs=[db(l),db(r)],dc=[round(v,7) for v in dc],
                correlation=round(corr,4),mono_change_db=mono_change,
                peak_dbfs=db(peak),peak_frame=peak_frame,full_scale_samples=total,
                estimated_peak_4x_dbtp=None if quick else db(tp),interpolated_frame=None if quick else frame,
                gain_to_ceiling=min(1.,round(CUT/max(tp,1.e-9),6)))

def levels(x,count,rate):
    # The yard's frame lengths alternate between 1066 and 1067 samples.
    # Cumulative exact rounding avoids a steadily increasing time error.
    idx=(np.arange(count+1,dtype=np.int64)*rate+FPS//2)//FPS
    energy=np.add.reduceat(np.sum(x*x,axis=1),idx[:-1],dtype=np.float64)
    power=np.sqrt(energy/(2*np.diff(idx)))
    top=np.maximum.reduceat(np.max(np.abs(x),axis=1),idx[:-1])
    return power,top

def gaps(x,rate,count,label,start,errors,stop=None):
    # Rounded 10 ms boundaries support either native clock.
    n=rate//100
    limited=x[:len(x)//n*n].reshape(-1,n,2)
    silent=np.max(np.abs(limited),axis=1)<=1./32768
    result=[]
    if stop is None:stop=count
    for c in range(2):
        for a,b in spans(silent[:,c]):
            if b-a<3:continue
            if label=="Crypt" and b>start*100/FPS+2 and a<stop*100/FPS-2:
                errors.append(f"Crypt channel {'LR'[c]} dropout from {a*.01:.2f} to {b*.01:.2f} seconds")
    for a,b in spans(silent.all(axis=1)):
        if b-a<3:continue
        end=min(count,(b*FPS+99)//100)
        kind="opening" if b<=start*100/FPS+2 else "city return" if a>=stop*100/FPS-2 else "between events" if label=="Yard" else "dropout"
        result.append(dict(from_s=round(a*.01,2),until_s=round(b*.01,2),
                           from_frame=a*FPS//100,until_frame=end,kind=kind))
    return result

def junction(x,f,rate):
    k=clock(f,rate)
    n=rate//5
    before=x[max(0,k-n):k]
    after=x[k:k+n]
    if not len(before) or not len(after):return None
    jump=float(np.max(np.abs(after[0]-before[-1])))
    local=np.diff(x[max(0,k-rate//100):k+rate//100],axis=0)
    surrounding=float(np.percentile(np.abs(local),99.7))
    return dict(before_dbfs=average_db(before),after_dbfs=average_db(after),
                boundary_delta_dbfs=db(jump),suspicious=bool(jump>.05 and jump>6.*surrounding))

def valley_timeline(log,count):
    lines=[s.strip().lower() for s in log.splitlines() if s.strip()]
    if not lines or lines[-1]!="complete=1" or "pass valley cycle" not in lines:
        raise ValueError("Incomplete Valley rehearsal")
    names=["approach the church with residents","daylight street","valley closes at dusk and the dead emerge","dawn reopens the valley"]
    frames=[]
    for title in names:
        found=[int(m[1]) for line in lines if (m:=re.fullmatch(r"pass (\d+) "+re.escape(title),line))]
        if len(found)!=1 or not (0<=found[0]<count) or (frames and frames[-1]>=found[0]):
            raise ValueError("Invalid Valley marker "+title)
        frames.append(found[0])
    return ([dict(step=i+1,frame=frame,label=title) for i,(frame,title) in enumerate(zip(frames[1:],["Day","Dusk","Dawn"]))],
            {},frames[0],[s for s in lines if s.startswith("failed")])

def inspect(folder,quick=False,rehearsal=False):
    required=[f for f in FILES if not (rehearsal and f.startswith("Yard."))]
    stats={file:(folder/file).stat() for file in required}
    stamp=header(folder/"stamps.tsv").split()
    accepted={"testchapter","valley"} if rehearsal else {"thebell"}
    if len(stamp)!=3 or stamp[0].lower() not in accepted or stamp[1]!="120":
        raise ValueError("Expected "+" or ".join(sorted(accepted))+" and the 120 frame warm-up in stamps.tsv")
    valley=stamp[0].lower()=="valley"
    count=int(stamp[2])
    if not 1<=count<=(7200 if rehearsal else 3600):raise ValueError(f"Invalid duration of {count} frames")
    log=header(folder/"result.txt")
    scenes,kills,approach,errors=(valley_timeline if valley else timeline)(log,count)
    crypt,yard=markers(folder,count,rehearsal)
    sound=native(folder/"Crypt.wav",count,RATE)
    fx=None if rehearsal else native(folder/"Yard.wav",count,32000)
    warnings=[];stop=count
    if valley:
        battles=[];cues=[]
        if not any(e["kind"]=="step" for e in crypt):errors.append("No valley walking audio")
        if any(e["kind"] in {"bell","seal","tag","resolve","loss","win"} or
               (e["kind"] in {"space","reveal","speech"} and e["variant"]) for e in crypt):
            errors.append("Interior or combat audio leaked into the Valley rehearsal")
    else:
        if rehearsal:
            # TestChapter deliberately returns to the street after the
            # epilogue. Its last silent frames carry the default scene.
            resets=[e["frame"] for e in crypt if e["kind"]=="chapter" and e["variant"]==1 and e["frame"]>scenes[-1]["frame"]]
            if len(resets)!=1:errors.append("Missing single TestChapter return to the city")
            else:
                stop=resets[0]
                if np.any(sound[clock(stop):]):errors.append("TestChapter audio leaked after return")
        battles,cues=cue_checks([e for e in crypt if e["frame"]<stop],yard,scenes,kills,sound,fx,errors,warnings)
    # The shot master's exact 3:2 conversion. The rounding surplus at the
    # end is at most one sample. Neither bus is time stretched or normalized.
    raw={"Crypt":(sound,RATE)}
    if fx is not None:
        summed=resample_poly(fx,3,2,axis=0)[:count*SPF]
        if summed.shape!=sound.shape:raise ValueError("The two sample clocks could not align")
        summed+=sound
        raw.update(Yard=(fx,32000),Sum=(summed,RATE))
    meters={};frames={}
    for label,(pcm,hz) in raw.items():
        meters[label]=profile(pcm,hz,label,errors,warnings,quick)
        frames[label]=levels(pcm,count,hz)
    active=np.flatnonzero(frames["Crypt"][1]>2./32768.)
    start=int(active[0]) if len(active) else count
    # Rehearse checks the valley five ticks after entry. Treat intentional
    # silence on the preceding ledger as pre-roll, never as a broken stem.
    if start>scenes[0]["frame"] or (approach is not None and start>approach+1):
        errors.append(f"Crypt audio starts late at frame {start}")
    if approach is not None and abs(start-(approach-5))>2:
        warnings.append(f"First sound at frame {start}, valley expected around {approach-5}")
    if start<stop and np.any(frames["Crypt"][0][start:stop]<.00016):
        for a,b in spans(frames["Crypt"][0]<.00016):
            if start<=a<stop and b-a>=2:errors.append(f"Crypt is nearly silent in frames {a} through {b-1}")
    pauses={k:gaps(x,hz,count,k,start,errors,stop) for k,(x,hz) in raw.items() if k!="Sum"}
    dialog=np.zeros(count,dtype=bool)
    for e in crypt:
        if e["kind"]=="speech":dialog[e["frame"]:]=bool(e["variant"])
    for j,scene in enumerate(scenes):
        a=scene["frame"]
        b=scenes[j+1]["frame"] if j+1<len(scenes) else stop
        scene["end_exclusive"]=b
        scene["speech_frames"]=int(dialog[a:b].sum())
        scene["levels"]={}
        for label,(x,hz) in raw.items():
            segment=x[clock(a,hz):clock(b,hz)]
            change=junction(x,a,hz)
            if change and change["suspicious"]:
                warnings.append(f"{label} has an abrupt transition at frame {a}")
            scene["levels"][label]=dict(rms_dbfs=average_db(segment),
                        peak_dbfs=db(np.max(np.abs(segment))),transition=change)
    available=(np.arange(count)>=start)&(np.arange(count)<stop)
    voiced=frames["Crypt"][0][dialog&available]
    open_air=frames["Crypt"][0][(~dialog)&available]
    dialogue=dict(spans=[dict(first=a,end_exclusive=b) for a,b in spans(dialog)],
                  median_speech_dbfs=db(np.median(voiced)) if len(voiced) else None,
                  median_other_dbfs=db(np.median(open_air)) if len(open_air) else None,
                  note="Measured levels reflect the music, actions and ambience present in each scene.")
    hashes={file:checksum(folder/file) for file in required}
    for file,before in stats.items():
        after=(folder/file).stat()
        if (before.st_size,before.st_mtime_ns)!=(after.st_size,after.st_mtime_ns):
            errors.append(file+" changed while the check was running")
    report=dict(status="fail" if errors else "review" if warnings else "pass",
        shot=stamp[0],fps=FPS,frames=count,seconds=round(count/FPS,4),warmup=int(stamp[1]),
        scope="rehearsal_crypt_only" if rehearsal else "two_stems",
        first_sound_frame=start,active_end_exclusive=stop,stems=meters,pauses=pauses,scene_transitions=scenes,
        battles=battles,cues=cues,dialogue=dialogue,source_sha256=hashes,
        errors=errors,warnings=warnings,
        measurement=("Single-stem rehearsal. Does not validate Yard combat or a release mix. " if rehearsal else
            "Dry stereo PCM. Sum uses unity gain, Yard resampled to 48 kHz. ")+"No Room bus. dB floor is -120. Pauses require at least 30 ms. "+
            ("Quick mode omits interpolation." if quick else "Inter-sample peaks use four-times FIR interpolation."))
    return report,frames,dialog

def chart(report,frames,dialog,label):
    left,width=118,1220
    single=report["scope"]=="rehearsal_crypt_only"
    height=376 if single else 750
    scale=width/report["frames"]
    x=lambda t:left+scale*t
    def txt(a,b,s,color="#ced9dd",size=15,anchor="start"):
        return f'<text x="{a:.1f}" y="{b}" font-size="{size}" fill="{color}" text-anchor="{anchor}">{html.escape(str(s))}</text>'
    lines=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1380" height="{height}" viewBox="0 0 1380 {height}" font-family="Segoe UI, sans-serif">',
           f'<rect width="1380" height="{height}" fill="#101820"/>',txt(32,44,report["shot"]+"   /   Native audio",size=25),
           txt(32,74,label+"     ·     "+str(report["frames"])+" frames at 30 fps     ·     "+report["status"].upper(),size=16),
           txt(1338,45,"RMS in color     ·     Sample peaks in white     ·     Dialogue shaded",size=14,anchor="end")]
    for a,b in spans(dialog):
        lines.append(f'<rect x="{x(a):.2f}" y="113" width="{(b-a)*scale:.2f}" height="{height-202}" fill="#21313d"/>')
    for scene in report["scene_transitions"]:
        a=x(scene["frame"])
        lines.append(f'<path d="M{a:.2f} 113V{height-89}" stroke="#637281" stroke-dasharray="4 5"/>')
        lines.append(txt(a+3,104,scene.get("label","S"+str(scene["step"])),"#c9e3eb",13))
    for i,(k,color) in enumerate((("Crypt","#55c7bf"),("Yard","#edb45c"),("Sum","#ad9aec"))):
        if k not in frames:continue
        top=118+i*187
        y=lambda d:top-min(0.,max(-72.,d))*1.94
        lines.append(txt(25,top+53,k,color,18))
        for d in (0,-24,-48,-72):
            lines.append(txt(left-9,round(y(d)+5),d,"#a7b9c5",12,"end"))
            lines.append(f'<path stroke="#3b4a55" stroke-width=".8" d="M{left} {y(d):.1f}H{left+width}"/>')
        for j,series in enumerate(frames[k]):
            points=" ".join(f"{x(n):.1f},{y(float(v)):.1f}" for n,v in enumerate(20*np.log10(np.maximum(1.e-6,series))))
            if not j:lines.append(f'<polygon fill="{color}" opacity=".8" points="{left},{y(-72):.1f} {points} {left+width},{y(-72):.1f}"/>')
            else:lines.append(f'<polyline stroke="#e1e9eb" stroke-width="1" fill="none" points="{points}"/>')
        m=report["stems"][k]
        note=f'RMS {m["rms_dbfs"]:.1f} dBFS     ·     Peak {m["peak_dbfs"]:.1f} dBFS     ·     Mono {m["mono_change_db"]:+.1f} dB'
        if m["estimated_peak_4x_dbtp"] is not None:note+=f'     ·     Estimated {m["estimated_peak_4x_dbtp"]:.1f} dBTP'
        lines.append(txt(left,top+160,note,color,14))
    stride=10 if report["frames"]>1800 else 5 if report["frames"]>600 else 2
    for t in range(0,report["frames"]//FPS+1,stride):
        lines.append(txt(x(t*FPS),height-54,f"{t}s","#a7b9c5",14,"middle"))
    footer="Rehearsal only    ·    Crypt at 48 kHz    ·    Combat bus excluded" if single else "Unmastered    ·    Crypt at 48 kHz, Yard at 32 kHz    ·    Sum at 48 kHz and unity gain    ·    No device audio"
    lines.append(txt(32,height-22,footer,size=14))
    return "\n".join(lines+["</svg>"])

def save(folder,name,quick,rehearsal=False):
    OUT.mkdir(parents=True,exist_ok=True)
    if not re.fullmatch(r"[A-Za-z0-9_][-A-Za-z0-9_.]{0,85}",name):
        raise ValueError("Use a short filename for --name")
    target=OUT/(name+".json")
    try:
        report,series,dialog=inspect(folder,quick,rehearsal)
    except (wave.Error,EOFError,OSError,ValueError,csv.Error) as e:
        report=dict(status="fail",errors=[str(e) or type(e).__name__],warnings=[])
    else:
        (OUT/(name+".svg")).write_text(chart(report,series,dialog,name),encoding="utf8")
        with (OUT/(name+".csv")).open("w",newline="",encoding="utf8") as target_csv:
            w=csv.writer(target_csv)
            w.writerow(["frame","seconds","speech"]+[k+"_"+stat+"_dbfs" for k in series for stat in ("rms","peak")])
            for f in range(report["frames"]):
                w.writerow([f,round(f/FPS,5),int(dialog[f])]+[db(track[f]) for k in series for track in series[k]])
    target.write_text(json.dumps(report,indent=2,allow_nan=False)+"\n",encoding="utf8")
    return report,target

def resolve_capture(path,rehearsal):
    """Use the same two profile layouts as yard_reel.find_group."""
    district=HERE.parent
    shots=("TestChapter","Valley") if rehearsal else ("TheBell",)
    folder=path.resolve()
    if (folder/"stamps.tsv").is_file() or (folder/"Crypt.wav").is_file():return folder
    group=folder.name
    if not folder.is_dir() and path.parent==Path(".") and re.fullmatch(r"[a-zA-Z0-9_-]+",group):
        folder=district/"Checks"/"Yard"/group
    options=[]
    for tag in shots:
        if folder.name.lower()==tag.lower():
            nested=folder/"Saved"/"DistrictReview"/"Yard"/folder.parent.name/tag
            if nested.is_dir():options.append(nested)
        else:
            direct=folder/tag
            suffix=Path("Saved")/"DistrictReview"/"Yard"/group/tag
            if (direct/suffix).is_dir():options.append(direct/suffix)
            elif (direct/"stamps.tsv").is_file():options.append(direct)
            elif folder.parent==district/"Checks"/"Yard" and (district/suffix).is_dir():
                options.append(district/suffix)
    if len(options)>1:raise ValueError("Both rehearsals are present. Specify the shot folder.")
    return options[0] if options else folder

def main():
    ap=argparse.ArgumentParser(description="Inspect the original Crypt and Yard stems against TheBell film markers.")
    ap.add_argument("folder",type=Path,help="Folder containing both stem pairs, result.txt and stamps.tsv, or its capture group name.")
    ap.add_argument("--name",help="Short report name, without extension. Defaults to capture group.")
    ap.add_argument("--quick",action="store_true",help="Omit the four-times peak estimate.")
    ap.add_argument("--rehearsal",action="store_true",help="Inspect Crypt.wav alone for TestChapter or Valley. Disabled for TheBell.")
    args=ap.parse_args()
    try:folder=resolve_capture(args.folder,args.rehearsal)
    except ValueError as e:ap.error(str(e))
    base=folder.parent.name if folder.name.lower()=="thebell" else folder.name
    if args.rehearsal and folder.name.lower() in ("testchapter","valley"):base=folder.parent.name+"-"+folder.name
    name=args.name or re.sub(r"[^A-Za-z0-9_.-]","_",base).strip(".-")[:78] or "TheBell"
    try:report,target=save(folder,name,args.quick,args.rehearsal)
    except (ValueError,OSError) as e:ap.error(str(e))
    print("REHEARSAL CRYPT ONLY" if args.rehearsal else "TWO STEMS",report["status"].upper(),target)
    if "frames" in report:
        print(f'{report["frames"]} frames, active from {report["first_sound_frame"]}, {len(report["cues"])} event windows')
        for k,m in report["stems"].items():
            print(f'{k:5s}  {m["rms_dbfs"]:6.2f} dBFS RMS   {m["peak_dbfs"]:6.2f} peak   {str(m["estimated_peak_4x_dbtp"]):>6} est. dBTP   {m["mono_change_db"]:+5.2f} dB mono')
        if "Sum" in report["stems"]:print('Gain ceiling for sum',report["stems"]["Sum"]["gain_to_ceiling"])
    for k in ("errors","warnings"):
        for line in report[k][:12]:print(k.upper(),line)
    return int(bool(report["errors"]))

if __name__=="__main__":
    sys.exit(main())
