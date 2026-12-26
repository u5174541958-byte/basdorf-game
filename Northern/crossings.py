import sys,time,threading,http.server,functools,json,math,random,numpy as np
from playwright.sync_api import sync_playwright
class Hd(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Hd,directory=__import__('os').environ.get('WEB','../browser')));threading.Thread(target=srv.serve_forever,daemon=True).start();R=[]
def ok(n,c,x=''):R.append(bool(c));print('PASS' if c else 'FAIL',n,x,flush=True)
rnd=random.Random(11);H=[]
JS=r"""
window.sim=(sec,keys=[],stick=[0,0],hand)=>{game.keys.clear();keys.forEach(k=>game.keys.add(k));game.stick=stick;game.hand=!!hand;for(let i=0,n=Math.round(sec*60);i<n;i++){game.time=(game.time||0)+1/60;game.step(1/60);game.cam=game.camera(1/60)}game.keys.clear();game.stick=[0,0];game.hand=false};
window.put=(x,z,yaw)=>{const p=game.p;game.way=[];game.mode='foot';p.x=x;p.z=z;p.y=game.S.floor(x,z,G.ground(x,z)+.4);p.vx=p.vy=p.vz=0;p.gr=true;game.yaw=yaw};
window.inside=(x,z,q)=>{let c=false;for(let i=0,j=q.length-1;i<q.length;j=i++){const a=q[i],b=q[j];if(a[1]>z!=b[1]>z&&x<(b[0]-a[0])*(z-a[1])/(b[1]-a[1])+a[0])c=!c}return c};
0"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=__import__('os').environ.get('CHROME'),args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server','--js-flags=--expose-gc']);pg=b.new_page(viewport={'width':800,'height':450});pg.set_default_timeout(70000);er=[]
    pg.on('pageerror',lambda e:er.append(str(e)[:300]));pg.add_init_script("window.__shot=1;try{localStorage.setItem('basdorf.q',0)}catch(e){};window.requestAnimationFrame=f=>{window.__tick=f;return 1}")
    t=time.time();pg.goto(f'http://127.0.0.1:{srv.server_port}/north.html');pg.wait_for_function("document.querySelector('#load').hidden",polling=200);print('loaded in',round(time.time()-t,1),'s');pg.evaluate(JS);pg.evaluate("document.querySelector('#go').click()")
    E=pg.evaluate
    pg.on('console',lambda msg:print(msg.text[:110]) if msg.type=='error' else None)
    print(E('G.J.limits'))
    from native import live,roads,get_parts,LineString
    pts=[]
    for wid,k,t,w,l in roads():
        if k=='rail':continue
        for g in get_parts(l.intersection(live)):
            if g.length<.05:continue
            if g.coords[-1][1]==614.4:g=LineString(list(g.coords)[::-1])
            if abs(g.coords[0][1]-614.4)>.01:continue
            x,z=g.coords[0];u,v=g.interpolate(min(g.length,7)).coords[0]
            pts.append((wid,k,x,z,math.atan2(u-x,v-z)))
    for wid,k,x,z,yaw in sorted(pts,key=lambda v:v[2]):
        E('async ([x,z])=>{await G.parts.settle(x,z,125,()=>{})}',[x,z])
        for car in ([False,True] if k in ['secondary','residential'] else [False]):
            for sign in [1,-1]:
                a=yaw+(0 if sign==1 else math.pi)
                out=E("""([x,z,a,car])=>{x-=3*Math.sin(a);z-=3*Math.cos(a);put(x,z,a);if(car){game.mode='car';Object.assign(game.c,{x,z,yaw:a,vx:0,vz:0,r:0,v:0,y:G.ground(x,z)})}
                 sim(.1);sim(car?2:4,['KeyW']);const q=car?game.c:game.p;return [q.x,q.z,q.y,G.parts.ready(q.x,q.z,20),G.gl.getError()]}""",[x,z,a,car])
                print(wid,k,car,sign,round(x,2),round(out[1],3),(out[1]-z)*sign>0 and out[3] and not out[4],flush=True)
    print('errors',er)
