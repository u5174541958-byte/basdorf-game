"""a restless player for several minutes: stick, buttons, car, map, pause, quality, turning the device, lost graphics; watches errors, position and memory
usage: monkey.py [seconds] [level]"""
import sys,os,time,threading,http.server,functools,random,re
from playwright.sync_api import sync_playwright
SEC=float(sys.argv[1]) if len(sys.argv)>1 else 240;LV=int(sys.argv[2]) if len(sys.argv)>2 else 1
class Hd(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Hd,directory=os.environ.get('WEB','/home/claude/v11/publish')));threading.Thread(target=srv.serve_forever,daemon=True).start()
HOOK=re.search(r'HOOK=r"""(.*?)"""',open('/home/claude/v11/audit/memory.py').read(),re.S).group(1);EMU=open('/home/claude/v11/audit/astc_emu.js').read();rnd=random.Random(int(sys.argv[3]) if len(sys.argv)>3 else 3);T0=time.time()
AT="({x:game.p.x,y:game.p.y,z:game.p.z,cx:game.c.x,cz:game.c.z,v:game.c.v,mode:game.mode,run,busy,big:bigOpen,level:G.level,menu:!document.querySelector('#menu').hidden,g:game.S&&game.mode=='foot'?game.p.y-G.ground(game.p.x,game.p.z):0,mem:__mem.sum()/1048576,js:performance.memory.usedJSHeapSize/1048576,tex:__mem.tex.size,buf:__mem.buf.size,rb:__mem.rb.size,fr,err:G.gl.getError()})"
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server','--enable-precise-memory-info']);cx=b.new_context(viewport={'width':420,'height':300},has_touch=True,is_mobile=True,device_scale_factor=1,user_agent='Mozilla/5.0 (iPad; CPU OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1');cx.add_init_script("try{if(!localStorage.getItem('basdorf.q'))localStorage.setItem('basdorf.q',%d)}catch(e){};"%LV+EMU+HOOK);pg=cx.new_page();pg.set_default_timeout(90000);er=[]
    pg.on('pageerror',lambda e:er.append(str(e)[:300]));pg.on('console',lambda m:er.append(m.text[:200]) if m.type=='error' and '404' not in m.text and 'favicon' not in m.text else None);pg.on('crash',lambda _:er.append('PAGE CRASHED'))
    pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html');ready="document.querySelector('#load').hidden&&!busy";pg.wait_for_function(ready,polling=200);cd=cx.new_cdp_session(pg);W,H=420,300;touch=lambda t,q:cd.send('Input.dispatchTouchEvent',{'type':t,'touchPoints':[{'x':x,'y':y,'id':i} for i,x,y in q]});pg.evaluate("adapt=()=>{game.res=.25}");pg.tap('#go');n=0;S=[];km=0;last=None;cnt={}
    def do(k):cnt[k]=cnt.get(k,0)+1
    while time.time()-T0<SEC:
        n+=1;a=pg.evaluate(AT);S.append(a)
        if a['err'] or not all(abs(a[k])<515 for k in('x','z','cx','cz')) or a['g']<-.4:er.append('state '+str(a))
        if last and not a['menu']:km+=((a['x']-last['x'])**2+(a['z']-last['z'])**2)**.5
        last=a;r=rnd.random()
        if a['busy']:pg.wait_for_function(ready,polling=200);continue
        if a['big']:pg.tap('#bigmap');do('map');continue
        if a['menu']:
            if r<.25:i=rnd.randrange(4);pg.locator('#q button').nth(i).tap();do('quality');pg.wait_for_timeout(100);pg.wait_for_function(ready,polling=200)
            elif r<.3:pg.tap('#info');do('info')
            elif r<.33:pg.tap('#home');do('home')
            else:pg.tap('#go')
            continue
        if r<.62:      # stick and view at the same time
            x,y=78+rnd.uniform(-30,30),H-96+rnd.uniform(-30,30);dx,dy=rnd.uniform(-50,50),-rnd.uniform(0,52);touch('touchStart',[(1,x,y)]);touch('touchMove',[(1,x+dx,y+dy)]);u,v=W*.62,H*.3;touch('touchStart',[(1,x+dx,y+dy),(2,u,v)])
            for k in range(6):touch('touchMove',[(1,x+dx,y+dy),(2,u+rnd.uniform(-70,70),v+rnd.uniform(-40,40))]);pg.wait_for_timeout(180)
            touch('touchEnd',[]);do('stick')
        elif r<.68:pg.evaluate("(()=>{game.act('use')})()");do('use')
        elif r<.74:pg.evaluate("(()=>{if(game.mode=='foot'){game.p.x=game.c.x+1.7;game.p.z=game.c.z;game.p.y=G.ground(game.p.x,game.p.z)}game.act('use')})()");do('to car')
        elif r<.80:s=rnd.choice(['#jump','#run','#lights','#view']);q=pg.locator(s);q.is_visible() and q.tap(force=True);do(s)
        elif r<.86:pg.tap('#mini');do('map')
        elif r<.94:pg.tap('#pause');do('pause')
        elif r<.96:W,H=rnd.choice([(420,300),(300,420),(500,280),(360,360)]);pg.set_viewport_size({'width':W,'height':H});pg.wait_for_timeout(300);do('turn')
        elif r<.985:pg.evaluate("G.gl.getExtension('WEBGL_lose_context').loseContext();for(const m of [__mem.tex,__mem.buf,__mem.rb])m.clear()");do('lost');pg.wait_for_timeout(200);pg.wait_for_function(ready,polling=200)
        else:
            x,z=rnd.uniform(-480,480),rnd.uniform(-480,480);pg.evaluate(f"(()=>{{const p=game.p;if(game.mode=='foot'&&game.S.free({x},{z},.35,G.ground({x},{z})+.3,G.ground({x},{z})+1.8)){{p.x={x};p.z={z};p.y=G.ground({x},{z})}}}})()");last=None;do('other place')
    by={}
    for a in S:
        if not a['busy']:by.setdefault(a['level'],[]).append(a['mem'])
    print(n,'steps in',round(time.time()-T0),'s, pictures drawn',S[-1]['fr'],'way',round(km),'m',cnt);print('graphics memory MB by level, first and last',{k:(round(v[0]),round(v[-1]),round(max(v))) for k,v in sorted(by.items())});print('JS heap MB: start',round(S[0]['js']),'max',round(max(a['js'] for a in S)),'end',round(S[-1]['js']),'| textures',S[0]['tex'],S[-1]['tex'],'buffers',S[0]['buf'],S[-1]['buf'],'renderbuffers',S[0]['rb'],S[-1]['rb']);print('errors',len(er),er[:4]);b.close()
sys.exit(1 if er else 0)
