# how the arrow keys steer: taps and holds at several speeds, on a free plain; feel207.py SITE
import functools,http.server,threading,sys
from playwright.sync_api import sync_playwright
ROOT=sys.argv[1]
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=ROOT));threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server'])
    c=b.new_context(viewport={'width':844,'height':390},has_touch=True,is_mobile=True,user_agent='Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Mobile Safari/537.36');g=c.new_page();g.set_default_timeout(150000);err=[];g.on('pageerror',lambda e:err.append(str(e)[:300]))
    g.add_init_script("window.__shot=1;window.requestAnimationFrame=f=>{window.__tick=f;return 1};try{localStorage.setItem('basdorf.q','0')}catch(e){}")
    g.goto(f'http://127.0.0.1:{s.server_port}/index.html');g.wait_for_function("document.querySelector('#load').hidden",polling=200);E=g.evaluate
    E("()=>{setPause(false);game.mode='car';game.S.push=()=>null;G.ground=()=>0;G.surf=()=>1;game.inside=()=>true;game.keepIn=()=>{};if(typeof Roads!=='undefined')Roads.lift=()=>0;Controls.frame(game,.016)}")
    RUN="""([kmh,hold,gas,key])=>{const c=game.c,dt=1/60,ev=(q,t,id)=>document.querySelector(q).dispatchEvent(new PointerEvent(t,{pointerId:id,bubbles:true,cancelable:true,clientX:(r=>r.left+r.width/2)(document.querySelector(q+' i').getBoundingClientRect()),clientY:380}));Object.assign(c,{x:0,z:0,y:0,yaw:0,vx:0,vz:kmh/3.6,v:kmh/3.6,r:0,st:0,pit:0,rol:0});
     for(let i=0;i<40;i++)Controls.frame(game,dt);if(gas)ev('#gas','pointerdown',7);ev(key,'pointerdown',8);let t=0,mxs=0,mxr=0,up=false,back=null,ay=0;const y0=c.yaw;
     for(let i=0;i<150;i++){if(!up&&t>=hold-1e-6){ev(key,'pointerup',8);up=true}Controls.frame(game,dt);game.drive(dt);t+=dt;mxs=Math.max(mxs,Math.abs(c.st));ay=Math.max(ay,Math.abs(c.r*c.v));if(up&&back===null&&Math.abs(c.r)<.02)back=t-hold}
     if(gas)ev('#gas','pointerup',7);return{turn:+((c.yaw-y0)*57.3).toFixed(1),side:+c.x.toFixed(1),wheel:+(mxs*57.3).toFixed(1),g:+(ay/9.81).toFixed(2),straightAfter:back&&+back.toFixed(2),kmh:+(c.v*3.6).toFixed(0),gasLeft:Controls.gas}}"""
    for v in(15,30,50,80,110):
        print(v,'km/h',' | '.join(f"{int(h*1000)} ms: "+str(E(RUN,[v,h,True,'#right'])).replace("'",'') for h in(.07,.15,.3,.8)))
    print('left',E(RUN,[50,.3,True,'#left']));print('errors',err);b.close()
