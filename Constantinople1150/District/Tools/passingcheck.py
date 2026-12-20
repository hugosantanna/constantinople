"""Compatibility exercise for the resident walking survey readers.

Run with the normal district Python after a bake. No production files are
written. The fixture covers a home at street zero and a raised second group.
"""
from io import BytesIO
from pathlib import Path
from struct import pack
from tempfile import TemporaryDirectory
from unittest.mock import patch
import sys

import numpy as np
from laneaudit import decode
import routines

sys.path.insert(0,str(Path(__file__).resolve().parents[2]/'Chronicle'/'Tools'))
from residents import visits


def route(x,y,z):
    return (pack('<4i7f',0,0,0,2,0.,1.,0.,1.,1.,1.,32.)+
            b''.join(pack('<5f',100*x+i,100*y,100*(z-.004),1.,32.) for i in (0.,25.)))


def packed(out,raised):
    z=np.zeros((150,350),np.float32)
    z[:,180:]=2.16
    np.savez(out/'MapAll.npz',x=0.,y=0.,unit=.1,z=z,reach=np.ones_like(z,bool))
    points=[(8.,7.,0.),(26.,7.,2.16)][:1+raised]
    homes=[(i,dict(datum=h,district=str(i),course=[(x,y,1.),(x+.25,y,1.)],name='Test',
                   seed=i,role='weaving',schedule={0:(1,90.),1:(2,0.)}))
           for i,(x,y,h) in enumerate(points)]
    with patch.object(routines,'OUT',out):
        floors=routines.local_ground(homes)
    start=pack('<i',len(points))+b''.join(route(*p) for p in points)+routines.timetable(homes)
    return start,floors


def check():
    with TemporaryDirectory() as d:
        for raised in (False,True):
            start,floors=packed(Path(d),raised)
            stream=pack('<i',115081)+start+floors
            cases=[stream]
            if not raised:
                # One zero-datum grid used to be written without count or Z.
                cases.append(pack('<i',115080)+start+floors[8:])
            for data in cases:
                assert len(decode(data))==len(visits(BytesIO(data),['Test']))==1+raised
            prefix=pack('<i',115081)+start
            for invalid in (stream[:-1],stream+b'x',prefix+pack('<i',65)+floors[4:],
                            prefix+floors[:4]+pack('<f',float('nan'))+floors[8:]):
                try:visits(BytesIO(invalid),['Test'])
                except (ValueError,RuntimeError):pass
                else:raise AssertionError('accepted broken floor survey')
    print('Passed single, legacy and raised street surveys and malformed data')


if __name__=='__main__':check()
