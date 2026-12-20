"""Verify separate continuous garment and limb shells in static NPC exports."""
import json
from collections import Counter
import numpy as np
from build_animation import ROOT,read_glb,accessor
from surface_atlas import TILES
m=json.loads((ROOT/'art/characters/manifest.json').read_text())
profiles=json.loads((ROOT/'art/characters/recipes.json').read_text())['bodyPassProfiles']
for k,v in m['assets'].items():
    if not v.get('bodyPass'):continue
    assert v['bodyPass'] in profiles.values()
    for lod in v['lods']:
        doc,b=read_glb(ROOT/lod['path']);p=doc['meshes'][0]['primitives'][0]
        tris=accessor(doc,b,p['indices']).reshape(-1,3)
        pos=accessor(doc,b,p['attributes']['POSITION'])
        uv=accessor(doc,b,p['attributes']['TEXCOORD_0'])
        regions=lod['anatomyRegions']
        assert set(regions)=={'shirt','arm.L','arm.R','boot.L','boot.R'}
        next_v=next_t=0
        for name,r in regions.items():
            kind=name.split('.')[0];n=r['bodyVertices'];t=r['bodyTriangles'];i=r['vertexStart'];j=r['triangleStart']
            assert (i,j)==(next_v,next_t);next_v+=n;next_t+=t
            shell=tris[j:j+t].astype(int)-i
            assert shell.min()==0 and shell.max()==n-1 and len(set(shell.ravel()))==n
            edges=Counter(tuple(sorted((int(a),int(b)))) for a,b,c in shell for a,b in ((a,b),(b,c),(c,a)))
            assert set(edges.values())=={2}
            adj=[set() for _ in range(n)]
            for a,b in edges:adj[a].add(b);adj[b].add(a)
            seen={0};stack=[0]
            while stack:
                for q in adj[stack.pop()]-seen:seen.add(q);stack.append(q)
            assert len(seen)==n
            assert t<=v['bodyPass'][kind]['triangles'][lod['lod']]+2
            mat=TILES.index({'shirt':'cloth','arm':'skin','boot':'leather'}[kind])
            assert np.all(np.floor(uv[i:i+n]*[4,2])==[mat%4,mat//4])
            region=pos[i:i+n];lo=region.min(0);hi=region.max(0)
            anchors=['shoulder.L','shoulder.R'] if kind=='shirt' else [f'wrist.{name[-1]}',f'palm.{name[-1]}'] if kind=='arm' else [f'ankle.{name[-1]}',f'foot.{name[-1]}']
            for key in anchors:
                q=np.array(v['anchors'][key])
                assert ((q>=lo-.025)&(q<=hi+.025)).all(),(k,lod['lod'],name,key,lo,hi,q)
        assert tris[next_t:].min()>=next_v
        assert lod['triangles']<=13000 and lod['bytes']<400000
        print('PASS',k,'LOD',lod['lod'],'5 independent watertight regions and anchors')
