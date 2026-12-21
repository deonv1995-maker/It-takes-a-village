"""Alpha 11F.4: new original equine silhouette, sculpted from anatomical landmarks.

The previous upright-neck experiment is deliberately not used as geometry.
The shared native game asset pipeline performs only fusion and LOD reduction.
Coordinates are metres, +Y up, +Z forward.
"""
import math,json
from pathlib import Path
import numpy as np
from PIL import Image
from wildlife_geometry import Animal,blend,palette,solid
from anatomy import fuse_body
from surface_atlas import make_atlas,uv
from gltf_asset import write_glb
ROOT=Path(__file__).resolve().parents[1];OUT=ROOT/'art/equine-anatomy'
def smooth(x):
    x=max(0,min(1,x));return x*x*(3-2*x)
def g(x,y,z,p,r):
    return math.exp(-sum(((a-b)/c)**2 for a,b,c in zip((x,y,z),p,r)))
def coat(p,n,f):
    x,y,z=p;ax=abs(x)
    chest=(.48,.186,.075);dark=(.12,.046,.023);light=(.73,.32,.13)
    c=blend(chest,dark,.22*max(0,n[1]));c=blend(c,light,.26*max(0,-n[1]))
    # Broad muscle planes; no periodic wood-grain bands.
    lightmask=.32*g(ax,y,z,(.23,1.27,.31),(.15,.25,.24))+.38*g(ax,y,z,(.25,1.26,-.72),(.15,.29,.29))+.34*g(ax,y,z,(.14,1.63,1.18),(.066,.17,.16))
    shadow=.23*g(ax,y,z,(.23,1.07,.04),(.10,.15,.20))+.27*g(ax,y,z,(.25,1.12,-.38),(.10,.20,.19))+.20*g(ax,y,z,(.17,1.42,.83),(.09,.13,.25))
    c=blend(c,light,lightmask);c=blend(c,dark,shadow)
    c=blend(c,(.045,.024,.015),.91*smooth((.63-y)/.48))
    # Individual broken flaxen stockings add strong silhouette cues.
    if (x>0 and z<-.40) or (x<0 and z>.05):
        sock=.26+.035*math.sin(z*47+x*32)+.02*math.cos(z*72-y*43)
        c=blend(c,(.69,.60,.45),smooth((sock-y)/.065)*.95)
    # The muzzle is dark, with naturally feathered pigment and a shadowed
    # lower lip, not a separate ball attached to the face.
    muzzle=smooth((z-1.23)/.20)*smooth((1.57-y)/.23)
    c=blend(c,(.075,.047,.036),muzzle*.94)
    eye=g(ax,y,z,(.126,1.793,1.197),(.055,.050,.068))
    c=blend(c,(.083,.034,.019),eye*.80)
    c=blend(c,(.028,.016,.012),g(ax,y,z,(.095,1.400,1.466),(.031,.036,.043))*.98)
    c=blend(c,(.07,.032,.018),g(ax,y,z,(.06,1.326,1.438),(.060,.016,.100))*.73)
    fine=1+.025*math.sin(x*131+y*83+z*91)*math.cos(z*67-y*41)+.023*math.sin(x*51-z*111)*math.sin(y*103)
    return tuple(v*fine for v in c)
def model(lod):
    a=Animal(lod,'fur',natural_eyes=True);a.anatomy_colour=coat
    def s(rows,n=24):a.loft(rows,coat,n)
    # One continuous barrel, withers and sloped neck. The changing axes and
    # section depths naturally form the topline and concave throat.
    s([(0,1.27,-1.045,.038,.093),(0,1.23,-.96,.165,.263),
       (0,1.20,-.81,.282,.335),(0,1.19,-.61,.289,.325),
       (0,1.15,-.40,.259,.314),(0,1.13,-.18,.273,.354),
       (0,1.16,.04,.286,.365),(0,1.22,.25,.264,.372),
       (0,1.31,.43,.225,.338),(0,1.48,.63,.164,.253),
       (0,1.69,.84,.125,.185),(0,1.795,1.02,.105,.134),
       (0,1.805,1.13,.080,.094)],36)
    # Shorter, vertically inclined head with distinct angular mandible,
    # broad cheeks, narrowed nose bridge and fleshy square muzzle.
    s([(0,1.83,1.06,.049,.053),(0,1.86,1.16,.111,.124),
       (0,1.79,1.245,.137,.132),(0,1.68,1.32,.116,.114),
       (0,1.56,1.391,.088,.091),(0,1.45,1.445,.100,.080),
       (0,1.385,1.468,.107,.076),(0,1.337,1.455,.081,.052),
       (0,1.317,1.433,.040,.023)],32)
    s([(0,1.76,1.10,.055,.057),(0,1.70,1.145,.135,.111),
       (0,1.61,1.195,.142,.099),(0,1.52,1.255,.106,.085),
       (0,1.43,1.35,.069,.061),(0,1.35,1.425,.071,.036)],24)
    for sign,side in [(-1,'L'),(1,'R')]:
        # The shoulder sits under the wither and reaches the elbow at the
        # rear of the brisket. Stance counterbalances the sloping neck.
        shift=.055 if sign>0 else -.035;x=sign
        s([(x*.095,1.44,.16,.06,.10),(x*.16,1.30,.28,.134,.174),
           (x*.21,1.12,.35,.14,.161),(x*.205,.96,.32,.097,.122),
           (x*.19,.84,.34,.063,.075)],26)
        s([(x*.12,1.40,-.79,.090,.105),(x*.19,1.28,-.76,.164,.183),
           (x*.21,1.10,-.73,.174,.176),(x*.22,.94,-.67,.130,.132),
           (x*.217,.81,-.58,.085,.089)],26)
        for kind,rows in [
            ('front',[(x*.175,1.16,.30+shift,.096,.125),(x*.20,.94,.33+shift,.096,.105),
                      (x*.21,.75,.37+shift,.066,.084),(x*.21,.60,.385+shift,.046,.057),
                      (x*.21,.53,.385+shift,.049,.054),(x*.21,.40,.42+shift,.028,.035),
                      (x*.21,.24,.41+shift,.030,.035),(x*.211,.19,.42+shift,.043,.043),
                      (x*.211,.135,.45+shift,.039,.039),(x*.211,.098,.48+shift,.045,.048)]),
            ('hind',[(x*.20,1.14,-.73+shift,.128,.154),(x*.22,.94,-.69+shift,.13,.116),
                     (x*.224,.79,-.66+shift,.089,.090),(x*.232,.65,-.76+shift,.063,.071),
                     (x*.237,.50,-.84+shift,.050,.064),(x*.237,.40,-.84+shift,.040,.045),
                     (x*.237,.26,-.83+shift,.029,.036),(x*.238,.19,-.83+shift,.043,.042),
                     (x*.238,.135,-.79+shift,.039,.040),(x*.238,.098,-.76+shift,.045,.048)])]:
            s(rows,22);px,y,pz,_,_=rows[-1]
            # Squared hoof, natural sloping front wall and pronounced fetlock.
            hoof=palette((.106,.087,.066),(.15,.127,.103),(.19,.164,.132))
            if (x>0 and kind=='hind') or (x<0 and kind=='front'):
                hoof=palette((.31,.255,.184),(.40,.32,.23),(.24,.19,.13))
            a.loft([(px,.004,pz+.017,.065,.078),(px,.016,pz+.017,.067,.080),
                    (px,.059,pz+.017,.059,.065),(px,.098,pz+.017,.049,.050),
                    (px,.111,pz+.017,.042,.044)],hoof,18,'horn',join=False)
            for i,k in enumerate(['root','upper','joint','lower','ankle','contact']):
                a.anchor(kind+'.'+side+'.'+k,rows[round(i*(len(rows)-1)/5)][:3] if k!='contact' else (px,.004,pz+.025))
        # Eyes follow the lateral skull plane and have restrained pigmented rims.
        a.ellipsoid((x*.126,1.793,1.197),(.020,.030,.037),solid((.12,.052,.032)),18,join=False)
        a.ellipsoid((x*.143,1.793,1.202),(.009,.019,.025),solid((.025,.013,.007)),14,join=False)
        a.ellipsoid((x*.151,1.800,1.208),(.002,.003,.003),solid((.50,.47,.38)),8,join=False)
        a.ellipsoid((x*.096,1.402,1.467),(.012,.023,.027),solid((.075,.037,.024)),16,join=False)
        a.ellipsoid((x*.105,1.402,1.475),(.006,.015,.019),solid((.021,.011,.008)),12,join=False)
        def ear(p,n,f):return blend(coat(p,n,f),(.10,.044,.026),max(0,n[2])*.8)
        a.loft([(x*.065,1.937,1.125,.032,.026),(x*.082,2.001,1.145,.037,.029),
                (x*.104,2.064,1.165,.027,.016),(x*.126,2.105,1.18,.004,.003)],ear,14,'fur',join=False)
        a.anchor('ear.'+side+'.base',(x*.065,1.937,1.125));a.anchor('ear.'+side+'.tip',(x*.126,2.105,1.18))
    # Short, close-lying mane follows the sloping crest instead of resembling
    # a helmet or long curtain. Tail grows from the dock at the rear hip.
    hair=palette((.027,.015,.011),(.066,.036,.020),(.125,.069,.037))
    a.loft([(.014,1.96,1.12,.030,.025),(.021,1.925,1.183,.034,.032),(.011,1.882,1.247,.019,.018),(.005,1.855,1.272,.004,.004)],hair,12,'hair',join=False)
    a.loft([(0,1.35,-.99,.044,.042),(.014,1.23,-1.082,.061,.066),
            (.025,1.02,-1.13,.087,.079),(.034,.74,-1.15,.099,.082),
            (.046,.49,-1.12,.084,.064),(.037,.27,-1.095,.045,.039),
            (.029,.18,-1.066,.009,.012)],hair,24,'hair',join=False)
    for i in range(7 if not lod else 3):
        x=(i%3-1)*.056;z=-1.15-(i//3)*.016
        a.loft([(x,.92,z,.027,.027),(x+.02,.69,z-.01,.031,.027),(x+.04,.46,z+.013,.024,.026),(x+.027,.23+.026*math.sin(i*3),z+.05,.004,.006)],hair,10,'hair',join=False)
    for k,p in [('spine',(0,1.19,-.15)),('neck',(0,1.46,.63)),('head',(0,1.83,1.16)),('nose',(0,1.385,1.468)),('tail',(0,1.35,-.99))]:a.anchor(k,p)
    return a
def main():
    for k in ('models','previews','textures'):(OUT/k).mkdir(parents=True,exist_ok=True)
    # Fine stochastic hair in the atlas, not repeating broad stripes.
    atlas=Image.open(make_atlas()).convert('RGB').resize((1024,512),Image.Resampling.BICUBIC)
    ar=np.array(atlas);rng=np.random.default_rng(1164);n=256
    cloud=np.asarray(Image.fromarray(rng.integers(0,255,(20,20),dtype=np.uint8)).resize((n,n),Image.Resampling.BICUBIC),dtype=float)
    fur=np.clip(232+rng.normal(0,5,(n,n))+(cloud-128)*.10,190,249).astype(np.uint8)
    ar[:n,:n,:]=fur[:,:,None];texture=OUT/'textures'/'equine-coat.jpg';Image.fromarray(ar).save(texture,quality=92,subsampling=0)
    lods=[];bounds=anchors=None
    for lod in (0,1):
        a=model(lod);stats=fuse_body(a,{'voxel':[.006,.012],'triangles':[8400,3100],'smooth':12},lod)
        m=a.mesh
        body=np.asarray(m.p[:stats['bodyVertices']])
        mane=palette((.028,.016,.012),(.060,.031,.019),(.121,.064,.034))
        rows=[]
        for i,z in enumerate(np.linspace(.235,1.11,23 if not lod else 12)):
            band=body[(abs(body[:,2]-z)<.042)&(abs(body[:,0])<.075)]
            if len(band)<4:band=body[np.argsort((body[:,2]-z)**2+body[:,0]**2)[:18]]
            y=float(np.percentile(band[:,1],95))
            taper=.30+.70*math.sin(math.pi*i/(22 if not lod else 11))**.45
            rows.append((.012,y-.008,float(z),.032*taper,.038*taper))
        a.loft(rows,mane,18,'hair',join=False)
        # Thin contiguous drape at the right crest keeps the mane attached.
        a.loft([(x+.020,y-.027,z,w*.88,r*1.22) for x,y,z,w,r in rows],mane,16,'hair',join=False)
        pos=np.asarray(m.p);floor=pos[:,1].min();pos[:,1]-=floor;m.p=pos.tolist();lo,hi=pos.min(0),pos.max(0)
        for i,p in enumerate(pos[:stats['bodyVertices']]):
            q=(p-lo)/np.maximum(hi-lo,.001);m.uv[i]=uv('fur',.07+.86*(.84*q[2]+.16*q[0]),.06+.88*q[1])
        if lod==0:bounds={'min':lo.tolist(),'max':hi.tolist()};anchors={k:[p[0],p[1]-floor,p[2]] for k,p in a.anchors.items()}
        data=write_glb(OUT/'models'/f'anatomical-horse-lod{lod}.glb',[m],[{'name':'Equine coat','pbrMetallicRoughness':{'baseColorTexture':{'index':0},'metallicFactor':0,'roughnessFactor':.88}}],[('equine-coat',texture,'image/jpeg')],[{'wrapS':33071,'wrapT':33071,'minFilter':9987,'magFilter':9729}],[{'source':0,'sampler':0}],'ITAV Alpha 11F.4 silhouette rebuild','anatomical-horse',ROOT)
        data.update(lod=lod,anatomy=stats);lods.append(data);print(lod,data['triangles'],data['bytes'],flush=True)
    assert lods[0]['triangles']<19000 and lods[1]['triangles']<lods[0]['triangles']*.66
    lo,hi=bounds['min'],bounds['max']
    asset={'label':'Bay horse · anatomy rebuild','species':'horse','kind':'livestock','description':'Original equine silhouette with sloping crest, deep jaw, grounded stance and defined hocks, fetlocks and hooves. Static review.','bounds':bounds,'width':2*max(abs(lo[0]),abs(hi[0])),'depth':2*max(abs(lo[2]),abs(hi[2])),'height':hi[1]-lo[1],'colliders':[],'floorHeight':0,'anchors':anchors,'model':lods[0],'lods':lods}
    (OUT/'manifest.json').write_text(json.dumps({'version':'11F.4','assets':{'anatomical-horse':asset}},indent=2)+'\n')
if __name__=='__main__':main()
