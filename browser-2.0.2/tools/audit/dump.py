# the geometry of the whole map exactly as the running game uploads it: dump.py ROOT OUT  -> OUT/<part>.<kind>.bin + json
import functools,http.server,json,threading,sys,os,time
from playwright.sync_api import sync_playwright
ROOT,OUT=sys.argv[1],sys.argv[2];os.makedirs(OUT,exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
    def do_POST(self):
        n=int(self.headers['Content-Length']);b=self.rfile.read(n);open(OUT+'/'+self.path.split('/')[-1],'wb').write(b);self.send_response(204);self.end_headers()
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=ROOT));threading.Thread(target=s.serve_forever,daemon=True).start()
JS="""()=>{const P=G.parts,vao=P.vao.bind(P);window.__up=[];window.__done=new Set();
 P.vao=function(own,b,ix,st){if(window.__grab)window.__grab.push([b.slice(0),ix.slice(0),st]);return vao(own,b,ix,st)};
 const mesh=P.mesh.bind(P);P.mesh=function(p,J,own){window.__grab=[];const r=mesh(p,J,own);const g=window.__grab;window.__grab=null;const near=!!J.a.wr,id=p.k+(near?'.n':'.f');if(g.length&&!window.__done.has(id)){window.__done.add(id);const[b,ix]=g[g.length-1];const cells=[...(J.cells||[]).map(c=>c[1]),...(J.surveyCells||[]).map(c=>c.r)];const R=near?cells:[J.r,...(J.surveyCells||[]).map(c=>c.r)];
   window.__up.push(fetch('/'+id+'.v',{method:'POST',body:b}),fetch('/'+id+'.i',{method:'POST',body:new Uint32Array(ix).buffer}),fetch('/'+id+'.json',{method:'POST',body:JSON.stringify({x:p.x,y:J.y,z:p.z,cells:R,base:J.get('sp').c/3})}))}return r}}"""
t0=time.time()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server'])
    g=b.new_page(viewport={'width':320,'height':240});g.set_default_timeout(280000);err=[];g.on('pageerror',lambda e:err.append(str(e)[:200]));g.on('console',lambda m:err.append(m.text[:200]) if m.type in('error','warning') and 'GL Driver' not in m.text else None)
    g.add_init_script("window.__shot=1;window.__nofix=1;try{localStorage.setItem('basdorf.q',2)}catch(e){};window.requestAnimationFrame=f=>{window.__tick=f;return 1}")
    g.goto(f'http://127.0.0.1:{s.server_port}/index.html');g.wait_for_function("document.querySelector('#load').hidden",polling=200);E=g.evaluate;E("()=>setPause(false)");E(JS);E("()=>G.parts.clear()")
    for ix in range(-4,12,2):
        for iz in (range(-4,12,2) if (ix//2)%2==0 else range(10,-5,-2)):
            E("""async([x,z])=>{await G.parts.settle(x,z,120,()=>{});for(let i=0;i<600;i++){G.parts.stream(x,z,80);const w=G.parts.list.filter(p=>G.parts.dist(p,x,z)<140&&(p.sn!==3)).length;if(!w)break;await new Promise(r=>setTimeout(r,10))}await Promise.all(window.__up.splice(0))}""",[(ix+1)*153.6,(iz+1)*153.6])
        print(ix,E("window.__done.size"),round(time.time()-t0),'s',flush=True)
    # far meshes of all parts, one by one
    n=E("""async()=>{let n=0;for(const p of G.parts.list)if(!window.__done.has(p.k+'.f')){p.sf=0;p.if=(p.if|0)+1;G.parts.fetch(p,'f');for(let i=0;i<400;i++){G.parts.stream(p.x,p.z,50);if(p.sf===3)break;await new Promise(r=>setTimeout(r,5))}n++;if(n%16===0)await Promise.all(window.__up.splice(0))}await Promise.all(window.__up.splice(0));return n}""")
    print('far extra',n,E("window.__done.size"),'errors',err[:5],round(time.time()-t0),'s');b.close()
