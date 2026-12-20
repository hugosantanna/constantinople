"""Check the geometry and collision records exported for Unreal.

Standard library only, also used by verify.py on a clean checkout.
"""
from hashlib import sha256
import json


def matches_piece(name,info,payload,signature):
    def stamp(row):
        h=sha256(json.dumps(row,sort_keys=True).encode())
        h.update(payload)
        return h.hexdigest()

    # The pier's wet contact table is stored outside the rendered mesh.
    if name=='TimberPier' and 'wetSupports' in info:
        if stamp({k:v for k,v in info.items() if k!='wetSupports'})==signature:
            return True
    # The generators append hulls to a previously signed mesh. Ships use
    # a single point cloud. Wares and their broken pieces use a list.
    if 'convex' in info:
        cloud=info['convex']
        if name in ('LittleCoaster','MarketSkiff0','MarketSkiff1','MarketSkiff2'):
            if len(cloud)!=1:
                return False
            cloud=cloud[0]
        elif not name.startswith(('Ware_','Sherd_')):
            return stamp(info)==signature
        original=stamp({k:v for k,v in info.items() if k!='convex'})
        combined=original+json.dumps(cloud,separators=(',',':'))
        if sha256(combined.encode()).hexdigest()==signature:
            return True
    # A joined mesh includes its final collision metadata in one pass.
    return stamp(info)==signature
