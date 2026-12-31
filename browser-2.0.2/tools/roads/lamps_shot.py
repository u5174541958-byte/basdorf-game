# the car with its lamps on in front of signs at night
import functools,http.server,json,threading,sys,os,math
sys.path.insert(0,'/home/claude/rd')
from base import L1,DW,yaw
from playwright.sync_api import sync_playwright
ROOT,OUT=sys.argv[1],sys.argv[2];os.makedirs(OUT,exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=ROOT));threading.Thread(target=s.serve_forever,daemon=True).start()
P=[('zebra',L1,592,1.6,1),('bake',L1,1088,1.6,1),('kreuz',L1,770,1.2,1),('nord',L1,1515,1.6,1),('zone',DW,488,1.5,1)]
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server'])
    g=b.new_page(viewport={'width':1180,'height':680});g.set_default_timeout(280000)
    g.add_init_script("window.__shot=1;try{localStorage.setItem('basdorf.q',2);localStorage.setItem('basdorf-tod','%s')}catch(e){};window.requestAnimationFrame=f=>{window.__tick=f;return 1}"%os.environ.get('TOD','2'))
    g.goto(f'http://127.0.0.1:{s.server_port}/index.html');g.wait_for_function("document.querySelector('#load').hidden",polling=200);E=g.evaluate;E("()=>setPause(false)");g.add_style_tag(content='.hud,#menu{display:none!important}')
    for n,F,t,o,d in P:
        q=F.at(t,o);y=math.radians(yaw(F.dir(t)*d))
        E("""async([x,z,y])=>{await G.parts.settle(x,z,200,()=>{});for(let i=0;i<400;i++){G.parts.stream(x,z,60);if(!(G.parts.busy+G.parts.jobs.length+G.parts.get.length))break;await new Promise(r=>setTimeout(r,15))}game.mode='car';const c=game.c;Object.assign(c,{x,z,yaw:y,vx:0,vz:0,v:0,y:G.ground(x,z)});game.lights=true;game.view=0;game.yaw=y;game.pit=.12;game.cp=null;await Yards.fill(G,x+Math.sin(y)*15,z+Math.cos(y)*15);await Roads.fill(G,x+Math.sin(y)*15,z+Math.cos(y)*15);for(let i=0;i<5;i++){game.step(1/60);game.pose();G.resize(1);Roads.step(G,.016,game);G.frame(game.camera(.05),.016)}}""",[float(q[0]),float(q[1]),y]);g.screenshot(path=f'{OUT}/{n}.png');print(n,flush=True)
    b.close()
