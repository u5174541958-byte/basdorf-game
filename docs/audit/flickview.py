"""shows the places that changed: flickview.py out.jpg quality "x,z,yaw;..." """
import sys,threading,http.server,functools,json,base64,numpy as np,cv2
from playwright.sync_api import sync_playwright
class Hd(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Hd,directory='/home/claude/v10/web'));threading.Thread(target=srv.serve_forever,daemon=True).start()
JS="""window.two=(x,z,yaw,W,H)=>{const g=game,G=g.G,gl=G.gl,y=G.ground(x,z)+1.65,a=yaw*Math.PI/180,b=.10,f=[Math.sin(a)*Math.cos(b),-Math.sin(b),Math.cos(a)*Math.cos(b)],r=[f[2],0,-f[0]];const o=[];
 for(const e of[0,1]){const A=new Uint8Array(W*H*4);G.tick=0;G.frame({p:[x+r[0]*.0006*e,y+.0004*e,z+r[2]*.0006*e],f,fov:1.05,focus:[x,y,z]},0);gl.readPixels(0,0,W,H,gl.RGBA,gl.UNSIGNED_BYTE,A);let s='';for(let i=0;i<A.length;i+=8192)s+=String.fromCharCode.apply(null,A.subarray(i,i+8192));o.push(btoa(s))}return o}"""
V=[tuple(map(float,v.split(','))) for v in sys.argv[3].split(';')];out=[]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server']);pg=b.new_page(viewport={'width':400,'height':240});pg.set_default_timeout(300000)
    pg.add_init_script(f"window.__shot=1;try{{localStorage.setItem('basdorf.q',{sys.argv[2]})}}catch(e){{}};window.requestAnimationFrame=f=>{{window.__tick=f;return 1}}")
    pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html');pg.wait_for_function("document.querySelector('#load').hidden",polling=400);pg.evaluate(JS+';0');W,H=pg.evaluate("[game.G.cv.width,game.G.cv.height]")
    for x,z,yaw in V:
        A,B=[np.frombuffer(base64.b64decode(t),np.uint8).reshape(H,W,4)[::-1,:,:3][...,::-1] for t in pg.evaluate(f'two({x},{z},{yaw},{W},{H})')];d=np.abs(A.astype(int)-B).max(2)>34;k=cv2.erode(cv2.boxFilter(d.astype(np.float32),-1,(3,3),normalize=False)>=6,None) if 0 else (cv2.boxFilter(d.astype(np.float32),-1,(3,3),normalize=False)>=6);m=A.copy();m[k]=(0,0,255);m=cv2.addWeighted(A,.25,m,.75,0);out+=[np.hstack([A,m])]
    b.close()
while len(out)%3:out.append(out[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(out[i:i+3]) for i in range(0,len(out),3)]),[1,88])
