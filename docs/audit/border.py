"""two zones side by side in the real game: runs and drives over the border on every street that crosses it.
border.py <folder with the two-zone page> <a_b of the second zone>     (PUBLISH=/home/claude/v11/two/ python3 bundle.py "0_0,0_-1")"""
import sys,json,threading,http.server,functools,math,numpy as np,cv2
from playwright.sync_api import sync_playwright
sys.path.insert(0,'/home/claude/v11/gen');from base import city
D=sys.argv[1];a,b=map(int,sys.argv[2].split('_'));E=614.4;ax=0 if a else 1;s=a or b;X=[]
for g,w,k,n,*r in city['R']:
    if k in('rail','light_rail','steps'):continue
    p=[(q[0],-q[1]) for q in g]
    for u,v in zip(p,p[1:]):
        if (u[ax]-s*(E-1))*(v[ax]-s*(E-1))<0:
            t=(s*(E-1)-u[ax])/(v[ax]-u[ax]);c=(u[0]+(v[0]-u[0])*t,u[1]+(v[1]-u[1])*t);d=np.array(v)-u;d=d/np.hypot(*d);d=d if d[ax]*s>0 else -d
            if abs(c[1-ax])<495:X.append((n or k,round(c[0],1),round(c[1],1),float(d[0]),float(d[1])))
print(len(X),'streets and paths cross the border')
class Hd(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Hd,directory=D));threading.Thread(target=srv.serve_forever,daemon=True).start()
JS="""async([x,z,dx,dz,car])=>{const L=22,sx=x-dx*L,sz=z-dz*L;game.car&&0;await G.parts.settle(sx,sz,1e9);game.keys.clear();if(game.mode=='car')game.toggle&&0;
 const p=game.p;p.x=sx;p.z=sz;p.y=G.ground(sx,sz)+.05;p.vy=0;let yaw=Math.atan2(dx,dz),Y=[],jump=0,last=p.y,off=0;
 for(let i=0;i<60*16;i++){game.yaw=yaw;game.keys.add('KeyW');game.keys.add('ShiftLeft');game.time=(game.time||0)+1/60;game.step(1/60);if(i%6==0)G.stream(p.x,p.z,3.5);const g=G.ground(p.x,p.z);jump=Math.max(jump,Math.abs(p.y-last));last=p.y;off=Math.max(off,Math.abs(p.y-g));
  const s=(p.x-x)*dx+(p.z-z)*dz;if(s>L)break;if(i%40==0)await new Promise(r=>setTimeout(r,0))}
 game.keys.clear();const s=(p.x-x)*dx+(p.z-z)*dz;return{over:+s.toFixed(1),jump:+jump.toFixed(2),off:+off.toFixed(2),ready:G.parts.ready(p.x,p.z,26)}}"""
with sync_playwright() as pw:
    br=pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server']);pg=br.new_page(viewport={'width':640,'height':400});pg.set_default_timeout(600000);er=[];pg.on('pageerror',lambda e:er.append(str(e)[:200]))
    pg.add_init_script("window.__shot=1;try{localStorage.setItem('basdorf.q',1)}catch(e){}");pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html');pg.wait_for_function("document.querySelector('#load').hidden",polling=400);pg.evaluate("window.requestAnimationFrame=f=>{window.__tick=f;return 1};0");good=0;im=[]
    print(pg.evaluate("JSON.stringify({limits:G.M?.limits||null,parts:G.parts.list.length})"))
    for q in X:
        for back in(0,1):
            v=[q[1],q[2],q[3],q[4],0] if not back else [q[1],q[2],-q[3],-q[4],0];r=pg.evaluate(JS,v);ok=r['over']>20 and r['jump']<.35;good+=ok;print('PASS' if ok else 'FAIL',q[0],'back' if back else 'there',q[1:3],r,flush=True)
        if len(im)<6:
            pg.evaluate("([x,z,dx,dz])=>G.parts.settle(x,z,1e9)",[q[1],q[2],q[3],q[4]]);pg.evaluate("([x,z,dx,dz])=>{const e=[x-dx*16,0,z-dz*16];e[1]=G.ground(e[0],e[2])+2.2;const f=[dx*.99,-.12,dz*.99];G.tick=0;for(let i=0;i<3;i++)G.frame({p:e,f,fov:1.1,focus:[x,e[1],z]},0)}",[q[1],q[2],q[3],q[4]]);im.append(cv2.imdecode(np.frombuffer(pg.screenshot(type='jpeg',quality=90),np.uint8),1))
    print(good,'of',2*len(X),'errors',er[:3]);br.close()
while len(im)%3:im.append(im[0]*0)
im and cv2.imwrite('/tmp/final/border.jpg',np.vstack([np.hstack(im[i:i+3]) for i in range(0,len(im),3)]),[1,86])
