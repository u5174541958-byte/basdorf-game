# no grass around the shops, the old town gardens and the Netto: cells of 0.6 m where the browser edition keeps the ground clear
import functools,http.server,threading,json,os,sys
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from paths import *
from playwright.sync_api import sync_playwright
ROOT=DIST
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=ROOT));threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME,args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server'])
    g=b.new_context(viewport={'width':320,'height':180}).new_page();g.set_default_timeout(1200000);g.on('pageerror',lambda e:print('ERR',str(e)[:600]))
    g.add_init_script("window.__shot=1;window.requestAnimationFrame=f=>{window.__tick=f;return 1};try{localStorage.setItem('basdorf.q','0')}catch(e){}")
    g.goto(f'http://127.0.0.1:{s.server_port}/index.html');g.wait_for_function("document.querySelector('#load').hidden",polling=500)
    r=g.evaluate("""()=>{const o={};for(let ix=-4;ix<12;ix++)for(let iz=-4;iz<12;iz++){const l=[];for(let j=0;j<256;j++)for(let i=0;i<256;i++)if(retailClearance(ix*153.6+(i+.5)*.6,(iz+1)*153.6-(j+.5)*.6))l.push(j*256+i);if(l.length)o[ix+'_'+iz]=l}return o}""")
    json.dump(r,open(WORK+'rawmisc/clear.json','w'));print({k:len(v) for k,v in r.items()});b.close()
