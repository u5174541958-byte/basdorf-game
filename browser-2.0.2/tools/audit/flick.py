# flicker: every view is drawn five times with the camera moved a few millimetres; what jumps is counted. flick.py ROOT OUT QUALITY VIEWS.json [from] [to]
import functools,http.server,json,threading,sys,os,time
from playwright.sync_api import sync_playwright
ROOT,OUT,Q=sys.argv[1],sys.argv[2],sys.argv[3];V=json.load(open(sys.argv[4]));A,Z=(int(sys.argv[i]) if len(sys.argv)>i else d for i,d in((5,0),(6,10**6)));V=V[A:Z];os.makedirs(OUT,exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
    def do_POST(self):n=int(self.headers['Content-Length']);b=self.rfile.read(n);open(OUT+'/'+self.path.split('/')[-1],'wb').write(b);self.send_response(204);self.end_headers()
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=ROOT));threading.Thread(target=s.serve_forever,daemon=True).start();t0=time.time();res=[]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server'])
    g=b.new_page(viewport={'width':760,'height':470});g.set_default_timeout(280000);err=[];g.on('pageerror',lambda e:err.append('PAGE '+str(e)[:300]));v0=V[0]
    g.add_init_script("window.__shot=1;window.__nofol=%d;try{localStorage.setItem('basdorf.q',%s);localStorage.setItem('basdorf-tod','0');localStorage.setItem('basdorf.place',JSON.stringify(['foot',%f,0,%f,0,%f,%f,0,0,0,0,0]))}catch(e){};window.requestAnimationFrame=f=>{window.__tick=f;return 1}"%(int(os.environ.get("NOFOL","1")),Q,v0[1],v0[2],v0[1]+3,v0[2]+3))
    g.goto(f'http://127.0.0.1:{s.server_port}/index.html');g.wait_for_function("document.querySelector('#load').hidden",polling=200);E=g.evaluate;E("()=>setPause(false)");g.add_style_tag(content='.hud,#menu{display:none!important}')
    for v in V:
        n,ex,ez,eh,tx,tz,th=v[:7]
        r=E("""async([n,ex,ez,eh,tx,tz,th,fov])=>{for(let i=0;i<900;i++){G.parts.stream(ex,ez,60);if(!(G.parts.busy+G.parts.jobs.length+G.parts.get.filter(q=>q[0]<260).length))break;await new Promise(r=>setTimeout(r,8))}
          if(G.yard){G.yard.at=null;for(let i=0;i<400;i++){Yards.tick(G,ex,ez);if(!G.yard.more)break}}if(G.roads){G.roads.at=null;for(let i=0;i<400;i++){Roads.tick(G,ex,ez);if(!G.roads.more)break}}
          G.setActors([]);G.resize(1);if(window.__nofol){G.q.tree=1e-4;G.grass=()=>{G.gn=null}}const gl=G.gl,w=gl.drawingBufferWidth,h=gl.drawingBufferHeight,N=w*h,lo=new Uint8Array(N*3).fill(255),hi=new Uint8Array(N*3),px=new Uint8Array(N*4);
          const y=G.ground(ex,ez)+eh,y1=G.ground(tx,tz)+th;let first=null;G.tick=0;for(let i=0;i<7;i++)G.frame({p:[ex,y,ez],f:(d=>{const l=Math.hypot(...d);return d.map(v=>v/l)})([tx-ex,y1-y,tz-ez]),fov:fov*Math.PI/180,focus:[ex,y,ez]},0);const J=[[0,0,0],[.0015,0,0],[0,.0015,0],[0,0,.0015],[-.0015,.001,-.001]];
          for(const j of J){const e=[ex+j[0],y+j[1],ez+j[2]],d=[tx-ex,y1-y,tz-ez],l=Math.hypot(...d);G.frame({p:e,f:d.map(v=>v/l),fov:fov*Math.PI/180,focus:[ex,y,ez]},0);gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.readPixels(0,0,w,h,gl.RGBA,gl.UNSIGNED_BYTE,px);if(!first)first=px.slice();for(let i=0;i<N;i++)for(let c=0;c<3;c++){const q=px[i*4+c],o=i*3+c;if(q<lo[o])lo[o]=q;if(q>hi[o])hi[o]=q}}
          const m=new Uint8Array(N);let big=0;for(let i=0;i<N;i++)m[i]=Math.max(hi[i*3]-lo[i*3],hi[i*3+1]-lo[i*3+1],hi[i*3+2]-lo[i*3+2]);
          // solid patches only: the least value of 2 x 2 pixels
          let cnt=0,sum=0;const er=new Uint8Array(N);for(let a=0;a<h-1;a++)for(let b=0;b<w-1;b++){const i=a*w+b,q=Math.min(m[i],m[i+1],m[i+w],m[i+w+1]);er[i]=q;if(q>22){cnt++;sum+=q}}
          await fetch('/'+n+'.raw',{method:'POST',body:first});await fetch('/'+n+'.er',{method:'POST',body:er});return{w,h,cnt,sum,err:gl.getError(),rz:!!G.rz}}""",[n,ex,ez,eh,tx,tz,th,v[7]])
        res.append((n,r['cnt'],r['sum'],r['w'],r['h']));print(n,r,round(time.time()-t0),flush=True)
    json.dump(res,open(OUT+'/res.json','w'));print('errors',err[:4]);b.close()
