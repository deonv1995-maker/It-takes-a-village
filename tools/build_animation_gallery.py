"""Animation inspection route; no additional live renderer."""
from pathlib import Path
import json,shutil,html
ROOT=Path(__file__).resolve().parents[1]
def build_animation_gallery(dist):
    src=ROOT/'art/animation';m=json.loads((src/'manifest.json').read_text())
    gallery=dist/'animation-gallery';gallery.mkdir(exist_ok=True);models=dist/'animation-models';models.mkdir(exist_ok=True);previews=dist/'animation-previews';previews.mkdir(exist_ok=True)
    cards=[]
    titles={'idle':'Idle','walk':'In-place walk','work':'Work reach','graze':'Head-lowering study','peck':'Pecking study'}
    for key,v in m['assets'].items():
        for lod in v['lods']:shutil.copy2(ROOT/lod['path'],models/Path(lod['path']).name)
        for clip in v['clips']:
            for suffix in ('','-still'):
                file=f'{key}-{clip}{suffix}.webp';shutil.copy2(src/'previews'/file,previews/file)
        options=''.join(f'<option value="{c}">{html.escape(titles[c])} · {m["clips"][c]["seconds"]:.1f}s</option>' for c in v['clips'])
        links=''.join(f'<a href="../animation-models/{Path(lod["path"]).name}" download>LOD {i} GLB</a>' for i,lod in enumerate(v['lods']))
        cards.append(f'<article data-key="{key}"><img src="../animation-previews/{key}-idle-still.webp" alt="{html.escape(v["label"])} animated model preview" width="360" height="300" loading="lazy"><div class="details"><h2>{html.escape(v["label"])}</h2><p>{v["lods"][0]["jointCount"]} joints · {len(v["clips"])} clips · 2 LODs</p><label>Animation<select>{options}</select></label><button type="button" aria-pressed="false">Play animation</button><div class="links">{links}</div></div></article>')
    page="""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Animation Foundation — It Takes a Village</title><style>
*{box-sizing:border-box}body{margin:0;background:#18271f;color:#ecf1e2;font:16px system-ui,sans-serif}header,main{max-width:1040px;margin:auto;padding:18px}header{display:flex;align-items:flex-start;justify-content:space-between;flex-wrap:wrap;gap:14px}h1{font:500 clamp(28px,6vw,38px) Georgia;margin:0 0 9px}header p{max-width:690px;margin:0;color:#c5d3be;line-height:1.5}main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,280px),1fr));gap:16px}article{border:1px solid #5d705c;border-radius:12px;background:#26392c;overflow:hidden}img{display:block;width:100%;height:auto;aspect-ratio:6/5;object-fit:contain;background:#82917b}.details{padding:14px;display:grid;gap:10px}h2{font:500 21px Georgia;margin:0}p{margin:0;color:#c5d3be}label{display:grid;gap:6px}select,button,a{font:inherit;color:#e6ecdc;background:#344938;border:1px solid #789273;border-radius:8px;text-decoration:none;min-height:44px;padding:10px 12px}button{cursor:pointer}button[aria-pressed=true]{background:#6d805d;color:#101a11}a{display:inline-flex;align-items:center;justify-content:center}.links{display:flex;gap:8px;flex-wrap:wrap}.links a{flex:1}select:focus-visible,button:focus-visible,a:focus-visible{outline:3px solid #c7ad74;outline-offset:2px}
</style><header><div><h1>Animation Foundation</h1><p>Alpha 11D.1 · Inspect rendered motion studies from actual skinned GLBs. These are in-place art samples, not game AI or finished locomotion.</p></div><a href="../">Asset Studio</a></header><main>__CARDS__</main><script>
document.querySelectorAll('article').forEach(card=>{let playing=false;const select=card.querySelector('select'),img=card.querySelector('img'),button=card.querySelector('button');function update(){img.src='../animation-previews/'+card.dataset.key+'-'+select.value+(playing?'':'-still')+'.webp';button.textContent=playing?'Stop animation':'Play animation';button.setAttribute('aria-pressed',String(playing));}select.addEventListener('change',()=>{playing=false;update()});button.addEventListener('click',()=>{playing=!playing;update()});});
</script></html>"""
    (gallery/'index.html').write_text(page.replace('__CARDS__',''.join(cards)))
    index=dist/'index.html';s=index.read_text()
    if 'href="animation-gallery/"' not in s:s=s.replace('<nav class="studio-nav" aria-label="Asset studios">','<nav class="studio-nav" aria-label="Asset studios"><a href="animation-gallery/">Animation</a>',1)
    index.write_text(s)
    assert 'href="animation-gallery/"' in s
