"""Seeded households. Plot identities do not depend on the bake order.
The two maritime profiles are unplaced studies, using the same grammar.
Plans, thresholds, furnishings, households, probabilities and stops are
design choices. No census or claim about an individual's origin is implied.
"""
from pathlib import Path
from collections import Counter
from hashlib import blake2b
import random,json,math

RULES=Path(__file__).with_name('households.json')
GIVEN={
    'Gardener':('Petros','Ioannes','Stephanos','Kosmas','Menas'),
    'Cook':('Maria','Zoe','Anna','Eirene','Eudokia'),
    'Widow':('Martha','Thekla','Helenê','Euphemia','Marina'),
    'Cloth':('Ioanna','Sophia','Eugenia','Agathe','Kale'),
    'Spinner':('Anastasia','Euphrosyne','Eleni','Xene','Theodosia'),
    'Ceramist':('Zoe','Christina','Anastasia','Sophia','Maria'),
    'Tavern':('Nikolaos','Manuel','Andreas','Theodoros','Romanos'),
    'Potter':('Ioannes','Andronikos','Michael','Leon','Basileios'),
    'Courier':('Pavlos','Georgios','Demetrios','Isaak','Thomas'),
    'Clerk':('Gregorios','Niketas','Konstantinos','Markos','Symeon'),
    'Reader':('Dionysios','Basileios','Andreas','Leon','Ioannes'),
    'Guest':('Stephanos','Antonios','Manuel','Theodoros','Pavlos'),
}
PEOPLE={
    'vegetables':('Gardener','Cook','Widow'),
    'poultry':('Cook','Widow','Gardener'),
    'weaving':('Spinner','Cloth'),
    'pottery':('Ceramist','Potter'),
    'provisions':('Cook','Tavern','Clerk'),
    'shipping':('Courier','Clerk','Guest'),
    'cloth_trade':('Cloth','Clerk','Reader')
}
def read_rules():
    rules=json.loads(RULES.read_text('utf8'))
    if rules['schema']!=1 or rules['date']!=1150:raise ValueError('Household schema')
    return rules

def seed(*args):
    return int.from_bytes(blake2b('/'.join(map(str,args)).encode(),digest_size=8).digest(),'little')

def address(row):
    # Centimetre address of the surveyed plot, not an array index.
    return '%s_%d_%d'%(row['section'],round(row['origin'][0]*100),round(row['origin'][1]*100))

def design(row,profile=None,rules=None):
    rules=rules or read_rules()
    profile=profile or row['section']
    cfg=rules['profiles'][profile]
    key=address(row)
    controls=rules['plots'].get(key,{})
    salt=controls.get('variant',0)
    ident=seed(rules['seed'],key,profile,salt)
    w,d=row['width'],row['depth']
    space=w*d
    fields=rules['components']
    def roll(part,options,weights,valid=None):
        if len(options)!=len(weights) or any(v<0 for v in weights):raise ValueError(part+' weights')
        possible=[i for i,v in enumerate(weights) if v>0 and (not valid or valid(options[i]))]
        if not possible:raise ValueError(key+' no compatible '+part)
        if part in controls:
            if controls[part] not in [options[i] for i in possible]:raise ValueError(key+' incompatible '+part)
            return controls[part]
        return random.Random(seed(ident,part)).choices([options[i] for i in possible],[weights[i] for i in possible])[0]
    a,b,c=cfg['means']
    means=roll('means',list(rules['means']),[a*(1.6 if space<53 else .77 if space>72 else 1),b,c*(2.6 if space>72 else .4 if space<56 else 1)],lambda k:k!='wealthy' or space>=50)
    level=rules['means'][means]
    out=dict(key=key,profile=profile,means=means,variant=salt)
    # No poultry behind a shared party wall. The animal enclosure and
    # vegetable beds are made only on surveyed, open-air service strips.
    yard=bool(row.get('yard',False))
    valid=lambda v:(v not in ('vegetables','poultry') or yard) and (v not in ('shipping','cloth_trade') or 'landing' in cfg['anchors'])
    out['trade']=roll('trade',fields['trade'],cfg['trade'],valid)
    def fits(value):
        if value=='two_bays':return w>=8.43 and d>=7.07
        if value=='back_room':return d>=6.64
        if value=='side_bay':return w>=7.14
        return True
    out['plan']=roll('plan',fields['plan'],level['plan'],fits)
    out['fittings']=roll('fittings',fields['fittings'],level['fittings'])
    out['front']=roll('front',fields['front'],[u*v for u,v in zip(cfg['front'],level['front'])])
    out['roof']=roll('roof',fields['roof'],cfg['roof'])
    out['rhythm']=roll('rhythm',fields['rhythm'],cfg['rhythm'])
    out['floors']=roll('floors',[1,2,3],level['floors'],lambda v:v!=3 or w>7.9)
    out['members']=[]
    n=1+int(space>=70 and means!='modest')
    for i in range(n):
        uid=key+'_'+str(i+1)
        actor=random.Random(seed(ident,'person',i))
        models=PEOPLE[out['trade']] if not i else ('Reader','Clerk','Courier','Cloth','Tavern')
        options=[m for m in models if m not in [q['model'] for q in out['members']]]
        model=actor.choice(options)
        role=out['trade'] if not i else actor.choice(['errands','housework'])
        rhythm=out['rhythm'] if not i else actor.choice([k for k in fields['rhythm'] if k!=out['rhythm']])
        out['members'].append(dict(id=uid,name=actor.choice(GIVEN[model]),model=model,role=role,rhythm=rhythm,
            pace=round(actor.uniform(.86,1.12),4),scale=round(actor.uniform(.96,1.036),4),
            phase=round(actor.uniform(.02,.98),5),seed=seed(ident,'clock',i)%2147483647))
    return out

def assign(rows,rules=None):
    rules=rules or read_rules()
    used=set()
    for row in rows:
        profile=rules['profiles'].get(row['section'])
        if row['stage'] or not profile or profile['status']!='playable':continue
        if not row.get('door') or row['door']['face']!=0:continue
        # The back lane has garden walls and fruit trees in front. Pilot
        # frontage gardens face the broader lane immediately south of Mese.
        row['yard']=bool(row['door']['free']>=4.9 and row['width']>7.08)
        key=address(row)
        if key in used:raise ValueError('duplicate plot identity '+key)
        used.add(key)
        house=rules['locks'].get(key) or design(row,rules=rules)
        if house['key']!=key or house['profile']!=row['section']:raise ValueError('wrong address')
        if house['trade'] in ('poultry','vegetables') and not row['yard']:raise ValueError('no space for yard')
        row['household']=house
    return [row['household'] for row in rows if row.get('household')]

def typology(houses,rules=None):
    fields=(rules or read_rules())['components']
    return {k:dict(Counter(q[k] for q in houses)) for k in ['means',*fields]}
