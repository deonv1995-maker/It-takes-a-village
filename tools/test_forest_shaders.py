"""Optional Linux build check: compile/link actual benchmark GLSL using EGL/GLES 3.
Not a WebGL conformance check, not a browser or performance benchmark.
"""
import ctypes as C, ctypes.util, os, re, sys
from pathlib import Path
os.environ.setdefault('EGL_PLATFORM','surfaceless')
os.environ.setdefault('LIBGL_ALWAYS_SOFTWARE','1')
egl=C.CDLL(C.util.find_library('EGL') or 'libEGL.so.1')
gl=C.CDLL(C.util.find_library('GLESv2') or 'libGLESv2.so.2')
P=C.c_void_p;I=C.c_int;U=C.c_uint;B=C.c_char_p
def fn(lib,name,ret,args):
 f=getattr(lib,name);f.restype=ret;f.argtypes=args;return f
display=fn(egl,'eglGetDisplay',P,[P])(None);assert display
assert fn(egl,'eglInitialize',U,[P,C.POINTER(I),C.POINTER(I)])(display,None,None),'EGL initialize failed'
assert fn(egl,'eglBindAPI',U,[U])(0x30A0)
cfg=P();n=I();attrib=(I*9)(0x3033,1,0x3040,0x40,0x3024,8,0x3025,8,0x3038)
assert fn(egl,'eglChooseConfig',U,[P,C.POINTER(I),C.POINTER(P),I,C.POINTER(I)])(display,attrib,C.byref(cfg),1,C.byref(n)) and n.value
ctx=fn(egl,'eglCreateContext',P,[P,P,P,C.POINTER(I)])(display,cfg,None,(I*3)(0x3098,3,0x3038));assert ctx
surface=fn(egl,'eglCreatePbufferSurface',P,[P,P,C.POINTER(I)])(display,cfg,(I*5)(0x3057,8,0x3056,8,0x3038));assert surface
assert fn(egl,'eglMakeCurrent',U,[P,P,P,P])(display,surface,surface,ctx)
path=Path(sys.argv[1] if len(sys.argv)>1 else 'tools/forest_benchmark_template.html')
source=path.read_text();p=fn(gl,'glCreateProgram',U,[])()
for name,kind in [('VS',0x8B31),('FS',0x8B30)]:
 data=re.search(r'const '+name+r'=`([\s\S]*?)`',source).group(1).encode();shader=fn(gl,'glCreateShader',U,[U])(kind)
 fn(gl,'glShaderSource',None,[U,I,C.POINTER(B),C.POINTER(I)])(shader,1,C.byref(B(data)),None)
 fn(gl,'glCompileShader',None,[U])(shader)
 st=I();fn(gl,'glGetShaderiv',None,[U,U,C.POINTER(I)])(shader,0x8B81,C.byref(st))
 buf=C.create_string_buffer(8192);fn(gl,'glGetShaderInfoLog',None,[U,I,C.POINTER(I),P])(shader,len(buf),None,buf);assert st.value,buf.value.decode()
 fn(gl,'glAttachShader',None,[U,U])(p,shader);print(name,'compiled')
fn(gl,'glLinkProgram',None,[U])(p);st=I();fn(gl,'glGetProgramiv',None,[U,U,C.POINTER(I)])(p,0x8B82,C.byref(st));buf=C.create_string_buffer(8192)
fn(gl,'glGetProgramInfoLog',None,[U,I,C.POINTER(I),P])(p,len(buf),None,buf);assert st.value,buf.value.decode()
print('Program linked (native GLES 3, not WebGL).')
