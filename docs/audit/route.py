"""walks the route of the videos with the real game physics: platform, ramp, crossing, walk-through at Am Markt, yards behind Fontanestrasse, garage lane"""
import sys,time,threading,http.server,functools,json,os
from playwright.sync_api import sync_playwright
class Hd(http.server.SimpleHTTPRequestHandler):
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Hd,directory=os.environ.get('WEB','/home/claude/v11/publish')));threading.Thread(target=srv.serve_forever,daemon=True).start()
R={'Платформа, пандус, переход, Bahnhofstraße':[(-190,197),(-192.2,212),(-192.4,240),(-192.55,262),(-192.55,284),(-192.6,300),(-192.65,318),(-192.6,336.8),(-187.5,337.3),(-181.5,338.3),(-176,338.6),(-170.5,338.2)],
'Обратно на платформу':[(-170.5,338.2),(-176,338.6),(-181.5,338.3),(-187.5,337.3),(-192.5,336.8),(-192.6,318),(-192.6,300),(-187.6,297),(-187.7,270),(-187.6,240),(-187,205)],
'Проход у Am Markt насквозь':[(129.5,107.6),(134.1,110.1),(138.4,110.9),(148.2,112.3),(158.6,113.7),(161.8,114.3),(164,115.6),(170,117.5)],
'Marktplatz вокруг камней':[(168,119),(180,112),(196,112),(198,126),(184,128),(176,118)],
'Двор Fontanestraße, южный':[(124.5,346),(116,345.6),(108,344.6),(101,343),(95.4,343.6),(91,348.5),(88.6,355),(86.2,361.5),(83,366.4),(80.4,373),(77,383),(73,394)],
'Под стеклянной крышей и северный двор':[(73,394),(69.6,399.6),(67.6,404),(65.6,410.5),(62.7,420),(60.6,429),(58.1,437),(56,446),(60.5,452),(68.5,456.5)],
'Тротуар вдоль магазинов':[(33.5,452),(38.6,437),(44,421),(50,404.5),(54.5,392),(59.2,378.5),(64.1,369.7),(65.7,363.4),(66.4,357),(72,341),(77.4,324)],
'Проезд у гаражей и Waldheimstraße':[(409,361),(405,374),(402.6,384),(400.6,391.5),(402.5,394.4),(420,399.6),(450,408.4)],
'Primelstraße до школы':[(203,207),(218,216),(241,223.6),(262,232),(285,246),(305,262)]}
JS=r"""
window.walk=(L)=>{const p=game.p;game.way=[];game.mode='foot';p.x=L[0][0];p.z=L[0][1];p.y=game.S.floor(p.x,p.z,G.ground(p.x,p.z)+1.4);p.vx=p.vy=p.vz=0;p.gr=true;game.keys.clear();let up=0,y0=p.y,air=0,Y=[+(p.y-G.ground(p.x,p.z)).toFixed(2)];
 for(let i=1;i<L.length;i++){const[tx,tz]=L[i];let n=0,last=1e9,stuck=0;while(1){const d=Math.hypot(tx-p.x,tz-p.z);if(d<.55)break;game.yaw=Math.atan2(tx-p.x,tz-p.z);game.keys.add('KeyW');game.time=(game.time||0)+1/60;game.step(1/60);n++;up=Math.max(up,Math.abs(p.y-y0));y0=p.y;if(!p.gr)air++;if(n%60==0){if(last-d<.25)stuck++;else stuck=0;last=d;if(stuck>2)return{ok:false,at:[+p.x.toFixed(1),+p.z.toFixed(1)],to:L[i],up:+up.toFixed(2)}}if(n>60*60)return{ok:false,at:[p.x,p.z],to:L[i]}}Y.push(+(p.y-G.ground(p.x,p.z)).toFixed(2))}
 game.keys.clear();return{ok:true,up:+up.toFixed(3),air,over:Y}};0"""
bad=0
with sync_playwright() as p:
    b=p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox','--no-proxy-server']);pg=b.new_page(viewport={'width':640,'height':360});er=[]
    pg.on('pageerror',lambda e:er.append(str(e)[:300]));pg.add_init_script("window.__shot=1;window.__full=1;try{localStorage.setItem('basdorf.q',1)}catch(e){};window.requestAnimationFrame=f=>{window.__tick=f;return 1}")
    pg.goto(f'http://127.0.0.1:{srv.server_port}/index.html');pg.wait_for_function("document.querySelector('#load').hidden",polling=200);pg.evaluate(JS)
    for n,L in R.items():
        v=pg.evaluate('L=>walk(L)',[list(q) for q in L]);bad+=not v['ok'];print('PASS' if v['ok'] else 'FAIL',n,json.dumps(v),flush=True)
    print('page errors',er);b.close()
print(f'{len(R)-bad} of {len(R)}')
