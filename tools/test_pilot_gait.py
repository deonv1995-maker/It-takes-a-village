"""Evaluate exported joint transforms and skinning at every walk keyframe."""
import json,numpy as np
from build_animation import ROOT,read_glb,accessor
from pilot_gait import ankle_target
from pilot_rig import PilotRig
def mat(q):
 x,y,z,w=q
 return np.array([[1-2*(y*y+z*z),2*(x*y-z*w),2*(x*z+y*w)],[2*(x*y+z*w),1-2*(x*x+z*z),2*(y*z-x*w)],[2*(x*z-y*w),2*(y*z+x*w),1-2*(x*x+y*y)]])
m=json.loads((ROOT/'art/character-pilot-rig/manifest.json').read_text());src=json.loads((ROOT/'art/character-pilot/manifest.json').read_text())['assets']
for key,v in m['assets'].items():
 rig=PilotRig(src[key],'humanoid')
 for lod in v['lods']:
  d,b=read_glb(ROOT/lod['path']);p=d['meshes'][0]['primitives'][0]['attributes'];pos=accessor(d,b,p['POSITION']);j=accessor(d,b,p['JOINTS_0']);w=accessor(d,b,p['WEIGHTS_0']);bind=accessor(d,b,d['skins'][0]['inverseBindMatrices']).reshape(-1,4,4).transpose(0,2,1)
  ch={ (d['nodes'][c['target']['node']]['name'],c['target']['path']):accessor(d,b,a['samplers'][c['sampler']]['output']) for a in d['animations'] if a['name']=='walk' for c in a['channels']}
  size=len(next(iter(ch.values())));errs=[];soles=[];pen=[]
  for k in range(size):
   transforms=[]
   for name,parent,h,tail in rig.bones:
    r=mat(ch[(name,'rotation')][k]) if (name,'rotation') in ch else np.eye(3);t=ch[(name,'translation')][k] if (name,'translation') in ch else d['nodes'][1+rig.lookup[name]]['translation']
    g=np.eye(4);g[:3,:3]=r;g[:3,3]=t
    if parent:g=transforms[rig.lookup[parent]]@g
    transforms.append(g)
   tr=np.array(transforms)@bind;dest=np.zeros_like(pos)
   for ii in range(4):
    t=tr[j[:,ii]]
    dest+=w[:,ii,None]*(np.einsum('nij,nj->ni',t[:,:3,:3],pos)+t[:,:3,3])
   for side in ('L','R'):
    target,stance=ankle_target(rig,side,k/(size-1));real=transforms[rig.lookup['foot.'+side]][1:3,3];errs.append(np.linalg.norm(real-target))
    if stance:
     mask=(pos[:,0]*np.sign(rig.anchors['ankle.'+side][0])>0)&(pos[:,1]<.025)
     soles.append((dest[mask,1].min(),dest[mask,1].max()))
   pen.append(dest[:,1].min())
  assert max(errs)<.001, (key,lod['path'],'ankle target error',max(errs))
  assert min(pen)>-.001 and max(abs(x[0]) for x in soles)<.001, (key,lod['path'],'sole clearance',min(pen))
  print('PASS',key,lod['path'],'max ankle error mm',round(max(errs)*1000,4),'min floor m',round(min(pen),6))
