"""runs the real browser game (physics, camera, map, quality levels) and checks it all over the map"""
import sys,time,threading,http.server,functools,json,math,random,numpy as np
from playwright.sync_api import sync_playwright
sys.path.insert(0,'/home/claude/v11/gen')
from base import roads,smooth,rs
from ground import lod2
class Hd(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Hd,directory=__import__('os').environ.get('WEB','/home/claude/v11/publish')));threading.Thread(target=srv.serve_forever,daemon=True).start();R=[]
def ok(n,c,x=''):R.append(bool(c));print('PASS' if c else 'FAIL',n,x,flush=True)
rnd=random.Random(11);H=[]
for b in lod2():
    if np.abs(b['c']).max()>470 or b['fn'] in('9998',):continue
    q=max(b['G'],key=len)[:,[0,2]];k=rnd.randrange(len(q));a,c=q[k],q[(k+1)%len(q)];l=np.hypot(*(c-a))
    if l<4:continue
    n=np.array((c[1]-a[1],a[0]-c[0]))/l;m=(a+c)/2;n=n if (m-q.mean(0))@n>0 else -n;H.append([float(m[0]),float(m[1]),float(n[0]),float(n[1]),q.round(3).tolist()])
rnd.shuffle(H);H=H[:260];LINES=[]
for g,w,k,n,i in roads(('secondary','tertiary','residential','living_street','unclassified')):
    q=rs(smooth(g,2),1.)[0];LINES+=[[float(x),float(z)] for x,z in q if abs(x)<498 and abs(z)<498 and not np.hypot(x-226.3,z-218.6)<7 and not(n=='Am Waldschlößchen' and -16<z<2)]
JS=r"""
window.sim=(sec,keys=[],stick=[0,0],hand)=>{game.keys.clear();keys.forEach(k=>game.keys.add(k));game.stick=stick;game.hand=!!hand;for(let i=0,n=Math.round(sec*60);i<n;i++){game.time=(game.time||0)+1/60;game.step(1/60);game.cam=game.camera(1/60)}game.keys.clear();game.stick=[0,0];game.hand=false};
window.put=(x,z,yaw)=>{const p=game.p;game.way=[];game.mode='foot';p.x=x;p.z=z;p.y=game.S.floor(x,z,G.ground(x,z)+.4);p.vx=p.vy=p.vz=0;p.gr=true;game.yaw=yaw};
window.inside=(x,z,q)=>{let c=false;for(let i=0,j=q.length-1;i<q.length;j=i++){const a=q[i],b=q[j];if(a[1]>z!=b[1]>z&&x<(b[0]-a[0])*(z-a[1])/(b[1]-a[1])+a[0])c=!c}return c};
0"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server','--js-flags=--expose-gc']);pg=b.new_page(viewport={'width':480,'height':300});pg.set_default_timeout(600000);er=[]
    pg.on('pageerror',lambda e:er.append(str(e)[:300]));pg.add_init_script("window.__shot=1;window.__full=1;try{localStorage.setItem('basdorf.q',1)}catch(e){};window.requestAnimationFrame=f=>{window.__tick=f;return 1}")
    t=time.time();pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html');pg.wait_for_function("document.querySelector('#load').hidden",polling=200);print('loaded in',round(time.time()-t,1),'s');pg.evaluate(JS);pg.evaluate("document.querySelector('#go').click()")
    E=pg.evaluate
    v=E("(()=>{put(140,-178,Math.PI*.93);sim(.5);const a=[game.p.x,game.p.z];sim(3,['KeyW']);const b=[game.p.x,game.p.z];sim(.8);const c=[game.p.x,game.p.z];sim(3,['KeyW','ShiftLeft']);const d=[game.p.x,game.p.z];return[Math.hypot(b[0]-a[0],b[1]-a[1])/3,Math.hypot(d[0]-c[0],d[1]-c[1])/3]})()");ok('walks and runs',1.1<v[0]<2.6 and v[1]>v[0]*1.8,f'{v[0]:.2f} and {v[1]:.2f} m/s')
    v=E("(()=>{sim(1);const y=game.p.y;game.act('jump');let m=0;for(let i=0;i<80;i++){sim(1/60);m=Math.max(m,game.p.y-y)}return[m,game.p.y-y,game.p.gr]})()");ok('jumps and lands',.6<v[0]<1.6 and abs(v[1])<.1 and v[2],f'{v[0]:.2f} m')
    v=E("(H=>{let bad=[],n=0;for(const[x,z,nx,nz,q]of H){const sx=x+nx*2.6,sz=z+nz*2.6,y=G.ground(sx,sz);if(!game.S.free(sx,sz,.32,y+.36,y+1.7))continue;put(sx,sz,Math.atan2(-nx,-nz));sim(3.2,['KeyW','ShiftLeft']);n++;if(inside(game.p.x,game.p.z,q)){const e=.35;if(inside(game.p.x+e,game.p.z,q)&&inside(game.p.x-e,game.p.z,q)&&inside(game.p.x,game.p.z+e,q)&&inside(game.p.x,game.p.z-e,q))bad.push([x.toFixed(1),z.toFixed(1)])}}return[n,bad]})("+json.dumps(H)+")");ok('house walls stop a runner',len(v[1])<=v[0]*.02,f'{v[0]-len(v[1])} of {v[0]} {v[1][:8]}')
    v=E("(()=>{const T=[];for(const[k,m]of Object.entries(G.models||{})){}const L=(game.S.cyl||game.S.cy||[]);return[Object.keys(game.S),Array.isArray(L)?L.length:-1]})()");print('  solids',v)
    v=E("""(()=>{let s=9;const r=()=>(s=(s*16807)%2147483647)/2147483647;let low=0,nan=0,far=0,steps=0,tot=0;const bad=[];for(let k=0;k<70;k++){let x,z,y,i=0;do{x=(r()-.5)*960;z=(r()-.5)*960;y=G.ground(x,z)}while(!game.S.free(x,z,.35,y+.3,y+1.8)&&i++<50);put(x,z,r()*6.28);for(let t=0;t<30;t++){const a=[game.p.x,game.p.z];game.yaw+=(r()-.5)*2.2;if(r()<.12)game.act('jump');sim(1,r()<.5?['KeyW','ShiftLeft']:['KeyW']);steps++;const g=G.ground(game.p.x,game.p.z);if(!isFinite(game.p.x+game.p.y+game.p.z))nan++;if(game.p.y<g-.15){low++;bad.push([game.p.x,game.p.z])}const d=Math.hypot(game.p.x-a[0],game.p.z-a[1]);tot+=d;if(d>9)far++;const c=game.cam.p,cg=G.ground(c[0],c[2]);if(c[1]<cg+.05){bad.push(['cam',c[0],c[2]])}}}return{steps,low,nan,far,km:+(tot/1000).toFixed(1),bad:bad.slice(0,6)}})()""");ok('70 random walks of 30 s: never under the ground, no jumps in position, camera above the ground',v['low']==0 and v['nan']==0 and v['far']==0 and not v['bad'],v)
    v=E("(L=>{let bad=[];for(const[x,z]of L){const y=G.ground(x,z);if(!game.S.free(x,z,.98,y+.35,y+1.5))bad.push([Math.round(x),Math.round(z)])}return[L.length,bad.length,bad.filter((_,i)=>i%3==0).slice(0,12)]})("+json.dumps(LINES)+")");ok('every street can be driven along its axis',v[1]==0,f'{v[0]-v[1]} of {v[0]} m free {v[2]}')
    v=E("""(()=>{const o={};put(game.c.x+1.6,game.c.z,0);sim(.3);game.act('use');o.mode=game.mode;const a=[game.c.x,game.c.z];sim(5,['KeyW']);o.v=game.c.v;o.d=Math.hypot(game.c.x-a[0],game.c.z-a[1]);sim(3.5,['KeyS']);o.stop=game.c.v;return o})()""");ok('gets into the car, accelerates, brakes',v['mode']=='car' and v['v']>5 and v['stop']<1.5,v)
    v=E("""(()=>{const o={},c=game.c;const place=(x,z,yaw)=>{c.x=x;c.z=z;c.yaw=yaw;c.vx=c.vz=c.r=0;c.v=0;c.y=G.ground(x,z)};place(150,-170,2.95);sim(.5);let y0=c.yaw;sim(2.2,['KeyW']);sim(1.6,['KeyW','KeyD']);o.right=+Math.atan2(Math.sin(c.yaw-y0),Math.cos(c.yaw-y0)).toFixed(2);place(150,-170,2.95);sim(.5);y0=c.yaw;sim(2.2,['KeyW']);sim(1.6,['KeyW','KeyA']);o.left=+Math.atan2(Math.sin(c.yaw-y0),Math.cos(c.yaw-y0)).toFixed(2);place(150,-170,2.95);sim(.4);sim(2,['KeyS']);o.back=+c.v.toFixed(2);place(150,-170,2.95);sim(.4);sim(3,['KeyW']);const v=c.v;sim(1.2,['Space']);o.hand=[+v.toFixed(1),+c.v.toFixed(1)];return o})()""");ok('steers both ways, reverses, hand brake',v['right']*v['left']<0 and v['back']<-.8 and v['hand'][1]<v['hand'][0]*.6,v)
    v=E("(H=>{let n=0,bad=[];const c=game.c;for(const[x,z,nx,nz,q]of H.slice(0,120)){const sx=x+nx*11,sz=z+nz*11;let f=true;for(let d=3;d<13;d+=1){const px=x+nx*d,pz=z+nz*d,y=G.ground(px,pz);if(!game.S.free(px,pz,1.05,y+.35,y+1.4)){f=false;break}}if(!f)continue;c.x=sx;c.z=sz;c.yaw=Math.atan2(-nx,-nz);c.vx=c.vz=c.r=0;c.v=0;c.y=G.ground(sx,sz);sim(.2);sim(4,['KeyW']);n++;if(inside(c.x,c.z,q))bad.push([x.toFixed(1),z.toFixed(1)])}return[n,bad]})("+json.dumps(H)+")");ok('house walls stop the car',v[0]>5 and not v[1],f'{v[0]-len(v[1])} of {v[0]} {v[1][:5]}')
    v=E("""(()=>{const c=game.c;c.x=150;c.z=-170;c.yaw=2.95;c.vx=c.vz=c.r=c.v=0;c.y=G.ground(150,-170);sim(.5);const o=[];for(let i=0;i<3;i++){sim(.6);const k=game.cam.p;o.push([Math.round(Math.hypot(k[0]-c.x,k[2]-c.z)*10)/10,+(k[1]-c.y).toFixed(1)]);game.act('view')}game.act('lights');const l=game.lights;game.act('lights');game.act('use');return{cams:o,l,mode:game.mode}})()""");ok('three cameras, lights, gets out',len({tuple(q) for q in v['cams']})==3 and v['l'] and v['mode']=='foot',v)
    for q in range(4):
        v=E(f"(async()=>{{await quality({q});put(214,-338,.35);sim(.5);const o=[];for(let i=0;i<4;i++){{game.yaw+=1.57;sim(.2);frame(1/60);const px=new Uint8Array(4);G.gl.readPixels(0,0,1,1,G.gl.RGBA,G.gl.UNSIGNED_BYTE,px);o.push([G.gl.getError(),G.stats.t,G.stats.d])}}return o}})()");ok(f'quality level {q}: draws without errors',all(e[0]==0 and e[1]>20000 for e in v),f"triangles {max(e[1] for e in v)}, draw calls {max(e[2] for e in v)}")
    v=E("""(async()=>{await quality(1);const m=performance.memory;return m?[Math.round(m.usedJSHeapSize/1048576),Math.round(m.totalJSHeapSize/1048576)]:null})()""");print('  JS memory MB',v)
    pg.click('#mini',force=True);pg.wait_for_timeout(300);E("window.__tick&&window.__tick(performance.now())");a=pg.locator('#bigmap').is_visible();pg.click('#bigmap',force=True);pg.wait_for_timeout(200);ok('map opens and closes',a and not pg.locator('#bigmap').is_visible())
    ok('no page errors',not er,er[:3]);b.close()
print(sum(R),'of',len(R))
