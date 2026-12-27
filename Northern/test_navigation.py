"""Browser smoke/integration tests; real headless Chromium WebGL2 and map UI."""
import functools, http.server, json, math, os, threading, time
from pathlib import Path
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[1]
class H(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(H,directory=str(ROOT/'browser')));threading.Thread(target=srv.serve_forever,daemon=True).start()
OUT=Path(os.environ.get('QA_OUT','/tmp/basdorf-qa'));OUT.mkdir(parents=True,exist_ok=True)
checks=[]
def check(name,condition,detail=None):
    checks.append((name,bool(condition),detail));print('PASS' if condition else 'FAIL',name,detail or '',flush=True)
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=os.environ.get('CHROME','/usr/bin/chromium'),args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server'])
    page=browser.new_page(viewport={'width':1366,'height':768},device_scale_factor=1);page.set_default_timeout(120000)
    errors=[];page.on('pageerror',lambda e:errors.append(str(e))); page.on('console',lambda msg:errors.append(msg.text) if msg.type=='error' else None)
    page.add_init_script("window.__shot=1;try{localStorage.setItem('basdorf.q',0)}catch(e){};window.requestAnimationFrame=f=>{window.__tick=f;return 1}")
    t=time.monotonic();page.goto(f'http://127.0.0.1:{srv.server_port}/north.html');page.wait_for_function("document.querySelector('#load').hidden",polling=200);print('loaded',round(time.monotonic()-t,1),flush=True)
    E=page.evaluate
    check('both navigation tiles loaded',E('maps.pics.length===2 && maps.pics.every(p=>p[2].width===2048)'))
    check('world manifest 128 parts, two areas',E('G.J.zone.length===2 && Object.keys(G.J.chunks).length===128'))
    page.locator('#go').click();E('maps.drawMini(true)');page.screenshot(path=str(OUT/'mini-desktop.png'))
    check('minimap visible and square',E("(()=>{let r=document.querySelector('#mini').getBoundingClientRect();return r.width>=124&&Math.abs(r.width-r.height)<2})()"))
    page.locator('#miniDock').click();check('button opens map and pauses',E('bigOpen&&!run'));page.screenshot(path=str(OUT/'full-map.png'))
    check('full map fits world',E("(()=>{let v=maps.view();let a=maps.project(v,-505,-505),b=maps.project(v,505,1500);return a[0]>=0&&a[1]<=v.h&&b[0]<=v.w&&b[1]>=0})()"))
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
    check('no JS/WebGL console errors',not errors,errors[:5]);browser.close()
(OUT/'navigation-results.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2));assert all(c[1] for c in checks),checks
