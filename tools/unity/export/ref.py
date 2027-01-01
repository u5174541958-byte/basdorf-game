# pictures of the browser edition from given cameras, to compare with the Unity edition.  ref.py OUT W H quality name:hour:px:py:pz:yaw:pitchdeg:fovdeg:wx:wz ...
import functools,http.server,threading,sys,json,math,base64,time,os
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from paths import *
from playwright.sync_api import sync_playwright
OUT,W,H,Q=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]);ROOT=DIST;os.makedirs(OUT,exist_ok=True)
class S(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(S,directory=ROOT));threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME,args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server'])
    g=b.new_context(viewport={'width':W,'height':H}).new_page();g.set_default_timeout(2400000);g.on('pageerror',lambda e:print('ERR',str(e)[:400]))
    g.add_init_script("window.__shot=1;window.requestAnimationFrame=f=>{window.__tick=f;return 1};try{localStorage.setItem('basdorf.q','%d')}catch(e){}"%Q)
    g.goto(f'http://127.0.0.1:{s.server_port}/index.html');g.wait_for_function("document.querySelector('#load').hidden",polling=500)
    for a in sys.argv[5:]:
        n,h,px,py,pz,yaw,pit,fov,wx,wz=a.split(':');t=time.time()
        d=g.evaluate("""async([h,px,py,pz,yaw,pit,fov,wx,wz])=>{window.basdorfTime(h);await G.parts.settle(px,pz,300,()=>{});game.reset();game.p.x=wx;game.p.z=wz;game.p.y=game.S.floor(wx,wz,99);game.pose();G.resize(1);G.tick=0;const k=Math.cos(pit);const c={p:[px,py,pz],f:[Math.sin(yaw)*k,-Math.sin(pit),Math.cos(yaw)*k],fov,focus:[px,py,pz]};G.frame(c,.001);G.tick=0;G.frame(c,.001);return G.cv.toDataURL('image/jpeg',.9)}""",[int(h),float(px),float(py),float(pz),math.radians(float(yaw)),math.radians(float(pit)),math.radians(float(fov)),float(wx),float(wz)])
        open(f'{OUT}/{n}.jpg','wb').write(base64.b64decode(d.split(',')[1]));print(n,round(time.time()-t,1),'s',flush=True)
    b.close()
