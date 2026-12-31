# free camera pictures: shot.py ROOT OUT QUALITY VIEWS.json ; view = [name, ex, ez, eh, tx, tz, th, (fov)] heights above ground
import functools,http.server,json,threading,sys,os
from playwright.sync_api import sync_playwright
ROOT,OUT,Q=sys.argv[1],sys.argv[2],sys.argv[3];V=json.load(open(sys.argv[4]));os.makedirs(OUT,exist_ok=True);W,Hh=(int(v) for v in (sys.argv[5] if len(sys.argv)>5 else '1280x760').split('x'))
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=ROOT));threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server'])
    g=b.new_page(viewport={'width':W,'height':Hh});g.set_default_timeout(280000);err=[]
    g.on('pageerror',lambda e:err.append('PAGE '+str(e)[:400]));g.on('console',lambda m:err.append(m.type+' '+m.text[:600]) if m.type in('error','warning') and 'GPU stall' not in m.text else None)
    v0=V[0];g.add_init_script("window.__shot=1;try{localStorage.setItem('basdorf.q',%s);localStorage.setItem('basdorf-tod','%s');localStorage.setItem('basdorf.place',JSON.stringify(['foot',%f,0,%f,0,%f,%f,0,0,0,0,0]))}catch(e){};window.requestAnimationFrame=f=>{window.__tick=f;return 1}"%(Q,os.environ.get('TOD','0'),v0[1],v0[2],v0[1]+3,v0[2]+3))
    g.goto(f'http://127.0.0.1:{s.server_port}/index.html')
    try:g.wait_for_function("document.querySelector('#load').hidden",polling=200,timeout=200000)
    except Exception as e:print('NOT LOADED',err[:6],g.evaluate("document.querySelector('#load').innerText"));b.close();sys.exit(1)
    E=g.evaluate;E("()=>setPause(false)");g.add_style_tag(content='.hud,#menu{display:none!important}')
    for v in V:
        n,ex,ez,eh,tx,tz,th=v[:7];fov=v[7] if len(v)>7 else 62
        r=E("""async ([ex,ez,eh,tx,tz,th,fov,PH,CARP])=>{if(CARP)window.__car=CARP;await G.parts.settle(tx,tz,260,()=>{});for(let i=0;i<500;i++){G.parts.stream(ex,ez,60);if(!(G.parts.busy+G.parts.jobs.length+G.parts.get.length))break;await new Promise(r=>setTimeout(r,15))}
          let n=0,t0=performance.now(),mx=0;if(G.yard){G.yard.at=null;for(;n<400;n++){const a=performance.now();Yards.tick(G,ex,ez);mx=Math.max(mx,performance.now()-a);if(!G.yard.more)break}}if(G.roads){G.roads.at=null;for(let i=0;i<400;i++){const a=performance.now();Roads.tick(G,ex,ez);mx=Math.max(mx,performance.now()-a);if(!G.roads.more)break}Roads.reset();for(let i=0;i<PH*10;i++)Roads.step(G,.1,{mode:'x',p:{x:0,z:0},c:window.__car||{x:1e4,z:1e4,vx:0,vz:0}})}const tb=performance.now()-t0;
          const E=[ex,G.ground(ex,ez)+eh,ez],t=[tx,G.ground(tx,tz)+th,tz],d=t.map((v,i)=>v-E[i]),l=Math.hypot(...d);G.setActors&&G.setActors([]);G.resize(1);for(let i=0;i<4;i++)G.frame({p:E,f:d.map(v=>v/l),fov:fov*Math.PI/180,focus:[ex+(tx-ex)*.4,G.ground(tx,tz)+1,ez+(tz-ez)*.4]},.016);
          return{err:G.gl.getError(),tris:Math.round(G.stats.t),draws:G.stats.d,plots:G.yard?G.yard.live.size:0,road:G.roads?G.roads.live.size:0,rmb:G.roads?+(G.roads.bytes/1048576).toFixed(1):0,built:n,ms:Math.round(tb),worst:Math.round(mx),mb:G.yard?+(G.yard.bytes/1048576).toFixed(1):0,prog:Object.entries(G.P||{}).filter(([k,p])=>!p||!G.gl.getProgramParameter(p,35714)).map(e=>e[0])}}""",[ex,ez,eh,tx,tz,th,fov,v[8] if len(v)>8 else 5,v[9] if len(v)>9 else None])
        g.screenshot(path=f'{OUT}/{n}.png');print(n,r,flush=True)
    if err:print('LOG',*err[:8],sep='\n  ')
    b.close()
