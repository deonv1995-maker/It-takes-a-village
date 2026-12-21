"""Equine refinement: anatomical silhouette, coat and individually shaped mane locks."""
import json, math
from pathlib import Path
import numpy as np
from PIL import Image
from wildlife_geometry import Animal,blend,palette,solid
from anatomy import fuse_body
from surface_atlas import make_atlas,uv
from gltf_asset import write_glb
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'art/equine-refinement'
def smooth(x): x=max(0,min(1,x));return x*x*(3-2*x)
def gauss(x,y,z,sx,sy,sz):return math.exp(-((x/sx)**2+(y/sy)**2+(z/sz)**2))
def coat(p,n,f):
 x,y,z=p;ax=abs(x)
 # Region-specific tonal detail, including shoulder, rib and haunch transitions.
 base=(.44,.142,.052);dark=(.128,.047,.024); light=(.69,.32,.13)
 c=blend(base,dark,.24*max(0,n[1]));c=blend(c,light,.28*max(0,-n[1]))
 shoulder=gauss(ax-.28,y-1.28,z-.43,.10,.26,.21)
 haunch=gauss(ax-.28,y-1.28,z+.66,.12,.25,.25)
 cheek=gauss(ax-.13,y-1.67,z-1.02,.055,.13,.17)
 flank=gauss(ax-.26,y-1.08,z+.34,.10,.15,.18)
 c=blend(c,light,.41*shoulder+.38*haunch+.36*cheek)
 c=blend(c,dark,.32*flank+.24*gauss(ax-.24,y-1.21,z-.20,.09,.18,.12))
 c=blend(c,dark,.19*gauss(ax-.19,y-1.28,z+.36,.09,.22,.14))
 # Fine coat texture, moving from shorter facial hair to coarse leg hair.
 fleck=1+.021*math.sin(x*143+y*121+z*83)*math.cos(z*97-y*68)+.017*math.cos(y*176-z*73)*math.sin(x*89+z*31)
 c=tuple(v*fleck for v in c)
 c=blend(c,(.038,.021,.015),.92*smooth((.68-y)/.48))
 # Natural dark hair roots fill the narrow exposed strip under the layered mane.
 crest=1.93-.69*(.82-z); root=smooth((y-crest+.105)/.063)*smooth((.84-z)/.055)*smooth((z-.31)/.075)*smooth((.16-ax)/.05)
 c=blend(c,(.067,.033,.019),root*.99)
 muzzle=smooth((z-1.10)/.22)*smooth((1.62-y)/.30)
 c=blend(c,(.105,.065,.048),muzzle*.89)
 blaze=max(0,1-abs(x-.009*math.sin(y*31))/.045)*smooth((z-.98)/.18)*smooth((y-1.43)/.13)*smooth((1.88-y)/.12)
 c=blend(c,(.79,.73,.61),smooth(blaze)*.88)
 orbital=gauss(ax-.135,y-1.797,z-.99,.05,.037,.049)
 c=blend(c,(.082,.039,.022),orbital*.76)
 # Nasal folds, lip and cheekbone value transitions support the modeled details.
 nostril=gauss(ax-.091,y-1.410,z-1.34,.030,.029,.045)
 c=blend(c,(.025,.016,.012),nostril*.94)
 lip=gauss(ax-.087,y-(1.34+.10*(1.32-z)),z-1.275,.05,.015,.12)
 c=blend(c,(.037,.022,.016),lip*.85)
 return c
def horse(lod):
 a=Animal(lod,'fur',natural_eyes=True);a.anatomy_colour=coat
 def sculpt(rows,sides=22):a.loft(rows,coat,sides)
 # Barrel, withers and croup: curved top and changing chest/rib/loin cross sections.
 sculpt([(0,1.115,-1.04,.035,.055),(0,1.185,-.94,.185,.245),(0,1.21,-.78,.272,.253),(0,1.17,-.55,.283,.278),(0,1.14,-.32,.255,.268),(0,1.13,-.03,.278,.318),(0,1.16,.22,.285,.355),(0,1.215,.44,.259,.370),(0,1.21,.61,.172,.277),(0,1.18,.73,.06,.114)],30)
 # Oblique, deep neck into shoulder with a narrow throat and broad poll.
 sculpt([(0,1.13,.38,.131,.17),(0,1.28,.47,.213,.305),(0,1.44,.54,.165,.282),(0,1.61,.60,.125,.236),(0,1.75,.70,.106,.176),(0,1.86,.80,.096,.122),(0,1.88,.86,.065,.080)],28)
 # Profiled skull with lower jaw integrated into face, relatively long forehead
 # and blunt fleshy muzzle, instead of a sphere on a narrow wedge.
 sculpt([(0,1.84,.73,.048,.080),(0,1.865,.86,.118,.128),(0,1.79,.993,.137,.125),(0,1.70,1.10,.110,.097),(0,1.58,1.20,.086,.080),(0,1.49,1.285,.093,.074),(0,1.43,1.342,.114,.085),(0,1.391,1.37,.098,.057)],28)
 sculpt([(0,1.695,.91,.058,.073),(0,1.665,.988,.144,.120),(0,1.545,1.09,.111,.101),(0,1.435,1.20,.082,.073),(0,1.36,1.31,.088,.047)],20)
 for sign,side in [(-1,'L'),(1,'R')]:
  s=sign; shift=.035 if s>0 else -.025
  # Shoulder and hindquarter sculpted into barrel rather than limb sockets.
  sculpt([(s*.095,1.38,.44,.060,.084),(s*.180,1.27,.49,.145,.164),(s*.208,1.08,.46,.141,.160),(s*.205,.92,.47,.082,.087),(s*.19,.84,.50,.052,.056)],22)
  sculpt([(s*.09,1.39,-.74,.070,.091),(s*.19,1.27,-.72,.155,.170),(s*.205,1.12,-.69,.147,.169),(s*.215,.94,-.61,.114,.126),(s*.20,.80,-.54,.062,.073)],24)
  # Four distinct articulated limb profiles: carpus/fetlock on front, stifle
  # and rearward hock on hind. Slight stance offsets keep all four feet planted.
  for limb,rows in [
    ('front',[(s*.19,1.13,.49+shift,.10,.115),(s*.205,.97,.48+shift,.089,.111),(s*.207,.76,.51+shift,.050,.065),(s*.206,.61,.50+shift,.054,.065),(s*.206,.43,.52+shift,.031,.038),(s*.206,.25,.53+shift,.032,.037),(s*.206,.165,.54+shift,.043,.040),(s*.205,.10,.575+shift,.049,.043)]),
    ('hind',[(s*.20,1.14,-.70+shift,.12,.13),(s*.215,.91,-.60+shift,.110,.105),(s*.23,.76,-.59+shift,.075,.084),(s*.235,.56,-.80+shift,.056,.067),(s*.235,.45,-.83+shift,.043,.046),(s*.235,.23,-.81+shift,.035,.037),(s*.235,.15,-.79+shift,.044,.045),(s*.235,.10,-.76+shift,.049,.043)])]:
   sculpt(rows,20);x,y,z,r,_=rows[-1]
   # Flat-soled, bevelled solid hooves with forward toe and heel slope.
   hoof=palette((.13,.102,.081),(.18,.149,.119),(.12,.10,.085))
   a.loft([(x,.009,z+.019,.060,.074),(x,.017,z+.019,.064,.078),(x,.048,z+.019,.061,.071),(x,.085,z+.019,.052,.058),(x,.112,z+.019,.046,.048)],hoof,16,'horn',join=False)
   for i,k in enumerate(['root','upper','joint','lower','ankle','contact']):
    a.anchor(limb+'.'+side+'.'+k,rows[round(i*(len(rows)-1)/5)][:3] if k!='contact' else (x,.01,z+.02))
  # Sculpted orbital rim, inset eye and catchlight; nostrils use raised rims
  # and recessed dark centers rather than spherical buttons.
  a.ellipsoid((s*.132,1.798,.99),(.014,.033,.045),solid((.19,.080,.032)),18,join=False)
  a.ellipsoid((s*.136,1.798,.998),(.013,.020,.030),solid((.073,.037,.017)),16,join=False)
  a.ellipsoid((s*.147,1.798,1.00),(.005,.016,.022),solid((.012,.008,.006)),12,join=False)
  a.ellipsoid((s*.152,1.805,1.006),(.0025,.0035,.004),solid((.58,.54,.47)),8,join=False)
  a.ellipsoid((s*.092,1.432,1.346),(.020,.027,.034),solid((.135,.077,.048)),18,join=False)
  a.ellipsoid((s*.109,1.434,1.351),(.007,.017,.025),solid((.025,.014,.011)),14,join=False)
  # Mouth line follows the side of the lower jaw; ends taper into the skin.
  a.loft([(s*.081,1.358,1.337,.004,.002),(s*.101,1.374,1.30,.004,.003),(s*.096,1.390,1.255,.004,.003),(s*.078,1.406,1.224,.001,.001)],solid((.075,.035,.020)),8,join=False)
  # Shaped ear with recessed front and warm interior pigment.
  def earcoat(p,n,f):return blend(coat(p,n,f),(.073,.031,.022),max(0,n[2])*.82)
  a.loft([(s*.064,1.890,.835,.032,.027),(s*.082,1.962,.817,.043,.023),(s*.101,2.025,.804,.032,.017),(s*.116,2.065,.798,.004,.004)],earcoat,14,'fur',join=False)
  a.anchor('ear.'+side+'.base',(s*.064,1.890,.835));a.anchor('ear.'+side+'.tip',(s*.116,2.065,.798))
 # Mane follows the crest with individually tapered locks; dark chestnut, no
 # separate floating ridge. Tail is one continuous mass with tapered locks.
 hair=palette((.032,.019,.013),(.079,.040,.022),(.14,.074,.038))
 # Hair flow follows the neck crest, then drapes across the right side as
 # curved and staggered locks. The fringe is distinct from the mane.
 a.loft([(0,1.59,.32,.025,.034),(.01,1.74,.47,.040,.076),(.012,1.87,.60,.052,.075),(.014,1.94,.73,.051,.067),(.015,1.955,.85,.041,.039)],hair,20,'hair',join=False)
 for i in range(13 if not lod else 6):
  t=i/(12 if not lod else 5);yy=1.94-.37*t;zz=.825-.51*t
  size=.020+.01*math.sin(i*2.4)**2
  a.loft([(.025,yy+.025,zz,size,.053),(.060,yy-.018,zz-.022,size*2.0,.059),(.100+.027*t,yy-.107,zz-.062,size*1.4,.047),(.094+.036*t,yy-.246-.018*math.sin(i*1.9),zz-.111,.003,.005)],hair,12,'hair',join=False)
 for i in range(3 if not lod else 1):
  x=.025*(i-1);a.loft([(x,1.946,.86,.023,.023),(x,1.907,.929,.027,.028),(x-.017,1.857,.995,.015,.019),(x-.024,1.827,1.033,.003,.003)],hair,12,'hair',join=False)
 # Thick tail at the dock with separate irregular flowing strands.
 a.loft([(0,1.35,-.934,.04,.041),(.01,1.24,-1.05,.072,.072),(.022,1.06,-1.14,.088,.086),(.041,.79,-1.18,.111,.093),(.055,.53,-1.17,.095,.076),(.059,.32,-1.14,.065,.041),(.046,.20,-1.12,.013,.013)],hair,24,'hair',join=False)
 for i in range(9 if not lod else 3):
  x=(i%3-1)*.06;z=-1.18-(i//3)*.021
  a.loft([(x,1.02,z,.029,.034),(x+.023,.76,z-.02,.033,.035),(x+.038,.52,z+.015,.027,.028),(x+.041,.26+.036*math.sin(i*4.0),z+.025,.009,.014),(x+.02,.18+.036*math.sin(i*4.0),z+.07,.002,.003)],hair,10,'hair',join=False)
 for key,point in [('spine',(0,1.14,0)),('neck',(0,1.45,.58)),('head',(0,1.865,.86)),('nose',(0,1.43,1.342)),('tail',(0,1.30,-.94))]:a.anchor(key,point)
 return a
def main():
 for f in ('models','previews','textures'):(OUT/f).mkdir(parents=True,exist_ok=True)
 # Keep a separate review atlas. Short equine hair is much less directional
 # than the woodland fur atlas, avoiding broad streaks at close range.
 atlas=Image.open(make_atlas()).convert('RGB').resize((2048,1024),Image.Resampling.BICUBIC);ar=np.array(atlas);rng=np.random.default_rng(1163)
 n=512;yy,xx=np.mgrid[:n,:n];fine=rng.normal(0,7,(n,n));cloud=np.asarray(Image.fromarray(rng.integers(0,255,(36,36),dtype=np.uint8)).resize((n,n),Image.Resampling.BICUBIC),dtype=float)
 hair=np.sin(xx*2.5+yy*.9)*np.cos(yy*2.0-xx*.3)
 fur=np.clip(231+fine*.7+(cloud-128)*.075+3*hair,165,253).astype(np.uint8);ar[:n,:n,:]=fur[:,:,None]
 texture=OUT/'textures'/'horse-coat.jpg';Image.fromarray(ar).save(texture,quality=89,subsampling=0)
 lods=[];bounds=anchors=None
 for lod in (0,1):
  a=horse(lod);stats=fuse_body(a,{'voxel':[.006,.012],'triangles':[9500,3200],'smooth':9},lod)
  m=a.mesh;pos=np.asarray(m.p);ground=pos[:,1].min();pos[:,1]-=ground;m.p=pos.tolist()
  lo,hi=pos.min(0),pos.max(0)
  # Non-tiling normalized side projection for the smooth coat; no mirrored
  # discontinuities. Dark mane and face details keep individual atlas UVs.
  for i,p in enumerate(pos[:stats['bodyVertices']]):
   q=(p-lo)/np.maximum(hi-lo,.001);m.uv[i]=uv('fur',.07+.86*(.84*q[2]+.16*q[0]),.06+.88*q[1])
  if lod==0:bounds={'min':lo.tolist(),'max':hi.tolist()};anchors={k:[v[0],v[1]-ground,v[2]] for k,v in a.anchors.items()}
  model=write_glb(OUT/'models'/f'chestnut-horse-lod{lod}.glb',[m],[{'name':'Chestnut coat and mane','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':.82}}],[('equine-coat',texture,'image/jpeg')],[{'wrapS':33071,'wrapT':33071,'minFilter':9987,'magFilter':9729}],[{'source':0,'sampler':0}],'ITAV Alpha 11F.3 original equine pilot','chestnut-horse',ROOT)
  model.update(lod=lod,anatomy=stats);lods.append(model);print(lod,model['triangles'],model['bytes'])
 assert lods[0]['triangles']<19000 and lods[1]['triangles']<lods[0]['triangles']*.66
 lo,hi=bounds['min'],bounds['max'];asset={'label':'Bay horse · detail refinement','species':'horse','kind':'livestock','description':'Original bay horse with refined head anatomy, detailed eyes, muzzle, individually sculpted mane locks and shaded coat. Static review.','bounds':bounds,'width':2*max(abs(lo[0]),abs(hi[0])),'depth':2*max(abs(lo[2]),abs(hi[2])),'height':hi[1]-lo[1],'colliders':[],'floorHeight':0,'anchors':anchors,'model':lods[0],'lods':lods}
 (OUT/'manifest.json').write_text(json.dumps({'version':'11F.3','assets':{'chestnut-horse':asset}},indent=2)+'\n')
if __name__=='__main__':main()
