"""Alpha 11E.6d: independently animated left-hand torch with ready/stow transitions."""
from build_pilot_axe_action import build, OUT

READY=((0,0,0),(0,0,0))
STOWED=((-12,-3,-8),(-.035,-.88,.07))
# Poses use camera-space pitch/yaw/roll and metre offsets. No harvesting event.
IDLE=[
    (0.0,*READY),
    (0.6,(1.3,-1.6,1.2),(-.004,.006,.004)),
    (1.2,*READY),
    (1.8,(-1.3,1.6,-1.2),(.004,-.006,-.004)),
    (2.4,*READY),
]
WALK=[
    (0.0,*READY),
    (.25,(2.0,2.0,1.5),(.014,-.024,-.012)),
    (.5,*READY),
    (.75,(-2.0,-2.0,-1.5),(-.014,-.024,.012)),
    (1.0,*READY),
]
EQUIP=[
    (0.0,*STOWED),
    (.18,(-8,-2,-5),(-.025,-.42,.055)),
    (.40,*READY),
]
STOW=[(round(.4-t,8),r,p) for t,r,p in reversed(EQUIP)]
PROFILES=[
    ('torch_idle',IDLE,{'loop':True,'startPose':'ready','endPose':'ready'}),
    ('torch_walk',WALK,{'loop':True,'startPose':'ready','endPose':'ready'}),
    ('torch_equip',EQUIP,{'loop':False,'startPose':'stowed','endPose':'ready'}),
    ('torch_stow',STOW,{'loop':False,'startPose':'ready','endPose':'stowed'}),
]
if __name__=='__main__':
    build(asset_key='woman-torch',out=OUT/'torch',version='11E.6d-candidate',profiles=PROFILES)
