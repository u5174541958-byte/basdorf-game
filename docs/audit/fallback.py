"""tablets without compressed textures, or with a faulty implementation: the game must notice and take ordinary, smaller textures"""
import http.server,threading,functools,re,sys
from playwright.sync_api import sync_playwright
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory='/home/claude/v11/publish'));threading.Thread(target=srv.serve_forever,daemon=True).start()
HOOK=re.search(r'HOOK=r"""(.*?)"""',open('/home/claude/v11/audit/memory.py').read(),re.S).group(1);EMU=open('/home/claude/v11/audit/astc_emu.js').read();R=[]
UA='Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1'
CASE={'no extension':'','wrong colours':EMU.replace("return o};let WW","return o.fill(7)};let WW"),'readback with noise':EMU+";(()=>{const o=WebGL2RenderingContext.prototype.readPixels;WebGL2RenderingContext.prototype.readPixels=function(...a){o.apply(this,a);const u=a[6];if(u instanceof Uint32Array)for(let i=0;i<u.length;i+=3)u[i]^=1<<(i%31)}})()",'upload refused':EMU.replace("wrap('compressedTexSubImage3D',(g,o,a)=>{","wrap('compressedTexSubImage3D',(g,o,a)=>{throw Error('refused');"),'works':EMU}
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server'])
    for n,js in CASE.items():
        cx=b.new_context(viewport={'width':600,'height':420},has_touch=True,is_mobile=True,device_scale_factor=1,user_agent=UA);cx.add_init_script("window.__shot=1;"+js+";"+HOOK);pg=cx.new_page();pg.set_default_timeout(120000);er=[];pg.on('pageerror',lambda e:er.append(str(e)[:200]));pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html');pg.wait_for_function("document.querySelector('#load').hidden&&!busy||document.querySelector('#again')",polling=200)
        v=pg.evaluate("(()=>{still();const g=G.gl,w=G.fw,h=G.fh,u=new Uint8Array(4*w*h);g.readPixels(0,0,w,h,g.RGBA,g.UNSIGNED_BYTE,u);let s=0,m=0;for(let i=0;i<u.length;i+=397*4)s+=u[i]+u[i+1]+u[i+2],m++;return{packed:!!G.astc,err:G.packErr,mb:Math.round(__mem.sum()/1048576),peak:Math.round(__mem.peak/1048576),light:Math.round(s/m/3),gl:g.getError(),level:G.level}})()");pg.screenshot(path=f'/tmp/fb_{n.replace(" ","_")}.png');good=v['packed']==(n=='works') and v['mb']<300 and v['light']>40 and v['gl']==0 and not er;R.append(good);print('PASS' if good else 'FAIL',n,v,er[:2],flush=True);cx.close()
    b.close()
print(sum(R),'of',len(R))
