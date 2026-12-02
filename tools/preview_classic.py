#!/usr/bin/env python3
"""Render the real face shader on headless Mesa/OpenGL, then composite original app glyph atlases. Linux only.
This verifies desktop shader rendering, not the BMW GPU or the OEM warning overlays."""
import ctypes as C,os,json,re,base64,zlib
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]; APP=ROOT/'apps/custom_cluster'; L=json.loads((APP/'hud/layouts/classic_m.json').read_text()); W,H=1920,640
os.environ.setdefault('EGL_PLATFORM','surfaceless');os.environ.setdefault('LIBGL_ALWAYS_SOFTWARE','1')
e=C.CDLL('libEGL.so.1'); g=C.CDLL('libGL.so.1'); I=C.c_int; P=C.c_void_p; U=C.c_uint; F=C.c_float
def f(lib,n,r,*a):
 fn=getattr(lib,n);fn.restype=r;fn.argtypes=a;return fn
def gl(n,r,*a):return f(g,'gl'+n,r,*a)
D=f(e,'eglGetDisplay',P,P)(None);v=I();w=I();assert f(e,'eglInitialize',U,P,C.POINTER(I),C.POINTER(I))(D,C.byref(v),C.byref(w));assert f(e,'eglBindAPI',U,U)(0x30A2)
cfg=P();n=I();aa=(I*13)(0x3033,1,0x3040,8,0x3024,8,0x3023,8,0x3022,8,0x3021,8,0x3038);assert f(e,'eglChooseConfig',U,P,C.POINTER(I),C.POINTER(P),I,C.POINTER(I))(D,aa,C.byref(cfg),1,C.byref(n)) and n.value
s=f(e,'eglCreatePbufferSurface',P,P,P,C.POINTER(I))(D,cfg,(I*5)(0x3057,W,0x3056,H,0x3038));ctx=f(e,'eglCreateContext',P,P,P,P,C.POINTER(I))(D,cfg,None,(I*1)(0x3038));assert f(e,'eglMakeCurrent',U,P,P,P,P)(D,s,s,ctx)
print('OpenGL',gl('GetString',C.c_char_p,U)(0x1F02).decode())
frag=re.search(r'const RT_POINTERS = `([\s\S]*?)`;', (ROOT/'shared/shaders.js').read_text()).group(1)
# Desktop GLSL 1.20 equivalent; only strip the ES precision declaration.
frag='#version 120\n'+re.sub(r'precision\s+\w+\s+float\s*;','',frag)
vert='#version 120\nvarying vec2 v_uv; void main(){gl_Position=gl_Vertex; v_uv=vec2(gl_Vertex.x*.5+.5,.5-gl_Vertex.y*.5);}'
def shader(typ,src):
 a=gl('CreateShader',U,U)(typ); b=C.c_char_p(src.encode());gl('ShaderSource',None,U,I,C.POINTER(C.c_char_p),C.POINTER(I))(a,1,C.byref(b),None);gl('CompileShader',None,U)(a); ok=I();gl('GetShaderiv',None,U,U,C.POINTER(I))(a,0x8B81,C.byref(ok));msg=C.create_string_buffer(8192);gl('GetShaderInfoLog',None,U,I,C.POINTER(I),P)(a,8192,None,msg);assert ok.value,msg.value.decode();return a
vs=shader(0x8B31,vert);fs=shader(0x8B30,frag);pr=gl('CreateProgram',U)();gl('AttachShader',None,U,U)(pr,vs);gl('AttachShader',None,U,U)(pr,fs);gl('LinkProgram',None,U)(pr);ok=I();gl('GetProgramiv',None,U,U,C.POINTER(I))(pr,0x8B82,C.byref(ok));assert ok.value,'link failed';gl('UseProgram',None,U)(pr)
def uni(name,vals):
 p=gl('GetUniformLocation',I,U,C.c_char_p)(pr,name.encode());assert p>=0,name;gl('Uniform'+str(len(vals))+'f',None,I,*([F]*len(vals)))(p,*vals)
face=next(w for w in L['widgets'] if w['type']=='rtpointers');uni('u_size',[W,H]);uni('u_left',face['left']);uni('u_right',face['right']);uni('u_spans',face['spans']);uni('u_side',face['side']);uni('u_read',[0,800/6000,.22,.4]);uni('u_red',[5500/6000]);gl('Viewport',None,I,I,I,I)(0,0,W,H);gl('Begin',None,U)(7)
for x,y in [(-1,-1),(1,-1),(1,1),(-1,1)]:gl('Vertex2f',None,F,F)(x,y)
gl('End',None)();gl('Finish',None)();buf=C.create_string_buffer(W*H*4);gl('ReadPixels',None,I,I,I,I,U,U,P)(0,0,W,H,0x1908,0x1401,buf);assert gl('GetError',U)()==0
im=Image.new('RGBA',(1920,720),'black');im.alpha_composite(Image.open(ROOT/'Classic_M_static_face.png').convert('RGBA').resize((W,H),Image.Resampling.BILINEAR));im.alpha_composite(Image.frombytes('RGBA',(W,H),buf.raw).transpose(Image.Transpose.FLIP_TOP_BOTTOM))
TOK={'speed':'0','stage':'D','time':'15:58','ambient':'+6','u:temp':'°C','mode':'SPORT INDIVIDUAL','range':'174','avgSpeed':'67','oil':'90'}
def text(w,s):
 font=json.loads((APP/'hud/fonts'/f"{w['font']}.json").read_text());a=Image.frombytes('L',(font['width'],font['height']),base64.b64decode(font['alpha']));gs=[font['glyphs'].get(ch,font['glyphs'].get(' ',{'advance':0,'w':0,'h':0,'ox':0})) for ch in s];m=Image.new('L',(w['w'],w['h']));pen=round((w['w']-sum(g['advance'] for g in gs))/2)
 for g in gs:
  if g['w'] and g['h']:m.paste(a.crop((g['x'],g['y'],g['x']+g['w'],g['y']+g['h'])),(round(pen+g['ox']),0))
  pen+=g['advance']
 o=Image.new('RGBA',m.size,(239,241,235,255));o.putalpha(m);return o
for w in (w for w in L['widgets'] if w['type']=='text'):
 s=w['text']
 for k,v in TOK.items():s=s.replace('{{'+k+'}}',v)
 im.alpha_composite(text(w,s),(w['x'],w['y']))
preview=APP/'hud/previews/classic_m.json';preview.parent.mkdir(exist_ok=True)
def pack(size):
 p=im.resize(size,Image.Resampling.LANCZOS);return dict(w=size[0],h=size[1],z=base64.b64encode(zlib.compress(p.tobytes(),9)).decode())
preview.write_text(json.dumps({'big':pack((888,333)),'small':pack((280,105))},separators=(',',':')))
im.convert('RGB').save(ROOT/'Classic_M_preview.png');print('Shader compiled, rendered and preview saved.')
