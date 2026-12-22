"""Regenerate the colour field used for the two perspectives prior to final path trimming.
This is retained only for the exact distribution of drawn brush marks in the colour plates.
FieldLimits, UseMask, Cover and Orchard always govern installation."""
import cover as c
from context import *
from shapely.ops import unary_union
# The path shifted behind the smaller roof once the two art plates were drawn.
# Keep the original random brush distribution by restoring the untrimmed centreline here.
a=c.paths[0]
q=[[-1299.05,-1357.33],[-1295.21,-1355.05],[-1290.72,-1355.66],c.cottages[0]['door']]
line=LineString(q);t=np.linspace(0,line.length,int(line.length*4)+1)
p=np.asarray([line.interpolate(s).coords[0]for s in t])
c.fork=unary_union([LineString(v).buffer(.6)for v in [np.array(a['xyz'])[:,:2],np.round(p,4)]])
c.zone=c.band.buffer(4).buffer(-.35).difference(c.lane.union(c.wall).union(c.fork))
c.base=verges.intersection(c.zone)
p,z,d,h,k,old,flow,dry=c.clusters()
assert len(p)==98055
np.savez_compressed(HERE/'BrushWeights.npz',XYH=np.round(np.c_[p,z],4).astype('f8'),top_agl=np.round(h,3).astype('f4'),type=k,old_verge=old,exposure=np.round(dry,3).astype('f4'),flow=np.round(flow,3).astype('f4'))
