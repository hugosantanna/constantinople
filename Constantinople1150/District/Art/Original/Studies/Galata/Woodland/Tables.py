"""Numeric controls correspond to the editable vector sheets."""
from Grove import *
def tables():
    save_csv('Planting.csv',['id','kind','u','v','z','height_m','crown_u','crown_v','crown_radius_m','bole_diameter_m','leaf_base_m','station_m','right_offset_m','scope','clip_at_v_minus_688_5'],[
      [t['id'],t['kind'],*t['p'],t['z'],t['h'],*t['co'],t['r'],t['db'],t['under'],t['st'],t['d'],'backwood' if t['id'] in far_ids else ('grove' if t['id'][0]=='G' else 'approach'),int(t['id'] in ['O008','H008'])] for t in trees+outer])
    (BASE/'RockyGaps.json').write_text(json.dumps(gaps,indent=1)+'\n',encoding='utf-8')
    routes=[]
    for name,path in trails.items():
        cum=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
        for i in [*range(0,len(cum)-1,8),len(cum)-1]:
            routes.append([name,cum[i],*path[i],project(path[i]),4.0 if name=='Summit' else 1.60,3.60 if name=='Summit' else 2.40])
    save_csv('GrovePaths.csv',['name','station_m','u','v','z','width_m','clear_height_m'],routes)
    from Sections import finish
    save_csv('Section-A.csv',['right_m','u','v','ground_z','design_z'],[
      [d,*xy(cut,d),z(cut,d),z(cut)+finish(d)] for d in sorted(set([-11.4,-8.1,-4.9,-3.8,-3.25,-3.05,-2.60,-2.15,-2,-1.5,0,1.5,2,3.8,4.75,8.5,10.75]+list(ds[(ds>=-11)&(ds<=10)])))])
    save_csv('Bank.csv',['station_m','bank_run','toe_u','toe_v','toe_z','cap_z','swale_invert_u','swale_invert_v','swale_invert_z'],[
      [a,next((i+1 for i,(lo,hi) in enumerate(cfg['bank']['runs']) if lo<=a<=hi),0),*xyz(a,-3.25),z(a,-3.25)+.58,*xy(a,-2.6),z(a)-.0755] for a in np.arange(460,498.01,.5)])
    save_csv('Protection.csv',['id','type','u','v','z','nearest_alignment_m','station_m','action'],[[w['id'],w['type'],*w['p'],w['z'],w['margin'],w['st'],'retain' if w['type'].startswith('DistantTree') else ('move from reserve' if w['margin']<2 else 'verify foliage and move only if it overlaps')] for w in mature+moves]+[['B49','SykaiBush0',222.8023,-767.5252,float(project([222.8023,-767.5252])),horse_axis.query([222.8023,-767.5252])[0],None,'verify summit path foliage']])
if __name__=='__main__':tables()
