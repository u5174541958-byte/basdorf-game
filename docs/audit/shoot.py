"""shoot.py out.jpg W H quality "x,z,yaw,pitch[,h[,fov]];..." cols"""
import sys,time,threading,http.server,functools,numpy as np,cv2
from playwright.sync_api import sync_playwright
out,W,H,ql,V=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),[[float(q) for q in v.split(',')] for v in sys.argv[5].split(';')];cols=int(sys.argv[6]) if len(sys.argv)>6 else 2;page=sys.argv[7] if len(sys.argv)>7 else 'view.html'
class Hd(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Hd,directory=__import__('os').environ.get('WEB','/home/claude/v11/web')));threading.Thread(target=srv.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server']);pg=b.new_page(viewport={'width':W,'height':H})
    pg.on('console',lambda m:print('LOG',m.text[:900]) if m.type in('error','warning') and 'ReadPixels' not in m.text and 'favicon' not in m.text and '404' not in m.text else None);pg.on('pageerror',lambda e:print('ERR',str(e)[:1500]))
    if __import__('os').environ.get('EMU'):pg.add_init_script(open('/home/claude/v11/audit/astc_emu.js').read())      # as on a tablet, with compressed textures
    t=time.time();pg.goto(f'http://127.0.0.1:{srv.server_port}/{page}');pg.set_default_timeout(300000)
    try:print(pg.evaluate(f'boot({ql},{"true" if ql else "false"})'),'boot',round(time.time()-t,1))
    except Exception as e:print('BOOT',str(e)[:3000]);sys.exit(1)
    im=[]
    for i,v in enumerate(V):
        r=pg.evaluate(f'view({",".join(map(str,v))})')
        if i<2 or r['e']:print(r)
        im.append(cv2.imdecode(np.frombuffer(pg.screenshot(type='jpeg',quality=92,timeout=120000),np.uint8),1));cv2.putText(im[-1],str(i),(6,22),0,.7,(0,255,255),2)
    if __import__('os').environ.get('EMU'):print(pg.evaluate('JSON.stringify([G.packErr,__astc])'))
    b.close()
while len(im)%cols:im.append(im[0]*0)
cv2.imwrite(out,np.vstack([np.hstack(im[i:i+cols]) for i in range(0,len(im),cols)]),[1,87])
