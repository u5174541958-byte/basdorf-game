# the car is called from the gates of plots all over the map: python3 call206.py SITE
import functools,http.server,json,threading,sys,random,pickle,collections
from playwright.sync_api import sync_playwright
ROOT=sys.argv[1]
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=ROOT));threading.Thread(target=s.serve_forever,daemon=True).start()
Z=pickle.load(open('/home/claude/yd/plan2b.pkl','rb'));P=[(round(float(z['g'][0][1]),1),round(float(z['g'][0][2]),1)) for z in Z if z['g']];random.Random(5).shuffle(P);P=[(113,125),(-262,20),(238,914)]+P[:45]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server']);g=b.new_page(viewport={'width':600,'height':400});g.set_default_timeout(200000);err=[];g.on('pageerror',lambda e:err.append(str(e)[:200]))
    g.add_init_script("window.__shot=1;try{localStorage.setItem('basdorf.q',0)}catch(e){};window.requestAnimationFrame=f=>{window.__tick=f;return 1}");g.goto(f'http://127.0.0.1:{s.server_port}/index.html');g.wait_for_function("document.querySelector('#load')&&document.querySelector('#load').hidden",polling=200);g.evaluate("()=>setPause(false)");c=collections.Counter();D=[]
    for x,z in P:
        r=g.evaluate("""async([x,z])=>{await G.parts.settle(x,z,130,()=>{});const p=game.p;p.x=x;p.z=z;p.y=G.ground(x,z);game.mode='foot';Object.assign(game.c,{x:x+400,z:z,vx:0,vz:0});document.dispatchEvent(new KeyboardEvent('keydown',{code:'KeyR',key:'r',bubbles:true}));window.dispatchEvent(new KeyboardEvent('keydown',{code:'KeyR',key:'r'}));for(let i=0;i<30;i++){await new Promise(r=>setTimeout(r,20));if(Math.hypot(game.c.x-x,game.c.z-z)<200)break}return[Math.hypot(game.c.x-x,game.c.z-z),game.c.x,game.c.z]}""",[x,z])
        ok=r[0]<120;c['ok' if ok else 'no']+=1;D.append(round(r[0]) if ok else None)
        if not ok:print('no car at',x,z)
    print(dict(c),'distances',sorted(d for d in D if d is not None));print('errors',err);b.close()
