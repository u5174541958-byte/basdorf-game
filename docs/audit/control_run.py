import sys,threading,http.server,functools,json,math
from playwright.sync_api import sync_playwright
P=json.load(open('/tmp/ctl/places.json'))
JS="""window.pair=(x,y,z,yaw,pit)=>{const g=game,G=g.G,gl=G.gl,W=G.cv.width,H=G.cv.height,a=yaw,b=pit,f=[Math.sin(a)*Math.cos(b),-Math.sin(b),Math.cos(a)*Math.cos(b)],r=[f[2],0,-f[0]],A=new Uint8Array(W*H*4),B=new Uint8Array(W*H*4);
 for(const[P,e]of[[A,0],[B,1]]){G.tick=0;G.frame({p:[x+r[0]*.0006*e,y+.0004*e,z+r[2]*.0006*e],f,fov:.7,focus:[x,y,z]},0);gl.readPixels(0,0,W,H,gl.RGBA,gl.UNSIGNED_BYTE,P)}
 const m=new Uint8Array(W*H);for(let i=0,j=0;j<W*H;i+=4,j++)m[j]=Math.max(Math.abs(A[i]-B[i]),Math.abs(A[i+1]-B[i+1]),Math.abs(A[i+2]-B[i+2]))>34?1:0;let c=0;for(let v=1;v<H-3;v+=3)for(let u=1;u<W-3;u+=3){let n=0;for(let q=0;q<3;q++)for(let w=0;w<3;w++)n+=m[(v+q)*W+u+w];if(n>=6)c++}return c}"""
class Hd(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server'])
    for name,d in(('fixed map','/home/claude/v11/web'),('control','/tmp/ctl')):
        srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Hd,directory=d));threading.Thread(target=srv.serve_forever,daemon=True).start();pg=b.new_page(viewport={'width':400,'height':240});pg.set_default_timeout(300000)
        pg.add_init_script("window.__shot=1;try{localStorage.setItem('basdorf.q',1)}catch(e){};window.requestAnimationFrame=f=>{window.__tick=f;return 1}");pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html');pg.wait_for_function("document.querySelector('#load').hidden",polling=400);pg.evaluate(JS+';0');R=[]
        for x,y,z,nx,nz,a in P:
            l=math.hypot(nx,nz);nx,nz=nx/l,nz/l;cx,cy,cz=x+nx*4+nz*1.2,y+.5,z+nz*4-nx*1.2;dx,dy,dz=x-cx,y-cy,z-cz;R.append(pg.evaluate(f'pair({cx},{cy},{cz},{math.atan2(dx,dz)},{math.asin(-dy/math.sqrt(dx*dx+dy*dy+dz*dz))})'))
        print(name,'places with changing patches',sum(r>1 for r in R),'of',len(R),sorted(R)[-12:]);pg.close()
    b.close()
