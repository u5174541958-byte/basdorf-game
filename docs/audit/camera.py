"""is the player hidden from the camera by a wall, roof or fence? reachable places, all views, on foot and in the car"""
import sys,json,time,threading,http.server,functools,numpy as np,cv2
from playwright.sync_api import sync_playwright
n=int(sys.argv[1]) if len(sys.argv)>1 else 1500
class Hd(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Hd,directory='/home/claude/v11/publish'));threading.Thread(target=srv.serve_forever,daemon=True).start()
o=np.load('/home/claude/v11/data/trap.npy');m=((o&1)>0)&((o&2)==0);m=cv2.erode(m.astype(np.uint8),np.ones((3,3),np.uint8));y,x=np.nonzero(m);r=np.random.default_rng(5);k=r.choice(len(y),n,replace=False);P=[(float(x[i]*.25-505+.12),float(y[i]*.25-505+.12),float(a)) for i,a in zip(k,r.uniform(-3.14,3.14,n))]
JS=open('/home/claude/v11/audit/holes.py').read().split('JS=r"""')[1].split('"""')[0]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server']);pg=b.new_page(viewport={'width':300,'height':200});pg.set_default_timeout(300000);er=[];pg.on('pageerror',lambda e:er.append(str(e)[:300]));pg.add_init_script("window.__full=1;window.__shot=1;try{localStorage.setItem('basdorf.q',0)}catch(e){};window.requestAnimationFrame=f=>{window.__tick=f;return 1}")
    pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html');pg.wait_for_function("document.querySelector('#load').hidden&&!busy",polling=300);pg.evaluate(JS);pg.evaluate("holeInit();G.HW=9;G.HH=9;0")
    v=pg.evaluate("""(P=>{const out=[];const g=game,p=g.p;for(const[x,z,yaw]of P){for(const mode of['foot','car'])for(let view=0;view<3;view++){const y=G.ground(x,z);if(mode=='car'&&!g.S.free(x,z,1.1,y+.3,y+1.5))continue;g.mode=mode;g.view=view;g.cp=null;g.idle=0;g.pit=.157;g.yaw=yaw;if(mode=='foot'){p.x=x;p.z=z;p.y=y}else{g.c.x=x;g.c.z=z;g.c.y=y;g.c.yaw=yaw;g.c.v=0}for(let i=0;i<50;i++)g.cam=g.camera(1/20);g.idle=0;const c=g.cam,F=c.focus,D=Math.hypot(c.p[0]-F[0],c.p[1]-F[1],c.p[2]-F[2]);const f=[(F[0]-c.p[0])/D,(F[1]-c.p[1])/D,(F[2]-c.p[2])/D];holeView(c.p,f,.02,30);let n=1e9,q=null;for(const h of G.HB){const j=(4*9+4)*4,b=h.b;const d=Math.hypot(b[j]-c.p[0],b[j+1]-c.p[1],b[j+2]-c.p[2]);if(d<n){n=d;q=[b[j],b[j+1],b[j+2],b[j+3]]}}if(n<D-.45)out.push([mode,view,x,z,yaw,D,n,...q])}}return out})("""+json.dumps(P)+")")
    print(n,'places; hidden',len(v),er[:2]);import collections;print(collections.Counter((a[0],a[1]) for a in v));json.dump(v,open('/home/claude/v11/data/camera.json','w'));[print([round(q,2) if isinstance(q,float) else q for q in a]) for a in v[:14]];b.close()
