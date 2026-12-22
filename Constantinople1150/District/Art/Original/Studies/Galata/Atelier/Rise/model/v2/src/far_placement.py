import json,csv,collections
K=[0]+[k for k in (.15,.3,.45,.6,.7,.8,.9,1.) for _ in range(16)]
LAND=('GH:GH_Land','G:GoldenHorn','G:Sykai','G:Slopes','G:Peninsula')
H=json.load(open('inputs/FarHits.json'));out=[]
for r in csv.DictReader(open('inputs/FarTrees.csv')):
    h=H[r['key']];g=float(r['H']);c={n:z for n,j,z in h if j==0}
    foot=max([z for n,z in c.items() if n in LAND and n!='G:GoldenHorn'] or [g])
    low=min(z for n,j,z in h if n in('G:Sykai','GH:GH_Land') and K[j]<=.15)
    free=1.;who=set()
    for n,j,z in h:
        if n in LAND: continue
        lim=.12 if 'Lane' in n or 'Step' in n else .5
        if ('Lane' in n or 'Step' in n):
            if K[j]<=.15 and z>foot-.5: free=0;who.add(n)
        elif z>foot+lim:
            who.add(n)
            free=min(free,K[j]-.08 if K[j] else 0)
    st='placed' if free>=1 else 'narrowed' if free>=.68 else 'held'
    out.append(dict(key=r['key'],type=r['type'],foot_H=round(foot,3),low_H=round(low,3),scheduled_H=g,free=round(free,2),status=st,conflict='|'.join(sorted(who))))
    if st!='placed': print(out[-1])
print(collections.Counter(o['status'] for o in out),max(abs(o['foot_H']-o['scheduled_H']) for o in out),max(o['foot_H']-o['low_H'] for o in out))
w=csv.DictWriter(open('inputs/FarPlacement.csv','w',newline=''),out[0]);w.writeheader();w.writerows(out)
