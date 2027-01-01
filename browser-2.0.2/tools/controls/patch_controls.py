# 2.0.7 controls: hooks for controls.js, four arrow keys and little else on the screen, settings in the menu
import sys
D=sys.argv[1];s=open(D+'index.html',encoding='utf8').read()
def once(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:170]);s=s.replace(a,b)
once('<script src="driving.js"></script>','<script src="driving.js"></script><script src="controls.js?v=205"></script>')
# ---- game: camera, steering, jump
once(" look(dx,dy,k){this.yaw=wrap(this.yaw+dx*k);this.pit=clamp(this.pit+dy*k*.8,rad(this.view===3?-25:-6),rad(65));this.idle=0}\n",
 " look(dx,dy,k){if(typeof Controls==='undefined')this.turn(dx*k,dy*k*.8);else Controls.look(dx,dy,k);this.idle=0}\n"
 " turn(x,y){const car=this.mode==='car';this.yaw=wrap(this.yaw+x);this.pit=clamp(this.pit+y,rad(this.view===3?car?-25:-62:-26),rad(this.view===3&&!car?74:65))}\n")
once("this.p.gr){this.p.vy=5.1;this.p.gr=false}if(run)hud()}","this.p.gr){this.p.vy=5.1;this.p.gr=false;this.p.late=9}else if(k=='jump'&&this.mode=='foot')this.p.soon=.16;if(run)hud()}")
once("m=Math.min(1,hyp(mx,my));const run=k('ShiftLeft','ShiftRight')||this.runT,","E_=typeof Controls==='undefined'?null:Controls;if(E_){mx+=E_.axis[0];my+=E_.axis[1]}let m=Math.min(1,hyp(mx,my));const run=k('ShiftLeft','ShiftRight')||this.runT||!!(E_&&E_.sprint),")
once("my=(k('KeyW','ArrowUp')?1:0)-(k('KeyS','ArrowDown')?1:0)+this.stick[1],E_=","my=(k('KeyW','ArrowUp')?1:0)-(k('KeyS','ArrowDown')?1:0)+this.stick[1];const E_=")
# a jump pressed a moment too early or too late still counts
once("}}else p.air=0;\n  const mv=","}}else{p.air=0;p.late=0}\n  p.soon=Math.max(0,(p.soon||0)-dt);if(p.soon>0&&(p.gr||p.air<.11&&p.vy<=0&&!(p.late>1))){p.vy=5.1;p.gr=false;p.soon=0;p.late=9}\n  const mv=")
once("+this.stick[0],-1,1),sy=clamp((k('KeyW','ArrowUp')?1:0)-(k('KeyS','ArrowDown')?1:0)+this.stick[1],-1,1),hb=K.has('Space')||this.hand?1:0;",
 "+this.stick[0]+(E_?E_.axis[0]:0),-1,1),sy=clamp((k('KeyW','ArrowUp')?1:0)-(k('KeyS','ArrowDown')?1:0)+this.stick[1]+(E_?E_.gas-E_.brake:0),-1,1),hb=K.has('Space')||this.hand||E_&&E_.hand?1:0;")
once(" drive(dt){const K=this.keys,"," drive(dt){const E_=typeof Controls==='undefined'?null:Controls,K=this.keys,")
# full lock is as much as the tyres can hold at this speed: the whole way of the stick is useful at 50 km/h too
once("mx=rad(32)/(1+Math.abs(c.v)*.045);c.st=mv(c.st,sx*mx,rad(75)*dt);","fine=Math.abs(sx)>.001&&Math.abs(sx)<.999,mx=Math.min(rad(33),Math.atan(9.03*CAR.L*(fine?1.12:.92)/Math.max(c.v*c.v,1))),to=sx*mx,home=Math.abs(to)<Math.abs(c.st)||to*c.st<0;c.st=mv(c.st,to,Math.max(rad(10),mx*(home?3.6:fine?5:2.4))*dt);")
once(" camera(dt){if(this.view===4&&this.mode==='car')"," camera(dt){const q=this.camera0(dt);if(typeof Controls!=='undefined'&&innerWidth<innerHeight)q.fov=Controls.wide(q.fov);return q}\n camera0(dt){if(this.view===4&&this.mode==='car')")
once("D=(car?[7.25,10,4.6]:[4.2,6.65,2.6])[this.view],","E_=typeof Controls==='undefined'?null:Controls,D=(car?[7.25,10,4.6]:[4.2,6.65,2.6])[this.view]*(E_?E_.zoom:1),")
once("if(car&&this.idle>1.75&&Math.abs(c.v)>1.2){const t=c.v<-1.2?c.yaw:c.yaw;this.yaw=wrap(this.yaw+wrap(t-this.yaw)*(1-Math.exp(-dt*2.6)));this.pit+=(rad(9)-this.pit)*(1-Math.exp(-dt*1.6))}",
 "const way=car?E_?E_.chase(this,dt):this.idle>1.75&&Math.abs(c.v)>1.2?[c.yaw,2.6]:null:null;if(way){this.yaw=wrap(this.yaw+wrap(way[0]-this.yaw)*(1-Math.exp(-dt*way[1])));this.pit+=(rad(9)-this.pit)*(1-Math.exp(-dt*1.6))}")
# ---- loop
once("function frame(dt){if(DEV.on)","function frame(dt){Controls.frame(game,dt);if(DEV.on)")
once("if(DRIVE.panel){try{consoleFrame(now)}","Controls.tick(Math.min(.1,Math.max(0,(now-last)/1000)));\nif(DRIVE.panel){try{consoleFrame(now)}")
# ---- input
i=s.index(" const P=new Map(),pad=$('#pad');vw.addEventListener('contextmenu'");j=s.index(" $('#pause').onclick=()=>setPause(true);",i);s=s[:i]+" Controls.bind();\n"+s[j:]
once("if(c=='KeyF')game.act('use');","if(c=='KeyF')Controls.use();if(c=='KeyR'&&!DEV.on)Controls.bring();")
once("ui(){initDriveUI();tourUI();const K=game.keys,vw=$('#scene');","ui(){initDriveUI();tourUI();const K=game.keys;")
once("$('#go').onclick=()=>{setPause(false);","$('#go').onclick=()=>{setPause(false);Controls.first();")
# ---- display
a=s.index("function hud(){");b=s.index("\n",a)
s=s[:a]+"""function hud(){const g=game,car=g.mode=='car',d=g.dist(),near=!car&&d<=3.6,cl=document.body.classList,put=(id,t)=>{const e=$(id);if(e.textContent!==t)e.textContent=t};
 cl.toggle('car',car);cl.toggle('hb',Controls.parking);cl.toggle('near',near);cl.toggle('away',!car&&d>14);cl.toggle('slow',car&&Math.abs(g.c.v)<1);cl.toggle('nav',!!navWaypoint);
 put('#use',car?'Выйти':'Сесть');put('#view',g.view===3?'1-е лицо':'Вид');$('#lights').classList.toggle('on',g.lights);
 const h=$('#hint'),t=g.hold>.3?(G.parts.err?'Нет связи: участок карты не загрузился':'Загружаю участок карты…'):g.rim>0?'Край карты: дальше ещё не построено':g.out>0?'Отсюда не выбраться. Возвращаю назад':Controls.tipText||(near&&!touch?'F — сесть в Mercedes':'');if(h.textContent!=t)h.textContent=t;
 const s=$('#speed');s.hidden=!car||g.view===3;if(car)s.innerHTML=`<b>${Math.round(Math.abs(g.c.v)*3.6)}</b><span>км/ч${g.c.v<-.3||g.c.thr<0?' · назад':''}</span>`;$('#fps').textContent=Math.round(fps)+' FPS'}"""+s[b:]
I=lambda d,k='':f'<svg{k} viewBox="0 0 24 24" aria-hidden="true"><path d="{d}"/></svg>'
once('<div id="btn" class="hud t"><button id="use">Сесть</button><button id="jump">Прыжок</button><button id="run">Бег</button><button id="lights">Фары</button><button id="view">Вид</button></div>',
 '<div id="steer" class="hud t"><button id="left" class="key" aria-label="Влево"><i>'+I('M14.5 5 7.5 12l7 7')+'</i></button><button id="right" class="key" aria-label="Вправо"><i>'+I('M9.5 5l7 7-7 7')+'</i></button></div>'
 '<div id="btn" class="hud t"><button id="brk" class="key" aria-label="Тормоз и назад"><i>'+I('M5 9.500l7 7 7-7')+'</i></button><button id="gas" class="key" aria-label="Газ"><i>'+I('M5 14.500l7-7 7 7')+'</i></button><button id="jump" class="key" aria-label="Прыжок"><i>'+I('M12 19V5.500M6 11l6-6 6 6')+'</i></button><button id="hand" class="key" aria-label="Ручник"><i>P</i></button></div>'
 '<button id="use" class="hud t">Сесть</button><button id="more" class="hud t" aria-label="Ещё" aria-expanded="false" aria-controls="side"><i></i></button>'
 '<div id="side" class="hud t"><button id="call">Позвать авто</button><button id="view">Вид</button><button id="lights">Фары</button></div>')
i=s.index("#btn{right:calc(18px");j=s.index("#menu,#load,#bigmap{position:fixed",i)
s=s[:i]+""":root{--k:min(78px,calc((100vw - 68px)/4));--kb:calc(20px + env(safe-area-inset-bottom));--kl:calc(16px + env(safe-area-inset-left));--kr:calc(16px + env(safe-area-inset-right));--kc:#0a171b66}
@media(min-width:700px) and (min-height:600px){:root{--k:92px}}
.key{position:absolute;bottom:0;height:calc(var(--kb) + var(--k) + 26px);padding:0;touch-action:none;pointer-events:none}.play .key{pointer-events:auto}
.key i{position:absolute;bottom:var(--kb);width:var(--k);height:var(--k);border-radius:50%;background:var(--kc);display:grid;place-items:center;font:650 26px/1 system-ui,sans-serif;color:#fff;transition:background .12s,transform .12s}
.key svg{width:46%;height:46%;fill:none;stroke:#fff;stroke-width:2.700;stroke-linecap:round;stroke-linejoin:round}.key.down i{background:#ffffff59;transform:scale(.94)}
#steer,#btn{bottom:0;width:calc(2*var(--k) + 46px);height:calc(var(--kb) + var(--k) + 26px);pointer-events:none!important}#steer{left:0}#btn{right:0}.touch #steer,.touch #gas,.touch #brk,.touch #hand,.touch.car #jump,.touch.car #pad{display:none}.touch.car #steer,.touch.car #gas,.touch.car #brk{display:block}
#left{left:0;width:calc(var(--kl) + var(--k) + 5px)}#left i{right:5px}#right{left:calc(var(--kl) + var(--k) + 5px);width:calc(var(--k) + 25px)}#right i{left:5px}
#gas,#jump{right:0;width:calc(var(--kr) + var(--k) + 5px)}#gas i,#jump i{left:5px}#brk{right:calc(var(--kr) + var(--k) + 5px);width:calc(var(--k) + 25px)}#brk i{right:5px}#jump{width:calc(var(--kr) + var(--k) + 22px)}#jump i{left:22px}
.touch.car.hb #hand{display:block}#hand{right:calc(var(--kr) + 2*var(--k) - 40px);bottom:calc(var(--kb) + var(--k) + 20px);width:50px;height:50px}#hand i{bottom:0;left:0;width:50px;height:50px;font-size:19px}
#use{right:var(--kr);bottom:calc(var(--kb) + var(--k) + 22px);height:46px;padding:0 21px;border-radius:23px;background:var(--kc);font-weight:600;visibility:hidden}.near #use,.slow #use{visibility:visible}.near #use{background:var(--ac);color:#14240f}
#more{right:calc(66px + env(safe-area-inset-right));top:calc(14px + env(safe-area-inset-top));width:44px;height:44px;border-radius:50%;background:var(--kc);padding:0}#more i{position:absolute;left:50%;top:50%;width:4.5px;height:4.5px;margin:-2.25px;border-radius:50%;background:#fff;box-shadow:-9px 0 #fff,9px 0 #fff}.more #more{background:#ffffff59}
.touch #pause{width:44px;height:44px;background:var(--kc);box-shadow:none}.touch #pause::before{inset:14.500px 15.500px;border-width:0 4px}
#side{right:calc(14px + env(safe-area-inset-right));top:calc(68px + env(safe-area-inset-top));flex-flow:column wrap;align-items:flex-end;gap:8px;max-height:calc(100vh - 176px)}.touch #side{display:none}.touch.more #side{display:flex}
#side button,#side #driveOpen{position:static;height:42px;min-height:0;padding:0 17px;border:0;border-radius:21px;background:#0a171bc4;color:#fff;font:600 14px/1 system-ui,sans-serif;white-space:nowrap}#side button.on{background:#fff;color:#0a171b}#side #call,body:not(.car) #side #lights{display:none}.away #side #call{display:block}
#speed{padding:0;background:none;text-align:center;text-shadow:0 1px 3px #000c,0 0 12px #0008}#speed b{display:block;min-width:0;text-align:center;font-size:36px;font-weight:600}#speed span{font-size:12px;opacity:.85}
.touch #pad{left:calc(22px + env(safe-area-inset-left));bottom:calc(24px + env(safe-area-inset-bottom));width:120px;height:120px;background:none;box-shadow:inset 0 0 0 1.5px #ffffffb0}.touch #knob{left:38px;top:38px;width:44px;height:44px;background:#ffffffb0;box-shadow:none}.touch.play #pad{opacity:.4}.touch.play #pad.on{opacity:.95}.touch #pad.far{box-shadow:inset 0 0 0 3px #fff}
.touch #miniDock{width:clamp(88px,20vmin,150px);border:0;border-radius:18px;box-shadow:0 2px 10px #0005}.touch:not(.nav) #mapStatus{display:none}.touch #mapStatus{padding:5px 8px;font-size:10px;text-align:center}.touch #fps{top:calc(20px + env(safe-area-inset-top) + clamp(88px,20vmin,150px));font-size:11px;opacity:.6!important}.touch.nav #fps{top:calc(44px + env(safe-area-inset-top) + clamp(88px,20vmin,150px))}.touch:not(.play) #fps{opacity:0!important}
@media(orientation:portrait){.touch #speed{bottom:calc(var(--kb) + var(--k) + 20px)}.touch.car.hb #speed{bottom:calc(var(--kb) + var(--k) + 78px)}.touch.car.hb #hint{bottom:calc(var(--kb) + var(--k) + 150px)}.touch #hint{bottom:calc(var(--kb) + var(--k) + 92px);white-space:normal;text-align:center;width:max-content;max-width:86vw}}
@media(orientation:landscape){.touch #hint{bottom:calc(var(--kb) + var(--k) + 16px);white-space:normal;text-align:center;width:max-content;max-width:min(50vw,440px)}}
.more #use{visibility:hidden!important}
@media(max-height:360px){.touch #speed b{font-size:28px}}@media(max-width:359px){#use{padding:0 15px}}
#ctl .row{display:grid;grid-template-columns:1fr auto;gap:2px 10px;align-items:center;font-size:14px;margin:0 0 9px}#ctl input{grid-column:span 2;width:100%;height:30px;margin:0;accent-color:var(--ac)}#ctl output{color:var(--dim);font-variant-numeric:tabular-nums}
"""+s[j:]
once("@media(max-height:430px){#btn{transform:scale(.86);transform-origin:100% 100%}#pad{transform-origin:0 100%}","@media(max-height:430px){")
i=s.index('<button id="info" class="b">Об игре</button>')
s=s[:i]+'<fieldset id="ctl"><legend>Управление</legend><label class="row"><span>Чувствительность камеры</span><output id="sensOut">100 %</output><input type="range" id="sens" min="0.4" max="2.4" step="0.1" value="1"></label><div class="shopLinks" style="grid-template-columns:1fr 1fr"><button class="b" id="optFollow" style="grid-column:auto">Помощь камеры: да</button><button class="b" id="optFlip" style="grid-column:auto">Вверх-вниз: обычно</button><button class="b" id="optHand" style="grid-column:auto">Ручник на экране: нет</button><button class="b" id="bringCar" style="grid-column:auto">Машину ко мне</button></div></fieldset>\n'+s[i:]
once("WASD движение, Shift бег, Space прыжок или ручник, F сесть или выйти, L фары, C смена камеры (после вида от первого лица — камера на водителя), I мультимедиа, M карта, F2 свободный полёт, Esc пауза. Для обзора веди мышью с зажатой кнопкой.",
 "WASD движение, Shift бег, Space прыжок или ручник, F сесть или выйти, R подать машину, L фары, C смена камеры (после вида от первого лица — камера на водителя), I мультимедиа, M карта, F2 свободный полёт, Esc пауза. Щёлкни по картинке — мышь поворачивает камеру без зажатой кнопки; если браузер не даёт, веди с зажатой. Колесо — ближе и дальше, Q и E поворачивают камеру. Геймпад: стики — идти и смотреть, курки — газ и тормоз, A прыжок или ручник, X сесть, Y вид, LB фары.")
once('<button id="go" class="b">Начать</button>','<button id="go" class="b">Начать</button><button id="toCtl" class="b" style="min-height:44px;text-align:center">Графика и управление</button>')
# the small map on a phone is only a map: no compass, no scale bar
once("this.playerIcon(v,q,mini);this.compass(v);this.scale(v)}","this.playerIcon(v,q,mini);if(!mini||!touch){this.compass(v);this.scale(v)}}")
open(D+'index.html','w',encoding='utf8').write(s);print('controls patched')
