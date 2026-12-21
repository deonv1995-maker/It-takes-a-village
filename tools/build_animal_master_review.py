"""Publish isolated livestock & wildlife 11F.7 comparison routes."""
from pathlib import Path
import re,sys,json,copy,shutil,html
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'art/animal-master'
MANIFEST=json.loads((OUT/'manifest.json').read_text())
ASSETS=MANIFEST['assets'];VERSION=MANIFEST['version']
EXTENSIONS=json.loads((OUT/'review-placements.json').read_text())
def build(dist):
    dist=Path(dist)
    gallery='animal-master-gallery';modeldir='animal-master-models';previewdir='animal-master-previews'
    for d in (gallery,modeldir,previewdir,'livestock-master','wildlife-master'):(dist/d).mkdir(exist_ok=True)
    for key,asset in ASSETS.items():
        for lod in asset['lods']:
            src=ROOT/lod['path'];shutil.copy2(src,dist/modeldir/src.name)
        src=OUT/'previews'/f'{key}.jpg';assert src.is_file();shutil.copy2(src,dist/previewdir/src.name)
    for suffix in ('before','face-before','face'):
        src=OUT/'previews'/f'red-deer-doe-{suffix}.jpg'
        if src.is_file():shutil.copy2(src,dist/previewdir/src.name)
    def section(pack,label):
        src=(dist/pack/'index.html').read_text()
        pattern=r'(<script id="scene-data" type="application/json">)(.*?)(</script>)'
        scene=json.loads(re.search(pattern,src,re.S)[2]);scene['gallery']='../'+gallery+'/#'+pack
        original_keys=set(scene['assets'])
        extension=EXTENSIONS[pack]
        scene['layout'].extend(extension['layout']);scene['landmarks'].update(extension['landmarks'])
        modelkeys=[k for k in scene['assets'] if k in ASSETS]+list(dict.fromkeys(p['asset'] for p in extension['layout']))
        assert len(modelkeys)==len(set(modelkeys))
        for k in modelkeys:
            a=copy.deepcopy(ASSETS[k])
            for l in a['lods']:l['url']='../'+modeldir+'/'+Path(l['path']).name
            a['model']=a['lods'][0];scene['assets'][k]=a
        yard=re.sub(pattern,lambda m:m[1]+json.dumps(scene,separators=(',',':'))+m[3],src,flags=re.S)
        yard=re.sub(r'Alpha (?:11F\.1|11D\.4b)', 'Alpha '+VERSION,yard)
        yard=yard.replace(f'../{pack}-gallery/',f'../{gallery}/#{pack}')
        options=''.join(f'<option value="{html.escape(k)}">{html.escape(v["label"])}</option>' for k,v in scene['landmarks'].items())
        yard=re.sub(r'(<select id="landmark">).*?(</select>)',lambda m:m[1]+options+m[2],yard,flags=re.S)
        yard=yard.replace('Wildlife Observation Meadow','Wildlife Quality Meadow').replace('Livestock Observation Farm','Farm Animal Quality Yard')
        (dist/(pack+'-master')/'index.html').write_text(yard)
        cards=[]
        for k in sorted(modelkeys,key=lambda k:k in original_keys):
            a=ASSETS[k];src=a['source'];new=f'../{previewdir}/{k}.jpg';old=f'../{pack}-previews/{k}.jpg'
            title=html.escape(a['label'])
            comment=src.get('note','')
            if k=='red-deer-doe' and VERSION=='11F.8':
                figures=f'<div class="compare"><figure><img loading="lazy" src="../{previewdir}/{k}-before.jpg" alt="11F.7 doe"><figcaption>Before · 11F.7</figcaption></figure><figure><img loading="lazy" src="{new}" alt="Revised doe"><figcaption>Revised · {VERSION}</figcaption></figure><figure><img loading="lazy" src="../{previewdir}/{k}-face-before.jpg" alt="Previous muzzle profile"><figcaption>Previous face</figcaption></figure><figure><img loading="lazy" src="../{previewdir}/{k}-face.jpg" alt="Revised muzzle profile"><figcaption>Revised face</figcaption></figure></div>'
            elif k in original_keys:
                assert (dist/pack/old).resolve().is_file()
                figures=f'<div class="compare"><figure><img loading="lazy" src="{old}" alt="Previous {title}"><figcaption>Previous</figcaption></figure><figure><img loading="lazy" src="{new}" alt="Current {title}"><figcaption>{"Approved 11F.5" if k=="horse" else "Approved 11F.6"}</figcaption></figure></div>'
            else:
                figures=f'<figure><img loading="lazy" src="{new}" alt="{title}: actual new model"><figcaption>Added · 11F.7</figcaption></figure>'
            cards.append(f'<article id="{html.escape(k)}"><h3>{title}</h3>{figures}<p class="details">{a["height"]:.2f} m · {a["lods"][0]["triangles"]:,} near · {a["lods"][1]["triangles"]:,} far triangles</p>{("<p class=note>"+html.escape(comment)+"</p>") if comment else ""}<a class="source" href="{html.escape(src["url"])}">CC0 source</a></article>')
        return f'<section id="{pack}"><h2>{label} · {len(modelkeys)}</h2><a class="primary" href="../{pack}-master/">Walk through the {"farm" if pack=="livestock" else "woodland"}</a><div class="grid">{"".join(cards)}</div></section>'
    content=section('livestock','Farm animals')+section('wildlife','Wild animals')
    (dist/gallery/'index.html').write_text(f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Animal quality · Alpha {VERSION}</title><style>
*{{box-sizing:border-box}}body{{margin:0;background:#17261e;color:#e9eddf;font:16px system-ui,sans-serif}}main{{max-width:1240px;margin:auto;padding:20px}}h1,h2,h3{{font-family:Georgia,serif;font-weight:400}}h1{{font-size:clamp(28px,6vw,46px);margin:20px 0 8px}}h2{{font-size:30px;margin:24px 0 10px}}h3{{font-size:21px;margin:0 0 12px}}p{{color:#c6d0bf;line-height:1.5}}nav{{display:flex;gap:10px;flex-wrap:wrap}}a{{display:inline-block;color:#eaf0e2;background:#304638;border:1px solid #788d76;padding:10px 15px;border-radius:8px;text-decoration:none;min-height:44px}}a.primary{{background:#d0ddac;color:#213322}}.grid{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;margin-top:16px}}article{{padding:12px;background:#24372a;border:1px solid #526354;border-radius:12px}}.compare{{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:6px}}figure{{margin:0;border-radius:8px;overflow:hidden;background:#354a39}}img{{display:block;width:100%;aspect-ratio:4/3;object-fit:contain;background:#84947f}}figcaption{{padding:8px;font-size:14px}}.details,.note{{margin:10px 0 5px;font-size:14px}}.source{{background:none;border:0;padding:4px 0;font-size:14px;min-height:0;text-decoration:underline;color:#c6d6aa}}section{{border-top:1px solid #526354;margin:26px 0;padding-top:8px}}@media(max-width:720px){{main{{padding:12px}}.grid{{grid-template-columns:1fr}}}}
</style></head><body><main><nav><a href="../">Asset Studio</a><a href="#livestock">Farm animals</a><a href="#wildlife">Wild animals</a></nav><h1>Animal quality · Alpha {VERSION}</h1><p>All {len(ASSETS)} animal variants, including the cat, dog, cougar, bear and squirrel. The red deer doe has a refined face in 11F.8. Compare actual rendered game meshes, then inspect the static models in the walkable yards. The rabbit is a visual stand-in and the red deer stag is rearing; neither is ready for animation.</p>{content}</main></body></html>""")
    root=dist/'index.html';page=root.read_text();link=f'<a href="animal-master-gallery/">Animal Quality {VERSION}</a>'
    page=re.sub(r'<a href="animal-master-gallery/">Animal Quality [^<]+</a>','',page)
    if link not in page:root.write_text(page.replace('<nav class="studio-nav" aria-label="Asset studios">','<nav class="studio-nav" aria-label="Asset studios">'+link,1))
if __name__=='__main__':build(sys.argv[1])
