"""Data for the Unity project from the finished build: world.bytes, pictures, surface raster of the zone, shared surfaces, sky and tree views.   python3 unity.py <project> [zone, for example 0_0]"""
import sys,os,io,json,struct,shutil,base64,threading,http.server,functools,numpy as np,cv2
from PIL import Image
from base import ROOT,DATA,poi
P=sys.argv[1].rstrip('/')+'/Assets/Data/';T=P+'Textures/';Z=P+'Zones/'+(sys.argv[2] if len(sys.argv)>2 else '0_0')+'/';os.makedirs(T,exist_ok=True);os.makedirs(Z,exist_ok=True);WEB=ROOT+'web/';E=614.4
shutil.copy(WEB+'world.bin',Z+'world.bytes')
r=open(WEB+'map/tex.bin','rb').read();n=struct.unpack('<I',r[:4])[0];J=json.loads(r[4:4+n])
def web(k):o,l,_=J[k];return np.array(Image.open(io.BytesIO(r[4+n+o:4+n+o+l])))
def jpg(name,im,q=90,to=T):Image.fromarray(im[...,:3]).save(to+name+'.jpg',quality=q,subsampling=0)
def png(name,im,to=T):Image.fromarray(im).save(to+name+'.png')
rgb=lambda f:cv2.cvtColor(cv2.imread(f),cv2.COLOR_BGR2RGB)
for i in range(J['count']):jpg(f'tile_{i:02d}',rgb(ROOT+f'tex/a{i:02d}.png')[::-1],88);jpg(f'relief_{i:02d}',rgb(ROOT+f'tex/n{i:02d}.png')[::-1],90)
for k,nm in enumerate(('windows','signs1','signs2','signs3','signs4','signs5','fences')):
    f=DATA+f'x{k}.png';a=np.array(Image.open(f)) if os.path.exists(f) else web(f'x{k}')
    if a.shape[2]==3:a=np.dstack([a,np.full(a.shape[:2],255,np.uint8)])
    png(f'atlas_{k}_{nm}',a if a.shape[0]==2048 else cv2.resize(a,(2048,2048),interpolation=cv2.INTER_CUBIC))
png('leaves',cv2.cvtColor(cv2.imread(ROOT+'tex/leaf.png',-1),cv2.COLOR_BGRA2RGBA));png('leaf_normals',web('leafn')[...,:3])
jpg('ground_colour',rgb(DATA+'base.png'),91,Z);jpg('roof_colour',rgb(DATA+'roof.png'),90,Z);jpg('map',rgb(DATA+'map.png'),88,Z)
T1,T2=np.load(DATA+'T1.npy'),np.load(DATA+'T2.npy');png('classes_1',T1[...,:3],Z);png('classes_2',T2[...,:3],Z)
s=1234567;d=np.empty(256*256*4,np.uint8)
for i in range(len(d)):s=(s*1103515245+12345)&0x7fffffff;d[i]=(s>>16)&255
png('noise',d.reshape(256,256,4))
# kind of surface and distance to the next paving, 0.6 m: the grass uses it; 7 = built over
a,b=T1.astype(int)-128,T2.astype(int);A,V,L,S=a[...,0],a[...,1],a[...,2],b[...,0]-128;K=np.where(A>0,1,np.where(S>0,2,np.where(V>0,3,np.where(L>0,4,np.where(b[...,1]>140,5,0)))));m=np.maximum(np.maximum(A,S),np.maximum(V,L));ed=np.where(m>=0,0,np.minimum(15,np.round(-m*5/255/.1))).astype(int);k=K.shape[0]
from ground import lod2
import pickle
B=np.zeros((k,k),np.uint8);px=lambda q:np.round(np.stack([(q[:,0]+E)/(2*E)*k,(E-q[:,1])/(2*E)*k],1)*16).astype(np.int32)
for h in lod2():
    for g in h['G']:cv2.fillPoly(B,[px(g[:,[0,2]])],1,8,4)
for e in poi['extra']:
    if not e.get('bad') and not e['train']:cv2.fillPoly(B,[px(np.array([(u,-v) for u,v in e['p']],float))],1,8,4)
K[B>0]=7;(K|ed<<4).astype(np.uint8).tofile(Z+'surface.bytes');print('built over',round(float(B.mean()),4),'raster',k)
# sky and tree views come from the shaders of the browser version
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=WEB));threading.Thread(target=srv.serve_forever,daemon=True).start()
JS='''async()=>{const gl=G.gl,b64=u=>{let s='';for(let i=0;i<u.length;i+=32768)s+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(s)};
 const read=(t,w,h)=>{const f=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,f);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,t,0);const u=new Uint8Array(w*h*4);gl.readPixels(0,0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,u);gl.bindFramebuffer(gl.FRAMEBUFFER,null);return b64(u)};
 const o={};gl.activeTexture(gl.TEXTURE11);let t=gl.getParameter(gl.TEXTURE_BINDING_2D);const w=gl.getTexParameter?2048:2048;o.a=read(t,2048,4096);gl.activeTexture(gl.TEXTURE12);t=gl.getParameter(gl.TEXTURE_BINDING_2D);o.b=read(t,2048,4096);
 const fs=FS_CUBE.replace(/vec3 dir\\(\\)\\{[^}]*\\}/,'vec3 dir(){float a=(q.x)*3.14159265,b=q.y*1.57079633;return vec3(sin(a)*cos(b),sin(b),cos(a)*cos(b));}').replace('o=vec4(c,1.);','c=clamp(c*.5,0.,1.);o=vec4(mix(c*12.92,1.055*pow(max(c,vec3(1e-6)),vec3(1./2.4))-.055,step(vec3(.0031308),c)),1.);');
 const p=G.prog(VS_CUBE,fs,{tQ:10});G.fin(p);const s=gl.createTexture();gl.activeTexture(gl.TEXTURE14);gl.bindTexture(gl.TEXTURE_2D,s);gl.texStorage2D(gl.TEXTURE_2D,1,gl.RGBA8,2048,1024);const f=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,f);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,s,0);gl.viewport(0,0,2048,1024);gl.disable(gl.DEPTH_TEST);gl.disable(gl.CULL_FACE);gl.useProgram(p);if(p.u.uS)gl.uniform3f(p.u.uS,...G.sunDir);gl.bindVertexArray(G.va0);gl.drawArrays(gl.TRIANGLES,0,3);const u=new Uint8Array(2048*1024*4);gl.readPixels(0,0,2048,1024,gl.RGBA,gl.UNSIGNED_BYTE,u);o.s=b64(u);o.e=gl.getError();
 o.trees=G.models.filter(m=>m.tree).map(m=>[m.name,m.row]);return o}'''
with sync_playwright() as p:
    br=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server']);pg=br.new_page(viewport={'width':320,'height':200});pg.on('pageerror',lambda e:print('ERR',str(e)[:900]));pg.goto(f'http://127.0.0.1:{srv.server_port}/view.html');pg.set_default_timeout(300000);pg.evaluate('boot(3,true)');o=pg.evaluate(JS);br.close()
rd=lambda k,w,h:np.frombuffer(base64.b64decode(o[k]),np.uint8).reshape(h,w,4)[::-1]
a=rd('a',2048,4096);c=(a[...,:3].astype(np.float32)/255)**2;c=np.where(c<=.0031308,c*12.92,1.055*np.maximum(c,1e-6)**(1/2.4)-.055);png('trees',np.dstack([(c*255+.5).astype(np.uint8),a[...,3]]));png('tree_normals',rd('b',2048,4096)[...,:3].copy());png('sky',rd('s',2048,1024)[...,:3].copy());print('GL error',o['e'],'tree rows',o['trees'])
f='/home/claude/v09/basdorf-game-unity-0.9/Assets/Resources/BasdorfUI.ttf';os.makedirs(P+'../Resources',exist_ok=True);shutil.copy(f,P+'../Resources/BasdorfUI.ttf')
print('data',round(sum(os.path.getsize(os.path.join(q,x)) for q,_,l in os.walk(P) for x in l)/1e6,1),'MB')
