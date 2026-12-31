// Poses in metres in car space. The same meshes and pivots serve both cameras.
function armVector(a,b){
 const [x,y,z]=b.map((v,i)=>v-a[i]),l=Math.hypot(x,y,z),q=[-z,0,x,l-y],n=Math.hypot(...q);
 return [n<1e-6?qx(Math.PI):q.map(v=>v/n),l]
}
function seatDriver(L,g,c,q,fp){
 const t=g.time||0,breathe=.003*Math.sin(t*1.95),lean=clamp(-c.ax*.005,-.05,.05);
 const add=(m,p,r,len=1)=>L.push({m,p:cabinPoint(c,q,p),q:qm(q,r),len});
 const hip=[-.386,.562+breathe,-.111],spine=qm(qx(-.111+lean),qz(clamp(c.ay*.005,-.05,.05)));
 const joint=a=>qv(spine,a).map((v,i)=>hip[i]+v);
 add('p_body',hip,spine);
 if(!fp)add('p_head',joint([0,.686,.021]),qm(qy(clamp(c.st*.78,-.44,.44)),qx(.018*Math.sin(t*1.7)+lean)));
 const turn=clamp(-c.st*14,-1.05,1.05),rim=qm(axisQ(MERCEDES.steerAxis,turn),qx(.278));
 for(const s of [-1,1]){
  const thigh=[hip[0]+s*.095,.53,-.105],r=qx(-1.59);
  add('p_thigh',thigh,r);add('p_shin',qv(r,[0,-.42,0]).map((v,i)=>v+thigh[i]),qx(-.59+(s>0?c.thr||0:0)*.05));
  const sh=joint([s*.20,.432,0]),hand=qv(rim,[s*.182,.016,-.009]).map((v,i)=>v+MERCEDES.steering[i]);
  const wrist=qv(rim,[s*.012,0,-.074]).map((v,i)=>v+hand[i]);
  const d=wrist.map((v,i)=>v-sh[i]),D=Math.hypot(...d),pole=[s*.32,-1,-.12],dot=pole.reduce((a,v,i)=>a+v*d[i],0)/(D*D);
  const out=pole.map((v,i)=>v-dot*d[i]),bend=Math.sqrt(Math.max(.00025,.284**2-(D/2)**2))/Math.hypot(...out);
  const el=sh.map((v,i)=>v+.52*d[i]+bend*out[i]);
  const [upper,l]=armVector(sh,el),[lower,h]=armVector(el,wrist);
  add('p_uarm',sh,upper,l/.285);add('forearm',el,lower,h/.26);
  add('hand_grip',wrist,qm(rim,qm(qx(-Math.PI/2),qy(s>0?Math.PI:0))));
 }
}
