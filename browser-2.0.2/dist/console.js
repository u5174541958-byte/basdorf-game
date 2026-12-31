/* The display is a mesh, not a DOM layer. Pixels, touch and camera share this plane. */
const MBU={width:960,height:540,zoom:1,bright:1,dirty:true,stamp:0,buttons:[],files:[],track:0,msg:'',vol:.75,dim:false,phone:'contacts',contact:0,calling:false,callStart:0,reply:'',inbox:0,playlist:false,temperature:21,fan:2,ac:true,shuffle:false,repeat:false};
function displayFrame(c){
 const car=carQuaternion(c),q=qm(car,qm(qy(.105),qx(.19))),p=cabinPoint(c,car,[.048,.883,.596]);
 return {q,p,center:qv(q,[0,0,-.002]).map((v,i)=>v+p[i]),f:qv(q,[0,0,1]),r:qv(q,[1,0,0]),u:qv(q,[0,1,0])}
}
function displayCamera(c){
 const {center,f}=displayFrame(c),d=.243,half=Math.max(.098,.167*innerHeight/innerWidth);
 return {p:center.map((v,i)=>v-f[i]*d),f,fov:2*Math.atan(half/d),focus:center}
}
function driverCamera(c){
 const q=carQuaternion(c),p=cabinPoint(c,q,[.065,1.197,.489]),f=qv(q,[-.538,-.145,-.830]);
 return {p,f:f.map(v=>v/Math.hypot(...f)),fov:rad(60),focus:cabinPoint(c,q,[-.386,1.13,-.12])}
}
function displayXY(cam,c,x,y){
 const s=displayFrame(c),f=cam.f,rl=Math.hypot(f[2],f[0]);if(rl<.0001)return;
 const r=[f[2]/rl,0,-f[0]/rl],u=[f[1]*r[2],rl,-f[1]*r[0]],k=2*Math.tan(cam.fov/2)/innerHeight;
 const d=f.map((a,i)=>a+k*((x-innerWidth*.5)*r[i]+(innerHeight*.5-y)*u[i]));
 const dot=(a,b)=>a.reduce((t,v,i)=>t+v*b[i],0),v=s.center.map((a,i)=>a-cam.p[i]),t=dot(s.f,v)/dot(s.f,d);
 if(!(t>.12&&t<1.6))return;
 const p=d.map((a,i)=>a*t-v[i]),X=.5+dot(p,s.r)/.288,Y=.5-dot(p,s.u)/.162;
 if(X>=0&&X<=1&&Y>=0&&Y<=1)return[X*960,Y*540]
}
function renderDrivePanel(){MBU.dirty=true}
function initTexture(g){
 const gl=g.gl;g.screen=g.tex(20,gl.TEXTURE_2D,{clamp:1,nomip:1});
 gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA8,960,540,0,gl.RGBA,gl.UNSIGNED_BYTE,null);
 if(!MBU.canvas){MBU.canvas=document.createElement('canvas');MBU.canvas.width=960;MBU.canvas.height=540;MBU.ctx=MBU.canvas.getContext('2d',{alpha:false})}
 renderDrivePanel()
}
function updateConsole(g,cam){
 const m=MBU;if(!g.screen||!game)return;
 m.cam=cam;const now=performance.now(),car=game.mode==='car';
 if(m.car!==car){m.car=car;m.dirty=true}
 if(!m.dirty&&(!car||now-m.stamp<(DRIVE.panel?105:game.view===3?155:800)))return;
 m.stamp=now;m.dirty=false;drawConsole(m.ctx,car);
 const gl=g.gl;gl.activeTexture(gl.TEXTURE0+20);gl.bindTexture(gl.TEXTURE_2D,g.screen);
 gl.texSubImage2D(gl.TEXTURE_2D,0,0,0,gl.RGBA,gl.UNSIGNED_BYTE,m.canvas)
}
function musicTime(s){s=Number.isFinite(s)?Math.floor(s):0;return Math.floor(s/60)+':'+String(s%60).padStart(2,'0')}
function listen(){
 const a=MBU.audio;MBU.msg='';a.play().catch(()=>{MBU.msg='Нажмите ▶ или выберите другой файл';renderDrivePanel()})
}
const DRIVE_CONTACTS=[['Алекс','Увидимся у вокзала?'],['Лена','Заедешь в REWE?'],['Диспетчер','Добро пожаловать в Басдорф!']];
function nextTrack(){const m=MBU;if(m.repeat){m.audio.currentTime=0;listen()}else chooseTrack(m.shuffle&&m.files.length>1?m.track+1+Math.floor(Math.random()*(m.files.length-1)):m.track+1)}
function chooseTrack(i){
 const m=MBU,a=m.audio;if(!m.files.length)return $('#tracks').click();
 m.track=(i+m.files.length)%m.files.length;a.pause();if(m.url)URL.revokeObjectURL(m.url);
 m.url=URL.createObjectURL(m.files[m.track]);a.src=m.url;listen()
}
function drawConsole(x,car){
 const m=MBU,a=m.audio,cyan='#73e9c5',soft='#a4b9c9',fg='#f3f8ff',tab=DRIVE.tab,now=performance.now();
 m.buttons=[];
 function rect(X,Y,w,h,c,r=14){x.fillStyle=c;x.beginPath();x.roundRect(X,Y,w,h,r);x.fill()}
 function text(t,X,Y,size=24,color=fg,weight=550,align='left',max=900){x.fillStyle=color;x.textAlign=align;x.textBaseline='middle';x.font=(weight>=600?'bold ':'normal ')+size+'px Arial, DejaVu Sans, sans-serif';x.fillText(String(t),X,Y,max)}
 function hit(X,Y,w,h,fn){m.buttons.push({X,Y,w,h,fn})}
 function btn(t,X,Y,w,h,fn,active=false,size=25){rect(X,Y,w,h,active?'#145a75':'#1c344b');text(t,X+w/2,Y+h/2,size,active?cyan:fg,600,'center',w-18);hit(X,Y,w,h,fn)}
 function page(k){DRIVE.tab=k;m.picker=false;m.playlist=false}
 const grad=x.createLinearGradient(0,0,850,540);grad.addColorStop(0,'#172f35');grad.addColorStop(.58,'#101e29');grad.addColorStop(1,'#080e16');
 rect(0,0,960,540,car?grad:'#090b0e',0);if(!car)return;
 const speed=Math.round(Math.abs(game.c.v)*3.6),clock=new Date().toLocaleTimeString('ru-RU',{hour:'2-digit',minute:'2-digit'});
 text('BASDORF  /  CONNECT',23,36,17,cyan,730);text('•',210,35,22,soft);
 text(DRIVE.gear+'    '+speed+' км/ч',240,36,24);
 if(a&&!a.paused)text('♫   '+musicTime(a.currentTime),490,36,21,cyan);
 text(clock,704,36,25,fg,650,'right');
 btn(DRIVE.panel?'К дороге   ×':'Приблизить',742,7,202,56,closeDrivePanel,true,23);
 rect(18,73,924,2,'#25465d',0);
 // Larger road view with the turn cue readable from the driver's seat.
 if(!DRIVE.panel&&tab==='nav'&&maps){
  const c=game.c,v={x,w:960,h:462,k:1.55*m.zoom,cx:c.x,cz:c.z};
  x.save();x.translate(0,78);maps.ground(v);rect(0,0,960,462,'#03162b49',0);maps.names(v,true);drawDriveRoute(maps,v);
  if(navWaypoint)maps.icon(v,...navWaypoint,'way','#ffc964','',true);
  x.save();x.translate(480,231);x.rotate(c.yaw);x.beginPath();x.moveTo(0,-38);x.lineTo(26,27);x.lineTo(0,16);x.lineTo(-26,27);x.closePath();x.lineWidth=7;x.strokeStyle='#063c56';x.stroke();x.fillStyle=cyan;x.fill();x.restore();
  rect(14,329,932,117,'#071625ef',20);
  text(DRIVE.route.length?driveDistance(DRIVE.remaining):'Basdorf',42,387,53,cyan,700,'left',274);
  text(DRIVE.name?DRIVE.status:'Выбрать маршрут  ›',912,387,42,fg,650,'right',563);
  x.restore()
 }else if(tab==='home'){
  const c=game.c,playing=a&&!a.paused;
  rect(19,89,548,344,'#122a36',22);
  x.save();x.translate(28,98);x.beginPath();x.roundRect(0,0,530,215,16);x.clip();
  const v={x,w:530,h:215,k:m.zoom*.85,cx:c.x,cz:c.z};
  if(maps){maps.ground(v);rect(0,0,530,215,'#071b2850',0);maps.names(v,true);drawDriveRoute(maps,v)}
  x.save();x.translate(265,107);x.rotate(c.yaw);x.beginPath();x.moveTo(0,-20);x.lineTo(13,13);x.lineTo(0,7);x.lineTo(-13,13);x.closePath();x.fillStyle=cyan;x.fill();x.restore();x.restore();
  text(DRIVE.name||'Где поедем?',38,345,29,fg,650,'left',495);
  text(DRIVE.route.length?driveDistance(DRIVE.remaining)+' · '+DRIVE.status:'Выберите место на карте',38,385,22,soft,500,'left',495);
  hit(19,89,548,344,()=>page('nav'));
  rect(582,89,360,158,'#263b42',20);
  text('МУЗЫКА',601,115,17,cyan,700);
  text(m.files.length?m.files[m.track].name.replace(/\.[^.]+$/,''):'Моя медиатека',601,154,26,fg,650,'left',315);
  btn(playing?'Ⅱ':'▶',602,183,94,49,()=>m.files.length?(playing?a.pause():listen()):$('#tracks').click(),true,24);
  btn('Далее  ›',707,183,214,49,()=>page('media'),false,21);
  rect(582,260,360,173,'#182c36',20);
  text('САЛОН',601,286,17,cyan,700);
  text(m.temperature+'°',601,333,42,fg,650);text('Вентилятор '+m.fan,730,333,21,soft);
  btn('−',602,367,92,50,()=>m.temperature=Math.max(16,m.temperature-1),false,31);
  btn('+',705,367,92,50,()=>m.temperature=Math.min(30,m.temperature+1),false,30);
  btn('Климат',808,367,113,50,()=>{page('car');m.climate=true},false,19);
 }else if(tab==='phone'){
  btn('Контакты',20,90,280,56,()=>{m.phone='contacts';m.reply=''},m.phone==='contacts');
  btn('Сообщения',310,90,280,56,()=>{m.phone='messages';m.reply=''},m.phone==='messages');
  text('Виртуальная связь',930,119,20,soft,600,'right');
  if(m.calling){
   rect(22,164,916,260,'#192f38',22);text('Виртуальный звонок',480,200,23,cyan,600,'center');
   text(DRIVE_CONTACTS[m.contact][0],480,250,42,fg,700,'center');
   text(musicTime((Date.now()-m.callStart)/1000),480,301,26,soft,500,'center');
   btn('Завершить звонок',310,347,340,58,()=>{m.calling=false},true,24)
  }else if(m.phone==='contacts'){
   DRIVE_CONTACTS.forEach(([name],i)=>{const Y=162+i*89;rect(22,Y,916,78,'#172d38');rect(38,Y+13,52,52,'#315453',26);text(name[0],64,Y+39,27,cyan,700,'center');text(name,108,Y+39,28,fg,650);btn('Позвонить',734,Y+10,185,58,()=>{m.contact=i;m.calling=true;m.callStart=Date.now()},false,23)})
  }else{
   DRIVE_CONTACTS.forEach(([name,msg],i)=>{let Y=160+i*81;btn(name,22,Y,246,72,()=>{m.inbox=i;m.reply=''},m.inbox===i,24)});
   rect(282,160,658,272,'#192e39');text(DRIVE_CONTACTS[m.inbox][0],305,190,24,cyan,700);
   text(DRIVE_CONTACTS[m.inbox][1],305,234,25,fg,500,'left',606);
   text(m.reply?'Вы: '+m.reply:'Быстрый ответ (только в игре)',305,286,22,soft,500,'left',610);
   btn('Еду',303,344,188,65,()=>m.reply='Еду',false,24);btn('Позже',510,344,188,65,()=>m.reply='Позже',false,24);btn('Хорошо',716,344,203,65,()=>m.reply='Хорошо',false,24);
  }
 }else if(tab==='nav'){
  if(m.picker){
   text('Куда поедем?',32,119,33);btn('Назад',765,87,174,59,()=>m.picker=false);
   DRIVE_DEST.forEach(([name,X,Z],i)=>btn(name,26+i%2*460,161+Math.floor(i/2)*93,445,78,()=>{m.picker=false;navWaypoint=[X,Z];planDriveRoute(name,navWaypoint)},false,26))
  }else{
   x.save();x.translate(22,91);x.beginPath();x.roundRect(0,0,525,340,19);x.clip();
   const v={x,w:525,h:340,k:m.zoom*1.35,cx:game.c.x,cz:game.c.z},c=game.c;
   if(maps){maps.ground(v);rect(0,0,525,340,'#03213a48',0);maps.names(v,true);drawDriveRoute(maps,v);if(navWaypoint)maps.icon(v,...navWaypoint,'way','#ffc964','',true);maps.scale(v)}
   x.save();x.translate(262.5,170);x.rotate(c.yaw);
   x.beginPath();x.moveTo(0,-23);x.lineTo(15,16);x.lineTo(0,8);x.lineTo(-15,16);x.closePath();x.lineWidth=5;x.strokeStyle='#063c56';x.stroke();x.fillStyle=cyan;x.fill();x.restore();x.restore();
   btn('+',469,107,62,62,()=>m.zoom=Math.min(4,m.zoom*1.45),false,36);
   btn('−',469,179,62,62,()=>m.zoom=Math.max(.16,m.zoom/1.45),false,36);
   text(DRIVE.name||'Навигация',575,123,30,fg,640,'left',357);
   text(DRIVE.route.length?driveDistance(DRIVE.remaining):'Basdorf',575,183,48,cyan,650);
   text(DRIVE.status,575,225,22,soft,500,'left',356);if(DRIVE.route.length&&DRIVE.remaining>9)text('≈ '+Math.max(1,Math.ceil(DRIVE.remaining/500))+' мин · 30 км/ч',575,250,17,cyan,500,'left',356);
   btn('Куда поедем?',569,267,368,73,()=>m.picker=true,true,27);
   btn('Вся карта',569,353,181,73,()=>{closeDrivePanel();toggleMap()});
   btn('Сбросить',760,353,177,73,()=>{navWaypoint=null;clearDriveRoute();maps.drawMini(true)})
  }
 }else if(tab==='media'&&m.playlist){
  text('Медиатека',25,115,31);btn('Назад',756,88,181,54,()=>m.playlist=false);
  if(!m.files.length){text('Добавьте собственные аудиофайлы',30,203,28,soft);btn('Выбрать файлы',26,260,380,70,()=>$('#tracks').click(),true);btn('Spotify ↗',426,260,250,70,()=>window.open('https://open.spotify.com/','_blank','noopener,noreferrer'))}
  else{const start=Math.max(0,Math.min(m.listStart||0,Math.max(0,m.files.length-4)));m.listStart=start;
   m.files.slice(start,start+4).forEach((f,i)=>btn((start+i===m.track?'▶  ':'')+f.name.replace(/\.[^.]+$/,''),24,151+i*66,700,58,()=>{chooseTrack(start+i);m.playlist=false},start+i===m.track,23));
   btn('▲',740,151,192,58,()=>m.listStart=Math.max(0,start-4));btn('▼',740,217,192,58,()=>m.listStart=Math.min(Math.max(0,m.files.length-4),start+4));btn('Импорт +',740,283,192,58,()=>$('#tracks').click(),true,21);btn('Spotify ↗',740,349,192,58,()=>window.open('https://open.spotify.com/','_blank','noopener,noreferrer'),false,21);
  }
 }else if(tab==='media'){
  const ready=m.files.length>0,playing=a&&!a.paused;
  rect(25,92,266,244,'#103b54',22);
  for(let i=0;i<27;i++){const h=12+Math.abs(Math.sin(i*.48+(playing?now/435:0))*Math.cos(i*.12+(playing?now/720:0)))*140;rect(50+8*i,201-h/2,5,h,i<14?cyan:'#6ea4ff',3)}
  text(ready?(m.track+1)+'   /   '+m.files.length:'АУДИО',158,292,20,soft,600,'center');
  btn('⇄',43,309,108,36,()=>m.shuffle=!m.shuffle,m.shuffle,22);btn('↻',165,309,109,36,()=>m.repeat=!m.repeat,m.repeat,22);
  text(ready?m.files[m.track].name.replace(/\.[^.]+$/,'').slice(0,46):'Моя музыка',323,126,32,fg,650,'left',600);
  text(m.msg||(ready?(playing?'Воспроизведение':'На паузе'):'Выбери аудиофайлы на устройстве'),324,173,22,soft,500,'left',608);
  const dur=a?.duration||0,t=a?.currentTime||0;
  rect(325,209,589,8,'#385066',4);if(dur>0)rect(325,209,589*t/dur,8,cyan,4);
  hit(320,191,600,48,f=>{if(Number.isFinite(dur)&&dur>0)a.currentTime=f*dur});
  text(musicTime(t),324,241,20,soft);text(musicTime(dur),920,241,20,soft,500,'right');
  btn('I◀',325,267,123,70,()=>chooseTrack(m.track-1));
  btn(playing?'Ⅱ':'▶',460,267,132,70,()=>!ready?chooseTrack(0):playing?a.pause():listen(),true,30);
  btn('▶I',604,267,123,70,()=>chooseTrack(m.track+1));
  btn('Файлы +',739,267,185,70,()=>$('#tracks').click());
  btn('Медиатека',25,356,266,71,()=>{m.playlist=true;m.listStart=Math.max(0,m.track-1)});
  const volume=step=>{const desired=clamp(m.vol+step,0,1);a.volume=desired;m.vol=a.volume;a.muted=desired<.01;m.msg=Math.abs(m.vol-desired)>.01?'Громкость меняется кнопками устройства':''};
  btn('−',325,356,82,71,()=>volume(-.1),false,34);
  btn(a.muted?'Звук выключен':'Громкость   '+Math.round(m.vol*100)+' %',420,356,407,71,()=>{a.muted=!a.muted;if(!a.muted&&m.vol<.01)volume(.5)});
  btn('+',840,356,84,71,()=>volume(.1),false,34)
 }else if(tab==='car'){
  if(m.climate){
   text('Климат · симуляция',25,118,28);btn('Приборы',750,89,188,56,()=>m.climate=false);
   rect(25,160,440,267,'#182e39');text('Температура',45,197,23,soft);text(m.temperature+'°C',245,258,58,fg,700,'center');
   btn('−',45,340,181,63,()=>m.temperature=Math.max(16,m.temperature-1),false,32);btn('+',246,340,198,63,()=>m.temperature=Math.min(30,m.temperature+1),false,32);
   rect(482,160,456,267,'#182e39');text('Вентилятор',502,197,23,soft);
   for(let i=0;i<5;i++)btn(String(i),502+i*83,231,74,57,()=>m.fan=i,m.fan===i,23);
   btn(m.ac?'A/C ВКЛ':'A/C ВЫКЛ',502,340,414,63,()=>m.ac=!m.ac,m.ac,24);
  }else{
  const stats=[['Скорость',speed,'км/ч',speed/257],['Обороты',Math.round(DRIVE.rpm),'об/мин',DRIVE.rpm/7000],['Передача',DRIVE.gear,'АКПП',Number(DRIVE.gear.slice(1))/6||0],['Поездка',DRIVE.trip.toFixed(2),'км',DRIVE.trip%1]];
  stats.forEach(([name,value,unit,f],i)=>{const X=24+231*i;rect(X,99,215,221,'#132b40');text(name,X+18,139,23,soft);text(value,X+18,202,50,fg,630,'left',181);text(unit,X+18,253,22,soft);rect(X+18,286,178,6,'#35556d',3);if(f>0)rect(X+18,286,178*Math.min(f,1),6,cyan,3)});
  btn(game.lights?'Фары включены':'Включить фары',24,350,448,76,()=>game.act('lights'),game.lights);
  btn('Сброс км',487,350,216,76,()=>DRIVE.trip=0);btn('Климат',717,350,218,76,()=>m.climate=true,true);
  }
 }else{
  text('Яркость экрана',31,131,28);[.4,.65,.85,1].forEach((b,i)=>btn(Math.round(100*b)+'%',394+i*136,96,125,70,()=>m.bright=b,m.bright===b));
  text('Ночной режим с фарами',31,229,26);
  btn(m.dim?'Включён':'Выключен',593,194,336,70,()=>m.dim=!m.dim,m.dim);
  text('Камера в салоне',31,345,27);btn('За рулём',392,309,246,79,()=>{m.restore=3;game.yaw=game.c.yaw;game.pit=rad(12);closeDrivePanel()},m.restore===3);
  btn('На водителя',651,309,278,79,()=>{m.restore=4;closeDrivePanel()},m.restore===4)
 }
 if(DRIVE.panel||tab!=='nav'){rect(18,450,924,2,'#25465d',0);
 ;[['home','Обзор'],['nav','Карта'],['media','Музыка'],['phone','Связь'],['car','Авто'],['settings','Опции']].forEach(([id,label],i)=>{const X=18+i*155;btn(label,X,462,149,67,()=>page(id),tab===id,23);if(tab===id)rect(X+35,460,79,4,cyan,2)});
 }
 const dim=1-m.bright*(m.dim&&game.lights ? .7 : 1);if(dim)rect(0,0,960,540,'rgba(0,0,0,'+dim+')',0)
}
function hideDriveHUD(){$('#driveOpen').hidden=true}
function openDrivePanel(){
 if(!game||game.mode!=='car'||busy||bigOpen||DRIVE.panel||!run)return;
 MBU.restore=game.view;game.view=3;DRIVE.panel=true;run=false;
 if(!MBU.opened){MBU.opened=true;DRIVE.tab='home'}
 game.keys.clear();game.stick=[0,0];game.hand=false;knob(0,0);hideDriveHUD();
 document.body.classList.add('inConsole');store.set('live','');renderDrivePanel();consoleFrame(performance.now())
}
function consoleFrame(now){
 if(busy||!game||!DRIVE.panel||document.hidden)return;
 if(MBU.dirty||now-MBU.stamp>=110){
  game.pose();G.resize(1);G.frame(displayCamera(game.c),.001)
 }
}
function leaveConsole(){
 DRIVE.panel=false;document.body.classList.remove('inConsole');MBU.picker=false;
 game.view=MBU.restore;game.cp=null;game.keys.clear();game.stick=[0,0];game.hand=false;renderDrivePanel()
}
function closeDrivePanel(){
 if(!DRIVE.panel)return;leaveConsole();
 if($('#menu').hidden&&!bigOpen&&!busy){run=true;last=performance.now();$('#scene').focus();keep()}
}
function initDriveUI(){
 if(MBU.audio)return;
 const a=MBU.audio=new Audio();a.volume=MBU.vol;MBU.vol=a.volume;
 a.onended=nextTrack;a.onerror=()=>{MBU.msg='Не удалось открыть файл';renderDrivePanel()};
 a.onplay=a.onpause=a.onloadedmetadata=renderDrivePanel;
 $('#tracks').onchange=e=>{const files=Array.from(e.target.files);if(!files.length)return;
  MBU.files=files;e.target.value='';chooseTrack(0);renderDrivePanel()};
 $('#driveOpen').onclick=openDrivePanel;
 const scene=$('#scene');let tap=null;
 scene.addEventListener('pointerdown',e=>{
  if(!game||busy||!MBU.cam||game.mode!=='car'||(!DRIVE.panel&&(!run||game.view!==3||DEV.on)))return;
  const p=displayXY(MBU.cam,game.c,e.clientX,e.clientY);
  if(!p&&!DRIVE.panel)return;
  e.stopImmediatePropagation();e.preventDefault();
  tap=[e.pointerId,e.clientX,e.clientY,DRIVE.panel];try{scene.setPointerCapture(e.pointerId)}catch{}
 },true);
 scene.addEventListener('pointerup',e=>{
  if(!tap||tap[0]!==e.pointerId)return;const [,x,y,panel]=tap;tap=null;
  e.preventDefault();e.stopImmediatePropagation();
  if(Math.hypot(e.clientX-x,e.clientY-y)>22||panel!==DRIVE.panel)return;
  if(!panel){openDrivePanel();return}
  const p=displayXY(MBU.cam,game.c,x,y);if(!p){closeDrivePanel();return}
  const [X,Y]=p,b=MBU.buttons.find(b=>X>=b.X&&X<=b.X+b.w&&Y>=b.Y&&Y<=b.Y+b.h);
  if(b){b.fn((X-b.X)/b.w);renderDrivePanel()}
 },true);
 scene.addEventListener('pointercancel',()=>tap=null,true);
 $('#driveDemo').onclick=async()=>{await travelTo(...G.J.start,G.J.car);if(!busy){game.enter();game.view=3;game.cp=null;hud();keep()}};
}
