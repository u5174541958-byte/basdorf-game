"""missing faces: places where the back of a wall or roof is nearer than any front. Eyes in every 25 m square (1.65 m and 3.4 m high, four directions) and from above.
holes.py part parts -> data/holes_<part>.npy (x,y,z,pixels) """
import sys,json,time,threading,http.server,functools,base64,numpy as np
from playwright.sync_api import sync_playwright
part,parts=int(sys.argv[1]),int(sys.argv[2]);only=json.load(open(sys.argv[3])) if len(sys.argv)>3 else None
class Hd(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Hd,directory='/home/claude/v11/web'));threading.Thread(target=srv.serve_forever,daemon=True).start()
JS=r"""
window.holeInit=()=>{const gl=G.gl;gl.getExtension('EXT_color_buffer_float');const fs='#version 300 es\nprecision highp float;in vec3 vW;in float vM;out vec4 o;void main(){o=vec4(vW,vM);}';G.HP=G.fin(G.prog(VS_OBJ,fs,{}));const gs='#version 300 es\nprecision highp float;in vec3 vW;out vec4 o;void main(){o=vec4(vW,-5.);}';G.HG=G.fin(G.prog(VS_GND,gs,{}));
 const W=360,H=216;G.HB=[0,1].map(()=>{const t=gl.createTexture();gl.activeTexture(gl.TEXTURE14);gl.bindTexture(gl.TEXTURE_2D,t);gl.texStorage2D(gl.TEXTURE_2D,1,gl.RGBA32F,W,H);const r=gl.createRenderbuffer();gl.bindRenderbuffer(gl.RENDERBUFFER,r);gl.renderbufferStorage(gl.RENDERBUFFER,gl.DEPTH_COMPONENT24,W,H);const f=gl.createFramebuffer();gl.bindFramebuffer(gl.FRAMEBUFFER,f);gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,gl.TEXTURE_2D,t,0);gl.framebufferRenderbuffer(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.RENDERBUFFER,r);return{f,b:new Float32Array(W*H*4)}});G.HW=W;G.HH=H;gl.bindFramebuffer(gl.FRAMEBUFFER,null);
 G.solidModels=G.models.filter(m=>!m.leaf&&!m.tree&&(m.name.startsWith('car_')||m.name.startsWith('lamp')))};
window.holeView=(p,f,fov,far,up)=>{const gl=G.gl,W=G.HW,H=G.HH,V=lookLH(p,f,up||[0,1,0]),VP=mul(persp(fov,W/H,.12,far*1.2),V),F=G.fr;F.set(VP,0);gl.bindBuffer(gl.UNIFORM_BUFFER,G.ubo);gl.bufferSubData(gl.UNIFORM_BUFFER,0,F);const P=planes(VP),cs=G.cells.filter(k=>{if(!boxIn(P,k.b))return false;const b=k.b;return Math.hypot(Math.max(b[0]-p[0],0,p[0]-b[3]),Math.max(b[2]-p[2],0,p[2]-b[5]))<far}).sort((a,b)=>a.r[0][0]-b.r[0][0]);
 for(let k=0;k<2;k++){gl.bindFramebuffer(gl.FRAMEBUFFER,G.HB[k].f);gl.viewport(0,0,W,H);gl.clearBufferfv(gl.COLOR,0,[1e6,1e6,1e6,-9]);gl.clearBufferfv(gl.DEPTH,0,[1]);gl.enable(gl.DEPTH_TEST);gl.depthMask(true);gl.depthFunc(gl.LESS);gl.disable(gl.BLEND);gl.enable(gl.CULL_FACE);gl.frontFace(gl.CW);gl.cullFace(k?gl.FRONT:gl.BACK);G.stats={t:0,d:0,i:0};
  gl.useProgram(G.HP);G.drawTown(cs,0);G.drawTown(cs,1);
  gl.useProgram(G.HG);gl.cullFace(gl.BACK);G.drawGround(G.cells.filter(c=>{const b=c.b;return Math.hypot(Math.max(b[0]-p[0],0,p[0]-b[3]),Math.max(b[2]-p[2],0,p[2]-b[5]))<far}));
  gl.readPixels(0,0,W,H,gl.RGBA,gl.FLOAT,G.HB[k].b)}
 gl.bindVertexArray(null);gl.bindFramebuffer(gl.FRAMEBUFFER,null);const A=G.HB[0].b,B=G.HB[1].b,o=[];const M=new Map();for(let i=0;i<W*H;i++){const j=i*4;if(B[j+3]<0)continue;const a=Math.hypot(A[j]-p[0],A[j+1]-p[1],A[j+2]-p[2]),b=Math.hypot(B[j]-p[0],B[j+1]-p[1],B[j+2]-p[2]);if(b+.03<a){const k=Math.round(B[j]*2)+','+Math.round(B[j+1]*2)+','+Math.round(B[j+2]*2);let m=M.get(k);if(!m)M.set(k,m=[0,0,0,0,B[j+3],b]);m[0]+=B[j];m[1]+=B[j+1];m[2]+=B[j+2];m[3]++;m[5]=Math.min(m[5],b)}}
 for(const m of M.values())if(m[3]>=3)o.push([m[0]/m[3],m[1]/m[3],m[2]/m[3],m[3],m[4],m[5]]);return o};
window.free=(x,z)=>{const S=window.SOL;for(let i=0;i<80;i++){const r=i*.15,a=i*2.4,u=x+Math.cos(a)*r,v=z+Math.sin(a)*r,y=G.ground(u,v);if(S.free(u,v,.35,y+.3,y+1.8))return[u,y,v]}return null};
window.square=(x,z,seed)=>{const o=[],e=[x,G.ground(x,z),z];for(const[h,s]of[seed%2<1?[1.65,0]:[3.2,.4]])for(let k=0;k<4;k++){const a=seed+s+k*Math.PI/2,b=h>2?.22:.02;for(const q of holeView([e[0],e[1]+h,e[2]],[Math.sin(a)*Math.cos(b),-Math.sin(b),Math.cos(a)*Math.cos(b)],1.02,110))o.push([...q,e[0],e[2]])}return o};
window.above=(x,z)=>{const y=G.ground(x,z)+45;return holeView([x,y,z],[0,-1,.0001],1.05,60,[0,0,1]).map(q=>[...q,x,z])};0"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server']);pg=b.new_page(viewport={'width':64,'height':64});pg.set_default_timeout(300000);pg.on('pageerror',lambda e:print('ERR',str(e)[:300],flush=True));pg.goto(f'http://127.0.0.1:{srv.server_port}/view.html');pg.evaluate('boot(0,false)')
    src=open('/home/claude/v11/web/src/game.js').read();a=src.index('// ---------- solid things');z=src.index('// ---------- the game\n');pg.add_script_tag(content='const hyp=Math.hypot;'+src[a:z]+';window.SOL=null;window.mkS=()=>{window.SOL=G.phys=new Solid(G);for(const p of G.parts.list)p.n.s=SOL.add(p.n.J,p)}');pg.evaluate('mkS()');pg.evaluate(JS);pg.evaluate('holeInit()')
    T=time.time();R=[];S=only or [(-487.5+25*i,-487.5+25*j) for j in range(40) for i in range(40)];S=S[part::parts];n=0
    import cv2;RE=cv2.erode(np.unpackbits(np.load('/home/claude/v11/data/reach.npy'),axis=1),np.ones((13,13),np.uint8));SN=RE.shape[0]
    def eyes(x,z):      # two places in the square that a player can reach
        j,i=int((x-12.5+614.4)/.125),int((614.4-z-12.5)/.125);m=RE[i:i+200,j:j+200];y,u=np.nonzero(m)
        if len(y)<40:return []
        k=(len(y)*31+7*int(x)+3*int(z))%len(y);d=(y-y[k])**2+(u-u[k])**2;k2=int(d.argmax());return [((j+u[q])*.125-614.4+.06,614.4-(i+y[q])*.125-.06) for q in(k,k2)]
    for q_,(x,z) in enumerate(S):
        E_=eyes(x,z);n+=not E_
        for ex,ez in E_:R+=pg.evaluate(f'square({ex},{ez},{(ex*7.13+ez*3.77)%6.283})')
        if q_ in(3,40,400):print(q_,len(R),round(time.time()-T),'s',flush=True)
    A=[]
    if not only:
        for x,z in [(-480+40*i,-480+40*j) for j in range(25) for i in range(25)][part::parts]:A+=pg.evaluate(f'above({x},{z})')
    np.save(f'/home/claude/v11/data/holes_{part}.npy',np.array(R,np.float32).reshape(-1,8));np.save(f'/home/claude/v11/data/holes_top_{part}.npy',np.array(A,np.float32).reshape(-1,8));print('done',len(S),'squares, blocked',n,'spots',len(R),'top',len(A),round(time.time()-T),'s');b.close()
