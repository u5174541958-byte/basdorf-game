"""Browser smoke/integration tests; real headless Chromium WebGL2 and map UI."""
import functools, http.server, json, math, os, threading, time, subprocess, sys, tempfile
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
    def log_error(self,fmt,*args):print("HTTP",self.path,fmt%args,flush=True)
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT/'browser')));threading.Thread(target=srv.serve_forever,daemon=True).start()
OUT=Path(os.environ.get('QA_OUT','/tmp/basdorf-qa'));OUT.mkdir(parents=True,exist_ok=True)
checks=[]
def check(name,condition,detail=None):
    checks.append((name,bool(condition),detail));print('PASS' if condition else 'FAIL',name,detail or '',flush=True)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROME','/usr/bin/chromium'),args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server'])
    page=browser.new_page(viewport={'width':1366,'height':768},device_scale_factor=1);page.set_default_timeout(120000)
    errors=[];page.on('pageerror',lambda e:errors.append(str(e))); page.on('console',lambda msg:errors.append(msg.text+' '+msg.location.get('url','')) if msg.type=='error' else None);page.on('response',lambda r:errors.append(f'HTTP {r.status} {r.url}') if r.status>=400 else None)
    page.add_init_script("window.__shot=1;try{localStorage.setItem('basdorf.q',0)}catch(e){};window.requestAnimationFrame=f=>{window.__tick=f;return 1}")
    t=time.monotonic();page.goto(f'http://127.0.0.1:{srv.server_port}/index.html');page.wait_for_function("document.querySelector('#load').hidden",polling=200);print('loaded',round(time.monotonic()-t,1),flush=True)
    E=page.evaluate
    check('single unified navigation atlas loaded',E('maps.pics.length===1 && maps.pics[0][2].width===4096 && maps.pics[0][2].height===4096'))
    check('world manifest 256 parts, one open world',E('G.J.zone.length===4 && Object.keys(G.J.chunks).length===256 && game.inside(0,502.5,-2)'))
    if os.environ.get("EAST_ONLY")=="1":
        sys.path.insert(0,str(ROOT/'Eastern'))
        from views import views
        views(page,E,OUT,check,errors)
        (OUT/"east-results.json").write_text(json.dumps(checks,indent=2))
        page.close();browser.close();sys.exit(0 if all(c[1] for c in checks) else 1)
    if os.environ.get("LANDMARKS_ONLY")=="1":
        assert E("!!G.J.landmarkPark")
        page.locator("#go").click()
        for name,x,z,dx,dz,dy in [('netto',-160.6,646,27,42,19),('skatepark',-125,751,30,30,18),('crossing-north',-117.223,806.609,20,-28,10),('crossing-south',-200,481,26,-32,12)]:
            E("""async ([x,z,dx,dz,dy])=>{await G.parts.settle(x,z,125,()=>{});let y=G.ground(x,z),eye=[x+dx,y+dy,z+dz],d=[x-eye[0],y+1-eye[1],z-eye[2]],l=Math.hypot(...d);G.setActors([]);G.resize(.85);G.frame({p:eye,f:d.map(v=>v/l),fov:rad(58),focus:[x,y,z]},.016)}""",[x,z,dx,dz,dy])
            page.screenshot(path=str(OUT/f'landmark-{name}.png'))
            check('landmark render '+name,E('G.gl.getError()===0&&!G.parts.err'))
        for crossing in [q for q in json.loads((ROOT/'Northern/QA/landmarks.json').read_text()) if 'posts' in q]:
            for x,z in crossing['posts']:
                E('async ([x,z])=>{await G.parts.settle(x,z,100,()=>{})}',[x,z])
                result=E('([x,z])=>[G.surf(x,z),G.solid(x,z)]',[x,z])
                check('barrier clear of road '+crossing['id'],result[0]!=1 and result[1],result)
    if os.environ.get("LANDMARKS_ONLY")=="1":
        check("no JS/WebGL console errors",not errors,errors[:5]);page.close();browser.close();(OUT/"landmark-results.json").write_text(json.dumps(checks,indent=2));sys.exit(0 if all(c[1] for c in checks) else 1)
    page.locator('#go').click();E('maps.drawMini(true)');page.screenshot(path=str(OUT/'mini-desktop.png'))
    check('minimap visible and square',E("(()=>{let r=document.querySelector('#mini').getBoundingClientRect();return r.width>=124&&Math.abs(r.width-r.height)<2})()"))
    page.locator('#miniDock').click();check('button opens map and pauses',E('bigOpen&&!run'));page.screenshot(path=str(OUT/'full-map.png'))
    check('full map fits world',E("(()=>{let v=maps.view();let a=maps.project(v,-500,-500),b=maps.project(v,1500,1500);return a[0]>=0&&a[1]<=v.h&&b[0]<=v.w&&b[1]>=0})()"))
    pos=E("(()=>{let v=maps.view(),r=maps.big.getBoundingClientRect(),[x,y]=maps.project(v,-155,950);return [r.left+x,r.top+y]})()")
    page.mouse.click(*pos);check('map click sets north waypoint',E('Math.hypot(navWaypoint[0]+155,navWaypoint[1]-950)<3'),E('navWaypoint'))
    page.locator('#mapPlus').click();check('zoom button',E('maps.zm>1'));old=E('maps.vc.slice()');bb=page.locator('#big').bounding_box();page.mouse.move(bb['x']+bb['width']/2,bb['y']+bb['height']/2);page.mouse.down();page.mouse.move(bb['x']+bb['width']/2+80,bb['y']+bb['height']/2+26,steps=6);page.mouse.up();check('drag pans without changing waypoint',E('Math.hypot(navWaypoint[0]+155,navWaypoint[1]-950)<3') and E('maps.vc')!=old)
    page.locator('#mapCenter').click();check('locate player',E('Math.hypot(maps.vc[0]-game.p.x,maps.vc[1]-game.p.z)<.01'))
    page.locator('#mapFit').click();check('fit restores overview',E('maps.zm===1&&maps.vc===null'));page.locator('#mapClear').click();check('clear waypoint',E('navWaypoint===null'))
    page.keyboard.press('Escape');check('Escape resumes game',E('run&&!bigOpen'));page.keyboard.press('m');check('M opens map',E('bigOpen'));page.locator('#mapClose').click()
    page.keyboard.press('F2');check('F2 developer mode',E('DEV.on'));E('DEV.p=[-155,20,950];maps.drawMini(true)');check('developer map follows camera',E('maps.player().z===950&&maps.player().fly'));page.keyboard.press('F2');check('F2 exits',E('!DEV.on'))
    E('game.mode="foot";game.c.x=game.p.x+.8;game.c.z=game.p.z+.8;game.act("use");maps.drawMini(true)');check('enter car',E('game.mode==="car"'));check('car minimap follows vehicle',E('maps.player().car&&maps.player().x===game.c.x'))
    # Position inside northern region, load actual geometry and render once.
    E('async()=>{await G.parts.settle(-155,950,125,()=>{});game.mode="foot";Object.assign(game.p,{x:-155,z:950,y:G.ground(-155,950)+.03,yaw:0,vx:0,vy:0,vz:0});game.cp=null;still();maps.drawMini(true)}')
    check('north map and renderer',E('maps.player().z===950&&G.parts.ready(-155,950,14)&&G.gl.getError()===0'));page.screenshot(path=str(OUT/'north-mini.png'))
    # Test full map responsive on tablet/mobile without expensive reload.
    page.set_viewport_size({'width':768,'height':1024});page.keyboard.press('m');E('maps.drawBig()');check('tablet layout inside viewport',E("(()=>{let r=$('#big').getBoundingClientRect();return r.width>0&&r.height>0&&r.bottom<=innerHeight&&r.right<=innerWidth})()"));page.screenshot(path=str(OUT/'tablet-map.png'))
    page.set_viewport_size({'width':390,'height':844});E('maps.drawBig()');check('phone layout inside viewport',E("(()=>{let r=$('#big').getBoundingClientRect();return r.width>0&&r.height>0&&r.bottom<=innerHeight&&r.right<=innerWidth})()"));page.screenshot(path=str(OUT/'phone-map.png'))
    # Re-run the ten road/path seam approaches in both directions. The original source cache is not needed.
    E('toggleMap()'); E("""window.sim=(sec,keys=[])=>{game.keys.clear();keys.forEach(k=>game.keys.add(k));game.stick=[0,0];game.hand=false;for(let i=0,n=Math.round(sec*60);i<n;i++){game.time=(game.time||0)+1/60;game.step(1/60);game.cam=game.camera(1/60)}game.keys.clear()};window.put=(x,z,yaw)=>{const p=game.p;game.way=[];game.mode='foot';p.x=x;p.z=z;p.y=game.S.floor(x,z,G.ground(x,z)+.4);p.vx=p.vy=p.vz=0;p.gr=true;game.yaw=yaw};0""")
    # Cross the overlap of the two published limits along Prenzlauer Straße.
    E('async()=>{await G.parts.settle(-12,502.5,125,()=>{})}')
    for sign in (1,-1):
        angle=math.atan2(-.34,1)+(0 if sign==1 else math.pi)
        r=E("""([a,sg])=>{let x=-12-4*Math.sin(a),z=502.5-4*Math.cos(a);put(x,z,a);game.mode='car';Object.assign(game.c,{x,z,yaw:a,vx:0,vz:0,r:0,v:0,y:G.ground(x,z)});sim(.1);sim(2.4,['KeyW']);return [game.c.z,G.parts.ready(game.c.x,game.c.z,20),G.gl.getError()]}""",[angle,sign])
        check('continuous drive across playable-area overlap '+str(sign),(r[0]-502.5)*sign>3 and r[1] and r[2]==0,r)
    crossings=[]
    for o in json.loads((ROOT/'Northern/QA/objects.json').read_text()):
        if o.get('kind') not in ('secondary','residential','service','track','footway','path','cycleway') or 'path' not in o:continue
        pts=o['path'];pts=pts[::-1] if abs(pts[-1][1]-614.4)<.01 else pts
        if abs(pts[0][1]-614.4)>.01:continue
        x,z=pts[0];remaining=7.;u,v=x,z
        for a,b in zip(pts,pts[1:]):
            d=math.dist(a,b)
            if d==0:continue
            f=min(1.,remaining/d);u,v=a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f;remaining-=d
            if remaining<=0:break
        yaw=math.atan2(u-x,v-z)
        E('async ([x,z])=>{await G.parts.settle(x,z,125,()=>{})}',[x,z])
        for car in ([False,True] if o['kind'] in ('secondary','residential') else [False]):
            for sign in (1,-1):
                ang=yaw+(0 if sign==1 else math.pi)
                r=E("""([x,z,a,car])=>{x-=3*Math.sin(a);z-=3*Math.cos(a);put(x,z,a);if(car){game.mode='car';Object.assign(game.c,{x,z,yaw:a,vx:0,vz:0,r:0,v:0,y:G.ground(x,z)})}sim(.1);sim(car?2:4,['KeyW']);const q=car?game.c:game.p;return [q.z,G.parts.ready(q.x,q.z,20),G.gl.getError()]}""",[x,z,ang,car])
                passed=(r[0]-z)*sign>0 and r[1] and r[2]==0; crossings.append(passed);print('CROSS',o['id'],o['kind'],car,sign,round(r[0],3),passed,flush=True)
    check('28 seam crossings on roads and paths',len(crossings)==28 and all(crossings),f'{sum(crossings)}/{len(crossings)}')
    if E("!!G.J.pathLinks"):
        samples=[];clear=[];surf=[]
        for link in E("G.J.pathLinks"):
            pts=link['points'];total=0;bad=0;blocked=0
            for a,b in zip(pts,pts[1:]):
                d=math.dist(a,b);n=max(2,math.ceil(d/2))
                coords=[[a[0]+(b[0]-a[0])*i/n,a[1]+(b[1]-a[1])*i/n] for i in range(n)]
                E('async ([x,z])=>{await G.parts.settle(x,z,125,()=>{})}',coords[len(coords)//2])
                r=E("(pts)=>pts.map(([x,z])=>[G.surf(x,z),G.solid(x,z)])",coords)
                total+=len(r);bad+=sum(k not in (1,2,3,4) for k,_ in r);blocked+=sum(b for _,b in r)
            samples.append([link['id'],total,bad,blocked])
        # Every link must have continuous walkable material and clear centerline.
        check('provisional path links coverage',all(x[2]<=max(1,x[1]*.03) for x in samples),samples)
        check('provisional links centerline free',all(x[3]==0 for x in samples),samples)
        check('detail texture available',E("G.gl.getError()===0 && G.J.detailAtlas==='east-detail.webp'"))
        # Render representative building, forest and field positions; actual WebGL pixels, not a mock.
        page.set_viewport_size({'width':1366,'height':768})
        for label,x,z,yaw,pitch in [('houses',-56.79,1414.37,2.686,.08),('forest',56.8,618,-.94,.04),('field',-410,1300,0,.10),('seam',-49,611,-.33,.08)]:
            E("""async ([x,z,yaw,pitch])=>{await G.parts.settle(x,z,125,()=>{});game.mode='foot';Object.assign(game.p,{x,z,y:G.ground(x,z)+.03,yaw,vx:0,vy:0,vz:0});game.yaw=yaw;game.pit=pitch;game.cp=null;still();maps.drawMini(true)}""",[x,z,yaw,pitch])
            page.screenshot(path=str(OUT/f'detail-{label}.png'));check('render '+label,E('G.gl.getError()===0'))

    if E("!!G.J.environment"):
        env=E("""()=>{const m=G.models;return Object.values(G.J.environment).flat().map(r=>[m[r[0]].name,...r.slice(1)])}""")
        check('environment models and positions loaded',len(env)>8000 and all(r[0].startswith('env_') for r in env),len(env))
        # Verify the runtime stream, ground alignment and solid prop collision against actual physics.
        examples={}
        for name in ['env_garden_set','env_mailbox','env_reflector','env_fencecap','env_fern','env_manhole']:
            rows=[r for r in env if r[0]==name and 620<r[3]<1490]
            if not rows:rows=[r for r in env if r[0]==name]
            assert rows,name
            examples[name]=rows[len(rows)//2]
        for name,r in examples.items():
            x,y,z,yaw=r[1:5]
            E('async ([x,z])=>{await G.parts.settle(x,z,125,()=>{})}',[x,z])
            result=E("""([x,y,z,kind])=>{const h=G.ground(x,z),k=G.surf(x,z);const p=G.parts.list.find(p=>p.k===Math.floor(x/153.6)+','+Math.floor(z/153.6));return [h,k,!!p?.n?.L?.some(c=>c.l.some(a=>a[0].name===kind)),G.solid(x,z)]}""",[x,y,z,name])
            check('environment part loaded '+name,result[2],result)
            if name in ('env_garden_set','env_mailbox','env_reflector','env_fern','env_manhole'):
                check('ground alignment '+name,abs(result[0]-y)<.28,[y,result[0]])
            if name in ('env_garden_set','env_mailbox','env_reflector'):
                check('solid environment prop collision '+name,result[3] and result[1] not in (1,2,3,4),result)
            # Render close inspection from several metres away without placing the player inside an object.
            E("""([x,y,z,a,name])=>{const h=G.ground(x,z),dist=name==='env_garden_set'?5:name==='env_fencecap'?3:name==='env_reflector'?4:2.4;const target=[x,name==='env_fencecap'?y:y+.36,z];const e=[x+Math.sin(a+.8)*dist,Math.max(h+1.35,target[1]+.65),z+Math.cos(a+.8)*dist];const d=target.map((v,i)=>v-e[i]),l=Math.hypot(...d);G.setActors([]);G.resize(1);G.frame({p:e,f:d.map(v=>v/l),fov:rad(58),focus:target},.016)}""",[x,y,z,yaw,name])
            page.screenshot(path=str(OUT/f'environment-{name}.png'));check('environment render '+name,E('G.gl.getError()===0'))
        deck=next(r for r in env if r[0]=='env_deck')
        check('grass excluded from deck footprint',E('([x,z])=>G.deckCover(x,z)',[deck[1],deck[3]]))
        # Exercise shadow and detailed grass shaders, at the same desktop resolution.
        E("""async()=>{await quality(1);return G.level}""")
        check('medium graphics initializes',E('G.level===1&&!busy&&G.gl.getError()===0'))
        r=examples['env_garden_set'];x,y,z,yaw=r[1:5]
        E("""async ([x,y,z,a])=>{await G.parts.settle(x,z,125,()=>{});G.setActors([]);G.resize(.85);const e=[x+Math.sin(a+.8)*5,y+1.6,z+Math.cos(a+.8)*5],d=[x-e[0],y+.4-e[1],z-e[2]],l=Math.hypot(...d);G.frame({p:e,f:d.map(v=>v/l),fov:rad(58),focus:[x,y,z]},.016)}""",[x,y,z,yaw])
        page.screenshot(path=str(OUT/'environment-medium.png'));check('medium graphics render with shadows',E('G.gl.getError()===0'))
    if E("!!G.J.roof01"):
        from PIL import Image,ImageDraw
        import base64,io
        sheet=Image.new("RGB",(960,900))
        for idx,(code,u,v,x,z,h) in enumerate(json.loads((ROOT/'Northern/QA/group01.json').read_text())['cameras']):
            E("""async ([u,v,x,z,h])=>{await G.parts.settle(x,z,140,()=>{});let y=G.ground(x,z),eye=[u,G.ground(u,v)+4.6,v],d=[x-u,y+h*.42-eye[1],z-v],l=Math.hypot(...d);G.setActors([]);G.resize(.85);G.frame({p:eye,f:d.map(t=>t/l),fov:rad(55),focus:[x,y,z]},.016)}""",[u,v,x,z,h])
            path=OUT/(code+'.png');page.screenshot(path=str(path));im=Image.open(path).convert('RGB');im.thumbnail((480,180));sheet.paste(im,(idx%2*480,idx//2*180))
            check(code,E('G.gl.getError()===0 && !G.parts.err'))
        b=io.BytesIO();sheet.save(b,'JPEG',quality=65);print('BUILDINGS01 '+base64.b64encode(b.getvalue()).decode(),flush=True)
        check('sampler budget',E("Object.values(G.P).every(p=>{let gl=G.gl,n=0;for(let i=0;i<gl.getProgramParameter(p,gl.ACTIVE_UNIFORMS);i++){let u=gl.getActiveUniform(p,i);if([gl.SAMPLER_2D,gl.SAMPLER_2D_ARRAY,gl.SAMPLER_CUBE,gl.SAMPLER_2D_ARRAY_SHADOW].includes(u.type))n+=u.size}return n<=16})"))
    if E("!!G.J.surveyBuildings"):
        for b in json.loads((ROOT/'Northern/QA/survey_buildings.json').read_text()):
            x,z=b['x'],b['z']
            E("""async ([x,z])=>{await G.parts.settle(x,z,120,()=>{});let y=G.ground(x,z),eye=[x+16,y+6,z+12],d=[x-eye[0],y+2-eye[1],z-eye[2]],l=Math.hypot(...d);G.setActors([]);G.resize(.85);G.frame({p:eye,f:d.map(v=>v/l),fov:rad(55),focus:[x,y,z]},.016)}""",[x,z])
            page.screenshot(path=str(OUT/('survey-'+b['id']+'.png')))
            check('survey '+b['id'],E("""([x,z])=>{const p=G.parts.part(x,z);let roofs=0,walls=0;G.phys.near(x,z,12,s=>{if(s.t===3&&G.phys.roof(s,x,z)!=null)roofs++;if(s.t===0)walls++});return p.sn===3&&p.n.cells.some(c=>c.b[0]<=x&&c.b[3]>=x&&c.b[2]<=z&&c.b[5]>=z&&c.r[0][1]>0)&&roofs>0&&walls>=4&&G.gl.getError()===0}""",[x,z]))
    if E("!!G.J.landmarkPark"):
        for name,x,z,dx,dz,dy in [('netto',-160.6,646,27,42,19),('skatepark',-125,751,30,30,18),('crossing-north',-117.223,806.609,20,-28,10),('crossing-south',-200,481,26,-32,12)]:
            E("""async ([x,z,dx,dz,dy])=>{await G.parts.settle(x,z,125,()=>{});let y=G.ground(x,z),eye=[x+dx,y+dy,z+dz],d=[x-eye[0],y+1-eye[1],z-eye[2]],l=Math.hypot(...d);G.setActors([]);G.resize(.85);G.frame({p:eye,f:d.map(v=>v/l),fov:rad(58),focus:[x,y,z]},.016)}""",[x,z,dx,dz,dy])
            page.screenshot(path=str(OUT/f'landmark-{name}.png'))
            check('landmark render '+name,E('G.gl.getError()===0&&!G.parts.err'))
        for crossing in [q for q in json.loads((ROOT/'Northern/QA/landmarks.json').read_text()) if 'posts' in q]:
            for x,z in crossing['posts']:
                E('async ([x,z])=>{await G.parts.settle(x,z,100,()=>{})}',[x,z])
                result=E('([x,z])=>[G.surf(x,z),G.solid(x,z)]',[x,z])
                check('barrier clear of road '+crossing['id'],result[0]!=1 and result[1],result)
    check('no JS/WebGL console errors',not errors,errors[:5]);page.close()
    with tempfile.TemporaryDirectory() as temp:
        f=Path(temp)/'BASDORF.html';subprocess.run([sys.executable,str(ROOT/'Northern/offline.py'),str(f)],check=True)
        off=browser.new_page(viewport={'width':1024,'height':640});off.set_default_timeout(120000);offline_errors=[];off.on('pageerror',lambda e:offline_errors.append(str(e)));off.on('console',lambda msg:offline_errors.append(msg.text) if msg.type=='error' else None)
        off.add_init_script("window.__shot=1;try{localStorage.setItem('basdorf.offline.q',0)}catch(e){};window.requestAnimationFrame=f=>{window.__tick=f;return 1}")
        off.goto(f.as_uri());off.wait_for_function("document.querySelector('#load').hidden",polling=200);off.locator('#go').click();off.evaluate('maps.drawMini(true)');check('offline HTML starts at REWE with unified navigation atlas',off.evaluate('maps.pics.length===1&&Math.abs(game.p.z+337.83)<5&&G.gl.getError()===0'));off.screenshot(path=str(OUT/'offline-basdorf.png'));check('offline without JS/WebGL errors',not offline_errors,offline_errors[:5]);off.close()
    browser.close()
# Compact visual contact sheet in QA log for reviewers without artifact access.
if (OUT/'detail-houses.png').exists():
    from PIL import Image,ImageDraw
    import io,base64
    sheet=Image.new('RGB',(960,570),'#182423');d=ImageDraw.Draw(sheet)
    for i,label in enumerate(('houses','forest','field','seam')):
        im=Image.open(OUT/f'detail-{label}.png').convert('RGB');im.thumbnail((480,255));x=(i%2)*480;y=(i//2)*285;sheet.paste(im,(x,y+20));d.text((x+8,y+3),label,fill='white')
    sheet.save(OUT/'detail-contact.jpg',quality=78)
    b=io.BytesIO();sheet.resize((720,428)).save(b,'JPEG',quality=55);print('QA_CONTACT_BASE64 '+base64.b64encode(b.getvalue()).decode(),flush=True)
if (OUT/'environment-env_garden_set.png').exists():
    from PIL import Image,ImageDraw
    import io,base64
    sheet=Image.new('RGB',(960,400),'#182423');d=ImageDraw.Draw(sheet)
    for i,label in enumerate(('env_garden_set','env_mailbox','env_reflector','env_fencecap','env_fern','env_manhole')):
        im=Image.open(OUT/f'environment-{label}.png').convert('RGB');im.thumbnail((320,180));x=(i%3)*320;y=(i//3)*200;sheet.paste(im,(x,y+20));d.text((x+8,y+3),label,fill='white')
    sheet.save(OUT/'environment-contact.jpg',quality=78)
    b=io.BytesIO();sheet.resize((960,400)).save(b,'JPEG',quality=70);print('QA_ENV_BASE64 '+base64.b64encode(b.getvalue()).decode(),flush=True)
(OUT/'navigation-results.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2));assert all(c[1] for c in checks),checks
