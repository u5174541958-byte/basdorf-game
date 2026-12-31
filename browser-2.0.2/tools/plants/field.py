# test field: every plant model on a meadow; field.py ROOT OUT OLD(0/1) QUALITY
import functools,http.server,json,threading,sys,os
from playwright.sync_api import sync_playwright
ROOT,OUT,OLD,Q=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4];os.makedirs(OUT,exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=ROOT));threading.Thread(target=s.serve_forever,daemon=True).start()
SETS=dict(leaf=([0,2,3,4],11.5,15,60),narrow=([7,8,5,6],8.5,13,60),fir=([9,11,12,13],8,14,60),bush=([14,15,16,17],3.0,5.6,46),hedge=([18,19],3.4,4.8,46),mid=([0,3,4,7,9,12],13,58,40),far=([0,3,4,7,9,12],14,130,24))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server'])
    g=b.new_page(viewport={'width':1100,'height':620});g.set_default_timeout(280000);err=[];g.on('pageerror',lambda e:err.append(str(e)[:300]))
    g.add_init_script("window.__shot=1;%stry{localStorage.setItem('basdorf.q',%s);localStorage.setItem('basdorf-tod','%s');localStorage.setItem('basdorf.place',JSON.stringify(['foot',-330,0,1290,0,-330,1290,0,0,0,0,0]))}catch(e){};window.requestAnimationFrame=f=>{window.__tick=f;return 1}"%('window.__oldplants=1;' if OLD=='1' else '',Q,os.environ.get('TOD','0')))
    g.goto(f'http://127.0.0.1:{s.server_port}/index.html')
    try:g.wait_for_function("document.querySelector('#load').hidden",polling=200,timeout=200000)
    except Exception as e:print('NOT LOADED',err[:4],g.evaluate("document.querySelector('#load').innerText"));b.close();sys.exit(1)
    E=g.evaluate;E("()=>setPause(false)");g.add_style_tag(content='.hud,#menu{display:none!important}')
    for n,(ids,gap,dist,fov) in SETS.items():
        if len(sys.argv)>5 and n not in sys.argv[5].split(','):continue
        r=E("""async([ids,gap,dist,fov,n])=>{const X=-330,Z=1290;await G.parts.settle(X,Z,120,()=>{});const near=[],q=Math.floor(ids.length/2);G.extra=[];
          const hedge=n==='hedge',put=(i,x,z,L,yaw=.6,s=[1,1,1])=>{const y=G.ground(x,z);G.extra.push({m:G.models[i],L,d:new Float32Array([x,y,z,yaw,...s,1,1,1,0])})};
          ids.forEach((id,k)=>{const x=X+(k-(ids.length-1)/2)*gap,z=Z;const L=dist>92?2:dist>34?1:0;if(hedge){for(let j=-1;j<2;j++)put(id,x+j*1.5,z,L,0,[1.03,k?1.7:1.3,k?.66:.8])}else put(id,x,z,L)});
          const ey=G.ground(X,Z-dist)+(dist>30?3:1.7),E=[X,ey,Z-dist],h=G.models[ids[0]].h*(hedge?1.2:1),t=[X,G.ground(X,Z)+h*.47,Z],d=t.map((v,i)=>v-E[i]),l=Math.hypot(...d);G.setActors([]);const K=G.q.tree,C=G.cullModels.bind(G);G.cullModels=function(P,c,s){const L=G.parts.list;const keep=L.map(p=>[p.n&&p.n.L,p.f&&p.f.L]);for(const p of L){if(p.n)p.n.L=[];if(p.f)p.f.L=[]}const r=C(P,c,s);L.forEach((p,i)=>{if(p.n)p.n.L=keep[i][0];if(p.f)p.f.L=keep[i][1]});return r};
          const SH=G.shadows.bind(G);if(dist>92)G.shadows=function(){this.SM=this.SM&&this.SM.length?this.SM:[]};G.resize(1);for(let i=0;i<8;i++)G.frame({p:E,f:d.map(v=>v/l),fov:fov*Math.PI/180,focus:[X,G.ground(X,Z),Z]},.016);G.cullModels=C;G.shadows=SH;return G.gl.getError()}""",[ids,gap,dist,fov,n])
        g.screenshot(path=f'{OUT}/{n}.png');print(n,r,flush=True)
    print(err[:3]);b.close()
