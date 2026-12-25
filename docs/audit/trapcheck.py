"""plays every suspicious place of data/trap.json with the real physics: runs and jumps from the way in towards the place, then tries to get out. trapcheck.py [tries]"""
import sys,json,threading,http.server,functools,os,math
from playwright.sync_api import sync_playwright
T=json.load(open('/home/claude/v11/data/trap.json'));N=int(sys.argv[1]) if len(sys.argv)>1 else 12
class Hd(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Hd,directory='/home/claude/v11/publish'));threading.Thread(target=srv.serve_forever,daemon=True).start()
JS=r"""window.sim=(sec,keys=[],yaw)=>{game.keys.clear();keys.forEach(k=>game.keys.add(k));for(let i=0,n=Math.round(sec*60);i<n;i++){if(yaw!==undefined)game.yaw=yaw;game.time=(game.time||0)+1/60;game.step(1/60)}game.keys.clear()};
window.put=(x,z,y)=>{const p=game.p;game.mode='foot';p.x=x;p.z=z;p.y=y;p.vx=p.vy=p.vz=0;p.gr=true;p.air=0};
window.seal=(x,z,y)=>{ // rays from the chest in all directions: how far can one see, and is there a roof above
 let far=0;for(let a=0;a<48;a++){const d=[Math.sin(a*TAU2/48),Math.cos(a*TAU2/48)],t=game.S.ray([x,y+1.2,z],[x+d[0]*14,y+1.2,z+d[1]*14]);if(t>.98)far++}return[far,game.S.under(x,z,y+.4,y+30)]};
window.leave=(o,q,depth)=>{ // the way out may have corners: go on from the three farthest places that were reached
 let d=0;const E=[];for(let j=0;j<16;j++){put(q[0],q[2],q[1]);const c=j*TAU2/16;sim(.3,['KeyW'],c);game.act('jump');sim(1.5,['KeyW','ShiftLeft'],c);sim(.5,['KeyW'],c+.7);const p=game.p,e=Math.hypot(p.x-o[0],p.z-o[2]);if(e>=9)return e;d=Math.max(d,e);E.push([e,p.x,p.y,p.z])}
 if(depth<2||d<1)return d;E.sort((a,b)=>b[0]-a[0]);for(const e of E.slice(0,3)){const v=leave(o,e.slice(1),depth-1);if(v>=9)return v;d=Math.max(d,v)}return d};
window.trapTry=(r,n)=>{const o=[];const L=[];const S=game.S,g=G.ground(...r.frm);L.push(g);S.near(r.frm[0],r.frm[1],.05,s=>{if(s.t==3){const v=S.roof(s,...r.frm);if(v!==null)L.push(v)}});const a=Math.atan2(r.into[0]-r.frm[0],r.into[1]-r.frm[1]);
 for(const y of L)for(let k=0;k<n;k++){const b=a+(k%5-2)*.22,s=k%3*.5;put(r.frm[0]-Math.sin(b)*s,r.frm[1]-Math.cos(b)*s,y);if(S.under(game.p.x,game.p.z,y+.4,y+1.7)||!S.free(game.p.x,game.p.z,.2,y+.4,y+1.7))continue;{const w0=seal(game.p.x,game.p.z,y);if(w0[0]==0&&w0[1])continue}sim(.12+.1*(k%4),['KeyW','ShiftLeft'],b);if(k&1)game.act('jump');sim(1.6,['KeyW','ShiftLeft'],b);sim(.6);const q=[game.p.x,game.p.y,game.p.z],w=seal(q[0],q[2],q[1]);if(w[0]==0&&w[1]){ // looks closed: try to leave
   const d=leave(q,q,3);
   if(d<9)o.push([y,b,k,q.map(v=>+v.toFixed(1)),+d.toFixed(1)])}}return o};0"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server']);pg=b.new_page(viewport={'width':200,'height':150});pg.set_default_timeout(300000)
    pg.add_init_script("window.__shot=1;window.__full=1;try{localStorage.setItem('basdorf.q',0)}catch(e){};window.requestAnimationFrame=f=>{window.__tick=f;return 1}");pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html');pg.wait_for_function("document.querySelector('#load').hidden",polling=200);pg.evaluate(JS);n=0
    for r in T[:int(os.environ.get('MAX',400))]:
        o=pg.evaluate(f'trapTry({json.dumps(r)},{N})')
        if o:n+=1;print('TRAPPED',r['x'],r['z'],'area',r['area'],'from',r['frm'],'to',r['into'],len(o),'times, e.g.',o[0])
    print('places',len(T),'really a trap',n)
