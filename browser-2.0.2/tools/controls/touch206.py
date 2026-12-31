# thumbs on a phone: stick, run, look, pinch, car with pedals, calling the car; touch206.py SITE OUT
import functools,http.server,json,threading,os,sys
from playwright.sync_api import sync_playwright
ROOT,OUT=sys.argv[1],sys.argv[2];os.makedirs(OUT,exist_ok=True);bad=[]
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
    def log_error(self,f,*a):bad.append(self.path)
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=ROOT));threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server'])
    for n,w,h in (('portrait',390,844),('landscape',844,390),('small',320,568)):
        c=b.new_context(viewport={'width':w,'height':h},device_scale_factor=1.5,has_touch=True,is_mobile=True,user_agent='Mozilla/5.0 (Linux; Android 14; Pixel 8) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0 Mobile Safari/537.36');g=c.new_page();g.set_default_timeout(150000);err=[];g.on('pageerror',lambda e:err.append(str(e)[:300]))
        g.add_init_script("window.__shot=1;window.__n=0;window.requestAnimationFrame=f=>{window.__tick=f;return 1};try{localStorage.setItem('basdorf.q','0')}catch(e){}")
        g.goto(f'http://127.0.0.1:{s.server_port}/index.html');g.wait_for_function("document.querySelector('#load').hidden",polling=200);E=g.evaluate;cd=c.new_cdp_session(g)
        E("()=>{window.__fr=G.frame;window.__draw=1;const f=G.frame.bind(G);G.frame=(...a)=>{if(window.__draw)f(...a)}}")
        def step(k,ms=16.667,draw=False):E("async([k,ms,d])=>{window.__draw=0;window.__n=Math.max(window.__n,performance.now());for(let i=0;i<k;i++){if(d&&i===k-1)window.__draw=1;const f=window.__tick;window.__n+=ms;f(window.__n);if(i%30==29)await new Promise(r=>setTimeout(r,2))}window.__draw=1}",[k,ms,draw])
        def T(kind,pts):(cd.send('Input.dispatchTouchEvent',{'type':kind,'touchPoints':[{'x':x,'y':y,'id':i} for i,(x,y) in pts.items()]}),g.wait_for_timeout(35))
        def shot(k):step(2,16,True);g.screenshot(path=f'{OUT}/{n}-{k}.png')
        st=lambda:E("()=>({m:game.mode,x:game.p.x,z:game.p.z,sp:game.p.sp,yaw:game.yaw,pit:game.pit,v:game.c.v,st:game.stick,zoom:Controls.zoom,d:game.dist(),hint:document.querySelector('#hint').textContent,gas:Controls.gas,brk:Controls.brake,steer:game.c.st,cyaw:game.c.yaw,cls:document.body.className})")
        box=lambda q:E("q=>{const r=document.querySelector(q).getBoundingClientRect();return[r.left+r.width/2,r.top+r.height/2,r.width,r.height]}",q)
        g.screenshot(path=f'{OUT}/{n}-menu.png');go=box('#go');g.touchscreen.tap(go[0],go[1]);step(20);E("()=>{game.p.x=113;game.p.z=114;game.p.y=G.ground(113,114)}");step(20);r0=st();print(n,'started',r0['m'],r0['hint'],r0['cls']);shot('foot')
        # overlapping controls
        print('  overlaps',E("""()=>{const I=['#pad','#use','#jump','#run','#gas','#brk','#view','#lights','#driveOpen','#pause','#miniDock','#speed','#hint','#timeOfDay'];const R=I.map(q=>{const e=document.querySelector(q),r=e.getBoundingClientRect(),s=getComputedStyle(e);return[q,r,!e.hidden&&s.display!='none'&&s.visibility!='hidden'&&r.width>0]}).filter(a=>a[2]);const o=[];R.forEach((a,i)=>R.slice(i+1).forEach(b=>{const x=Math.min(a[1].right,b[1].right)-Math.max(a[1].left,b[1].left),y=Math.min(a[1].bottom,b[1].bottom)-Math.max(a[1].top,b[1].top);if(x>2&&y>2)o.push(a[0]+b[0]+' '+Math.round(x)+'x'+Math.round(y))}));R.forEach(a=>{if(a[1].left<0||a[1].top<0||a[1].right>innerWidth||a[1].bottom>innerHeight)o.push('outside '+a[0])});return o}"""))
        pad=box('#pad');R=pad[2]*.4;E("()=>{const f=[];for(let a=0;a<360;a+=15){const s=Math.sin(a/57.3),c=Math.cos(a/57.3);let d=0;while(d<40&&G.surf(game.p.x+s*d,game.p.z+c*d)===1&&game.S.free(game.p.x+s*d,game.p.z+c*d,.5,game.p.y+.3,game.p.y+1.7))d++;f.push([d,a])}f.sort((x,y)=>y[0]-x[0]);game.yaw=f[0][1]/57.3;return f[0]}")
        T('touchStart',{1:(pad[0],pad[1])});step(2);T('touchMove',{1:(pad[0],pad[1]-R*.5)});step(60);a=st();T('touchMove',{1:(pad[0],pad[1]-R)});step(60);b1=st();T('touchMove',{1:(pad[0],pad[1]-R*1.6)});step(60);c1=st()
        print('  walk half',round(a['sp'],2),'full',round(b1['sp'],2),'beyond the ring',round(c1['sp'],2),'m/s');shot('run')
        # second finger looks at the same time
        x=w*.75;y=h*.45;y0=c1['yaw'];T('touchStart',{1:(pad[0],pad[1]-R*1.6),2:(x,y)});step(1)
        for i in range(10):T('touchMove',{1:(pad[0],pad[1]-R*1.6),2:(x-(i+1)*8,y)});step(1)
        step(25);d=st();print('  look 80 px',round((d['yaw']-y0)*57.3,1),'deg, still running',round(d['sp'],2));T('touchEnd',{1:(pad[0],pad[1]-R*1.6)});step(2);T('touchEnd',{});step(20);print('  released',round(st()['sp'],2),st()['st'])
        # walk sideways with one thumb: the camera follows
        y0=st()['yaw'];T('touchStart',{1:(pad[0],pad[1])});step(1);T('touchMove',{1:(pad[0]+R*.8,pad[1]-R*.6)});step(120);print('  one thumb to the right turns the camera by',round((st()['yaw']-y0)*57.3,1),'deg');T('touchEnd',{});step(5)
        # pinch
        z=st()['zoom'];T('touchStart',{1:(w*.55,h*.3)});T('touchStart',{1:(w*.55,h*.3),2:(w*.9,h*.3)});step(1)
        for i in range(8):T('touchMove',{1:(w*.55+i*4,h*.3),2:(w*.9-i*4,h*.3)});step(1)
        T('touchEnd',{});step(2);print('  pinch zoom',z,'->',round(st()['zoom'],2));E("()=>{Controls.S.zoom=1}")
        # jump
        j=box('#jump');T('touchStart',{1:(j[0],j[1])});step(12);up=E("game.p.y-G.ground(game.p.x,game.p.z)");T('touchEnd',{});step(60);print('  jump height after .2 s',round(up,2))
        # call the car from far away, get in, drive, bend, brake
        E("()=>{const q=game.p,c=game.c;c.x=q.x+80;c.z=q.z+60}");step(10);u=box('#use');print('  button',E("document.querySelector('#use span').textContent"),E("getComputedStyle(document.querySelector('#use')).visibility"));T('touchStart',{1:(u[0],u[1])});T('touchEnd',{});step(8);f=st();print('  called, distance',round(f['d'],1),f['hint'])
        E("()=>{const c=game.c,p=game.p,s=Math.sin(c.yaw),o=Math.cos(c.yaw);p.x=c.x-o*1.9;p.z=c.z+s*1.9;p.y=G.ground(p.x,p.z);game.yaw=c.yaw+.6}");step(20);shot('near');u=box('#use');T('touchStart',{1:(u[0],u[1])});T('touchEnd',{});step(10);E("()=>{game.view=0}");step(6);print('  in the car',st()['m'],st()['hint'],'visible',E("['#gas','#brk','#jump','#run','#use','#lights','#view'].map(q=>q+':'+(getComputedStyle(document.querySelector(q)).display!='none'&&getComputedStyle(document.querySelector(q)).visibility=='visible'))"));shot('car')
        print('  overlaps',E("""()=>{const I=['#pad','#use','#jump','#run','#gas','#brk','#view','#lights','#driveOpen','#pause','#miniDock','#speed','#hint','#timeOfDay'];const R=I.map(q=>{const e=document.querySelector(q),r=e.getBoundingClientRect(),s=getComputedStyle(e);return[q,r,!e.hidden&&s.display!='none'&&s.visibility!='hidden'&&r.width>0]}).filter(a=>a[2]);const o=[];R.forEach((a,i)=>R.slice(i+1).forEach(b=>{const x=Math.min(a[1].right,b[1].right)-Math.max(a[1].left,b[1].left),y=Math.min(a[1].bottom,b[1].bottom)-Math.max(a[1].top,b[1].top);if(x>2&&y>2)o.push(a[0]+b[0]+' '+Math.round(x)+'x'+Math.round(y))}));R.forEach(a=>{if(a[1].left<0||a[1].top<0||a[1].right>innerWidth||a[1].bottom>innerHeight)o.push('outside '+a[0])});return o}"""))
        gs=box('#gas');br=box('#brk');T('touchStart',{1:(gs[0],gs[1])});step(90);v=st();T('touchStart',{1:(gs[0],gs[1]),2:(pad[0],pad[1])});step(1);T('touchMove',{1:(gs[0],gs[1]),2:(pad[0]+R*.5,pad[1]+20)});step(40);q=st();print('  gas 1.5 s',round(v['v']*3.6,1),'km/h, half steering',round(q['st'][0],2),'wheel',round(q['steer']*57.3,1),'deg, turned',round((q['cyaw']-v['cyaw'])*57.3,1),'deg, camera behind by',round((q['yaw']-q['cyaw'])*57.3,1))
        T('touchMove',{1:(br[0],br[1]),2:(pad[0],pad[1])});step(20);q=st();print('  thumb rolled to the brake: gas',round(q['gas'],2),'brake',round(q['brk'],2),'speed',round(q['v']*3.6,1));step(60);print('  stands / backs',round(st()['v']*3.6,1));step(100);print('  camera when backing up',round(abs((st()['yaw']-st()['cyaw'])*57.3)%360),'deg from the front');T('touchEnd',{});step(60);print('  errors',err[:3],'http',bad[:3]);c.close()
    b.close()
