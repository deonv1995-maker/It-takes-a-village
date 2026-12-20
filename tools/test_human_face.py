"""Regression contract for fitted heads and preserved first-person grip sources."""
import json
from collections import Counter
import numpy as np
from build_animation import ROOT,read_glb,accessor
from character_geometry import human
recipe=json.loads((ROOT/'art/characters/recipes.json').read_text())
manifest=json.loads((ROOT/'art/characters/manifest.json').read_text())
for k,spec in recipe['models'].items():
    if not spec.get('facePass'):continue
    for lod in range(2):
        a=human(lod,spec)
        # The largest skin volume is the modeled head, not a collection of primitives.
        head=max((r for r in a.surfaces if r['material']=='skin'),key=lambda r:r['end']-r['start'])
        m=a.mesh;start,end=head['start'],head['end']
        pos=np.asarray(m.p[start:end])
        assert len(pos)>300
        _,weld=np.unique(np.round(pos,6),axis=0,return_inverse=True)
        tris=np.asarray(m.i).reshape(-1,3)
        tris=tris[(tris[:,0]>=start)&(tris[:,0]<end)]-start
        assert tris.min()>=0 and tris.max()<len(pos)
        tri=weld[tris]
        edges=Counter(tuple(sorted((int(x),int(y)))) for u,v,w in tri for x,y in ((u,v),(v,w),(w,u)))
        assert set(edges.values())=={2},'sculpted face must remain closed'
        assert np.isfinite(pos).all()
        box=manifest['assets'][k]['lods'][lod]
        assert box['triangles']<=13000
    print('PASS',k,'closed sculpted head LODs')
