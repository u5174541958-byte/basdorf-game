"""photo and game from the same place, side by side.   pairs.py out.jpg "i,j,k.." [cols] [quality] [fov]   (numbers in data/photo_pick.json)"""
import sys,json,math,threading,http.server,functools,numpy as np,cv2
sys.path.insert(0,'/home/claude/v11/audit');from photos import fetch
from playwright.sync_api import sync_playwright
L=json.load(open('/home/claude/v11/data/photo_pick.json'));out=sys.argv[1];I=[int(x) for x in sys.argv[2].split(',')] if ',' in sys.argv[2] or sys.argv[2].isdigit() else list(range(*[int(x) for x in sys.argv[2].split(':')]));cols=int(sys.argv[3]) if len(sys.argv)>3 else 2;q=int(sys.argv[4]) if len(sys.argv)>4 else 2;fov=float(sys.argv[5]) if len(sys.argv)>5 else 60
W,H=400,300
class Hd(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Hd,directory='/home/claude/v11/web'));threading.Thread(target=srv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server']);pg=b.new_page(viewport={'width':W,'height':H});pg.set_default_timeout(300000);pg.goto(f'http://127.0.0.1:{srv.server_port}/view.html');pg.evaluate(f'boot({q},true)');T=[]
    for i in I:
        a=L[i];pg.evaluate(f"view({a['x']},{a['z']},{a['h']},2,1.9,{fov})");g=cv2.imdecode(np.frombuffer(pg.screenshot(type='jpeg',quality=90,timeout=120000),np.uint8),1);f=cv2.resize(cv2.imread(fetch(a)),(W,H),interpolation=cv2.INTER_AREA);t=np.hstack([f,g]);cv2.rectangle(t,(0,0),(330,20),(0,0,0),-1);cv2.putText(t,f"{i}  {a['x']:.0f}/{a['z']:.0f} h{a['h']:.0f} {a['d'][:7]}",(4,15),0,.5,(0,255,255),1,16);T.append(t)
    b.close()
while len(T)%cols:T.append(T[0]*0)
cv2.imwrite(out,np.vstack([np.hstack(T[k:k+cols]) for k in range(0,len(T),cols)]),[cv2.IMWRITE_JPEG_QUALITY,84])
