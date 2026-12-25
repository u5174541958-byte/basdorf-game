"""what happens when the browser takes the graphics away or throws the page out: the game has to come back at the same place"""
import sys,os,time,threading,http.server,functools
from playwright.sync_api import sync_playwright
class Hd(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Hd,directory=os.environ.get('WEB','/home/claude/v11/publish')));threading.Thread(target=srv.serve_forever,daemon=True).start();U=f'http://127.0.0.1:{srv.server_port}/index.html';R=[]
def ok(n,c,x=''):R.append(bool(c));print('PASS' if c else 'FAIL',n,x,flush=True)
AT="({x:game.p.x,z:game.p.z,cx:game.c.x,cz:game.c.z,mode:game.mode,run,busy,level:G.level,lost:G.gl.isContextLost(),load:!document.querySelector('#load').hidden,menu:!document.querySelector('#menu').hidden,note:document.querySelector('#note').textContent,go:document.querySelector('#go').textContent,msg:document.querySelector('#msg').textContent,astc:!!G.astc})"
PIX="(()=>{still();const g=G.gl,w=G.fw,h=G.fh,u=new Uint8Array(4*w*h);g.readPixels(0,0,w,h,g.RGBA,g.UNSIGNED_BYTE,u);let s=0,m=0;for(let i=0;i<u.length;i+=397*4)s+=u[i]+u[i+1]+u[i+2],m++;return[s/m/3,g.getError()]})()"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server'])
    cx=b.new_context(viewport={'width':500,'height':350},has_touch=True,is_mobile=True,device_scale_factor=1,user_agent='Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1');cx.add_init_script("window.__shot=1;"+(open('/home/claude/v11/audit/astc_emu.js').read() if os.environ.get('EMU') else ''));er=[]
    def page():
        pg=cx.new_page();pg.set_default_timeout(45000);pg.on('pageerror',lambda e:er.append(str(e)[:300]));return pg
    ready="document.querySelector('#load').hidden&&!busy";dist=lambda a,b,k=('x','z'):((a[k[0]]-b[k[0]])**2+(a[k[1]]-b[k[1]])**2)**.5
    pg=page();pg.goto(U);pg.wait_for_function(ready,polling=200);a=pg.evaluate(AT);ok('first start: menu, no note, level for tablets',a['menu'] and not a['note'] and a['go']=='Начать' and a['level']==1,(a['level'],a['astc']))
    pg.tap('#go');pg.evaluate("(()=>{game.p.x=140;game.p.z=-178;game.p.y=G.ground(140,-178);game.yaw=1})()");pg.wait_for_timeout(1500);a=pg.evaluate(AT);px=pg.evaluate(PIX)
    # 1. graphics lost, the browser gives them back after a moment
    pg.evaluate("(()=>{const e=G.gl.getExtension('WEBGL_lose_context');window.__c=document.querySelector('#c');e.loseContext();setTimeout(()=>e.restoreContext(),700)})()");pg.wait_for_timeout(300);m=pg.evaluate(AT);ok('lost graphics: message on screen, game stopped',m['load'] and not m['run'],m['msg'])
    pg.wait_for_function(ready+"&&run",polling=200);c=pg.evaluate(AT);q=pg.evaluate(PIX);same=pg.evaluate("window.__c===document.querySelector('#c')");ok('graphics given back: goes on by itself at the same place',dist(a,c)<1 and c['run'] and c['level']==1 and same,round(dist(a,c),2));ok('picture is there again',abs(px[0]-q[0])<12 and q[1]==0,(round(px[0],1),round(q[0],1),q[1]))
    # 2. again, and this time the browser does not give the old canvas back; second loss in short time: one level lower
    pg.evaluate("G.gl.getExtension('WEBGL_lose_context').loseContext()");pg.wait_for_timeout(300);pg.wait_for_function(ready+"&&run",polling=200);c=pg.evaluate(AT);q=pg.evaluate(PIX);same=pg.evaluate("window.__c===document.querySelector('#c')");ok('not given back: new canvas, same place, one level lower',dist(a,c)<1 and c['level']==0 and not same,(round(dist(a,c),2),c['level']));ok('picture on the new canvas',q[0]>30 and q[1]==0,(round(q[0],1),q[1]))
    x0=pg.evaluate(AT);bx=pg.locator('#pad').bounding_box();cd=cx.new_cdp_session(pg);X,Y=bx['x']+bx['width']/2,bx['y']+bx['height']/2;cd.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':X,'y':Y,'id':1}]});cd.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':X,'y':Y-45,'id':1}]});pg.wait_for_timeout(2500);cd.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});x1=pg.evaluate(AT);ok('stick still works afterwards',dist(x0,x1)>.8,round(dist(x0,x1),2))
    # 3. change of quality without a new start of the page
    pg.tap('#pause');pg.wait_for_timeout(300);w=pg.evaluate(AT);pg.locator('#q button').nth(2).tap();pg.wait_for_timeout(200);pg.wait_for_function(ready,polling=200);c=pg.evaluate(AT);q=pg.evaluate(PIX);ok('change of quality loads the new pictures at once',c['level']==2 and c['menu'] and dist(w,c)<.5 and q[0]>30 and q[1]==0 and pg.evaluate("G.loaded")==2,(c['level'],round(q[0],1)));pg.locator('#q button').nth(1).tap();pg.wait_for_timeout(200);pg.wait_for_function(ready,polling=200)
    # 4. in the car, then the page process dies
    pg.evaluate("(()=>{game.p.x=game.c.x+1.6;game.p.z=game.c.z})()");pg.tap('#go');pg.wait_for_timeout(300);pg.evaluate("game.act('use')");pg.evaluate("game.c.x=150;game.c.z=-170;game.c.yaw=2.95");pg.wait_for_timeout(5200);a=pg.evaluate(AT);lv=pg.evaluate("[store.get('live'),store.get('place')]");print('  noted',lv)
    def kill(pg):
        try:pg.goto('chrome://crash',timeout=5000)      # kills the process of the page without any goodbye
        except Exception:pass
        time.sleep(1)
        try:pg.close()
        except Exception:pass
    kill(pg);pg=page();pg.goto(U);pg.wait_for_function(ready,polling=200);c=pg.evaluate(AT);ok('page thrown out: same place, car, note',c['mode']=='car' and dist(a,c,('cx','cz'))<3 and c['note'] and c['go']=='Продолжить' and c['level']==1,(round(dist(a,c,('cx','cz')),2),c['note']))
    pg.tap('#go');pg.wait_for_timeout(1500);kill(pg);pg=page();pg.goto(U);pg.wait_for_function(ready,polling=200);c=pg.evaluate(AT);ok('second time: one level lower, with a note',c['level']==0 and 'Низкая' in c['note'],c['note'])
    # 5. ordinary leaving is not a crash
    pg.tap('#go');pg.wait_for_timeout(1200);pg.goto('about:blank');pg.goto(U);pg.wait_for_function(ready,polling=200);c=pg.evaluate(AT);ok('ordinary leaving: no note, level kept, place kept',not c['note'] and c['level']==0 and c['mode']=='car' and c['go']=='Продолжить',c['note'])
    pg.tap('#home');pg.wait_for_timeout(600);c=pg.evaluate(AT);ok('button to the REWE car park starts from the beginning',c['mode']=='foot' and dist(c,{'x':216.66,'z':-337.83})<2)
    # 6. number of drawn pixels: device held at 30 pictures a second, slow graphics, fast graphics
    v=pg.evaluate("(()=>{const sim=(f,secs)=>{game.res=1;game.acc.length=0;game.m0=game.hold=game.wait=game.hn=game.calm=0;let t=0,n=0,p=1,min=1,late=0;while(t<secs){const d=f(game.res);adapt(d);t+=d;if(game.res!==p){n++;p=game.res;if(t>secs/2)late++}min=Math.min(min,p)}return[+game.res.toFixed(2),n,+min.toFixed(2),late]};run=false;const o={cap:sim(()=>1/30,70),slow:sim(r=>.008+.027*r*r,90),fast:sim(()=>1/60,30)};game.res=1;return o})()");ok('pixels: full picture again if fewer bring nothing; steady if they help',v['cap'][0]==1 and v['cap'][2]>.7 and .6<v['slow'][0]<.8 and v['slow'][3]==0 and v['fast'][:2]==[1,0],v)
    ok('no page errors',not er,er[:3]);b.close()
print(sum(R),'of',len(R))
