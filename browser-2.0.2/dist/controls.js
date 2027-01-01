// BASDORF 2.0.7 - controls: four arrow keys in the car (left, right, brake, gas), a stick on foot, a soft camera, mouse look without a held button,
// zoom with wheel or two fingers, gamepad, settings that stay on this device, the car comes when it is called.
const Controls=(()=>{
 const S={sens:1,flip:0,hand:0,follow:1,zoom:1},axis=[0,0],B={id:null,x:0,y:0,hx:0,hy:0},P=new Map(),H=new Map(),was={};
 let lx=0,ly=0,soft=26,gas=0,brake=0,wantGas=0,wantBrake=0,wantTurn=0,steer=0,held=0,turn0=0,mode0='',panel=0,sum=()=>{},padGas=0,padBrake=0,padHand=false,padRun=false,sprint=false,text='',left=0,fails=0,locked=false,quiet=false,back=0,dirty=0,shown={};
 const num=(v,a,b,d)=>v!==null&&v!==''&&Number.isFinite(+v)?Math.min(b,Math.max(a,+v)):d,rise=m=>m<=0?0:Math.pow(Math.min(1,m),1.35),clip=v=>Math.max(-160,Math.min(160,v||0));
 function load(){try{const q=JSON.parse(store.get('ctl')||'{}');S.sens=num(q.sens??1,.4,2.4,1);S.zoom=num(q.zoom??1,.55,1.9,1);S.flip=q.flip?1:0;S.hand=q.hand?1:0;S.follow=q.follow===0?0:1;shown=q.shown||{}}catch(e){}}
 const save=()=>store.set('ctl',JSON.stringify({...S,shown}));
 const tip=(t,s=4)=>{text=t;left=s},once=(k,t,s)=>{if(shown[k])return;shown[k]=1;tip(t,s);save()};
 const cabin=()=>game.mode==='car'&&game.view>2;
 // ---- camera: every wish to turn is collected and paid out over a few frames, so uneven touch reports do not jerk
 function look(dx,dy,k){lx+=dx*k*S.sens;ly+=dy*k*.8*S.sens*(S.flip?-1:1)}
 function zoom(k){if(cabin()||game.view===3)return;S.zoom=Math.min(1.9,Math.max(.55,S.zoom*k));dirty=1}
 // ---- the stick: round dead zone, gentle start, full speed before the edge; beyond the ring the walk becomes a run
 function stick(x,y,R){
  const l=Math.hypot(x,y)/R;sprint=l>1.3;if(l<.12)return[0,0];const m=rise((l-.12)/.78);return[x/R/l*m,-y/R/l*m]
 }
 // ---- the arrow keys: a short tap is a small correction, a held key runs up to what the tyres hold at this speed, a released one comes back by itself
 function ramp(dir,v,dt){
  if(dir!==turn0){turn0=dir;held=0}held+=dt;const k=Math.min(1,Math.max(0,(v-4)/20));
  if(!dir)steer=mv(steer,0,dt*(4.4-1.2*k));
  else if(steer*dir<0)steer=mv(steer,0,dt*6.5);
  else steer=mv(steer,dir,dt*(3.5-1.7*k)*(.5+.5*Math.min(1,held/.16)));
  const at=f=>Math.min(33*Math.PI/180,Math.atan(9.03*CAR.L*f/Math.max(v*v,1)));return steer*Math.min(.998,at(.92)/at(1.12))
 }
 function bind(){
  load();const vw=$('#scene'),pad=$('#pad'),mouse=e=>e.pointerType==='mouse',put=()=>{pad.style.transform=`translate(${B.x-B.hx}px,${B.y-B.hy}px)`};
  const push=e=>{const R=pad.offsetWidth*.40;let x=e.clientX-B.x,y=e.clientY-B.y,l=Math.hypot(x,y);const far=R*1.75;
   if(l>far){const q=1-far/l;B.x+=x*q;B.y+=y*q;x-=x*q;y-=y*q;l=far;put()}            // the ring follows the finger
   const q=l>R?R/l:1;knob(x*q,y*q);game.stick=stick(x,y,R);pad.classList.toggle('far',sprint)};
  vw.addEventListener('contextmenu',e=>e.preventDefault());
  vw.addEventListener('pointerdown',e=>{if(!run)return;e.preventDefault();more(false);try{vw.setPointerCapture(e.pointerId)}catch(_){}
   if(!mouse(e)&&B.id===null&&game.mode==='foot'&&e.clientX<innerWidth*.42&&e.clientY>innerHeight*.38){
    B.id=e.pointerId;pad.classList.add('on');const r=pad.getBoundingClientRect();B.hx=r.left+r.width/2;B.hy=r.top+r.height/2;const near=Math.hypot(e.clientX-B.hx,e.clientY-B.hy)<r.width*.6;B.x=near?B.hx:e.clientX;B.y=near?B.hy:e.clientY;put();push(e)
   }else{P.set(e.pointerId,[e.clientX,e.clientY,performance.now()]);if(mouse(e)&&e.button===0)lock(vw)}});
  vw.addEventListener('pointermove',e=>{if(e.pointerId===B.id){push(e);return}const p=P.get(e.pointerId);if(!p||!run)return;const dx=e.clientX-p[0],dy=e.clientY-p[1],t=performance.now();
   if(P.size===2&&!mouse(e)){let o=null;for(const[k,q]of P)if(k!==e.pointerId)o=q;const a=Math.hypot(p[0]-o[0],p[1]-o[1]),b=Math.hypot(e.clientX-o[0],e.clientY-o[1]);if(a>30&&b>30)zoom(a/b)}
   else if(!locked){const v=Math.hypot(dx,dy)/Math.max(6,t-p[2]);soft=mouse(e)?60:26;game.look(dx,dy,rad(mouse(e)?.29:Math.min(.44,Math.max(.29,145/Math.max(300,Math.min(innerWidth,innerHeight*1.2))))*(.82+.55*Math.min(1,v/1.5))))}
   p[0]=e.clientX;p[1]=e.clientY;p[2]=t});
  const up=e=>{if(e.pointerId===B.id)drop();P.delete(e.pointerId)};for(const n of['pointerup','pointercancel','lostpointercapture'])vw.addEventListener(n,up);
  vw.addEventListener('wheel',e=>{if(!run||DEV.on)return;e.preventDefault();zoom(Math.pow(1.0011,e.deltaY*(e.deltaMode?16:1)))},{passive:false});
  // mouse look without holding a button, where the browser allows it; otherwise dragging works as before
  document.addEventListener('pointerlockerror',()=>{fails++});
  document.addEventListener('mousemove',e=>{if(locked&&run){soft=60;game.look(clip(e.movementX),clip(e.movementY),rad(.13))}});
  document.addEventListener('pointerlockchange',()=>{const on=document.pointerLockElement===vw;if(on){locked=true;P.clear();once('lock','Мышь поворачивает камеру · Esc — меню',5)}else if(locked){locked=false;if(!quiet&&run&&!bigOpen&&!DRIVE.panel)setPause(true);quiet=false}});
  // buttons
  const tap=(s,f)=>$(s).addEventListener('pointerdown',e=>{e.preventDefault();e.stopPropagation();if(run)f(e)});
  tap('#use',()=>use());tap('#more',()=>more(!panel));
  const pick=(q,f)=>tap(q,()=>{panel=6;f()});pick('#lights',()=>game.act('lights'));pick('#view',()=>game.act('view'));tap('#call',()=>{more(false);bring()});
  // keys by side: a thumb that slides from one key to its neighbour switches without being lifted; the whole corner of the screen belongs to the keys
  const side={left:'turn',right:'turn',brk:'go',gas:'go',hand:'',jump:''},K={};for(const n in side)K[n]=$('#'+n);
  sum=()=>{const v=new Set(H.values()),car=game.mode==='car';wantTurn=car?+v.has('right')-+v.has('left'):0;wantGas=car&&v.has('gas')?1:0;wantBrake=car&&v.has('brk')?1:0;game.hand=car&&v.has('hand');for(const n in K)K[n].classList.toggle('down',v.has(n))};
  const roll=(n,x)=>{if(!side[n])return n;const[a,b]=side[n]==='turn'?['left','right']:['brk','gas'],m=(K[a].getBoundingClientRect().right+K[b].getBoundingClientRect().left)/2;return x<m+(n===a?6:-6)?a:b};
  for(const n in K){const b=K[n];
   b.addEventListener('pointerdown',e=>{e.preventDefault();e.stopPropagation();if(!run)return;try{b.setPointerCapture(e.pointerId)}catch(_){}H.set(e.pointerId,n);if(n==='jump')game.act('jump');more(false);sum()});
   b.addEventListener('pointermove',e=>{const o=H.get(e.pointerId);if(!o)return;const q=roll(o,e.clientX);if(q!==o){H.set(e.pointerId,q);sum()}});
   for(const m of['pointerup','pointercancel','lostpointercapture'])b.addEventListener(m,e=>{if(H.delete(e.pointerId))sum()})}
  if(touch){const d=$('#driveOpen'),t=$('#timeOfDay'),sd=$('#side');d.textContent='Медиа';sd.append(d);if(t){t.style.cssText='';sd.append(t);t.addEventListener('pointerdown',()=>{panel=6})}}
  // settings in the menu
  const show=()=>{$('#sens').value=S.sens;$('#sensOut').textContent=Math.round(S.sens*100)+' %';$('#optFlip').textContent='Вверх-вниз: '+(S.flip?'наоборот':'обычно');$('#optHand').textContent='Ручник на экране: '+(S.hand?'да':'нет');$('#optHand').hidden=!touch;$('#optFollow').textContent='Помощь камеры: '+(S.follow?'да':'нет')};
  $('#sens').addEventListener('input',e=>{S.sens=num(e.target.value,.4,2.4,1);show();save()});
  const flip=(id,k)=>{$(id).onclick=()=>{S[k]=S[k]?0:1;show();save();hud()}};flip('#optFlip','flip');flip('#optHand','hand');flip('#optFollow','follow');
  $('#toCtl').onclick=()=>$('#q').closest('fieldset').scrollIntoView({behavior:'smooth',block:'start'});
  $('#bringCar').onclick=()=>{if(busy)return;setPause(false);$('#go').textContent='Продолжить';if(game.mode==='car')tip('Ты уже в машине',3);else bring()};show()
 }
 function drop(){B.id=null;sprint=false;if(game)game.stick=[0,0];knob(0,0);const p=$('#pad');p.style.transform='';p.classList.remove('far','on')}
 // the rare buttons live behind one button and fold away again by themselves
 function more(on){panel=on?6:0;document.body.classList.toggle('more',!!on);$('#more').setAttribute('aria-expanded',on?'true':'false')}
 function lock(vw){if(locked||fails>2||cabin()||!vw.requestPointerLock)return;try{const q=vw.requestPointerLock();if(q&&q.catch)q.catch(()=>{fails++})}catch(e){fails++}}
 // F or the round button: get in, get out, or call the car when it is far away
 function use(){const g=game;if(g.mode==='foot'&&g.dist()>3.6){if(g.dist()>14)bring();return}g.act('use');if(g.mode==='car'&&touch)once('arrows','Слева поворот, справа тормоз и газ',5)}
 // the car drives up: nearest free place on the right-hand lane of a street (lanes.bin: middle of the carriageway, direction, half width)
 let lanes=null;
 function bring(){const g=game;if(g.mode!=='foot')return;if(!lanes){lanes=fetch((G.J.dir||'')+'lanes.bin').then(r=>{if(!r.ok)throw Error('lanes');return r.arrayBuffer()}).then(b=>{lanes=new DataView(b);place()}).catch(()=>{lanes=null;tip('Не вышло подать машину: нет связи',4)});return}
  if(lanes.getInt16)place()}
 function place(){const g=game,p=g.p,Q=g.S,D=lanes,L=[];
  for(let o=0;o<D.byteLength;o+=6){const x=D.getInt16(o,true)/16,z=D.getInt16(o+2,true)/16,d=hyp(x-p.x,z-p.z);if(d>95)continue;const a=D.getUint8(o+4)/256*TAU2,h=D.getUint8(o+5)/20;
   for(const t of[a,a+Math.PI]){const s=Math.sin(t),c=Math.cos(t),w=h>2.2?h*.5:0,X=x+c*w,Z=z-s*w;L.push([hyp(X-p.x,Z-p.z)+(h>2.2?0:3),X,Z,t])}}
  L.sort((a,b)=>a[0]-b[0]);
  for(const[d,x,z,t]of L){if(d<3.2||!g.inside(x,z,-4)||!G.parts.ready(x,z,8))continue;const s=Math.sin(t),c=Math.cos(t);let ok=true;
   for(const u of[-2.2,-.75,.75,2.2,3.7,5.2]){const X=x+s*u,Z=z+c*u,y=G.ground(X,Z);if(!Q.free(X,Z,1.02,y+.3,y+1.5)){ok=false;break}}if(!ok)continue;
   Object.assign(g.c,{x,z,y:G.ground(x,z),yaw:wrap(t),vx:0,vz:0,r:0,st:0,v:0,thr:0,brk:0});tip('Машина ждёт на улице, '+Math.round(g.dist())+' м',4);hud();return true}
  tip('Рядом нет свободной улицы. Подойди ближе к дороге',5);return false
 }
 // ---- gamepad with the standard layout
 function poll(dt){let q=null;try{for(const p of(navigator.getGamepads&&navigator.getGamepads())||[])if(p&&p.connected&&p.mapping==='standard'){q=p;break}}catch(e){}
  axis[0]=axis[1]=padGas=padBrake=0;padHand=false;if(!q){padRun=false;return}
  const v=i=>q.buttons[i]?q.buttons[i].value||+q.buttons[i].pressed:0,hit=i=>{const n=v(i)>.5,o=was[i];was[i]=n;return n&&!o},ax=(i,j)=>{const x=q.axes[i]||0,y=q.axes[j]||0,l=Math.hypot(x,y);if(l<.16)return[0,0];const m=Math.pow(Math.min(1,(l-.16)/.8),1.5);return[x/l*m,y/l*m]};
  const a=hit(0),x=hit(2),y=hit(3),lb=hit(4),map=hit(8),start=hit(9),l3=hit(10);
  if(start&&!busy&&!DRIVE.panel){if(bigOpen)toggleMap();else setPause(run);return}
  if(!run){if(a&&!busy&&!bigOpen&&!$('#menu').hidden)$('#go').click();return}
  if(map){toggleMap();return}
  const L=ax(0,1),R=ax(2,3),car=game.mode==='car';axis[0]=L[0];axis[1]=car?0:-L[1];if(R[0]||R[1]){soft=45;lx+=R[0]*2.9*dt*S.sens;ly+=R[1]*1.9*dt*S.sens*(S.flip?-1:1);game.idle=0}
  if(l3)padRun=!padRun;if(Math.hypot(...L)<.1)padRun=false;padGas=car?v(7):0;padBrake=car?v(6):0;padHand=car&&(v(0)>.5||v(5)>.5);if(!car&&a)game.act('jump');if(x)use();if(y)game.act('view');if(lb)game.act('lights')
 }
 // ---- once per picture, also while the game is paused
 function tick(dt){if(!game)return;if(locked&&(!run||bigOpen||DRIVE.panel||cabin())){quiet=true;document.exitPointerLock()}if(!run&&(H.size||B.id!==null||P.size||panel)){H.clear();P.clear();drop();sum();more(false)}poll(dt);if(dirty&&!P.size&&(dirty+=dt)>2){dirty=0;save()}}
 function frame(g,dt){
  left=Math.max(0,left-dt);if(panel&&(panel-=dt)<=0)more(false);
  if(g.mode!==mode0){mode0=g.mode;H.clear();sum();drop();steer=turn0=0}                                     // nothing stays pressed when one gets in or out
  gas=mv(gas,wantGas,dt*3.4);brake=mv(brake,wantBrake,dt*6);if(touch&&g.mode==='car')g.stick=[ramp(wantTurn,Math.abs(g.c.v),dt),0];
  const K=g.keys;if(!DEV.on&&(K.has('KeyQ')||K.has('KeyE'))){soft=30;lx+=((K.has('KeyE')?1:0)-(K.has('KeyQ')?1:0))*1.9*dt*S.sens;g.idle=0}
  // walking with one thumb: the camera swings to the side one walks to
  if(S.follow&&touch&&g.mode==='foot'&&g.view<3&&B.id!==null&&!P.size&&g.idle>.6&&g.stick[1]>-.4)g.yaw=wrap(g.yaw+g.stick[0]*Math.abs(g.stick[0])*1.45*dt*Math.min(1,(g.idle-.6)*2));
  if(lx||ly){const a=1-Math.exp(-dt*soft),x=lx*a,y=ly*a;lx-=x;ly-=y;if(Math.abs(lx)+Math.abs(ly)<2e-5)lx=ly=0;g.turn(x,y)}
 }
 // where the camera behind the car wants to look: into the bend, and backwards when one has been reversing for a moment
 function chase(g,dt){const c=g.c,v=c.v,s=Math.abs(v);back=v<-.9?back+dt:v>.5?0:back;if(g.idle<(S.follow?touch?.5:1.1:1.75)||s<1.2)return null;if(!S.follow)return[c.yaw,2.6];const r=back>.8;return[wrap(c.yaw+(r?Math.PI:c.st*.5*Math.min(1,s/7))),r?3.2:2.5+Math.min(2,s*.12)]}
 // an upright phone sees too little to the sides: widen the picture there
 const wide=f=>{const a=innerWidth/Math.max(1,innerHeight);return a>=.8?f:Math.min(rad(86),2*Math.atan(Math.tan(f/2)*.8/a))};
 return{S,axis,bind,look,frame,tick,chase,wide,tip,use,bring,stick,get gas(){return Math.max(gas,padGas)},get brake(){return Math.max(brake,padBrake)},get hand(){return padHand},get sprint(){return sprint||padRun},get zoom(){return S.zoom},get tipText(){return left>0?text:''},get parking(){return!!S.hand},get steer(){return steer},
  first(){if(touch)once('walk7','Слева идёшь, справа смотришь. Потяни дальше — побежишь',6)}}
})();
