# sales floors, lamps, platforms, decks, start, street names, push buttons
import functools,http.server,threading,os,sys,json,re
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from paths import *
from playwright.sync_api import sync_playwright
ROOT,OUT=DIST,WORK+'rawmisc'
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
    def do_POST(self):
        n=int(self.headers['Content-Length']);name=self.path.split('name=')[1];assert re.fullmatch(r'[A-Za-z0-9_.\-]+',name)
        with open(OUT+'/'+name,'wb') as f:
            while n:
                b=self.rfile.read(min(n,1<<20));f.write(b);n-=len(b)
        self.send_response(200);self.send_header('Content-Length','0');self.end_headers()
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=ROOT));threading.Thread(target=s.serve_forever,daemon=True).start()
JS=open(os.path.dirname(os.path.abspath(__file__))+'/harvest.js',encoding='utf-8').read()
JS2="""async()=>{const r={};
for(const[n,M]of[['rewe',Shop],['dm',Dm]]){const d=M.design(),H=n==='rewe'?G.storeHall:G.dmHall;const v=new Float32Array(d.opaque.length+d.glass.length);v.set(d.opaque);v.set(d.glass,d.opaque.length);
 await save(n+'.bin',{hall:d.hallEnd/13/4*6,solid:d.opaque.length/13/4*6,all:v.length/13/4*6,stock:d.stockStart!==undefined?d.stockStart/13/4*6:-1,doors:M.doors,same:[H.hall,H.solid,H.all,H.stock]},{v});r[n]=[v.length/52,H.all,H.hall,H.solid]}
const C=(G.cityList||[]).map(q=>Array.from(q));await save('lights.bin',{list:C,big:Lite.state?Lite.state.big:null},{});r.lights=C.length;
const P=Roads.data.pads.map(p=>({x:p.x,z:p.z,c:p.c,s:p.s,d:p.d,nx:p.nx,nz:p.nz,M:Array.from(p.M),Y:Array.from(p.Y),S:p.S?Array.from(p.S):null,H:p.H?Array.from(p.H):null}));await save('pads.bin',P,{});r.pads=P.length;
const d=[];for(const[k,l]of G.parts.deck)for(const q of l)d.push([k,...q]);await save('deck.bin',d,{});r.deck=d.length;
const J=G.J,o={};for(const k of['E','size','zone','start','car','streets','limits','pics','mapAtlas','landmarkPark','build'])o[k]=J[k];o.push=Roads.data.push;o.radar=Roads.data.radar;await save('info.bin',o,{});r.keys=Object.keys(Roads.data);
r.sig=Array.from(Roads.sig);r.modes=[G.sunDir,G.sunC,G.expo];return r}"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME,args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server'])
    g=b.new_context(viewport={'width':640,'height':360}).new_page();g.set_default_timeout(1200000);g.on('pageerror',lambda e:print('ERR',str(e)[:600]))
    g.add_init_script("window.__shot=1;window.requestAnimationFrame=f=>{window.__tick=f;return 1};try{localStorage.setItem('basdorf.q','2')}catch(e){}")
    g.goto(f'http://127.0.0.1:{s.server_port}/index.html');g.wait_for_function("document.querySelector('#load').hidden",polling=500)
    g.evaluate(JS);print(json.dumps(g.evaluate(JS2))[:1500]);b.close()
