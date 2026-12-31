# straight-down pictures of the game beside the aerial photo: top.py ROOT OUT size  x,z x,z ...
import functools,http.server,json,threading,sys,os,math
import numpy as np,cv2
from playwright.sync_api import sync_playwright
ROOT,OUT,S=sys.argv[1],sys.argv[2],float(sys.argv[3]);P=[tuple(map(float,a.split(','))) for a in sys.argv[4:]];os.makedirs(OUT,exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=ROOT));threading.Thread(target=s.serve_forever,daemon=True).start()
RGB=np.load('/home/claude/geo/rgbi.npy',mmap_mode='r');N=900
def dop(x,z):
    i0=int((1520-z-S/2)*5);j0=int((x-S/2+520)*5);n=int(S*5);a=np.array(RGB[max(0,i0):i0+n,max(0,j0):j0+n,:3])[:,:,::-1];return cv2.resize(a,(N,N),interpolation=cv2.INTER_CUBIC)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server'])
    g=b.new_page(viewport={'width':N,'height':N});g.set_default_timeout(280000);err=[];g.on('pageerror',lambda e:err.append(str(e)[:300]))
    g.add_init_script("window.__shot=1;try{localStorage.setItem('basdorf.q',%s);localStorage.setItem('basdorf-tod','0')}catch(e){};window.requestAnimationFrame=f=>{window.__tick=f;return 1}"%os.environ.get('Q','2'))
    g.goto(f'http://127.0.0.1:{s.server_port}/index.html');g.wait_for_function("document.querySelector('#load').hidden",polling=200);g.evaluate("()=>setPause(false)");g.add_style_tag(content='.hud,#menu,#timeOfDay{display:none!important}')
    for x,z in P:
        g.evaluate("""async ([x,z,S])=>{await G.parts.settle(x,z,150,()=>{});for(let i=0;i<500;i++){G.parts.stream(x,z,60);if(!(G.parts.busy+G.parts.jobs.length+G.parts.get.length))break;await new Promise(r=>setTimeout(r,12))}
          const h=70,fv=2*Math.atan(S/2/h),y=G.ground(x,z);G.setActors&&G.setActors([]);G.resize(1);const M=G.parts.list;for(let i=0;i<3;i++)G.frame({p:[x,y+h,z-.02],f:[0,-1,.0003],fov:fv,focus:[x,y+1,z]},.016)}""",[x,z,S])
        g.screenshot(path='/tmp/_t.png');a=cv2.imread('/tmp/_t.png');cv2.imwrite(f'{OUT}/{x:.0f}_{z:.0f}.png',np.hstack([a,dop(x,z)]));print(x,z,flush=True)
    b.close();print(err[:3])
