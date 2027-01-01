# Runs the browser edition once without a player and writes every map part, model and texture as raw data.
# python3 harvest.py [count]
import functools,http.server,threading,os,sys,json,re,time
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from paths import *
from playwright.sync_api import sync_playwright
ROOT,OUT=DIST,WORK+'raw';LIMIT=int(sys.argv[1]) if len(sys.argv)>1 else 10**9
html=open(ROOT+'/index.html',encoding='utf-8').read()
def sub(a,b,n=1):
    global html
    assert html.count(a)>=1,a[:80];html=html.replace(a,b,n)
# keep a copy of everything that goes into a vertex buffer of a map part
sub("vao(own,b,ix,st){const gl=this.G.gl,v=gl.createVertexArray()","vao(own,b,ix,st){const gl=this.G.gl,v=gl.createVertexArray();v.__b=new Uint8Array(b.buffer?b.buffer.slice(b.byteOffset,b.byteOffset+b.byteLength):b.slice(0));v.__i=Uint32Array.from(ix);v.__s=st;const")
html=html.replace("v.__s=st;const,","v.__s=st;const ")
sub("yield;gl.pixelStorei(gl.UNPACK_ALIGNMENT,1);for(const[S,d,c,f]of[[this.S.m,A,4,gl.RGBA]","window.__mask=[A.slice(),B.slice()];yield;gl.pixelStorei(gl.UNPACK_ALIGNMENT,1);for(const[S,d,c,f]of[[this.S.m,A,4,gl.RGBA]")
sub("let ids;[b,ids]=Plants.join(b,idx,J.models);","let ids;[b,ids]=Plants.join(b,idx,J.models);window.__models={b:new Uint8Array(b.slice(0)),i:Uint32Array.from(ids),m:JSON.parse(JSON.stringify(J.models))};")
sub("this.tex(25,gl.TEXTURE_2D,{clamp:1,nomip:1});","window.__city=pixels.slice();this.tex(25,gl.TEXTURE_2D,{clamp:1,nomip:1});")
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
    def do_GET(self):
        if self.path.split('?')[0] in('/','/index.html'):
            b=html.encode();self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(b)));self.end_headers();self.wfile.write(b);return
        return super().do_GET()
    def do_POST(self):
        n=int(self.headers['Content-Length']);name=self.path.split('name=')[1];assert re.fullmatch(r'[A-Za-z0-9_.\-]+',name)
        with open(OUT+'/'+name,'wb') as f:
            while n:
                b=self.rfile.read(min(n,1<<20));f.write(b);n-=len(b)
        self.send_response(200);self.send_header('Content-Length','0');self.end_headers()
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=ROOT));threading.Thread(target=s.serve_forever,daemon=True).start()
JS=open(os.path.dirname(os.path.abspath(__file__))+'/harvest.js',encoding='utf-8').read()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME,args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server','--js-flags=--max-old-space-size=5000'])
    g=b.new_context(viewport={'width':640,'height':360}).new_page();g.set_default_timeout(1200000)
    g.on('pageerror',lambda e:print('ERR',str(e)[:600]));g.on('console',lambda m:print(m.type,m.text[:400]) if m.type in('error','warning') else None)
    g.add_init_script("""window.__shot=1;window.requestAnimationFrame=f=>{window.__tick=f;return 1};try{localStorage.setItem('basdorf.q','3')}catch(e){}
window.__src=[];const ss=WebGL2RenderingContext.prototype.shaderSource;WebGL2RenderingContext.prototype.shaderSource=function(s,t){window.__src.push([this.getShaderParameter(s,this.SHADER_TYPE)===this.VERTEX_SHADER?'v':'f',t]);return ss.call(this,s,t)};""")
    t=time.time();g.goto(f'http://127.0.0.1:{s.server_port}/index.html');g.wait_for_function("document.querySelector('#load').hidden",polling=500);print('loaded',round(time.time()-t))
    g.evaluate(JS);print(g.evaluate("()=>harvestGlobal()"))
    keys=g.evaluate("()=>G.parts.list.map(p=>p.k)");print(len(keys),'parts')
    tot={}
    for i,k in enumerate(keys[:LIMIT]):
        r=g.evaluate("k=>harvestPart(k)",k)
        for q,v in r.items():tot[q]=tot.get(q,0)+v
        if i%16==15 or i<2:print(i+1,round(time.time()-t),json.dumps(tot))
    print('total',json.dumps(tot));b.close()
