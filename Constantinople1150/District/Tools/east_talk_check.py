"""Match bilingual replies and local directions to actual First Hill visits.

C++ compares the immutable first marker in centimetres, not the changing
location of a person. Roster insertions and costume changes are harmless.
A moved or copied appointment should fail this check and prompt a review.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import struct


DISTRICT = Path(__file__).resolve().parents[1]
DUTIES = DISTRICT/'Source/Regia/EastTalk.inl'
PAIR = r'\{TEXT\("([^"\n]+)"\),TEXT\("([^"\n]+)"\)\}'
ENTRY = re.compile(r'^    \{(-?\d+),(-?\d+),(-?\d+),(East[A-Za-z]+),'+PAIR+
                   r', \{ // ([^\n]+)\n        '+PAIR+r',\n        '+PAIR+
                   r'\n    \}\},$',re.M)
AREAS = re.compile(r'^constexpr FLine (East[A-Za-z]+)\[3\]=\{\n    '+PAIR+
                   r',\n    '+PAIR+r',\n    '+PAIR+r'\n\};$',re.M)


def table():
    source = DUTIES.read_text(encoding='utf8')
    found = ENTRY.findall(source)
    places = AREAS.findall(source)
    assert (len(found)+len(places))*6==source.count('TEXT(')
    assert len(found)==source.count('    }},')
    assert len(found)>=80
    assert {r[3] for r in found}=={p[0] for p in places}
    lines = set()
    for area,*prompts in places:
        for message in prompts:
            assert message==message.strip() and 1<len(message)<=74,(area,message)
            assert message not in lines,(area,message)
            lines.add(message)
    for x,y,z,area,label,rotulo,task,first,primeira,again,outra in found:
        for message in (first,primeira,again,outra):
            assert message == message.strip() and 1<len(message)<=74,(task,message)
            assert message not in lines,(task,message)
            lines.add(message)
        assert max(len(label),len(rotulo))<=28,(label,rotulo)
        yield (int(x),int(y),int(z)),task


def check(folder):
    duty = list(table())
    data = json.loads((folder/'Activity.json').read_bytes())['residents']
    visits = (folder/'Scene/Visits.regiapath').read_bytes()
    fmt,n = struct.unpack_from('<2i',visits)
    assert fmt==115081
    places = []
    pos = 8
    for i in range(n):
        model,_,flags,stops = struct.unpack_from('<4i',visits,pos)
        marker = struct.unpack_from('<3f',visits,pos+44)
        places.append((marker,model,flags,stops))
        pos+=44+20*stops
    touched = set()
    kinds = Counter()
    moving = watch = 0
    for xyz,task in duty:
        def near(point):
            return all(abs(a-b)<=.55 for a,b in zip(xyz,point))
        matches = [row for row in data if near([c*100 for c in row['points'][0][:3]])]
        assert len(matches)==1 and matches[0]['task']==task,(task,xyz,[r['task'] for r in matches])
        r = matches[0]
        cooked = [(i,p) for i,p in enumerate(places) if near(p[0])]
        assert len(cooked)==1,(task,xyz,cooked)
        i,(_,model,flags,stops) = cooked[0]
        assert i not in touched and model==r['model'] and stops==len(r['points']),task
        assert ((flags>>2)&63)==0 and bool(flags&1)==r['day'],task
        touched.add(i)
        kinds[r['ward']]+=1
        moving+=stops>1
        watch+=not r['day']
    print(len(touched),'duties in',len(kinds),'groups,',moving,'moving,',watch,'also at dusk,',
          len(touched)*2+3*len(AREAS.findall(DUTIES.read_text(encoding='utf8'))),'replies per language')


if __name__=='__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--campaign',type=Path,default=DISTRICT/'Checks/Campaign')
    check(ap.parse_args().campaign)
