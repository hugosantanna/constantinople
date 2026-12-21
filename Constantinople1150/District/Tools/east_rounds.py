"""Group independent walking checks without shortening a single route.

The native visitor loads the city once per group. Only the first stop of
each component walk may place the visitor. Budgets leave time under the
normal 700 s safety timeout. Each stop retains its original settling time.
"""
from math import dist
import json
from pathlib import Path


def groups(checks,folder):
    rows=json.loads((checks/'Campaign/UpperPalace.json').read_text('utf8'))['eastRoutes']
    batches=[]
    for name,row in rows.items():
        stops=json.loads((folder/(name+'.json')).read_text('utf8'))['stops']
        assert len(stops)==row['count'] and len(stops)>1,name
        assert all(s[7]==(j==0) for j,s in enumerate(stops)),name
        metres=sum(dist(a[1:4],b[1:4]) for a,b in zip(stops,stops[1:]))
        assert abs(row['metres']-metres)<.006,name
        estimate=metres/3.64+sum(s[6]+.953 for s in stops)
        if not batches or estimate+batches[-1]['estimate']>579.:
            batches.append(dict(stops=[],estimate=0.,routes=[],metres=0.))
        group=batches[-1]
        group['estimate']+=estimate
        group['metres']+=metres
        group['routes'].append(name)
        for s in stops:
            s[0]='_'+name+'_'+s[0].lstrip('_')
            group['stops'].append(s)
    assert sum(len(b['routes']) for b in batches)==len(rows)
    assert max(b['estimate'] for b in batches)<679.
    return {'EasternRound%02d'%i:b for i,b in enumerate(batches,1)}


def write(checks,folder):
    batches=groups(checks,folder)
    for name,b in batches.items():
        data=json.dumps(dict(stops=b['stops']),indent=1)
        (folder/(name+'.json')).write_text(data+'\n','utf8')
    return {k:dict(routes=b['routes'],count=len(b['stops']),metres=round(b['metres'],2))
            for k,b in batches.items()}


if __name__=='__main__':
    root=Path(__file__).resolve().parents[1]
    for k,b in write(root/'Checks',root/'Saved/DistrictReview').items():
        print(k,b['count'],b['metres'],*b['routes'])
