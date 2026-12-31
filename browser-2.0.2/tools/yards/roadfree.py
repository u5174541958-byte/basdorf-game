# road cells where a car fits: old version against the new one
import functools,http.server,json,threading,sys,math
from playwright.sync_api import sync_playwright
ROOT,OUT=sys.argv[1],sys.argv[2]
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=ROOT));threading.Thread(target=s.serve_forever,daemon=True).start()
JS="""async([ix,iz])=>{const PS=153.6,x0=ix*PS,z0=iz*PS;await G.parts.settle(x0+PS/2,z0+PS/2,125,()=>{});const o=[],K=G.parts.kind,E=614.4,S=G.phys;for(let i=0;i<153;i++)for(let j=0;j<153;j++){const x=x0+i+.5,z=z0+j+.5,k=window.__K?window.__K(x,z):K[(Math.floor((E-z)/.6)&2047)*2048+(Math.floor((x+E)/.6)&2047)];if(k!==1)continue;const y=G.ground(x,z);o.push([Math.round(x*2),Math.round(z*2),S.free(x,z,.92,y+.3,y+1.4)?1:0])}return o}"""
R=[]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server'])
    g=b.new_page(viewport={'width':400,'height':300});g.set_default_timeout(280000);g.add_init_script("window.__shot=1;try{localStorage.setItem('basdorf.q',0)}catch(e){};window.requestAnimationFrame=f=>{window.__tick=f;return 1}")
    g.goto(f'http://127.0.0.1:{s.server_port}/index.html');g.wait_for_function("document.querySelector('#load').hidden",polling=200);g.evaluate("()=>setPause(false)")
    for ix in range(-4,12):
        for iz in range(-4,12):
            try:R+=g.evaluate(JS,[ix,iz])
            except Exception as e:print(ix,iz,str(e)[:120])
    b.close()
json.dump(R,open(OUT,'w'));print(len(R),sum(r[2] for r in R))
