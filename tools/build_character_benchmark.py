"""Image-first character inspection gallery and existing renderer's character yard."""
from pathlib import Path
from html import escape
import json,shutil
ROOT=Path(__file__).resolve().parents[1]
def build_character_benchmark(dist,template):
    m=json.loads((ROOT/'art/characters/manifest.json').read_text())
    for d in ('characters','character-gallery','character-models','character-previews'):(dist/d).mkdir(exist_ok=True)
    def copy(v):
        lods=[]
        for lod in v['lods']:
            src=ROOT/lod['path'];shutil.copy2(src,dist/'character-models'/src.name)
            lods.append({'url':'../character-models/'+src.name,'triangles':lod['triangles']})
        return {**v,'lods':lods,'model':lods[0]}
    assets={k:copy(v) for k,v in m['assets'].items()}
    hands={k:copy(v) for k,v in m['hands'].items()}
    for f in (ROOT/'art/characters/previews').glob('*.jpg'):shutil.copy2(f,dist/'character-previews'/f.name)
    scene={**{k:m[k] for k in ('layout','grade','landmarks','spawnZ','lodDistance')},'assets':assets,'gallery':'../character-gallery/'}
    options=''.join(f'<option value="{escape(k)}">{escape(v["label"])}</option>' for k,v in scene['landmarks'].items())
    page=(template.replace('__SCENE_DATA__',json.dumps(scene,separators=(',',':')))
          .replace('Woodland Testing Ground','Character Inspection Yard')
          .replace('Forest benchmark · Alpha 03','Characters · Alpha 11D.4d')
          .replace('Walkable woodland test','Character Inspection Yard')
          .replace('Preparing the woodland','Preparing the character yard')
          .replace('../previews/oak-lod0.jpg','../character-previews/lineup.jpg')
          .replace('Actual oak model used in this test','Actual villager model lineup')
          .replace('It Takes a Village — Woodland Test','It Takes a Village — Characters')
          .replace("+' village assets<br>'","+' characters<br>'")
          .replace('<button id="reset">Reset position</button>',f'<label for="landmark" style="margin-top:8px">Inspect a villager</label><select id="landmark">{options}</select><button id="reset">Reset position</button>')
          .replace('>Tree Studio</a>','>Asset Studio</a>'))
    (dist/'characters/index.html').write_text(page)
    style=(dist/'vegetation-gallery/index.html').read_text().split('<style>')[1].split('</style>')[0]
    css="""
    section{max-width:1040px;margin:auto;padding:0 16px}header{flex-wrap:wrap}header nav,article nav{display:flex;gap:8px;flex-wrap:wrap}header nav a,article nav a{min-height:44px}h2{font-family:Georgia,serif}figure{margin:0 0 16px;border:1px solid #66765f;border-radius:12px;overflow:hidden}figure img{display:block;width:100%;aspect-ratio:1800/500;object-fit:contain}figcaption{padding:12px;color:#c5d2bc}main{grid-template-columns:repeat(3,minmax(0,1fr));padding:0;align-items:start}article img{object-fit:contain;aspect-ratio:640/820;background:#89947d}article.arm img,article details img{aspect-ratio:800/620}article .detail{padding:12px}article h2{font-size:21px}article p{font-size:15px;line-height:1.4}summary{cursor:pointer;min-height:44px;padding:10px 0;color:#e6eddb}select{min-height:44px;background:#29392c;color:#e9f1df;border:1px solid #778c72;border-radius:8px;padding:9px;font-size:16px;margin:10px 0 16px}article[hidden]{display:none}@media(max-width:800px){main{grid-template-columns:repeat(2,minmax(0,1fr))}}@media(max-width:520px){main{grid-template-columns:1fr}}
    """
    def tile(k,v,arm=False):
        hi,lo=v['lods'];reduction=round((1-lo['triangles']/hi['triangles'])*100);detail=''
        if not arm: detail=f'<details><summary>Face close-up</summary><img loading="lazy" src="../character-previews/{k}-face.jpg" alt="{escape(v["label"])} face detail"></details>'
        elif v['pose']=='grip': detail=f'<details><summary>Stone axe alignment</summary><img loading="lazy" src="../character-previews/{k}-axe.jpg" alt="Actual arm and existing stone axe aligned at grip origin"></details>'
        refinement=('<p>Connected tailored garments, hands and boots · 11D.4d</p>' if v.get('bodyPass') else '<p>Continuous hand and forearm skin · 11D.4c</p>' if v.get('anatomyPass') else '<p>Sculpted face, fitted hair and textured clothing · 11D.4c</p>' if v.get('facePass') else '<p>Refined surfaces · 11D.4a</p>' if v.get('surfacePass') else '')
        stats=f'{v["height"]:.2f} m tall · ' if not arm else ''
        return f'<article class="{("arm" if arm else "villager")}" data-age="{v.get("age","")}"><img loading="lazy" src="../character-previews/{k}.jpg" alt="{escape(v["label"])} actual GLB render"><div class="detail"><h2>{escape(v["label"])}</h2><p>{escape(v["description"])}</p><p>{stats}LOD0 {hi["triangles"]:,} tris · LOD1 {lo["triangles"]:,} tris ({reduction}% fewer)</p>{refinement}{detail}<nav><a href="{hi["url"]}" download>Detailed GLB</a><a href="{lo["url"]}" download>Low-detail GLB</a></nav></div></article>'
    gallery=''.join(tile(k,v) for k,v in assets.items());armtiles=''.join(tile(k,v,True) for k,v in hands.items())
    (dist/'character-gallery/index.html').write_text(f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Character art — Alpha 11D.4d</title><style>{style}{css}</style><header><div><h1>Villagers &amp; first-person hands</h1><p>Alpha 11D.4d · Original models at authored scale</p></div><nav><a href="../characters/">Walkable character yard</a><a href="../">Asset studio</a></nav></header><section><figure><img src="../character-previews/lineup.jpg" alt="Twelve actual villagers side by side on the same scale"><figcaption>All villagers share a modular anatomy and wardrobe recipe. Static poses, not rigged or animated yet.</figcaption></figure><label for="age">Filter by age</label> <select id="age"><option value="">All villagers</option><option value="adult">Adults</option><option value="elder">Elders</option><option value="child">Children</option></select><main id="villagers">{gallery}</main><h2>First-person hands &amp; forearms</h2><p>Separate left and right arms, with open and grip poses. The axe preview uses the existing equipment grip anchor; these models do not yet animate.</p><main>{armtiles}</main></section><script>document.getElementById('age').addEventListener('change',e=>{{document.querySelectorAll('.villager').forEach(a=>a.hidden=!!e.target.value&&a.dataset.age!==e.target.value)}})</script></html>""")
    studio=dist/'index.html';s=studio.read_text()
    if 'href="character-gallery/"' not in s:s=s.replace('<nav class="studio-nav" aria-label="Asset studios">','<nav class="studio-nav" aria-label="Asset studios"><a href="character-gallery/">Character Assets</a><a href="characters/">Character Yard</a>',1)
    studio.write_text(s)
