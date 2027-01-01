# thumbs on a phone: stick, run, look, pinch, arrow keys in the car, the folded menu, calling the car; touch207.py SITE OUT
import functools,http.server,json,threading,os,sys
from playwright.sync_api import sync_playwright
ROOT,OUT=sys.argv[1],sys.argv[2];os.makedirs(OUT,exist_ok=True);bad=[]
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
    def log_error(self,f,*a):bad.append(self.path)
s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=ROOT));threading.Thread(target=s.serve_forever,daemon=True).start()
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server'])
    for n,w,h in [q for q in(('portrait',390,844),('landscape',844,390),('small',320,568)) if len(sys.argv)<4 or q[0] in sys.argv[3]]:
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
        pad=box('#pad');R=pad[2]*.4;E("()=>{const f=[];for(let a=0;a<360;a+=15){const s=Math.sin(a/57.3),c=Math.cos(a/57.3);let d=0;while(d<40&&G.surf(game.p.x+s*d,game.p.z+c*d)===1&&game.S.free(game.p.x+s*d,game.p.z+c*d,.5,game.p.y+.3,game.p.y+1.7))d++;f.push([d,a])}f.sort((x,y)=>y[0]-x[0]);game.yaw=f[0][1]/57.3;return f[0]}")
        T('touchStart',{1:(pad[0],pad[1])});step(2);T('touchMove',{1:(pad[0],pad[1]-R*.5)});step(60);a=st();T('touchMove',{1:(pad[0],pad[1]-R)});step(60);b1=st();T('touchMove',{1:(pad[0],pad[1]-R*1.6)});step(60);c1=st()
        print('  walk half',round(a['sp'],2),'full',round(b1['sp'],2),'beyond the ring',round(c1['sp'],2),'m/s');shot('run')
        # second finger looks at the same time
        x=w*.75;y=h*.45;y0=c1['yaw'];T('touchStart',{1:(pad[0],pad[1]-R*1.6),2:(x,y)});step(1)
        for i in range(10):T('touchMove',{1:(pad[0],pad[1]-R*1.6),2:(x-(i+1)*8,y)});step(1)
        step(25);d=st();print('  look 80 px',round((d['yaw']-y0)*57.3,1),'deg, still running',round(d['sp'],2));T('touchEnd',{2:(x-80,y)});step(2);T('touchEnd',{});step(20);print('  released',round(st()['sp'],2),st()['st'])
        # walk sideways with one thumb: the camera follows
        y0=st()['yaw'];T('touchStart',{1:(pad[0],pad[1])});step(1);T('touchMove',{1:(pad[0]+R*.8,pad[1]-R*.6)});step(120);print('  one thumb to the right turns the camera by',round((st()['yaw']-y0)*57.3,1),'deg');T('touchEnd',{});step(5)
        # pinch
        z=st()['zoom'];T('touchStart',{1:(w*.55,h*.3)});T('touchStart',{1:(w*.55,h*.3),2:(w*.9,h*.3)});step(1)
        for i in range(8):T('touchMove',{1:(w*.55+i*4,h*.3),2:(w*.9-i*4,h*.3)});step(1)
        T('touchEnd',{});step(2);print('  pinch zoom',z,'->',round(st()['zoom'],2));E("()=>{Controls.S.zoom=1}")
        # jump
        j=box('#jump i');T('touchStart',{1:(j[0],j[1])});step(12);up=E("game.p.y-G.ground(game.p.x,game.p.z)");T('touchEnd',{});step(60);print('  jump height after .2 s',round(up,2))
        # the folded menu: open, call the car, closes
        vis=lambda q:E("q=>{for(let n=document.querySelector(q);n&&n!==document.body;n=n.parentElement){const s=getComputedStyle(n);if(n.hidden||s.display=='none'||s.visibility=='hidden')return false}return true}",q)
        def tap(q):u=box(q);T('touchStart',{1:(u[0],u[1])});T('touchEnd',{});step(4)
        E("()=>{const q=game.p,c=game.c;c.x=q.x+80;c.z=q.z+60}");step(10);print('  far from the car: use',vis('#use'),'menu',vis('#side'));tap('#more');print('  menu open: call',vis('#call'),'view',vis('#view'),'lights',vis('#lights'),'time',vis('#timeOfDay'));tap('#call');step(6);f=st();print('  called, distance',round(f['d'],1),f['hint'],'| menu closed',not vis('#side'))
        tap('#more');step(200);o1=vis('#side');step(220);print('  menu folds by itself: after 3.3 s',o1,'after 7 s',vis('#side'))
        E("()=>{const c=game.c,p=game.p,s=Math.sin(c.yaw),o=Math.cos(c.yaw);p.x=c.x-o*1.9;p.z=c.z+s*1.9;p.y=G.ground(p.x,p.z);game.yaw=c.yaw+.6}");step(20);print('  beside the car: use',vis('#use'),E("document.querySelector('#use').textContent"));shot('near');tap('#use');step(6);E("()=>{game.view=0}");step(6);print('  in the car',st()['m'],'|',st()['hint'],'| visible',E("()=>['#left','#right','#brk','#gas','#hand','#jump','#pad','#use'].filter(q=>{const s=getComputedStyle(document.querySelector(q));return s.display!='none'&&s.visibility!='hidden'}).join(' ')"));shot('car')
        tap('#more');print('  menu in the car: media',vis('#driveOpen'),'lights',vis('#lights'),'call',vis('#call'));l0=E("game.lights");tap('#lights');print('  lights',l0,'->',E("game.lights"));v0=E("game.view");tap('#view');print('  view',v0,'->',E("game.view"));E("()=>{game.view=0}");T('touchStart',{1:(w*.5,h*.45)});T('touchEnd',{});step(2);print('  a touch on the picture closes the menu',not vis('#side'))
        # free plain for the driving part
        E("()=>{const c=game.c;game.S.push=()=>null;game.inside=()=>true;c.vx=c.vz=c.v=0}");L,Rr,Ga,Br=[box(q+' i') for q in('#left','#right','#gas','#brk')]
        T('touchStart',{1:(Ga[0],Ga[1])});step(150);v=st();print('  gas 2.5 s',round(v['v']*3.6,1),'km/h, exit button',vis('#use'),'keys down',E("()=>[...document.querySelectorAll('.key.down')].map(e=>e.id).join(' ')"))
        T('touchStart',{1:(Ga[0],Ga[1]),2:(L[0],L[1])});step(30);q=st();print('  + left .5 s: wheel',round(q['steer']*57.3,1),'turned',round((q['cyaw']-v['cyaw'])*57.3,1),'deg',E("()=>[...document.querySelectorAll('.key.down')].map(e=>e.id).join(' ')"));shot('drive')
        T('touchMove',{1:(Ga[0],Ga[1]),2:(Rr[0],Rr[1])});step(30);q2=st();print('  thumb rolls to the right arrow: wheel',round(q2['steer']*57.3,1),E("()=>[...document.querySelectorAll('.key.down')].map(e=>e.id).join(' ')"))
        T('touchMove',{1:(Ga[0],Ga[1]),2:(Rr[0]+30,Rr[1]-120)});step(10);print('  thumb slips 120 px off the key: still',E("()=>[...document.querySelectorAll('.key.down')].map(e=>e.id).join(' ')"));T('touchEnd',{2:(Rr[0]+30,Rr[1]-120)});step(45);q=st();print('  released: wheel',round(q['steer']*57.3,2),'gas still',round(q['gas'],2),'down',E("()=>[...document.querySelectorAll('.key.down')].map(e=>e.id).join(' ')"),'steer',E('Controls.steer'),'stick',q['st'])
        # beside the drawn circle: the corner of the screen belongs to the key
        T('touchStart',{1:(Ga[0],Ga[1]),2:(4,h-5)});step(6);print('  touch in the very corner',E("()=>[...document.querySelectorAll('.key.down')].map(e=>e.id).join(' ')"));T('touchEnd',{2:(4,h-5)})
        T('touchMove',{1:(Br[0],Br[1])});step(20);q=st();print('  thumb rolls to the brake: gas',round(q['gas'],2),'brake',round(q['brk'],2),'speed',round(q['v']*3.6,1));step(110);print('  stands',round(st()['v']*3.6,1));step(100);print('  then backs up',round(st()['v']*3.6,1),'km/h:',E("document.querySelector('#speed').textContent"))
        T('touchEnd',{});step(60);T('touchStart',{2:(L[0],L[1])});step(20);E("()=>{game.c.vx=game.c.vz=game.c.v=0;Controls.use()}");step(5);print('  out of the car with a key held:',st()['m'],'stick',st()['st'],'down',E("document.querySelectorAll('.key.down').length"));T('touchEnd',{});step(3)
        print('  errors',err[:3],'http',bad[:3]);c.close()
    b.close()
