# what stands on the planned way of the plots that failed the walk test
import functools,http.server,json,threading,sys,pickle,math,collections
from playwright.sync_api import sync_playwright
ROOT=sys.argv[1];which=sys.argv[2] if len(sys.argv)>2 else 'walk';Z={z['n']:z for z in pickle.load(open('plan2b.pkl','rb'))};BAD=[b for b in json.load(open('walkbad.json')) if b[0]==which];import plan2 as B
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=ROOT));threading.Thread(target=s.serve_forever,daemon=True).start()
JS="""async ([x,z,L,R,y0,y1])=>{await G.parts.settle(x,z,185,()=>{});const S=G.phys,K=new Map(),key=a=>a.map(v=>Math.round(v*50)).join();
 for(const p of G.parts.list)for(const q of G.yard.by.get(p.k)||[]){if(Math.hypot(q.o?0:0)>1)continue;for(const k of['f','g','h','s','v','ba','b','m','pl','o']){const e={...q,f:[],g:[],h:[],s:[],o:[],v:null,ba:null,b:null,m:null,pl:null};e[k]=q[k];const put=o=>K.set(key([o.x,o.z]),k),seg=(a,b,c,d)=>K.set(key([a,b,c,d]),k);Yards.solid({yard:{by:new Map([[p.k,[e]]])}},p,put,seg,()=>{})}}
 const out=new Map();let y=G.ground(L[0][0],L[0][1]),s=0;for(let i=1;i<L.length;i++){const a=L[i-1],b=L[i],l=Math.hypot(b[0]-a[0],b[1]-a[1]),n=Math.ceil(l/.1);for(let t=0;t<=n;t++){const px=a[0]+(b[0]-a[0])*t/n,pz=a[1]+(b[1]-a[1])*t/n;y=S.floor(px,pz,y+.4);S.near(px,pz,R,o=>{if(o.t>1||o.y1<=y+y0||o.y0>=y+y1)return;let d;if(o.t===1)d=Math.hypot(px-o.x,pz-o.z)-o.r;else{const vx=o.x1-o.x0,vz=o.z1-o.z0,u=Math.min(1,Math.max(0,((px-o.x0)*vx+(pz-o.z0)*vz)/(vx*vx+vz*vz+1e-9)));d=Math.hypot(px-o.x0-vx*u,pz-o.z0-vz*u)}if(d>=R)return;const k=o.t===1?key([o.x,o.z]):key([o.x0,o.z0,o.x1,o.z1]),q=out.get(k);if(!q)out.set(k,[K.get(k)||'old',+(s+l*t/n).toFixed(1),+d.toFixed(2),o.t===1?[+o.x.toFixed(2),+o.z.toFixed(2),+o.r.toFixed(2)]:[+o.x0.toFixed(2),+o.z0.toFixed(2),+o.x1.toFixed(2),+o.z1.toFixed(2)],+(o.y0-y).toFixed(1),+(o.y1-y).toFixed(1)]);else if(d<q[2])q[2]=+d.toFixed(2)})}s+=l}
 return [s.toFixed(1),[...out.values()]]}"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server'])
    g=b.new_page(viewport={'width':500,'height':300});g.set_default_timeout(280000);g.on('pageerror',lambda e:print('PAGE',str(e)[:300]))
    g.add_init_script("window.__shot=1;try{localStorage.setItem('basdorf.q',0)}catch(e){};window.requestAnimationFrame=f=>{window.__tick=f;return 1}")
    g.goto(f'http://127.0.0.1:{s.server_port}/index.html');g.wait_for_function("document.querySelector('#load').hidden",polling=200);g.evaluate("()=>setPause(false)");C=collections.Counter()
    for _,a,n,why,c in BAD:
        z=Z[n];L=z['wl'] if which=='walk' else z['dl'];t,l=g.evaluate(JS,[z['c'][0],z['c'][1],[list(q) for q in L],.24 if which=='walk' else .92,.4,1.65 if which=='walk' else 1.4]);q=B.Q1[n]
        print(f"{a} n={n} lv={q['lv']} len={t} alone={(q.get('walk') or {}).get('alone')} {q['note']} {why.split(' [')[0]}")
        for e in l[:9]:print('    ',*e)
        for k in {e[0] for e in l}:C[k]+=1
    b.close();print(C)
