"""real touch and key events against the running page"""
import sys,time,threading,http.server,functools,json
from playwright.sync_api import sync_playwright
class Hd(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Hd,directory=__import__('os').environ.get('WEB','/home/claude/v11/publish')));threading.Thread(target=srv.serve_forever,daemon=True).start();R=[]
def ok(n,c,x=''):R.append(bool(c));print('PASS' if c else 'FAIL',n,x,flush=True)
AT="(()=>{const g=game,c=g.c,p=g.p;return{mode:g.mode,x:p.x,z:p.z,y:p.y,cx:c.x,cz:c.z,v:c.v,run:g.runT,l:g.lights,view:g.view,gr:p.gr,yaw:g.yaw,paused:!run,big:bigOpen}})()"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server'])
    for dev,W,H in(('tablet',800,560),('phone',667,320)):
        cx=b.new_context(viewport={'width':W,'height':H},has_touch=True,is_mobile=True,device_scale_factor=1,user_agent='Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1');EMU=__import__('os').environ.get('EMU');EMU and cx.add_init_script(open('/home/claude/v11/audit/astc_emu.js').read());pg=cx.new_page();pg.set_default_timeout(200000);er=[];pg.on('pageerror',lambda e:er.append(str(e)[:300]));pg.on('console',lambda m:er.append(m.text[:200]) if m.type=='error' and '404' not in m.text and 'favicon' not in m.text else None)
        pg.add_init_script("try{localStorage.setItem('basdorf.q',0)}catch(e){}");pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html');pg.wait_for_function("document.querySelector('#load').hidden",polling=300);cd=cx.new_cdp_session(pg);at=lambda:pg.evaluate(AT)
        def touch(t,pts):cd.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[{'x':x,'y':y,'id':i} for i,x,y in pts]})
        def box(s):q=pg.locator(s).bounding_box();return q['x']+q['width']/2,q['y']+q['height']/2
        def tap(s):x,y=box(s);touch('touchStart',[(1,x,y)]);pg.wait_for_timeout(120);touch('touchEnd',[]);pg.wait_for_timeout(500)
        pg.tap('#go');pg.wait_for_timeout(600);a=at();ok(dev+' start button',not a['paused'])
        x,y=box('#pad');touch('touchStart',[(1,x,y)]);touch('touchMove',[(1,x,y-45)]);pg.wait_for_timeout(2600);c=at();touch('touchEnd',[]);pg.wait_for_timeout(500);ok(dev+' stick walks',((c['x']-a['x'])**2+(c['z']-a['z'])**2)**.5>.8,round(((c['x']-a['x'])**2+(c['z']-a['z'])**2)**.5,2));s0=at();pg.wait_for_timeout(700);s1=at();ok(dev+' stick released stops',abs(s1['x']-s0['x'])+abs(s1['z']-s0['z'])<.25)
        y0=at()['yaw'];touch('touchStart',[(2,W*.6,H*.35)]);touch('touchMove',[(2,W*.6+90,H*.35)]);pg.wait_for_timeout(300);touch('touchEnd',[]);ok(dev+' drag turns view',abs(at()['yaw']-y0)>.2,round(at()['yaw']-y0,2))
        tap('#run');ok(dev+' run toggle',at()['run']);tap('#view');ok(dev+' view button',at()['view']==1);tap('#lights');ok(dev+' lights button',at()['l'])
        x,y=box('#jump');touch('touchStart',[(1,x,y)]);pg.wait_for_timeout(60);m=max([at()['y'] for _ in range(6)]);touch('touchEnd',[]);ok(dev+' jump button',m-s1['y']>.05,round(m-s1['y'],2));pg.wait_for_timeout(900)
        pg.evaluate("game.p.x=game.c.x+1.6;game.p.z=game.c.z-1.2");pg.wait_for_timeout(500);tap('#use');ok(dev+' enters car',at()['mode']=='car')
        x,y=box('#pad');touch('touchStart',[(1,x,y)]);touch('touchMove',[(1,x+8,y-50)]);pg.wait_for_timeout(2500);v=at();touch('touchEnd',[]);ok(dev+' drives',v['v']>1.5,round(v['v'],2))
        x,y=box('#jump');touch('touchStart',[(1,x,y)]);pg.wait_for_timeout(3500);touch('touchEnd',[]);pg.wait_for_timeout(300);ok(dev+' handbrake stops',abs(at()['v'])<.6,round(at()['v'],2));tap('#use');ok(dev+' leaves car',at()['mode']=='foot')
        tap('#mini');pg.wait_for_timeout(400);ok(dev+' map opens',at()['big'] and pg.locator('#bigmap').is_visible());pg.tap('#bigmap');pg.wait_for_timeout(400);ok(dev+' map closes',not at()['big'])
        pg.tap('#pause');pg.wait_for_timeout(300);ok(dev+' pause',pg.locator('#menu').is_visible());pg.screenshot(path=f'/tmp/ui_{dev}.png');pg.tap('#go');pg.wait_for_timeout(300);ok(dev+' no page errors',not er,er[:3]);r=pg.evaluate("[...document.querySelectorAll('#btn button,#pad,#mini,#pause,#speed')].filter(e=>!e.hidden).map(e=>{const r=e.getBoundingClientRect();return [e.id,r.left>=0&&r.top>=0&&r.right<=innerWidth&&r.bottom<=innerHeight]}).filter(q=>!q[1])");ok(dev+' controls on screen',not r,r);cx.close()
    b.close()
print(sum(R),'of',len(R))
