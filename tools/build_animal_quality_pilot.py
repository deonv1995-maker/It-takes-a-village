"""Original chestnut horse anatomical pilot, independent from stable livestock assets."""
import json, math
from pathlib import Path
import numpy as np
from PIL import Image
from wildlife_geometry import Animal,blend,palette,solid
from anatomy import fuse_body
from surface_atlas import make_atlas,uv
from gltf_asset import write_glb
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'art/animal-pilot'
def smooth(x): x=max(0,min(1,x));return x*x*(3-2*x)
def gauss(x,y,z,sx,sy,sz):return math.exp(-((x/sx)**2+(y/sy)**2+(z/sz)**2))
def coat(p,n,f):
 x,y,z=p;ax=abs(x)
 warm=(.53,.205,.085);dark=(.23,.065,.027);light=(.75,.36,.16)
 c=blend(warm,dark,.48*max(0,n[1]));c=blend(c,light,.35*max(0,-n[1]))
 # Regional chestnut gradients, fine variation and subtle muscle accents.
 muscle=.20*gauss(ax-.23,y-1.22,z+.64,.13,.25,.23)+.17*gauss(ax-.19,y-1.18,z-.48,.10,.24,.22)
 c=blend(c,light,muscle*1.4)
 c=blend(c,dark,.18*gauss(ax-.25,y-1.02,z+.18,.10,.24,.22))
 fleck=1+.045*math.sin(x*113+y*83+z*61)+.03*math.sin(x*29-y*17+z*42)+.027*math.cos(y*139-z*73)
 c=tuple(v*fleck for v in c)
 # Subtle darker lower limbs and muzzle; a tapered unique forehead mark.
 c=blend(c,(.12,.064,.037),.65*smooth((.45-y)/.36))
 muzzle=smooth((z-1.05)/.22)*smooth((1.66-y)/.35)
 c=blend(c,(.18,.115,.083),muzzle*.93)
 blaze=max(0,1-abs(x-.012*math.sin((y-1.5)*14))/.043)*smooth((z-.87)/.16)*smooth((y-1.38)/.18)*smooth((1.82-y)/.09)
 c=blend(c,(.79,.72,.58),smooth(blaze)*.88)
 # Lid shadows and small indented nostril colouring are baked into surface.
 orbital=gauss(ax-.119,y-1.739,z-.963,.045,.035,.043)
 c=blend(c,(.22,.083,.04),orbital*.6)
 nostril=gauss(ax-.081,y-1.345,z-1.291,.030,.024,.045)
 c=blend(c,(.026,.018,.015),nostril*.98)
 lip=gauss(ax-.075,y-(1.296+.07*(1.30-z)),z-1.238,.045,.012,.125)
 c=blend(c,(.08,.043,.029),lip*.72)
 return c
def horse(lod):
 a=Animal(lod,'fur',natural_eyes=True);a.anatomy_colour=coat
 def sculpt(rows,sides=22):a.loft(rows,coat,sides)
 # Barrel, withers and croup: curved top and changing chest/rib/loin cross sections.
 sculpt([(0,1.115,-1.04,.035,.055),(0,1.185,-.94,.185,.245),(0,1.18,-.78,.287,.293),(0,1.17,-.55,.278,.310),(0,1.12,-.32,.263,.324),(0,1.105,-.03,.283,.345),(0,1.12,.22,.278,.342),(0,1.17,.44,.245,.344),(0,1.21,.61,.172,.277),(0,1.18,.73,.06,.114)],30)
 # Oblique, deep neck into shoulder with a narrow throat and broad poll.
 sculpt([(0,1.13,.38,.131,.17),(0,1.25,.47,.215,.273),(0,1.40,.56,.180,.255),(0,1.55,.65,.145,.218),(0,1.69,.73,.103,.162),(0,1.80,.81,.079,.113),(0,1.84,.86,.061,.076)],28)
 # Profiled skull with lower jaw integrated into face, relatively long forehead
 # and blunt fleshy muzzle, instead of a sphere on a narrow wedge.
 sculpt([(0,1.79,.72,.043,.070),(0,1.805,.85,.116,.139),(0,1.73,.98,.128,.135),(0,1.63,1.07,.113,.101),(0,1.49,1.15,.092,.092),(0,1.39,1.235,.098,.076),(0,1.335,1.285,.105,.072),(0,1.295,1.31,.084,.052)],28)
 sculpt([(0,1.63,.91,.046,.063),(0,1.59,.98,.115,.110),(0,1.49,1.075,.095,.10),(0,1.38,1.17,.072,.071),(0,1.30,1.26,.079,.055)],20)
 for sign,side in [(-1,'L'),(1,'R')]:
  s=sign; shift=.035 if s>0 else -.025
  # Shoulder and hindquarter sculpted into barrel rather than limb sockets.
  sculpt([(s*.095,1.38,.44,.060,.084),(s*.180,1.27,.49,.145,.164),(s*.208,1.08,.46,.141,.160),(s*.205,.92,.47,.082,.087),(s*.19,.84,.50,.052,.056)],22)
  sculpt([(s*.09,1.39,-.74,.070,.091),(s*.19,1.27,-.72,.155,.170),(s*.205,1.12,-.69,.147,.169),(s*.215,.94,-.61,.114,.126),(s*.20,.80,-.54,.062,.073)],24)
  # Four distinct articulated limb profiles: carpus/fetlock on front, stifle
  # and rearward hock on hind. Slight stance offsets keep all four feet planted.
  for limb,rows in [
    ('front',[(s*.19,1.13,.49+shift,.10,.115),(s*.205,.94,.49+shift,.097,.106),(s*.207,.72,.51+shift,.059,.077),(s*.206,.58,.50+shift,.050,.060),(s*.206,.43,.52+shift,.035,.043),(s*.206,.25,.53+shift,.032,.037),(s*.206,.165,.54+shift,.043,.040),(s*.205,.10,.575+shift,.049,.043)]),
    ('hind',[(s*.20,1.14,-.70+shift,.12,.13),(s*.215,.91,-.60+shift,.110,.105),(s*.23,.76,-.59+shift,.075,.084),(s*.235,.56,-.80+shift,.053,.062),(s*.235,.45,-.83+shift,.043,.046),(s*.235,.23,-.81+shift,.035,.037),(s*.235,.15,-.79+shift,.044,.045),(s*.235,.10,-.76+shift,.049,.043)])]:
   sculpt(rows,20);x,y,z,r,_=rows[-1]
   # Flat-soled, bevelled solid hooves with forward toe and heel slope.
   hoof=palette((.13,.102,.081),(.18,.149,.119),(.12,.10,.085))
   a.loft([(x,.009,z+.025,.063,.076),(x,.022,z+.027,.064,.078),(x,.063,z+.018,.058,.064),(x,.101,z,.047,.048),(x,.11,z-.003,.042,.042)],hoof,16,'horn',join=False)
   for i,k in enumerate(['root','upper','joint','lower','ankle','contact']):
    a.anchor(limb+'.'+side+'.'+k,rows[round(i*(len(rows)-1)/5)][:3] if k!='contact' else (x,.01,z+.02))
  # Eyes sit in the face with dark socket pigment, not atop projecting spheres.
  a.ellipsoid((s*.122,1.739,.975),(.019,.026,.038),solid((.13,.069,.032)),16,join=False)
  a.ellipsoid((s*.138,1.739,.979),(.008,.018,.023),solid((.009,.006,.004)),10,join=False)
  a.ellipsoid((s*.145,1.747,.984),(.0028,.004,.004),solid((.50,.48,.40)),6,join=False)
  a.ellipsoid((s*.090,1.345,1.291),(.011,.019,.027),solid((.075,.038,.025)),12,join=False)
  a.ellipsoid((s*.098,1.348,1.292),(.005,.011,.017),solid((.021,.013,.011)),10,join=False)
  # Shaped ear with recessed front and warm interior pigment.
  def earcoat(p,n,f):return blend(coat(p,n,f),(.24,.102,.059),max(0,n[2])*.86)
  a.loft([(s*.064,1.845,.835,.031,.026),(s*.079,1.914,.815,.040,.028),(s*.098,1.977,.800,.027,.018),(s*.111,2.013,.794,.005,.003)],earcoat,14,'fur',join=False)
  a.anchor('ear.'+side+'.base',(s*.064,1.845,.835));a.anchor('ear.'+side+'.tip',(s*.111,2.013,.794))
 # Mane follows the crest with individually tapered locks; dark chestnut, no
 # separate floating ridge. Tail is one continuous mass with tapered locks.
 hair=palette((.105,.039,.018),(.17,.065,.027),(.23,.105,.047))
 a.loft([(0,1.51,.38,.025,.035),(.011,1.65,.47,.041,.065),(.022,1.78,.59,.047,.074),(.027,1.88,.72,.040,.068),(.017,1.93,.84,.036,.040)],hair,16,'hair',join=False)
 for i in range(7 if not lod else 4):
  t=i/(6 if not lod else 3);y=1.86-.29*t;z=.77-.36*t
  a.loft([(.019,y+.018,z,.037,.045),(.057,y-.067,z-.012,.044,.055),(.091,y-.15-.033*math.sin(i*2.1),z-.065,.028,.05),(.10,y-.22,z-.105,.003,.005)],hair,10,'hair',join=False)
 a.loft([(0,1.30,-.935,.035,.035),(.0,1.20,-1.05,.055,.059),(.017,1.05,-1.12,.079,.076),(.033,.79,-1.15,.094,.077),(.045,.55,-1.13,.081,.059),(.037,.31,-1.10,.040,.039),(.031,.22,-1.07,.005,.010)],hair,20,'hair',join=False)
 for i in [-1,1]:
  a.loft([(i*.033,.87,-1.16,.037,.043),(i*.055,.62,-1.16,.043,.041),(i*.051,.39,-1.12,.026,.029),(i*.035,.27,-1.09,.005,.003)],hair,12,'hair',join=False)
 for key,point in [('spine',(0,1.14,0)),('neck',(0,1.45,.58)),('head',(0,1.79,.85)),('nose',(0,1.335,1.31)),('tail',(0,1.30,-.94))]:a.anchor(key,point)
 return a
def main():
 for f in ('models','previews','textures'):(OUT/f).mkdir(parents=True,exist_ok=True)
 # Keep a separate review atlas. Short equine hair is much less directional
 # than the woodland fur atlas, avoiding broad streaks at close range.
 atlas=Image.open(make_atlas()).convert('RGB');ar=np.array(atlas);rng=np.random.default_rng(1162)
 n=128;fine=rng.normal(0,3.6,(n,n));cloud=np.asarray(Image.fromarray(rng.integers(0,255,(20,20),dtype=np.uint8)).resize((n,n),Image.Resampling.BICUBIC),dtype=float)
 fur=np.clip(239+fine+(cloud-128)*.085,212,252).astype(np.uint8);ar[:128,:128,:]=fur[:,:,None]
 texture=OUT/'textures'/'horse-coat.jpg';Image.fromarray(ar).save(texture,quality=94,subsampling=0)
 lods=[];bounds=anchors=None
 for lod in (0,1):
  a=horse(lod);stats=fuse_body(a,{'voxel':[.007,.012],'triangles':[6500,2700],'smooth':7},lod)
  m=a.mesh;pos=np.asarray(m.p);ground=pos[:,1].min();pos[:,1]-=ground;m.p=pos.tolist()
  lo,hi=pos.min(0),pos.max(0)
  # Non-tiling normalized side projection for the smooth coat; no mirrored
  # discontinuities. Dark mane and face details keep individual atlas UVs.
  for i,p in enumerate(pos[:stats['bodyVertices']]):
   q=(p-lo)/np.maximum(hi-lo,.001);m.uv[i]=uv('fur',.07+.86*(.84*q[2]+.16*q[0]),.06+.88*q[1])
  if lod==0:bounds={'min':lo.tolist(),'max':hi.tolist()};anchors={k:[v[0],v[1]-ground,v[2]] for k,v in a.anchors.items()}
  model=write_glb(OUT/'models'/f'chestnut-horse-lod{lod}.glb',[m],[{'name':'Chestnut coat and mane','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':.82}}],[('equine-coat',texture,'image/jpeg')],[{'wrapS':33071,'wrapT':33071,'minFilter':9987,'magFilter':9729}],[{'source':0,'sampler':0}],'ITAV Alpha 11F.2 original equine pilot','chestnut-horse',ROOT)
  model.update(lod=lod,anatomy=stats);lods.append(model);print(lod,model['triangles'],model['bytes'])
 assert lods[0]['triangles']<11500 and lods[1]['triangles']<lods[0]['triangles']*.66
 lo,hi=bounds['min'],bounds['max'];asset={'label':'Chestnut horse · anatomy pilot','species':'horse','kind':'livestock','description':'Original chestnut horse with fitted muscle volumes, long equine face, sculpted hooves and mane. Static quality review.','bounds':bounds,'width':2*max(abs(lo[0]),abs(hi[0])),'depth':2*max(abs(lo[2]),abs(hi[2])),'height':hi[1]-lo[1],'colliders':[],'floorHeight':0,'anchors':anchors,'model':lods[0],'lods':lods}
 (OUT/'manifest.json').write_text(json.dumps({'version':'11F.2','assets':{'chestnut-horse':asset}},indent=2)+'\n')
if __name__=='__main__':main()
