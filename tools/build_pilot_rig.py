"""Derive independent animation review models without altering approved masters."""
import json
from build_animation import ROOT,derive
from pilot_rig import PilotRig
from pilot_gait import pose
OUT=ROOT/'art/character-pilot-rig'
def main():
    source=json.loads((ROOT/'art/character-pilot/manifest.json').read_text())['assets']
    shared=json.loads((ROOT/'art/animation/recipes.json').read_text())
    clips=['idle','walk'];cfg={**shared,'clips':{k:shared['clips'][k] for k in clips}}
    (OUT/'models').mkdir(parents=True,exist_ok=True)
    m={'version':'11E.3a','fps':24,'previewFrames':12,'walkViews':['three-quarter','side'],'unit':'metres','clips':cfg['clips'],'assets':{}}
    for key,spec in source.items():
        lods=[derive(ROOT/l['path'],spec,'humanoid',clips,cfg,OUT/'models'/f'{key}-lod{i}.glb',rig_factory=PilotRig,pose_fn=pose) for i,l in enumerate(spec['lods'])]
        m['assets'][key]={**{k:spec[k] for k in ('label','height','bounds','gender')},'rig':'humanoid','pack':'characters','clips':clips,'lods':lods}
        print(key, [l['jointCount'] for l in lods],flush=True)
    (OUT/'manifest.json').write_text(json.dumps(m,indent=2)+'\n')
if __name__=='__main__':main()
