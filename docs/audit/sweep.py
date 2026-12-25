"""Flicker test in the running game: every 25 m square, eye height, two directions; the camera moves by 0.6 mm between two frames.
A surface that fights with another one changes whole patches of pixels, edges only single pixels.   sweep.py quality part parts"""
import sys,time,threading,http.server,functools,json
from playwright.sync_api import sync_playwright
ql,part,parts=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]);step=int(sys.argv[4]) if len(sys.argv)>4 else 1
class Hd(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Hd,directory=__import__('os').environ.get('WEB','/home/claude/v11/publish')));threading.Thread(target=srv.serve_forever,daemon=True).start()
JS="""window.sweep=(cx,cz,seed)=>{const g=game,G=g.G,gl=G.gl;let x=cx,z=cz,ok=false;
 for(let i=0;i<60&&!ok;i++){const r=i*.19,a=i*2.4;x=cx+Math.cos(a)*r;z=cz+Math.sin(a)*r;const y=G.ground(x,z);ok=g.S.free(x,z,.35,y+.3,y+1.8)}
 if(!ok)return null;const y=G.ground(x,z)+1.65,W=G.cv.width,H=G.cv.height,out=[];
 for(let k=0;k<1;k++){const a=seed+k*2.2,b=.10,f=[Math.sin(a)*Math.cos(b),-Math.sin(b),Math.cos(a)*Math.cos(b)],r=[f[2],0,-f[0]],A=new Uint8Array(W*H*4),B=new Uint8Array(W*H*4);let t=performance.now(),st;
  for(const[P,e]of[[A,0],[B,1]]){const p=[x+r[0]*.0006*e,y+.0004*e,z+r[2]*.0006*e];G.tick=0;G.frame({p,f,fov:1.05,focus:[x,y,z]},0);gl.readPixels(0,0,W,H,gl.RGBA,gl.UNSIGNED_BYTE,P);st={...G.stats}}
  const m=new Uint8Array(W*H);let sky=0;for(let i=0,j=0;j<W*H;i+=4,j++){m[j]=Math.max(Math.abs(A[i]-B[i]),Math.abs(A[i+1]-B[i+1]),Math.abs(A[i+2]-B[i+2]))>34?1:0}
  let c=0,first=null;for(let v=1;v<H-3;v+=3)for(let u=1;u<W-3;u+=3){let n=0;for(let q=0;q<3;q++)for(let w=0;w<3;w++)n+=m[(v+q)*W+u+w];if(n>=6){c++;first=first||[u,H-v]}}
  out.push({x:+x.toFixed(1),z:+z.toFixed(1),yaw:Math.round(a*180/Math.PI)%360,c,first,t:st.t,d:st.d,i:st.i,ms:Math.round(performance.now()-t)})}
 return out}"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server']);pg=b.new_page(viewport={'width':400,'height':240});pg.set_default_timeout(300000)
    pg.on('pageerror',lambda e:print('ERR',str(e)[:300],flush=True));pg.add_init_script(f"window.__shot=1;window.__full=1;try{{localStorage.setItem('basdorf.q',{ql})}}catch(e){{}}")
    pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html');pg.wait_for_function("document.querySelector('#load').hidden",polling=400);pg.evaluate('window.requestAnimationFrame=f=>{window.__tick=f;return 1};0');pg.evaluate(JS+';0');t=time.time();out=open(f'/home/claude/v11/data/sweep_{ql}_{part}{"b" if len(sys.argv)>5 else ""}.jsonl','w');n=0
    import random;S=[(-487.5+25*i,-487.5+25*j) for j in range(40) for i in range(40)];random.Random(5).shuffle(S);S=S[part::parts][::step];SKIP=int(sys.argv[5]) if len(sys.argv)>5 else 0;S=S[SKIP:]          # random order: a stopped run still covers the whole map
    if __import__('os').environ.get('SQUARES'):S=[tuple(q) for q in json.load(open(__import__('os').environ['SQUARES']))]      # only these squares
    for k,(x,z) in enumerate(S):
        r=pg.evaluate(f'sweep({x},{z},{(x*12.9898+z*78.233)%6.283})')
        for q in r or [dict(x=x,z=z,blocked=True)]:out.write(json.dumps(q)+'\n')
        out.flush()
        if k in(4,40):print(k,'squares',round(time.time()-t),'s',r,flush=True)
    print('done',len(S),round(time.time()-t),'s');b.close()
