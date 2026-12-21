"""Check atlas payload, UV isolation and the review subset's budget."""
import json,io
from PIL import Image
import numpy as np
from build_animation import ROOT,read_glb,accessor
from surface_atlas import ATLAS,N,TILES
expected={'wildlife':set(json.loads((ROOT/'art/wildlife/recipes.json').read_text())['models']),'livestock':{'bull','rooster','pig-sow'},'characters':{'villager-woman','blacksmith','farmer-woman'},'hands':{'left-open','right-open'}}
for pack,keys in expected.items():
    data=json.loads((ROOT/'art'/('characters' if pack=='hands' else pack)/'manifest.json').read_text())['hands' if pack=='hands' else 'assets']
    assert {k for k,v in data.items() if v.get('surfacePass')}==keys
    for k in keys:
        spec=data[k]
        for lod in spec['lods']:
            doc,b=read_glb(ROOT/lod['path'])
            assert len(doc['materials'])==len(doc['images'])==1
            im=doc['images'][0];v=doc['bufferViews'][im['bufferView']]
            payload=bytes(b[v['byteOffset']:v['byteOffset']+v['byteLength']])
            assert payload==ATLAS.read_bytes()
            assert Image.open(io.BytesIO(payload)).size==(N*4,N*2)
            p=doc['meshes'][0]['primitives'][0];uv=accessor(doc,b,p['attributes']['TEXCOORD_0'])
            tiles=np.floor(uv*[4,2]).astype(int)
            assert (tiles>=0).all() and (tiles<[4,2]).all()
            tri=accessor(doc,b,p['indices']).reshape(-1,3)
            assert np.all(tiles[tri]==tiles[tri[:,0]][:,None,:])
            assert len(set(map(tuple,tiles)))>=2
            assert lod['bytes']<400000
            if spec.get('anatomyPass'):
                from collections import Counter
                body=lod['anatomy'];n=body['bodyVertices'];m=body['bodyTriangles']
                shell=tri[:m];assert shell.max()<n and len(set(shell.ravel()))==n
                assert tri[m:].min()>=n and body['sourceVolumes']>=3
                edges=Counter(tuple(sorted((int(a),int(b)))) for a,b,c in shell for a,b in ((a,b),(b,c),(c,a)))
                assert set(edges.values())=={2}
                adj=[set() for _ in range(n)]
                for a,b in edges:adj[a].add(b);adj[b].add(a)
                reached={0};stack=[0]
                while stack:
                    for j in adj[stack.pop()]-reached:reached.add(j);stack.append(j)
                assert len(reached)==n, 'body is not one connected closed shell'
                assert m<=spec['anatomyPass']['triangles'][lod['lod']]+2
        assert spec['lods'][1]['triangles']<spec['lods'][0]['triangles']*.72
        print('PASS',pack,k,'atlas, UVs, 2 LODs')
