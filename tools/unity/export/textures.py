# every texture of the running browser edition, level 0, raw
import functools,http.server,threading,os,sys,json,re,time
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from paths import *
from playwright.sync_api import sync_playwright
ROOT,OUT=DIST,WORK+'rawtex'
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
    def do_POST(self):
        n=int(self.headers['Content-Length']);name=self.path.split('name=')[1];assert re.fullmatch(r'[A-Za-z0-9_.\-]+',name)
        with open(OUT+'/'+name,'wb') as f:
            while n:
                b=self.rfile.read(min(n,1<<20));f.write(b);n-=len(b)
        self.send_response(200);self.send_header('Content-Length','0');self.end_headers()
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=ROOT));threading.Thread(target=s.serve_forever,daemon=True).start()
HOOK="""window.__shot=1;window.requestAnimationFrame=f=>{window.__tick=f;return 1};try{localStorage.setItem('basdorf.q','3')}catch(e){}
(()=>{const P=WebGL2RenderingContext.prototype,B={};let U=0;window.__tex=[];const on=(n,f)=>{const o=P[n];P[n]=function(...a){const r=o.apply(this,a);f(this,a,r);return r}};
on('activeTexture',(g,a)=>{U=a[0]-33984});on('bindTexture',(g,a)=>{B[U+':'+a[0]]=a[1]});
const rec=(t,m)=>{if(t&&!t.__m){t.__m=m;t.__id=window.__tex.length;window.__tex.push(t)}};
on('texStorage2D',(g,a)=>rec(B[U+':'+a[0]],{u:U,t:a[0],l:a[1],f:a[2],w:a[3],h:a[4],d:1}));on('texStorage3D',(g,a)=>rec(B[U+':'+a[0]],{u:U,t:a[0],l:a[1],f:a[2],w:a[3],h:a[4],d:a[5]}));
on('texImage2D',(g,a)=>{if(a[1]!==0)return;const im=a[a.length-1];rec(B[U+':'+a[0]],{u:U,t:a[0],l:0,f:a[2],w:a.length>6?a[3]:im.width,h:a.length>6?a[4]:im.height,d:1})});
on('deleteTexture',(g,a)=>{if(a[0])a[0].__dead=1});
on('texParameteri',(g,a)=>{const t=B[U+':'+a[0]];if(t)(t.__p=t.__p||{})[a[1]]=a[2]});on('texParameterf',(g,a)=>{const t=B[U+':'+a[0]];if(t)(t.__p=t.__p||{})[a[1]]=a[2]});
window.__dump=async()=>{const gl=G.gl,fb=gl.createFramebuffer(),o=[];for(const t of window.__tex){const m=t.__m;if(t.__dead||m.t===34067||m.w<2)continue;const fl=m.f===34836,depth=[33190,36012,33189].includes(m.f);if(depth)continue;
 gl.bindFramebuffer(gl.FRAMEBUFFER,fb);const n=m.w*m.h*4,A=fl?new Float32Array(n):new Uint8Array(n);let ok=true;const parts=[];
 for(let z=0;z<m.d;z++){if(m.t===3553)gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,3553,t,0);else gl.framebufferTextureLayer(gl.FRAMEBUFFER,gl.COLOR_ATTACHMENT0,t,0,z);if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE){ok=false;break}
  gl.readPixels(0,0,m.w,m.h,gl.RGBA,fl?gl.FLOAT:gl.UNSIGNED_BYTE,A);parts.push(A.slice())}
 if(ok)await fetch('/save?name=tex_'+t.__id+'.raw',{method:'POST',body:new Blob(parts)});o.push({...m,id:t.__id,ok,p:t.__p})}gl.bindFramebuffer(gl.FRAMEBUFFER,null);return o}})();"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME,args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server'])
    g=b.new_context(viewport={'width':640,'height':360}).new_page();g.set_default_timeout(1200000);g.on('pageerror',lambda e:print('ERR',str(e)[:600]))
    g.add_init_script(HOOK);g.goto(f'http://127.0.0.1:{s.server_port}/index.html');g.wait_for_function("document.querySelector('#load').hidden",polling=500)
    r=g.evaluate("()=>__dump()");json.dump(r,open(OUT+'/textures.json','w'))
    for m in r:print(m['id'],'unit',m['u'],hex(m['t']),hex(m['f']),m['w'],m['h'],m['d'],'levels',m['l'],'ok',m['ok'],{hex(int(k)):v for k,v in (m.get('p') or {}).items()})
    b.close()
