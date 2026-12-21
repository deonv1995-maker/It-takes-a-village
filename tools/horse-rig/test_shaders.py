"""Link the actual GLSL ES 3.0 pairs using surfaceless Mesa EGL. Requires libEGL/GLES."""
import ctypes as C,os,re
from pathlib import Path
os.environ.setdefault('EGL_PLATFORM','surfaceless')
egl=C.CDLL('libEGL.so.1');gl=C.CDLL('libGLESv2.so.2')
I=C.c_int;U=C.c_uint;P=C.c_void_p;S=C.c_char_p
def f(lib,n,r,*args):
 p=getattr(lib,n);p.restype=r;p.argtypes=args;return p
display=f(egl,'eglGetDisplay',P,P)(None)
a=I();b=I();assert f(egl,'eglInitialize',U,P,C.POINTER(I),C.POINTER(I))(display,C.byref(a),C.byref(b))
assert f(egl,'eglBindAPI',U,U)(0x30A0)
config=P();count=I();attrs=(I*9)(0x3033,1,0x3040,0x40,0x3024,8,0x3023,8,0x3038)
assert f(egl,'eglChooseConfig',U,P,C.POINTER(I),C.POINTER(P),I,C.POINTER(I))(display,attrs,C.byref(config),1,C.byref(count)) and count.value
surface=f(egl,'eglCreatePbufferSurface',P,P,P,C.POINTER(I))(display,config,(I*5)(0x3057,8,0x3056,8,0x3038))
context=f(egl,'eglCreateContext',P,P,P,P,C.POINTER(I))(display,config,None,(I*3)(0x3098,3,0x3038))
assert context and surface
assert f(egl,'eglMakeCurrent',U,P,P,P,P)(display,surface,surface,context)
source=Path(__file__).with_name('studio.js').read_text()
shaders=dict(re.findall(r'const (vs|fs|boneVS|boneFS)=`(.*?)`;',source,re.S))
def compile(name,ty):
 s=f(gl,'glCreateShader',U,U)(ty);text=shaders[name].encode();p=S(text)
 f(gl,'glShaderSource',None,U,I,C.POINTER(S),C.POINTER(I))(s,1,C.byref(p),None)
 f(gl,'glCompileShader',None,U)(s);status=I()
 f(gl,'glGetShaderiv',None,U,U,C.POINTER(I))(s,0x8B81,C.byref(status))
 log=C.create_string_buffer(8192);f(gl,'glGetShaderInfoLog',None,U,I,C.POINTER(I),P)(s,len(log),None,log)
 assert status.value,log.value.decode();return s
for pair in [('vs','fs'),('boneVS','boneFS')]:
 p=f(gl,'glCreateProgram',U)()
 for s in [compile(pair[0],0x8B31),compile(pair[1],0x8B30)]:f(gl,'glAttachShader',None,U,U)(p,s)
 f(gl,'glLinkProgram',None,U)(p);status=I()
 f(gl,'glGetProgramiv',None,U,U,C.POINTER(I))(p,0x8B82,C.byref(status))
 log=C.create_string_buffer(8192);f(gl,'glGetProgramInfoLog',None,U,I,C.POINTER(I),P)(p,len(log),None,log)
 assert status.value,log.value.decode();print(*pair,'linked successfully')
