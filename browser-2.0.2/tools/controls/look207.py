# pictures of the touch layout on several screens: look207.py SITE OUT
import functools,http.server,threading,os,sys
from playwright.sync_api import sync_playwright
ROOT,OUT=sys.argv[1],sys.argv[2];os.makedirs(OUT,exist_ok=True);ONLY=sys.argv[3].split(',') if len(sys.argv)>3 else None
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=ROOT));threading.Thread(target=s.serve_forever,daemon=True).start()
LAP="""()=>{const I=['#pad','#left i','#right i','#gas i','#brk i','#jump i','#hand i','#use','#more','#pause','#call','#view','#lights','#driveOpen','#timeOfDay','#miniDock','#speed','#hint','#fps'];const R=I.map(q=>{const e=document.querySelector(q),r=e.getBoundingClientRect();let v=!e.hidden&&r.width>0;for(let n=e;n&&n!==document.body;n=n.parentElement){const s=getComputedStyle(n);if(s.display=='none'||s.visibility=='hidden'||+s.opacity<.05)v=false}return[q,r,v]}).filter(a=>a[2]);const o=[];R.forEach((a,i)=>R.slice(i+1).forEach(b=>{const x=Math.min(a[1].right,b[1].right)-Math.max(a[1].left,b[1].left),y=Math.min(a[1].bottom,b[1].bottom)-Math.max(a[1].top,b[1].top);if(x>1&&y>1)o.push(a[0]+b[0]+' '+Math.round(x)+'x'+Math.round(y))}));R.forEach(a=>{if(a[1].left<0||a[1].top<0||a[1].right>innerWidth+.5||a[1].bottom>innerHeight+.5)o.push('outside '+a[0])});return[R.map(a=>a[0]).join(' '),o]}"""
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server'])
    for n,w,h in (('portrait',390,844),('landscape',844,390),('small',320,568),('smallwide',568,320),('tablet',820,1180),('tabletwide',1180,820)):
        if ONLY and n not in ONLY:continue
        c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=1.5 if w*h<500000 else 1,has_touch=True,is_mobile=True,user_agent='Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Mobile Safari/537.36');g=c.new_page();g.set_default_timeout(150000);err=[];g.on('pageerror',lambda e:err.append(str(e)[:300]))
        g.add_init_script("window.__shot=1;window.__n=0;window.requestAnimationFrame=f=>{window.__tick=f;return 1};try{localStorage.setItem('basdorf.q','1')}catch(e){}")
        g.goto(f'http://127.0.0.1:{s.server_port}/index.html');g.wait_for_function("document.querySelector('#load').hidden",polling=200);E=g.evaluate
        E("()=>{const f=G.frame.bind(G);window.__draw=1;G.frame=(...a)=>{if(window.__draw)f(...a)}}")
        def step(k,draw=True):E("async([k,d])=>{window.__draw=0;window.__n=Math.max(window.__n,performance.now());for(let i=0;i<k;i++){if(d&&i===k-1)window.__draw=1;const f=window.__tick;window.__n+=16.667;f(window.__n);if(i%30==29)await new Promise(r=>setTimeout(r,2))}window.__draw=1}",[k,draw])
        def shot(k):step(3);g.wait_for_timeout(260);g.screenshot(path=f'{OUT}/{n}-{k}.png')
        go=E("()=>{const r=document.querySelector('#go').getBoundingClientRect();return[r.left+r.width/2,r.top+r.height/2]}");g.touchscreen.tap(*go);step(10,False)
        E("async()=>{await G.parts.settle(104,40,130,()=>{});const q=game.p,c=game.c;Object.assign(c,{x:104.2,z:46,yaw:-.12,vx:0,vz:0,v:0});c.y=G.ground(c.x,c.z);q.x=c.x-Math.cos(c.yaw)*1.75;q.z=c.z+Math.sin(c.yaw)*1.75;q.y=G.ground(q.x,q.z);game.yaw=.5;game.pit=.14}");step(20,False);shot('near');print(n,'near',*E(LAP))
        E("()=>{const q=game.p;q.x=92;q.z=20;q.y=G.ground(q.x,q.z);game.yaw=.2}");step(420,False);shot('foot');print(n,'foot',*E(LAP))
        g.touchscreen.tap(*E("()=>{const r=document.querySelector('#more').getBoundingClientRect();return[r.left+r.width/2,r.top+r.height/2]}"));shot('footmore');print(n,'foot, menu open',*E(LAP))
        E("()=>{game.act('use')}");E("()=>{const q=game.p,c=game.c;q.x=c.x-2;q.z=c.z;q.y=G.ground(q.x,q.z)}");step(5,False);E("()=>{Controls.use();game.view=0;game.yaw=game.c.yaw;game.pit=.16}");step(420,False);shot('car');print(n,'car',*E(LAP));E("()=>{Controls.S.hand=1;game.c.v=0}");step(3,False);shot('hand');print(n,'with the parking brake',*E(LAP));E("()=>{Controls.S.hand=0}")
        g.touchscreen.tap(*E("()=>{const r=document.querySelector('#more').getBoundingClientRect();return[r.left+r.width/2,r.top+r.height/2]}"));shot('carmore');print(n,'car, menu open',*E(LAP));E("()=>{setPause(true);document.querySelector('#toCtl').click()}");g.wait_for_timeout(900);g.screenshot(path=f'{OUT}/{n}-menu.png');print('  errors',err);c.close()
    b.close()
