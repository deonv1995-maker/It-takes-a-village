"""Pilot-specific skin binding, using the existing humanoid skeleton/clip contract.

The fitted static assets remain immutable. Bind weights depend on anatomy anchors,
not vertex ordering, so both LODs share the same anatomical weighting rules.
"""
import numpy as np
from animation_rig import Rig

def smooth(a,b,x):
    t=np.clip((x-a)/(b-a),0,1)
    return t*t*(3-2*t)

class PilotRig(Rig):
    def __init__(self,spec,family):
        super().__init__(spec,family)
        self.female=spec['gender']=='female'
    def set_surface_uv(self,uv):
        self.uv=uv
    def set_surface_colors(self,colors):
        self.colors=colors
    def motion_clearance(self,points):
        # An animation-only apron clearance shape. Anchor it at the waist and
        # give the freely hanging lower panel room over the dress.
        if not self.female:return None
        u,v=self.uv.T;mask=(u>.5)&(u<.75)&(v>.25)&(v<.5)&(self.colors[:,0]>.45)
        delta=np.zeros_like(points)
        waist=self.anchors['pelvis'][1]
        # Taper at the apron side edges too, so the layer does not float
        # visibly away from the dress in profile.
        width=np.max(np.abs(points[mask,0]))
        edge=1-smooth(width*.55,width*.92,np.abs(points[:,0]))
        delta[:,2]=mask*(.004+.014*edge)*(1-smooth(waist-.17,waist+.015,points[:,1]))
        return delta
    def weights(self,points,triangles):
        a=self.anchors;n=len(points)
        full=np.zeros((n,len(self.bones)),dtype=float)
        def put(name,value,mask=None):
            full[:,self.lookup[name]]+=value if mask is None else value*mask
        x,y,z=points.T;ax=np.abs(x)
        pelvis=a['pelvis'][1];spine=a['spine'][1];neck=a['neck'][1];head=a['head'][1]
        sh=np.asarray(a['shoulder.L']);el=np.asarray(a['elbow.L']);wr=np.asarray(a['wrist.L'])
        arm_center=np.interp(y,[wr[1],el[1],sh[1]],[wr[0],el[0],sh[0]])
        arm=smooth(arm_center-.085,arm_center-.028,ax)*smooth(wr[1]-.16,wr[1]-.10,y)*(1-smooth(sh[1]+.035,sh[1]+.085,y))
        u,v=self.uv.T
        exposed=(u<.5)&(v<.5)&(y<el[1]+.05)
        # The only exposed skin below the elbow is arm/hand. Never allow
        # fingertips to acquire pelvis or leg influence at the relaxed rest pose.
        arm=np.where(exposed,1.,arm)
        cloth=(u>.5)&(u<.75)&(v>.25)&(v<.5)
        # Tunic/skirts, belts and trousers are not forearms, even when their
        # silhouette overlaps a relaxed hand at hip height.
        arm=np.where((y<pelvis+.075)&(ax<arm_center-.025)&~exposed,0.,arm)
        # Head/hair remain rigid; blend only the anatomical base of the neck.
        u,v=self.uv.T
        hair_or_features=(u>.5)&(v<.25)
        skull=np.maximum(smooth(neck-.045,head-.025,y),hair_or_features.astype(float))
        arm*=1-skull
        remaining=1-arm-skull
        leg=1-smooth(pelvis-.13,pelvis+.08,y)
        torso=remaining*(1-leg)
        lower=remaining*leg
        spine_mix=smooth(pelvis-.01,spine+.035,y)
        neck_mix=smooth(neck-.10,neck+.015,y)
        put('head',skull)
        put('neck',torso*neck_mix)
        put('spine',torso*(1-neck_mix)*spine_mix)
        put('pelvis',torso*(1-neck_mix)*(1-spine_mix))
        # Distinct side assignments derived from actual anchor signs.
        for side in ('L','R'):
            signed=x*np.sign(a['shoulder.'+side][0])
            side_arm=(signed>=0).astype(float) if side=='L' else (signed>0).astype(float)
            elbow=smooth(el[1]-.075,el[1]+.075,y)
            hand=1-smooth(wr[1]-.035,wr[1]+.035,y)
            put('hand.'+side,arm*hand*side_arm)
            put('forearm.'+side,arm*(1-hand)*(1-elbow)*side_arm)
            put('upperArm.'+side,arm*(1-hand)*elbow*side_arm)
            hip=a['hip.'+side][1];knee=a['knee.'+side][1];ankle=a['ankle.'+side][1]
            # The dress/apron spans both legs. Broad seam blending prevents a hard
            # left/right split; footwear uses the narrower anatomical influence.
            skirt=cloth & (y<pelvis) & (self.female | (self.colors[:,0]>.32))
            side_leg=np.where(skirt,smooth(-.105,.105,signed),smooth(-.035,.035,signed))
            shin=1-smooth(knee-.095,knee+.095,y)
            foot=1-smooth(ankle-.025,ankle+.055,y)
            hipmix=1-smooth(hip-.13,hip+.015,y)
            # A continuous cloth shell follows the pelvis in the upper skirt and
            # both legs below; this is a skinning approximation, not cloth physics.
            put('pelvis',lower*side_leg*(1-hipmix))
            put('thigh.'+side,lower*side_leg*hipmix*(1-shin))
            put('shin.'+side,lower*side_leg*hipmix*shin*(1-foot))
            put('foot.'+side,lower*side_leg*hipmix*shin*foot)
        if self.female:
            # The apron is a separate shell over the fitted dress. Sample the
            # underlying dress surface, instead of independently guessing its
            # knee weights. Project onto triangle planes, then clamp barycentrics.
            apron=cloth & (self.colors[:,0]>.45)
            dress=cloth & (self.colors[:,0]<.40)
            ts=triangles[np.all(dress[triangles],axis=1)]
            ts=ts[np.max(points[ts,1],axis=1)<pelvis+.16]
            abc=points[ts];a0=abc[:,0];ab=abc[:,1]-a0;ac=abc[:,2]-a0
            d00=np.einsum('ij,ij->i',ab,ab);d01=np.einsum('ij,ij->i',ab,ac);d11=np.einsum('ij,ij->i',ac,ac)
            det=np.maximum(d00*d11-d01*d01,1e-16)
            for ix in np.flatnonzero(apron):
                delta=points[ix]-a0
                d20=np.einsum('ij,ij->i',delta,ab);d21=np.einsum('ij,ij->i',delta,ac)
                v=(d11*d20-d01*d21)/det;w=(d00*d21-d01*d20)/det
                bc=np.clip(np.column_stack((1-v-w,v,w)),0,1)
                bc/=np.maximum(bc.sum(1,keepdims=True),1e-9)
                projected=np.einsum('ij,ijk->ik',bc,abc)
                closest=np.argmin(np.linalg.norm(projected-points[ix],axis=1))
                full[ix]=bc[closest]@full[ts[closest]]
        order=np.argsort(-full,axis=1)[:,:4]
        weights=np.take_along_axis(full,order,axis=1)
        assert np.all(weights.sum(1)>0)
        weights/=weights.sum(1,keepdims=True)
        return order.astype('<u2'),weights.astype('<f4')
