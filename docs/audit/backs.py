"""backs.py out.jpg "ex,ez,tx,ty,tz[,h[,fov]];..." cols : like look.py, but every visible back of a face is magenta"""
import sys,math,threading,http.server,functools,numpy as np,cv2
sys.path.insert(0,'/home/claude/v11/audit')
from look_ import views
from playwright.sync_api import sync_playwright
class Hd(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Hd,directory=__import__('os').environ.get('WEB','/home/claude/v11/web')));threading.Thread(target=srv.serve_forever,daemon=True).start()
JS=r"""window.dbgInit=()=>{G.DP=G.fin(G.prog(VS_OBJ,`#version 300 es
precision highp float;in vec3 vW,vN;in vec4 vC;in float vM;out vec4 o;void main(){vec3 n=normalize(vN);float l=.45+.55*max(dot(n,normalize(vec3(-.6,.67,-.45))),0.);o=gl_FrontFacing?vec4(vec3(.25)+vC.rgb*l*.8,1.):vec4(1.,0.,1.,1.);}`,{}));G.DG=G.fin(G.prog(VS_GND,`#version 300 es
precision highp float;in vec3 vW,vN;out vec4 o;void main(){o=vec4(.35,.45,.3,1.);}`,{}))};
window.dbg=(x,z,yaw,pitch,h,fov)=>{const gl=G.gl,a=rad(yaw),b=rad(pitch),f=[Math.sin(a)*Math.cos(b),-Math.sin(b),Math.cos(a)*Math.cos(b)],p=[x,gy(x,z)+h,z];G.resize();const V=lookLH(p,f),VP=mul(persp(rad(fov),G.fw/G.fh,.12,900),V),F=G.fr;F.set(VP,0);gl.bindBuffer(gl.UNIFORM_BUFFER,G.ubo);gl.bufferSubData(gl.UNIFORM_BUFFER,0,F);gl.bindFramebuffer(gl.FRAMEBUFFER,G.T.f);gl.viewport(0,0,G.fw,G.fh);gl.clearColor(.6,.75,.95,1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);gl.enable(gl.DEPTH_TEST);gl.depthMask(true);gl.depthFunc(gl.LEQUAL);gl.disable(gl.BLEND);gl.disable(gl.CULL_FACE);gl.frontFace(gl.CW);G.stats={t:0,d:0,i:0};const cs=G.cells;gl.useProgram(G.DP);G.drawTown(cs,0);G.drawTown(cs,1);G.drawTown(cs,2);gl.useProgram(G.DG);G.drawGround(G.cells);G.show(G.fw,G.fh)};0"""
V=views(sys.argv[2]);W,H=520,340;im=[]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server']);pg=b.new_page(viewport={'width':W,'height':H});pg.set_default_timeout(200000);pg.on('pageerror',lambda e:print('ERR',str(e)[:400]));pg.goto(f'http://127.0.0.1:{srv.server_port}/view.html');pg.evaluate('boot(0,true)');pg.evaluate(JS);pg.evaluate('dbgInit()')
    for i,v in enumerate(V):
        pg.evaluate(f'dbg({",".join(map(str,v))})');im.append(cv2.imdecode(np.frombuffer(pg.screenshot(type='jpeg',quality=90,timeout=120000),np.uint8),1));cv2.putText(im[-1],str(i),(6,22),0,.7,(0,0,255),2)
    b.close()
c=int(sys.argv[3])
while len(im)%c:im.append(im[0]*0)
cv2.imwrite(sys.argv[1],np.vstack([np.hstack(im[i:i+c]) for i in range(0,len(im),c)]),[cv2.IMWRITE_JPEG_QUALITY,84])
