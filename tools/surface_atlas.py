"""Single neutral, deterministic surface atlas for original character art.
Tint and markings remain vertex-authored. One texture/material per model.
Tile edges have a 4-pixel guard; cylindrical UVs follow each authored profile.
"""
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw
ROOT=Path(__file__).resolve().parents[1]
ATLAS=ROOT/'art/shared/surface-atlas.jpg'
TILES=('fur','feather','cloth','skin','hair','leather','horn','smooth')
N=128
def uv(surface,u,v):
    i=TILES.index(surface)
    return ((i%4*N+4+u*(N-8))/ (N*4),(i//4*N+4+v*(N-8))/(N*2))
def make_atlas():
    rng=np.random.default_rng(11404);y,x=np.mgrid[:N,:N]
    def noise(w,h):
        a=Image.fromarray(rng.integers(0,256,(h,w),dtype=np.uint8))
        return (np.asarray(a.resize((N,N),Image.Resampling.BICUBIC),dtype=float)-127)/128
    fine=noise(N,N);cloud=noise(14,16);strand=noise(96,45)
    bend=2.3*noise(7,9)
    fur=226+15*strand+9*noise(48,32)+4*cloud+7*fine
    # Short tapered hair strokes, not long repeating wood-grain bands.
    im=Image.fromarray(np.clip(fur,0,255).astype(np.uint8));draw=ImageDraw.Draw(im)
    for _ in range(3300):
        xx,yy=rng.integers(0,N,2);length=int(rng.integers(2,6));v=int(rng.integers(177,250))
        draw.line((int(xx),int(yy),int(xx)+int(rng.integers(-1,2)),int(yy)+length),fill=v,width=1)
    fur=np.asarray(im,dtype=float)
    # Broad overlapping feather barbs, broken by natural value variation.
    feather=225+14*noise(40,30)+9*fine+6*np.cos((x+3*np.sin(y/12))*1.25)+8*np.sin(y*.65+np.sin(x*.15))
    cloth=222+11*np.cos(x*np.pi*.72)+10*np.cos(y*np.pi*.73)+11*noise(28,30)+10*cloud+4*fine
    skin=241+7*cloud+6*noise(35,32)+5*fine
    hair=223+20*strand+9*np.sin((x+bend)*1.45)+6*cloud+4*fine
    leather=226+15*noise(44,45)+12*cloud+9*fine
    horn=231+13*np.cos(y*.72+2*noise(9,12))+12*cloud+5*fine
    smooth=np.full_like(x,247,dtype=float)
    atlas=np.zeros((N*2,N*4),np.uint8)
    for i,t in enumerate((fur,feather,cloth,skin,hair,leather,horn,smooth)):
        atlas[i//4*N:(i//4+1)*N,i%4*N:(i%4+1)*N]=np.clip(t,145,255).astype(np.uint8)
    ATLAS.parent.mkdir(parents=True,exist_ok=True)
    Image.fromarray(atlas).convert('RGB').save(ATLAS,quality=91,subsampling=0)
    return ATLAS
