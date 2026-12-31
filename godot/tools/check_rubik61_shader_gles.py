"""Independent Mesa GLES3 compilation of the exact Godot fragment math.
This is not a Godot render or target hardware FPS test. Requires local EGL
surfaceless support and adapts Godot's varying/output built-ins only.
"""
import ctypes as C,os,re
from pathlib import Path
os.environ.setdefault('EGL_PLATFORM','surfaceless')
os.environ.setdefault('LIBGL_ALWAYS_SOFTWARE','1')
E=C.CDLL('libEGL.so.1'); G=C.CDLL('libGLESv2.so.2')
def api(lib,name,restype,*args):
 f=getattr(lib,name);f.restype=restype;f.argtypes=args;return f
ptr=C.c_void_p;I=C.c_int;U=C.c_uint;P=C.c_char_p
D=api(E,'eglGetDisplay',ptr,ptr)(None);major=I();minor=I()
assert api(E,'eglInitialize',U,ptr,C.POINTER(I),C.POINTER(I))(D,C.byref(major),C.byref(minor))
assert api(E,'eglBindAPI',U,U)(0x30A0)
attrs=(I*13)(0x3024,8,0x3023,8,0x3022,8,0x3033,1,0x3040,0x40,0x3038,0,0)
cfg=ptr();count=I();assert api(E,'eglChooseConfig',U,ptr,C.POINTER(I),C.POINTER(ptr),I,C.POINTER(I))(D,attrs,C.byref(cfg),1,C.byref(count)) and count.value==1
surf=api(E,'eglCreatePbufferSurface',ptr,ptr,ptr,C.POINTER(I))(D,cfg,(I*5)(0x3057,256,0x3056,64,0x3038))
ctx=api(E,'eglCreateContext',ptr,ptr,ptr,ptr,C.POINTER(I))(D,cfg,None,(I*3)(0x3098,3,0x3038))
assert surf and ctx and api(E,'eglMakeCurrent',U,ptr,ptr,ptr,ptr)(D,surf,surf,ctx)
source=(Path(__file__).resolve().parents[1]/'rubik49_concrete.gdshader').read_text()
s=source[source.index('uniform bool'):];s=re.sub(r'uniform bool (\w+)=false;',r'uniform bool \1;',s)
s=s.replace('varying vec3','in vec3')
s=re.sub(r'void vertex\(\)\{[^\n]*\}\n','',s)
s=s.replace('void fragment(){','out vec4 outColor;\nvoid main(){\nvec3 ALBEDO; float ROUGHNESS;')
s=s.replace('ROUGHNESS=wall_joint_design?.89:.94;','ROUGHNESS=wall_joint_design?.89:.94;\noutColor=vec4(ALBEDO,ROUGHNESS);')
frag='#version 300 es\nprecision highp float;\n'+s
vert='''#version 300 es
precision highp float;
out vec3 wp;out vec3 wn;
uniform float target;
uniform float wall_side;
uniform float scale_x;
uniform float scale_y;
void main(){
vec2 p=gl_VertexID==0?vec2(-1.,-1.):(gl_VertexID==1?vec2(3.,-1.):vec2(-1.,3.));
vec2 d=normalize(vec2(.932,-.363));vec2 n=vec2(-d.y,d.x);
vec2 xz=vec2(538.,295.)+d*(target+p.x*scale_x)+n*wall_side;
wp=vec3(xz.x,-18.+p.y*scale_y,xz.y);wn=vec3(0.,0.,1.);gl_Position=vec4(p,0.,1.);
}'''
def compile_(kind,code):
 h=api(G,'glCreateShader',U,U)(kind);a=P(code.encode());api(G,'glShaderSource',None,U,I,C.POINTER(P),C.POINTER(I))(h,1,C.byref(a),None);api(G,'glCompileShader',None,U)(h);ok=I();api(G,'glGetShaderiv',None,U,U,C.POINTER(I))(h,0x8B81,C.byref(ok));msg=C.create_string_buffer(8192);api(G,'glGetShaderInfoLog',None,U,I,C.POINTER(I),ptr)(h,len(msg),None,msg)
 assert ok.value,msg.value.decode();return h
v=compile_(0x8B31,vert);f=compile_(0x8B30,frag)
pr=api(G,'glCreateProgram',U)()
for h in (v,f):api(G,'glAttachShader',None,U,U)(pr,h)
api(G,'glLinkProgram',None,U)(pr);ok=I();api(G,'glGetProgramiv',None,U,U,C.POINTER(I))(pr,0x8B82,C.byref(ok));msg=C.create_string_buffer(8192);api(G,'glGetProgramInfoLog',None,U,I,C.POINTER(I),ptr)(pr,len(msg),None,msg)
assert ok.value,msg.value.decode()
print('PASS independent GLES3 fragment compile/link',api(G,'glGetString',P,U)(0x1F01).decode(),'not a Godot render')

# Render the actual fragment calculations as a tiny one-metre strip, only a
# mathematical material check (not the world/lighting/Godot screenshot).
api(G,'glUseProgram',None,U)(pr)
get=api(G,'glGetUniformLocation',I,U,P)
uni_i=api(G,'glUniform1i',None,I,I);uni_f=api(G,'glUniform1f',None,I,C.c_float)
uni_f(get(pr,b'target'),36.085567);uni_f(get(pr,b'wall_side'),-5.);uni_f(get(pr,b'scale_x'),.5);uni_f(get(pr,b'scale_y'),.1)
uni_i(get(pr,b'wall_joint_design'),1);uni_i(get(pr,b'soffit'),0)
api(G,'glViewport',None,I,I,I,I)(0,0,256,64)
def pixels():
 api(G,'glDrawArrays',None,U,I,I)(4,0,3)
 buf=(C.c_ubyte*(256*64*4))()
 api(G,'glReadPixels',None,I,I,I,I,U,U,ptr)(0,0,256,64,0x1908,0x1401,buf)
 return [buf[(256*32+i)*4] for i in range(256)]
line=pixels()
dark=[i for i in range(256) if line[i]<60]
assert 4<=len(dark)<=6 and all(124<=i<=131 for i in dark),(dark,line[120:136])
uni_i(get(pr,b'wall_joint_design'),0)
plain=pixels()
assert min(plain)>65, min(plain)
print('PASS independent material strip',len(dark),'dark pixels at 256px/m, expected 5.12px for 20mm; no stripe without wall material. No Godot scene render.')

# Independent photo-inspired procedural material variation across a 6m × 2m
# plain rectangle, avoiding any design seam. The test is not a game screenshot.
import numpy as np
uni_i(get(pr,b'wall_joint_design'),1)
uni_f(get(pr,b'target'),40.086);uni_f(get(pr,b'scale_x'),3.);uni_f(get(pr,b'scale_y'),1.)
api(G,'glDrawArrays',None,U,I,I)(4,0,3)
buf=(C.c_ubyte*(256*64*4))()
api(G,'glReadPixels',None,I,I,I,I,U,U,ptr)(0,0,256,64,0x1908,0x1401,buf)
lin=np.array(buf,dtype=float).reshape(-1,4)[:,:3].mean(1)/255.
srgb=np.where(lin<=.0031308,12.92*lin,1.055*np.power(lin,1/2.4)-.055)
per=np.percentile(srgb,[10,50,90]);ratio=per/per[1]
assert .8<ratio[0]<.99 and 1.01<ratio[2]<1.25,ratio
print('PASS independent weathering material variation p10/median/p90 ratios',ratio.tolist(),'not a Godot scene render')
