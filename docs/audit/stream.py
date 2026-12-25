"""drives across the whole map while parts are loaded and unloaded.   stream.py [levels, e.g. 1 or 0123] [EMU=1 in the environment: ASTC tablets]
1. a tour of 4.8 km at 30 m/s in real time through index.html: how often the car has to wait, memory at the start and the end, collision lists, errors
2. the same place before and after a tour through the map in view.html: both pictures have to be equal"""
import sys,os,time,threading,http.server,functools,re,json,numpy as np,cv2
from playwright.sync_api import sync_playwright
LV=[int(c) for c in(sys.argv[1] if len(sys.argv)>1 else '1')];EMU=os.environ.get('EMU');ROOT='/home/claude/v11/'
HOOK=re.search(r'HOOK=r"""(.*?)"""',open(ROOT+'audit/memory.py',encoding='utf-8').read(),re.S).group(1)
class Hd(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
def serve(d):
    s=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Hd,directory=ROOT+d));threading.Thread(target=s.serve_forever,daemon=True).start();return f'http://127.0.0.1:{s.server_port}/'
A,B=serve('publish'),serve('web');R=[]
def ok(n,c,x=''):R.append(bool(c));print('PASS' if c else 'FAIL',n,x,flush=True)
TOUR='''async(o)=>{run=false;const nap=t=>new Promise(r=>setTimeout(r,t)),P=[];for(let r=0;r<5;r++){const z=-480+240*r;P.push(r%2?[480,z]:[-480,z],r%2?[-480,z]:[480,z])}
 const mem=()=>{gc();return{gpu:Math.round(__mem.sum()/1e5)/10,js:Math.round(performance.memory.usedJSHeapSize/1e5)/10,near:G.parts.list.filter(p=>p.n).length,far:G.parts.list.filter(p=>p.f).length}};
 const at=async(x,z)=>{game.p.x=game.c.x=x;game.p.z=game.c.z=z;await G.parts.settle(x,z,1e9);await nap(300)};
 await at(...P[0]);still();const a=mem(),solid=()=>{let n=0;for(const k of Object.keys(G.phys)){const v=G.phys[k];if(v&&v.size!==undefined&&typeof v.size=='number')n+=v.size;else if(Array.isArray(v))n+=v.length}return n},s0=solid();
 let wait=0,steps=0,most=0,peak=0,worst=0,slow=0,last=performance.now();
 for(let i=0;i+1<P.length;i++){const[x0,z0]=P[i],[x1,z1]=P[i+1],L=Math.hypot(x1-x0,z1-z0),n=Math.ceil(L/o.speed*30);
  for(let k=0;k<n;k++){const x=x0+(x1-x0)*k/n,z=z0+(z1-z0)*k/n;game.p.x=game.c.x=x;game.p.z=game.c.z=z;const t=performance.now();G.stream(x,z,3.5);const d=performance.now()-t;worst=Math.max(worst,d);if(d>12)slow++;if(!G.parts.ready(x,z,26))wait++;steps++;
   if(steps%45==0){game.p.y=game.c.y=G.ground(x,z);still0();}
   if(steps%20==0){most=Math.max(most,G.parts.list.filter(p=>p.n).length);peak=Math.max(peak,__mem.sum())}
   const next=last+33;last=Math.max(next,performance.now());await nap(Math.max(0,next-performance.now()))}}
 await at(...P[0]);still();const b=mem();return{a,b,s0,s1:solid(),wait,steps,most,all:G.parts.list.length,peak:Math.round(peak/1e5)/10,worst:Math.round(worst),slow,err:G.gl.getError(),lost:G.gl.isContextLost()}}'''
ARG=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server','--js-flags=--expose-gc','--enable-precise-memory-info']
with sync_playwright() as p:
    for lv in LV:
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=ARG);pg=b.new_page(viewport={'width':300,'height':200});pg.set_default_timeout(900000);er=[];pg.on('pageerror',lambda e:er.append(str(e)[:200]));pg.on('console',lambda m:m.type in('error','warning') and 'GL Driver Message' not in m.text and '404' not in m.text and er.append(m.text[:160]))
        pg.add_init_script(HOOK);EMU and pg.add_init_script(open(ROOT+'audit/astc_emu.js').read());pg.add_init_script(f"try{{localStorage.setItem('basdorf.q','{lv}')}}catch(e){{}}")
        pg.goto(A);pg.wait_for_function("document.querySelector('#load').hidden&&!busy",polling=300);pg.evaluate("window.still0=()=>{game.pose();G.tick=0;G.frame(game.camera(.001),.001)}")
        r=pg.evaluate(TOUR,{'speed':30});print('level',lv,json.dumps(r),flush=True)
        ok(f'{lv}: full level kept',pg.evaluate('G.level')==lv);ok(f'{lv}: no error',not er and not r['err'] and not r['lost'],er[:3]);ok(f'{lv}: the ground is there before the car',r['wait']==0,f"{r['wait']} of {r['steps']} steps")
        ok(f'{lv}: graphics memory bounded',abs(r['b']['gpu']-r['a']['gpu'])<.01*r['a']['gpu'] and r['peak']<r['a']['gpu']*1.6,(r['a']['gpu'],r['peak'],r['b']['gpu']));ok(f'{lv}: JavaScript memory comes back',r['b']['js']<r['a']['js']+12,(r['a']['js'],r['b']['js']))
        ok(f'{lv}: same collision objects',r['s0']==r['s1'],(r['s0'],r['s1']));ok(f'{lv}: far parts are given back',r['most']<r['all'] or lv>1,(r['most'],r['all']));b.close()
        b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=ARG);pg=b.new_page(viewport={'width':480,'height':300});pg.set_default_timeout(900000);er=[];pg.on('pageerror',lambda e:er.append(str(e)[:200]))
        EMU and pg.add_init_script(open(ROOT+'audit/astc_emu.js').read());V=[(210,-331,20,-4,1.7,60),(-190,250,200,-6,3,60),(107,90,300,-5,1.7,60),(-420,-400,45,-8,12,60)];pg.goto(B+'view.html');pg.evaluate(f'boot({lv},{"true" if lv else "false"},{{full:0,at:[210,-331]}})')
        def shot(v):
            pg.evaluate(f'G.parts.settle({v[0]},{v[1]},1e9)');pg.evaluate(f'view({",".join(map(str,v))})');return cv2.imdecode(np.frombuffer(pg.screenshot(),np.uint8),1).astype(int)
        one=[shot(v) for v in V]
        for q in((450,450),(-450,450),(-450,-450),(450,-450),(0,0)):pg.evaluate(f'G.parts.settle({q[0]},{q[1]},1e9)')
        two=[shot(v) for v in V];d=[round(float(np.abs(a-c).mean()),3) for a,c in zip(one,two)];ok(f'{lv}: same pictures after a tour',max(d)<.35 and not er,(d,er[:2]))
        cv2.imwrite(f'/tmp/s/stream{lv}{"e" if EMU else ""}.jpg',np.vstack([np.hstack([a,c]) for a,c in zip(one,two)]).astype(np.uint8),[cv2.IMWRITE_JPEG_QUALITY,85]);b.close()
print(sum(R),'of',len(R))
