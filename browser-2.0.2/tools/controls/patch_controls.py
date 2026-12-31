# 2.0.6 controls: hooks for controls.js, new button layout, settings in the menu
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
s=s[:a]+"""function hud(){const g=game,car=g.mode=='car',d=g.dist(),near=!car&&d<=3.6,far=!car&&d>14,cl=document.body.classList,put=(id,t)=>{const e=$(id+' span');if(e.textContent!==t)e.textContent=t};
 cl.toggle('car',car);cl.toggle('ped',Controls.pedals);cl.toggle('near',near);cl.toggle('far',far);cl.toggle('slow',car&&Math.abs(g.c.v)<1);
 put('#use',car?'Выйти':far?'Позвать':'Сесть');put('#jump',car?'Ручник':'Прыжок');$('#run').classList.toggle('on',g.runT);$('#lights').classList.toggle('on',g.lights);
 const h=$('#hint'),t=g.hold>.3?(G.parts.err?'Нет связи: участок карты не загрузился':'Загружаю участок карты…'):g.rim>0?'Край карты: дальше ещё не построено':g.out>0?'Отсюда не выбраться. Возвращаю назад':Controls.tipText||(near&&!touch?'F — сесть в Mercedes':'');if(h.textContent!=t)h.textContent=t;
 const s=$('#speed');s.hidden=!car||g.view===3;if(car)s.innerHTML=`<b>${Math.round(Math.abs(g.c.v)*3.6)}</b> км/ч <i>${g.c.v<-.3||g.c.thr<0?'R':'D'}</i>`;put('#view',g.view===3?'1-е лицо':'Вид');$('#fps').textContent=Math.round(fps)+' FPS'}"""+s[b:]
I=lambda d,k='':f'<svg{k} viewBox="0 0 24 24" aria-hidden="true"><path d="{d}"/></svg>'
once('<div id="btn" class="hud t"><button id="use">Сесть</button><button id="jump">Прыжок</button><button id="run">Бег</button><button id="lights">Фары</button><button id="view">Вид</button></div>',
 '<div id="btn" class="hud t"><button id="use">'+I('M3 13.5 5.2 8.6A2 2 0 0 1 7 7.4h10a2 2 0 0 1 1.8 1.2L21 13.5V18h-3v-1.7H6V18H3zM3.6 12.2h16.8M6.6 14.6h1.6M15.8 14.6h1.6')+I('M13 4h6v16h-6M15 12H4.500M8.500 8l-4 4 4 4',' class="in"')+'<span>Сесть</span></button>'
 '<button id="jump">'+I('M12 15V4M7 9l5-5 5 5M5 20h14')+I('M12 4.500a7.500 7.500 0 1 0 0 15 7.500 7.500 0 0 0 0-15zM10.300 15.800V8.400h2.600a2.200 2.200 0 0 1 0 4.400h-2.600M3.600 6.200a10.500 10.500 0 0 0 0 11.600M20.400 6.200a10.500 10.500 0 0 1 0 11.600',' class="in"')+'<span>Прыжок</span></button><button id="run">'+I('M5 5l6 7-6 7M13 5l6 7-6 7')+'<span>Бег</span></button>'
 '<button id="gas">'+I('M6 13l6-6 6 6M6 19l6-6 6 6')+'<span>Газ</span></button><button id="brk">'+I('M6 5l6 6 6-6M6 11l6 6 6-6')+'<span>Тормоз</span></button></div>'
 '<div id="side" class="hud t"><button id="view">'+I('M4 8h3.2l1.6-2.2h6.4L16.800 8H20v10.500H4zM12 10.200a2.900 2.900 0 1 0 0 5.800 2.900 2.900 0 0 0 0-5.800z')+'<span>Вид</span></button><button id="lights">'+I('M10 5.500c-4.500 0-7 2.600-7 6.500s2.500 6.500 7 6.500c1.700-4 1.700-9 0-13zM14 7.500l7-1.500M14.500 12H21M14 16.500l7 1.500')+'<span>Фары</span></button></div>')
i=s.index("#btn{right:calc(18px");j=s.index("#menu,#load,#bigmap{position:fixed",i)
s=s[:i]+"""#pad.far{box-shadow:inset 0 0 0 3px #c4ef8ecc}#pad::before,#pad::after{content:"";position:absolute;top:50%;width:9px;height:9px;margin-top:-5px;border:solid #ffffffb0;border-width:2.5px 2.5px 0 0;opacity:0}#pad::before{left:13px;transform:rotate(-135deg)}#pad::after{right:13px;transform:rotate(45deg)}.car.ped #pad::before,.car.ped #pad::after{opacity:1}
#btn{right:calc(16px + env(safe-area-inset-right));bottom:calc(22px + env(safe-area-inset-bottom));width:196px;height:204px;pointer-events:none!important}
#btn button,#side button{display:grid;place-content:center;justify-items:center;gap:2px;border-radius:50%;background:#0e1b20a8;box-shadow:0 0 0 1px var(--ln);font-size:11px;line-height:1.1;font-weight:600;padding:0;pointer-events:none;touch-action:none}#btn button{position:absolute}.play #btn button,.play #side button{pointer-events:auto}
#btn svg,#side svg{width:27px;height:27px;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}#btn button.on,#side button.on{background:#c4ef8ee6;color:#14240f}#btn button:active,#btn button.down{background:#c4ef8ed0;color:#14240f}
#btn #jump{right:0;bottom:0;width:88px;height:88px}#btn #run{right:100px;bottom:4px;width:66px;height:66px}#btn #use{right:9px;bottom:102px;width:70px;height:70px;visibility:hidden}.near #btn #use,.far #btn #use,.slow #btn #use{visibility:visible}.near #btn #use{background:#c4ef8ee6;color:#14240f}
#btn #gas,#btn #brk{display:none;width:88px;border-radius:26px}.car #btn #run{display:none}.car.ped #btn #gas{display:grid;right:0;bottom:0;height:122px}.car.ped #btn #brk{display:grid;right:100px;bottom:0;height:98px}
.car.ped #btn #jump{right:112px;bottom:110px;width:64px;height:64px}.car.ped #btn #use{right:12px;bottom:134px;width:64px;height:64px}
#side{right:calc(14px + env(safe-area-inset-right));top:calc(70px + env(safe-area-inset-top));display:none!important;gap:8px;pointer-events:none!important}.touch #side{display:grid!important}#side button{width:48px;height:48px;font-size:9.5px;gap:0}#side svg{width:22px;height:22px}
#side #driveOpen{position:static;min-height:0;border:0;padding:0;font-weight:600}#btn .in{display:none}.car #btn .in{display:block}.car #btn .in~svg,.car #btn #use svg:not(.in),.car #btn #jump svg:not(.in){display:none}
@media(orientation:portrait){.touch #speed{bottom:calc(238px + env(safe-area-inset-bottom))}.touch #hint{bottom:calc(238px + env(safe-area-inset-bottom));white-space:normal;text-align:center;width:max-content;max-width:88vw}.touch.car #hint{bottom:calc(304px + env(safe-area-inset-bottom))}}
@media(max-width:359px){#side{grid-auto-flow:column;direction:rtl}#btn{transform:scale(.84);transform-origin:100% 100%}#pad{transform-origin:0 100%;width:112px;height:112px}#knob{left:28px;top:28px;width:56px;height:56px}}
#ctl .row{display:grid;grid-template-columns:1fr auto;gap:2px 10px;align-items:center;font-size:14px;margin:0 0 9px}#ctl input{grid-column:span 2;width:100%;height:30px;margin:0;accent-color:var(--ac)}#ctl output{color:var(--dim);font-variant-numeric:tabular-nums}
"""+s[j:]
once("@media(max-height:430px){#btn{transform:scale(.86);transform-origin:100% 100%}#pad{transform-origin:0 100%}","@media(max-height:430px){#btn{transform:scale(.9);transform-origin:100% 100%}#side{grid-auto-flow:column;direction:rtl}")
i=s.index('<button id="info" class="b">Об игре</button>')
s=s[:i]+'<fieldset id="ctl"><legend>Управление</legend><label class="row"><span>Чувствительность камеры</span><output id="sensOut">100 %</output><input type="range" id="sens" min="0.4" max="2.4" step="0.1" value="1"></label><div class="shopLinks" style="grid-template-columns:1fr 1fr"><button class="b" id="optFollow" style="grid-column:auto">Помощь камеры: да</button><button class="b" id="optFlip" style="grid-column:auto">Вверх-вниз: обычно</button><button class="b" id="optPedals" style="grid-column:auto">Авто: педали</button><button class="b" id="bringCar" style="grid-column:auto">Машину ко мне</button></div></fieldset>\n'+s[i:]
once("WASD движение, Shift бег, Space прыжок или ручник, F сесть или выйти, L фары, C смена камеры (после вида от первого лица — камера на водителя), I мультимедиа, M карта, F2 свободный полёт, Esc пауза. Для обзора веди мышью с зажатой кнопкой.",
 "WASD движение, Shift бег, Space прыжок или ручник, F сесть или выйти, R подать машину, L фары, C смена камеры (после вида от первого лица — камера на водителя), I мультимедиа, M карта, F2 свободный полёт, Esc пауза. Щёлкни по картинке — мышь поворачивает камеру без зажатой кнопки; если браузер не даёт, веди с зажатой. Колесо — ближе и дальше, Q и E поворачивают камеру. Геймпад: стики — идти и смотреть, курки — газ и тормоз, A прыжок или ручник, X сесть, Y вид, LB фары.")
once('<button id="go" class="b">Начать</button>','<button id="go" class="b">Начать</button><button id="toCtl" class="b" style="min-height:44px;text-align:center">Графика и управление</button>')
once('.hud{position:fixed;opacity:0','.touch #menu small{display:block;padding-right:92px}.hud{position:fixed;opacity:0')
open(D+'index.html','w',encoding='utf8').write(s);print('controls patched')
