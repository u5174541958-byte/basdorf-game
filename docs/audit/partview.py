"""same views with the whole map loaded and with parts loaded around the player. partview.py out.jpg level "x,z,yaw,pitch,h,fov;..." -> rows: full, parts, difference x4"""
import sys,time,threading,http.server,functools,numpy as np,cv2,os
from playwright.sync_api import sync_playwright
out,lv,V=sys.argv[1],int(sys.argv[2]),[[float(q) for q in v.split(',')] for v in sys.argv[3].split(';')];W,H=int(os.environ.get('W',480)),int(os.environ.get('H',320))
class Hd(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Hd,directory='/home/claude/v11/web'));threading.Thread(target=srv.serve_forever,daemon=True).start();R=[]
with sync_playwright() as p:
    for full in(1,0):
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server']);pg=b.new_page(viewport={'width':W,'height':H});pg.set_default_timeout(300000);pg.on('pageerror',lambda e:print('ERR',str(e)[:600]))
        if os.environ.get('EMU'):pg.add_init_script(open('/home/claude/v11/audit/astc_emu.js').read())
        pg.goto(f'http://127.0.0.1:{srv.server_port}/view.html');pg.evaluate(f'boot({lv},{"true" if lv else "false"},{{full:{full},at:[{V[0][0]},{V[0][1]}]}})');im=[]
        for v in V:
            pg.evaluate(f'G.parts.settle({v[0]},{v[1]},1e9)');r=pg.evaluate(f'view({",".join(map(str,v))})');n=pg.evaluate('[G.parts.list.filter(p=>p.n).length,G.parts.list.filter(p=>p.f).length]');print('full' if full else 'parts',v[:2],'tris',r['t'],'calls',r['d'],'near/far parts',n,'err',r['e']);im.append(cv2.imdecode(np.frombuffer(pg.screenshot(type='png',timeout=120000),np.uint8),1))
        R.append(im);b.close()
D=[np.clip(cv2.absdiff(a,b).astype(int)*4,0,255).astype(np.uint8) for a,b in zip(*R)];print('mean difference',[round(float(d.mean())/4,2) for d in D])
cv2.imwrite(out,np.vstack([np.hstack(r) for r in(*R,D)]),[cv2.IMWRITE_JPEG_QUALITY,88])
