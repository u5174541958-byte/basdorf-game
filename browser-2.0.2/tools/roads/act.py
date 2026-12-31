# the street module in the running game: signals, push buttons, raised surfaces, speed display, headlamps
import functools,http.server,json,threading,sys,os
sys.path.insert(0,'/home/claude/rd')
from base import L1,DW,yaw
from playwright.sync_api import sync_playwright
ROOT,OUT=sys.argv[1],sys.argv[2];os.makedirs(OUT,exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=ROOT));threading.Thread(target=s.serve_forever,daemon=True).start()
A=lambda t,o:[float(v) for v in L1.at(t,o)]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server'])
    g=b.new_page(viewport={'width':1180,'height':720});g.set_default_timeout(280000);err=[]
    g.on('pageerror',lambda e:err.append('PAGE '+str(e)[:400]));g.on('console',lambda m:err.append(m.type+' '+m.text[:300]) if m.type in('error','warning') and 'GPU stall' not in m.text and 'Mipmap' not in m.text else None)
    g.add_init_script("window.__shot=1;try{localStorage.setItem('basdorf.q',%s);localStorage.setItem('basdorf-tod','%s')}catch(e){};window.requestAnimationFrame=f=>{window.__tick=f;return 1}"%(os.environ.get('Q','1'),os.environ.get('TOD','0')))
    g.goto(f'http://127.0.0.1:{s.server_port}/index.html');g.wait_for_function("document.querySelector('#load').hidden",polling=200);E=g.evaluate;E("()=>setPause(false)");g.add_style_tag(content='.hud,#menu{display:none!important}')
    go="async([x,z])=>{await G.parts.settle(x,z,150,()=>{});for(let i=0;i<400;i++){G.parts.stream(x,z,60);if(!(G.parts.busy+G.parts.jobs.length+G.parts.get.length))break;await new Promise(r=>setTimeout(r,15))}}"
    lamps="()=>[...Array(38)].map((_,i)=>Roads.sig[i>>5]>>(i&31)&1)"
    # 1 whole cycle of the main crossing in half second steps
    x,z=A(790,8);E(go,[x,z]);r=E("""()=>{Roads.reset();const o=[],on=i=>Roads.sig[i>>5]>>(i&31)&1;const c={x:1e4,z:1e4,vx:0,vz:0};let last='';for(let t=0;t<142;t+=.5){for(let k=0;k<10;k++)Roads.step(G,.05,{mode:'x',p:{x:0,z:0},c});const s=['HS'+(on(0)?'R':'')+(on(1)?'Y':'')+(on(2)?'G':''),'NS'+(on(3)?'R':'')+(on(4)?'Y':'')+(on(5)?'G':''),'F2'+(on(7)?'g':'r'),'F3'+(on(9)?'g':'r'),'F4'+(on(11)?'g':'r')].join(' ');if(s!==last){o.push([t+.5,s]);last=s}
      if((on(2)||on(1))&&(on(5)||on(4))&&!(on(0)||on(3)))o.push(['CONFLICT cars',t]);if(on(5)&&on(7))o.push(['CONFLICT walkers across the side arms',t]);if(on(2)&&(on(9)||on(11)))o.push(['CONFLICT walkers across the main road',t])}return o}""");print('cycle',r,flush=True)
    # 2 standing at the button of the south arm and at Tannenstrasse
    for name,k in(('south arm',4),('Tannenstrasse',6)):
        r=E("""k=>{Roads.reset();const q=Roads.data.push.find(p=>p[2]===k),on=i=>Roads.sig[i>>5]>>(i&31)&1,c={x:1e4,z:1e4,vx:0,vz:0},[req,go]=k===4?[12,11]:[18,17];let a=null,w=null,e=null;for(let t=0;t<160;t+=.05){Roads.step(G,.05,{mode:'foot',p:t<2?{x:q[0]+.4,z:q[1]}:{x:0,z:0},c});if(a===null&&on(req))a=t;if(w===null&&on(go))w=t;if(w!==null&&e===null&&!on(go))e=t}return{pressed:a,green:w,red:e}}""",k);print(name,r,flush=True)
    # 3 heights along the road over both crossings, humps and platforms: largest step within 10 cm for wheels
    P=[('Prenzlauer crossing',[A(t,1.6) for t in(1335+i*.1 for i in range(400))]),('footway there',[A(t,6.2) for t in(1335+i*.1 for i in range(400))]),('Muehlenbecker Damm',[[-180-i*.1,491.9-(i*.1)*.36] for i in range(150)]),('platform',[A(t,-4.4) for t in(2222+i*.1 for i in range(260))])]
    for n,q in P:
        E(go,q[len(q)//2]);r=E("q=>{const h=q.map(([x,z])=>G.ground(x,z)+Roads.lift(x,z)),l=q.map(([x,z])=>Roads.lift(x,z));let m=0;for(let i=1;i<h.length;i++)m=Math.max(m,Math.abs(h[i]-h[i-1]));return{lift:+Math.max(...l).toFixed(3),step:+m.toFixed(3)}}",q);print(n,r,flush=True)
    # 4 drive over the level crossing at 40 km/h: vertical speed of the body
    x,z=A(1336,1.6);yw=yaw(L1.dir(1350));E(go,[x,z]);r=E("""([x,z,y])=>{game.mode='car';const c=game.c;c.x=x;c.z=z;c.yaw=y*Math.PI/180;const v=11;c.vx=Math.sin(c.yaw)*v;c.vz=Math.cos(c.yaw)*v;c.v=v;c.y=G.ground(x,z);let lo=9,hi=-9,p=0,o=[];for(let i=0;i<240;i++){const y0=c.y;game.keys.add('KeyW');game.step(1/60);o.push(c.y-G.ground(c.x,c.z));p=Math.max(p,Math.abs(c.pit))}game.keys.clear();return{above:+Math.max(...o).toFixed(3),pitch:+(p*57.3).toFixed(1),speed:+(c.v*3.6).toFixed(0),moved:+Math.hypot(c.x-x,c.z-z).toFixed(1)}}""",[x,z,yw]);print('drive',r,flush=True)
    # 5 speed display and a sign in the headlamps
    R=E("()=>Roads.data.radar");import math
    a=math.radians(R[2]);n=(math.sin(a),math.cos(a));d=22;px,pz=R[0]+n[0]*d-n[1]*2.6*-1,R[1]+n[1]*d+n[0]*2.6*-1
    r=E(go,[px,pz]);r=E("""async([x,z,y,v])=>{game.mode='car';const c=game.c;c.x=x;c.z=z;c.yaw=y;c.vx=Math.sin(y)*v;c.vz=Math.cos(y)*v;c.v=v;c.y=G.ground(x,z);Roads.step(G,.05,game);await Yards.fill(G,x,z);await Roads.fill(G,x,z);game.view=3;game.yaw=y;game.pit=.05;for(let i=0;i<3;i++){G.frame({p:[x-Math.sin(y)*-6,G.ground(x,z)+1.5,z-Math.cos(y)*-6],f:[Math.sin(y),0.02,Math.cos(y)],fov:.62,focus:[x,G.ground(x,z),z]},.016)}const s=[...Array(14)].map((_,i)=>Roads.sig[(24+i)>>5]>>((24+i)&31)&1).join('');return s}""",[px,pz,a+math.pi,47/3.6]);print('display segments',r,'at',round(px,1),round(pz,1),flush=True);g.screenshot(path=OUT+'/tempo.png')
    print('LOG',err[:8]);b.close()
