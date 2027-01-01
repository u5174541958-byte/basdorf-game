# walks and drives in the browser edition, positions every 15 steps: trace.py ../test/trace.txt, then run the test
import functools,http.server,threading,sys,json,math,random,os
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from paths import *
from playwright.sync_api import sync_playwright
ROOT=DIST
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=ROOT));threading.Thread(target=s.serve_forever,daemon=True).start()
random.seed(5);P=[(216.66,-337.83),(104,40),(-179,314),(-142,697),(725,14),(1344,1052),(60,420),(157,379),(599,239),(66,-113),(71,277),(107,104),(-105,792),(138,1482),(176,102),(51,125),(-5,-404),(22,122),(262,361),(540,440),(-334,17),(-271,246),(13,17),(497,-205),(-145,1225),(232,-318),(262,-386),(229,-300),(-98,1391),(905,-338)]
J=[]
for x,z in P:
    for k in range(4):J.append(('foot',x+random.uniform(-3,3),z+random.uniform(-3,3),random.uniform(-3.1,3.1),random.choice([0,0,.7,-.7]),1,k%2,360))
    for k in range(2):J.append(('car',x,z,random.uniform(-3.1,3.1),random.choice([0,.5,-1,1]),random.choice([1,1,-1]),0,420))
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=CHROME,args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server'])
    g=b.new_context(viewport={'width':320,'height':180}).new_page();g.set_default_timeout(1200000);g.on('pageerror',lambda e:print('ERR',str(e)[:300]))
    g.add_init_script("window.__shot=1;window.requestAnimationFrame=f=>{window.__tick=f;return 1};try{localStorage.setItem('basdorf.q','0')}catch(e){}")
    g.goto(f'http://127.0.0.1:{s.server_port}/index.html');g.wait_for_function("document.querySelector('#load').hidden",polling=500);o=open(sys.argv[1],'w')
    for j in J:
        r=g.evaluate("""async([k,x,z,a,mx,my,run,n])=>{await G.parts.settle(x,z,150,()=>{});const q=game;q.reset();q.mode=k==='car'?'car':'foot';Object.assign(q.p,{x,z,y:q.S.floor(x,z,99),yaw:a});Object.assign(q.c,{x:k==='car'?x:x+600,z,yaw:a,y:G.ground(x,z),vx:0,vz:0,r:0,st:0,v:0});q.yaw=a;q.stick=[mx,my];q.runT=!!run;q.way=[];q.tryT=0;const o=[];
         for(let i=0;i<n;i++){q.step(1/60);if(i%15===14){const e=k==='car'?q.c:q.p;o.push([e.x,e.y,e.z].map(v=>v.toFixed(4)).join(','))}}q.stick=[0,0];return o}""",list(j))
        o.write(','.join(str(v) for v in j)+';'+';'.join(r)+'\n')
    b.close()
