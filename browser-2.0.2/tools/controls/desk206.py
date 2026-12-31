# mouse, keyboard, wheel, pointer lock, gamepad, steering at speed; desk206.py SITE OUT
import functools,http.server,json,threading,os,sys
from playwright.sync_api import sync_playwright
ROOT,OUT=sys.argv[1],sys.argv[2];os.makedirs(OUT,exist_ok=True)
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=ROOT));threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server'])
    g=b.new_page(viewport={'width':1280,'height':720});g.set_default_timeout(150000);err=[];g.on('pageerror',lambda e:err.append(str(e)[:300]))
    g.add_init_script("window.__shot=1;window.__n=0;window.requestAnimationFrame=f=>{(window.__ticks||(window.__ticks=[])).push(f);return 1};try{localStorage.setItem('basdorf.q','0')}catch(e){};window.__pad=null;Object.defineProperty(navigator,'getGamepads',{value:()=>window.__pad?[window.__pad]:[]})")
    g.goto(f'http://127.0.0.1:{s.server_port}/index.html');g.wait_for_function("document.querySelector('#load').hidden",polling=200);E=g.evaluate
    E("()=>{const f=G.frame.bind(G);window.__draw=1;G.frame=(...a)=>{if(window.__draw)f(...a)}}")
    def step(k,ms=16.667):E("async([k,ms])=>{window.__draw=0;window.__n=Math.max(window.__n,performance.now());for(let i=0;i<k;i++){const L=window.__ticks;window.__ticks=[];window.__n+=ms;for(const f of L)f(window.__n);if(i%30==29)await new Promise(r=>setTimeout(r,1))}window.__draw=1}",[k,ms])
    st=lambda:E("()=>({m:game.mode,run,x:game.p.x,z:game.p.z,sp:game.p.sp,yaw:game.yaw*57.3,pit:game.pit*57.3,v:game.c.v*3.6,r:game.c.r,st:game.c.st*57.3,cyaw:game.c.yaw*57.3,zoom:Controls.zoom,view:game.view,lock:!!document.pointerLockElement,hint:document.querySelector('#hint').textContent,lights:game.lights,menu:!document.querySelector('#menu').hidden,big:bigOpen})")
    g.screenshot(path=OUT+'/menu.png');E("()=>document.querySelector('#menu>div').parentElement.scrollTo(0,1e5)");g.screenshot(path=OUT+'/menu2.png')
    g.click('#go');step(10);print('start',{k:st()[k] for k in('m','run','hint')})
    y=st()['yaw'];g.mouse.move(700,300);g.mouse.down();g.wait_for_timeout(60);q=st();print('pointer lock after a click:',q['lock']);
    for i in range(10):g.mouse.move(700+(i+1)*10,300+(i+1)*2)
    g.wait_for_timeout(30);step(20);q=st();print('mouse 100 px right:',round(q['yaw']-y,1),'deg');g.mouse.up();y=q['yaw']
    for i in range(10):g.mouse.move(800+(i+1)*10,320)
    g.wait_for_timeout(30);step(20);q=st();print('100 px without a button:',round(q['yaw']-y,1),'deg, hint',q['hint'])
    g.mouse.wheel(0,400);g.wait_for_timeout(30);step(2);a=st()['zoom'];g.mouse.wheel(0,-900);g.wait_for_timeout(30);step(2);print('wheel',round(a,2),round(st()['zoom'],2));E("()=>{Controls.S.zoom=1}")
    if q['lock']:
        E("()=>document.exitPointerLock()");g.wait_for_timeout(60);step(2);q=st();print('lock lost -> menu',q['menu']);g.click('#go');step(4)
    y=st()['yaw'];g.keyboard.down('KeyE');step(30);g.keyboard.up('KeyE');print('E for .5 s',round(st()['yaw']-y,1),'deg')
    g.keyboard.down('KeyW');step(60);a=st();g.keyboard.down('ShiftLeft');step(60);c=st();g.keyboard.up('ShiftLeft');g.keyboard.up('KeyW');step(30);print('W',round(a['sp'],2),'with Shift',round(c['sp'],2),'stop',round(st()['sp'],2))
    # jump asked for a little before landing
    E("()=>game.act('jump')");step(40);h=E("game.p.y-G.ground(game.p.x,game.p.z)");n=0
    while E("!game.p.gr") and n<60:
        if E("game.p.vy<-3.9&&game.p.y-G.ground(game.p.x,game.p.z)<.42"):E("()=>game.act('jump')");step(10);print('early jump counted:',E("game.p.vy>0||game.p.y-G.ground(game.p.x,game.p.z)>.3"));break
        step(1);n+=1
    step(80)
    g.keyboard.press('KeyM');step(2);print('map open',st()['big']);g.keyboard.press('KeyM');step(2)
    E("()=>{game.p.x=113;game.p.z=125;game.p.y=G.ground(113,125)}");g.keyboard.press('KeyR');g.wait_for_timeout(300);step(4);print('R:',st()['hint'])
    E("()=>{const c=game.c,p=game.p,s=Math.sin(c.yaw),o=Math.cos(c.yaw);p.x=c.x-o*1.9;p.z=c.z+s*1.9;p.y=G.ground(p.x,p.z)}");step(4);print('near',st()['hint']);g.keyboard.press('KeyF');step(4);E("()=>{game.view=0}")
    # steering: full lock at several speeds on an endless plane
    r=E("""()=>{const o=[];const S0=game.S.push,I=game.inside,gr=G.ground,sf=G.surf,li=Roads.lift;game.S.push=()=>null;game.inside=()=>true;G.ground=()=>10;G.surf=()=>1;Roads.lift=()=>0;const keep={...game.c};
      for(const v of[15,30,50,80,110]){Object.assign(game.c,{yaw:0,vx:0,vz:v/3.6,v:v/3.6,r:0,st:0});let t=0,full=0,y=0;const c=game.c;const x0=c.x;for(let i=0;i<150;i++){const th=c.v<v/3.6?.8:0;game.carStep(1/60,th,0,1,0);t+=1/60;if(!full&&c.st>=Math.min(33/57.3,Math.atan(9.03*CAR.L*1.12/(c.v*c.v)))*.98)full=t}
       const rad_=Math.abs(c.v/c.r);const a=c.r*c.v;Object.assign(game.c,{yaw:0,vx:0,vz:v/3.6,v:v/3.6,r:0,st:0});for(let i=0;i<150;i++)game.carStep(1/60,c.v<v/3.6?.8:0,0,.4,0);o.push([v,'full lock after',+full.toFixed(2),'s radius',+rad_.toFixed(1),'m side',+(a/9.81).toFixed(2),'g; 40 % stick: radius',+(c.v/c.r).toFixed(1),'speed kept',+(c.v*3.6).toFixed(0)].join(' '))}
      game.S.push=S0;delete game.S.push;delete game.inside;G.ground=gr;delete G.ground;delete G.surf;Roads.lift=li;Object.assign(game.c,keep);return o}""");print(*r,sep='\n')
    # gamepad
    btn="Array.from({length:17},()=>({value:0,pressed:false}))"
    E("()=>{window.__pad={connected:true,mapping:'standard',axes:[0,0,0,0],buttons:%s}}"%btn);step(2);E("()=>{window.__pad.buttons[7]={value:1,pressed:true}}");step(60);a=st();E("()=>{window.__pad.axes=[.6,0,0,0]}");step(30);c=st();E("()=>{window.__pad.buttons[7]={value:0,pressed:false};window.__pad.buttons[6]={value:1,pressed:true};window.__pad.axes=[0,0,0,0]}");step(40);d=st();print('pad: trigger 1 s',round(a['v'],1),'km/h, stick .6 wheel',round(c['st'],1),'brake',round(d['v'],1))
    E("()=>{window.__pad.buttons[6]={value:0,pressed:false};window.__pad.axes=[0,0,.8,0]}");y=st()['yaw'];step(30);print('pad: right stick .5 s',round(st()['yaw']-y,1),'deg');E("()=>{window.__pad.axes=[0,0,0,0]}");step(60)
    E("()=>{window.__pad.buttons[3]={value:1,pressed:true}}");step(2);print('pad: Y view',st()['view']);E("()=>{window.__pad.buttons[3]={value:0,pressed:false};window.__pad.buttons[9]={value:1,pressed:true}}");step(2);print('pad: start -> menu',st()['menu']);E("()=>{window.__pad.buttons[9]={value:0,pressed:false}}");step(2);E("()=>{window.__pad.buttons[0]={value:1,pressed:true}}");step(2);print('pad: A in the menu -> plays',st()['run'])
    g.screenshot(path=OUT+'/car.png');print('errors',err[:4]);b.close()
