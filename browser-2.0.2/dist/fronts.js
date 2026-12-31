// BASDORF 1.9.5. All changes are selected by offline chunk/vertex ID or named survey object.
function frontSigns(c){
 const g=c.getContext('2d'),w=c.width;
 g.fillStyle='#ffcf10';g.fillRect(0,0,w,w);
 const label=(s,x,y,px,col,width,italic=false)=>{
  g.font=(italic?'italic ':'')+'bold '+px+'px Arial, sans-serif';g.textAlign='center';g.fillStyle=col;
  g.fillText(s,x,y,width)
 };
 g.save();g.textAlign='center';g.font='italic bold 368px Arial, DejaVu Sans, sans-serif';g.lineJoin='round';
 g.strokeStyle='#b52017';g.lineWidth=37;g.strokeText('Netto',621,391,1080);
 g.fillStyle='#b52017';g.fillRect(83,393,1078,19);g.fillStyle='#ffce14';g.fillText('Netto',621,391,1080);
 label('Marken-Discount',769,526,103,'#b52017',842,true);g.restore();
 label('Mo – Sa    7 – 20 Uhr',626,738,110,'#a71812',1100);
 g.fillStyle='#f6f5eb';g.fillRect(0,800,1254,454);
 label('SKATEANLAGE',442,926,107,'#182c35',760);label('THE LOOP   /   BASDORF',442,1011,56,'#315565',780);
 for(let i=0;i<5;i++){g.fillStyle=i===0?'#b62d21':'#374952';g.fillRect(74,1052+i*33,700-i%3*49,10)}
 g.fillStyle='#ce241f';g.fillRect(850,820,400,430);label('FRISCH',1048,948,81,'white',380);label('JEDEN',1048,1051,84,'white',380);label('TAG!',1048,1170,112,'#ffde32',380)
}
async function loadFronts(G,map){
 const gl=G.gl,dir=map.dir||'',read=async f=>{const r=await fetch(dir+f);if(!r.ok)throw Error('Фасады '+f);return r};
 const [data,...images]=await Promise.all([read('fronts.json').then(r=>r.json()),...['home-atlas.png','landmark-atlas.png','brick-cc0.jpg','streets/meshy-gates.png','streets/meshy-frame.png'].map(async f=>G.img(await(await read(f)).blob()))]);
 G.districts=await read('districts.json?v=15').then(r=>r.json());
 G.facades=data;
 const [route,roof]=await Promise.all([read('prenzlauer/route.json').then(r=>r.json()),read('prenzlauer/roof.webp').then(r=>r.blob()).then(b=>G.img(b))]);
 G.avenue=route;
 const target=gl.TEXTURE_2D_ARRAY,S=1254,cv=document.createElement('canvas');cv.width=cv.height=S;
 G.tex(21,target,{clamp:1,an:4});gl.texStorage3D(target,11,gl.SRGB8_ALPHA8,S,S,8);
 for(let i=0;i<4;i++){
  if(i===2)cv.getContext('2d').drawImage(images[i],0,0,S,S);
  if(i===3)frontSigns(cv);
  gl.texSubImage3D(target,0,0,0,i,S,S,1,gl.RGBA,gl.UNSIGNED_BYTE,i<2?images[i]:cv)
 }
 gl.texSubImage3D(target,0,0,0,4,S,S,1,gl.RGBA,gl.UNSIGNED_BYTE,roof);
 G.drop(roof);avenueSigns(cv,route);
 gl.texSubImage3D(target,0,0,0,5,S,S,1,gl.RGBA,gl.UNSIGNED_BYTE,cv);
 districtSigns(cv,G);gatePanels(cv,images[3],images[4]);gl.texSubImage3D(target,0,0,0,6,S,S,1,gl.RGBA,gl.UNSIGNED_BYTE,cv);
 if(typeof OldTown!=='undefined'){
  OldTown.atlas(cv);gl.texSubImage3D(target,0,0,0,7,S,S,1,gl.RGBA,gl.UNSIGNED_BYTE,cv);
 }
 gl.generateMipmap(target);for(const im of images)G.drop(im);cv.width=cv.height=1
}
function patchFronts(b,ix,part){
 if(!part)return;
 const U=new Uint8Array(b);
 for(const [m,runs] of Object.entries(part))for(const [a,n] of runs){
  if(m==='hide'){ix.fill(0,a*3,(a+n)*3);continue}
  for(let j=a;j<a+n;j++)U[j*20+11]=Number(m)
 }
}
// Quad UV coordinates are carried through the survey mesh builder. Local +u points right when viewed from outside.
function buildingFrame(tri,x,z,nx,nz){
 const point=(u,y,v)=>[x-u*nz+v*nx,y,z+u*nx+v*nz];
 function quad(A,B,C,D,n,m,col,uv=[0,0,1,1]){
  const [l,t,r,b]=uv;
  tri.push([m,...col,...n,...A,...B,...C,l,t,r,t,r,b],[m,...col,...n,...A,...C,...D,l,t,r,b,l,b])
 }
 const face=(l,r,b,t,d,m,uv,col=[240,240,240])=>quad(point(l,t,d),point(r,t,d),point(r,b,d),point(l,b,d),[nx,0,nz],m,col,uv);
 const box=(l,r,b,t,d,depth,col,m=64)=>{
  const e=d-depth;
  face(l,r,b,t,d,m,undefined,col);
  quad(point(l,t,e),point(l,t,d),point(l,b,d),point(l,b,e),[nz,0,-nx],m,col);
  quad(point(r,t,d),point(r,t,e),point(r,b,e),point(r,b,d),[-nz,0,nx],m,col);
  quad(point(l,t,e),point(r,t,e),point(r,t,d),point(l,t,d),[0,1,0],m,col);
  quad(point(l,b,d),point(r,b,d),point(r,b,e),point(l,b,e),[0,-1,0],m,col);
  quad(point(r,t,e),point(l,t,e),point(l,b,e),point(r,b,e),[-nx,0,-nz],m,col)
 };
 return {point,box,face,quad}
}
function unitUV(id,pad=.003){const u=id%4*.25,v=Math.floor(id/4)*.25;return [u+pad,v+pad,u+.25-pad,v+.25-pad]}
function smallFront(row){
 const [x,z,nx,nz,L,g,H,area,mat,s]=row,tri=[],{box,face}=buildingFrame(tri,x,z,nx,nz);
 const util=area<50||H<2.5,dbl=util&&L>=2.95&&area>=12;
 const w=dbl?Math.min(2.85,L-.45):1.01,h=Math.min(H-.13,dbl?2.16:2.08);
 const style=dbl?(mat===110?6:4+s%2):util?14:12+s%2;
 const uv=unitUV(style);if(!dbl){uv[0]+=.058;uv[2]-=.058}
 const trim=mat===110?[90,73,55]:[191,192,185],dark=[56,57,55],offset=L>5.1?-.22*L:0;
 function opening(mid,w,b,h,uv,m){
  const l=mid-w/2,r=mid+w/2;
  box(l-.045,r+.045,b-.03,b+h+.05,.028,.052,dark);
  face(l,r,b,b+h,.044,m,uv);
  box(l-.058,l,b,b+h+.05,.082,.08,trim);box(r,r+.058,b,b+h+.05,.082,.08,trim);
  box(l-.06,r+.06,b+h,b+h+.065,.097,.097,trim);
  box(l-.072,r+.072,b-.055,b+.005,.128,.145,[149,148,142])
 }
 opening(offset,w,g-.03,h,uv,112);
 if(L>5.1&&H>2.18)opening(L*.255,util?.95:1.28,g+(util?1.09:.79),util?.77:1.18,unitUV(s%4),120);
 if(!util&&L>8&&H>4.94)for(let a of [-.29,0,.29])opening(a*L,1.15,g+3.45,1.19,unitUV((s+1)%4),120);
 if(tri.some(t=>t[7]<500&&t[9]<500||t[10]<500&&t[12]<500||t[13]<500&&t[15]<500))return null;
 return {tri}
}
// 1.9.25. Spot positions in the same local frames as the fascia and brick side wall.
// Front is +Z-ish, u is positive toward the entrance on the right, d is outwards.
const nettoFrontFrame=[-153.258,655.603,.32178,.94681];
const nettoSideFrame=[-150.574,630.282,.94766,-.31934];
const nettoPosts=[[-11.9,19,-1.37],[12.2,32,-1.40]];
const nettoSconces=[[16.38,1.96,.21],[10.24,2.52,.47],[-16.65,2.55,.47]];
function nettoPosition(frame,u,h,d){
 const [x,z,nx,nz]=frame;
 return [x-u*nz+d*nx,h,z+u*nx+d*nz]
}
function nettoLighting(){
 const out=[];
 for(const [u,v,y] of nettoPosts)out.push([...nettoPosition(nettoFrontFrame,u,y+5.73,v),18]);
 for(const [u,h,d] of nettoSconces)out.push([...nettoPosition(nettoSideFrame,u,h-.06,d+.10),u>15?19:17]);
 for(const u of [5.15,7.23,9.12])out.push([...nettoPosition(nettoFrontFrame,u,2.69,.67),16]);
 return out
}
function nettoDetails(tri,near){
 const front=buildingFrame(tri,...nettoFrontFrame),side=buildingFrame(tri,...nettoSideFrame);
 const iron=[53,57,60],alum=[153,155,152],cream=[214,202,182];
 // Warm pool on the left side of the car park and a quieter neutral one behind it.
 for(const [u,v,h] of nettoPosts){
  front.box(u-.067,u+.067,h-.17,h+5.88,v+.067,.134,iron,66);
  front.box(u-.145,u+.145,h-.12,h+.24,v+.145,.29,alum);
  front.box(u-.343,u+.343,h+5.79,h+5.94,v+.23,.46,iron,66);
  front.box(u-.31,u+.31,h+5.718,h+5.79,v+.206,.412,u<0?[255,192,103]:[255,237,196],136);
 }
 // Short pale render return at the corner, then the brick wall, lit glazed
 // side exit and service cabinet. Visible details only; keep shop collision intact.
 side.box(16.9,23.12,-1.23,3.43,.123,.092,[217,211,198],109);
 side.box(16.9,23.12,-1.24,-.69,.144,.063,[98,97,88]);
 side.box(19.32,20.78,-.26,1.86,.19,.09,iron,66);
 side.face(19.39,20.71,-.19,1.79,.205,67,undefined,[62,71,78]);
 side.box(19.27,20.84,-.299,-.231,.26,.145,alum,66);
 side.box(9.46,11.02,-1.13,2.45,.17,.126,iron);
 side.face(9.555,10.925,-.831,2.34,.192,137,[.387,.103,.461,.241]);
 side.box(9.45,11.03,-1.14,-.877,1.58,1.51,[165,161,152],119);
 side.box(-17.25,-16.05,-1.04,1.21,.213,.16,[177,180,177],66);
 // Small kerb with herringbone joints at the side door.
 if(near){
  for(let i=0;i<8;i++){
   const h=.29+i*.18;
   side.box(9.475,11.012,-.88,-.874,h,.009,[91,87,79]);
   for(let j=0;j<4;j++){
    const u=9.59+j*.367+(i%2)*.173;
    side.box(u,u+.009,-.881,-.874,h,.18,[96,94,83]);
   }
  }
 }
 for(const [u,h,d] of nettoSconces){
  side.box(u-.185,u+.185,h+.028,h+.103,d+.06,d+.02,iron,66);
  side.box(u-.137,u+.137,h-.042,h+.037,d+.046,.114,u>15?[255,187,86]:[255,232,181],136)
 }
 if(!near)return;
 // Head rail, push bar, mullions and green emergency light, as seen through glass.
 for(const u of [9.51,10.97])side.box(u-.043,u+.043,-.91,2.407,.225,.07,alum,66);
 for(const h of [-.866,1.405,2.34])side.box(9.55,10.93,h-.038,h+.032,.218,.048,alum,66);
 side.box(10.084,10.396,1.648,1.796,.20,.007,[34,222,147],136);
 side.box(9.63,10.842,.113,.154,.242,.029,iron,66);
 for(const u of [9.20,-15.86]){
  side.box(u-.049,u+.049,-1.09,3.45,.215,.106,alum,66);
  for(const h of [-.34,.92,2.42])side.box(u-.06,u+.06,h,h+.038,.226,.132,iron,66);
 }
 side.box(-17.16,-16.14,-.84,1.08,.246,.04,[205,205,196]);
 side.box(-17.11,-17.07,-.12,.048,.3,.06,iron,66);
 // Under the front canopy, keep only the doorway strips bright.
 for(const u of [5.15,7.23,9.12])front.box(u-.343,u+.343,2.788,2.865,.418,.26,[255,237,189],136);
 for(let i=0;i<5;i++)front.box(9.49,10.52,-.89+i*.161,-.864+i*.161,.422,.075,alum,66);
}
// Cables anchored to existing roadside trees. Keep the sweep above pedestrians.
function avenueLights(k){
 const anchors=k==='0,1'?[[89.70,6.43,196.30],[87.70,6.37,206.30],[85.90,6.32,215.30],[84.75,6.56,223.35],[81.70,6.49,236.10],[82.05,6.67,250.95],[79.90,6.43,262.70]]:
 [[112.50,6.40,56.70],[110.50,6.56,68.10],[108.45,6.36,84.75]];
 const tri=[];
 for(let j=1;j<anchors.length;j++){
  const [x,y,z]=anchors[j-1],[u,v,w]=anchors[j],len=Math.hypot(u-x,w-z);
  const point=t=>[x+t*(u-x),y+(v-y)*t-4*t*(1-t)*Math.min(.83,.052*len),z+t*(w-z)];
  const count=Math.round(len/1.055);
  for(let i=0;i<count;i++){
   const a=point(i/count),b=point((i+1)/count),c=point((i+.5)/count);
   const A=[a[0],a[1]-.021,a[2]],B=[b[0],b[1]-.021,b[2]];
   for(const [p,q,r] of [[a,b,B],[a,B,A],[B,b,a],[A,B,a]]){
    tri.push([64,40,39,37,1,0,0,...p,...q,...r])
   }
   const [px,py,pz]=c,rad=.047,h=py-.081,cap=[px,py-.008,pz],tip=[px,h-.056,pz];
   const corner=i=>[px+Math.cos(i*Math.PI/2)*rad,h,pz+Math.sin(i*Math.PI/2)*rad];
   for(let f=0;f<4;f++){
    const T=corner(f),U=corner(f+1),nx=Math.cos((f+.5)*Math.PI/2),nz=Math.sin((f+.5)*Math.PI/2);
    tri.push([135,255,177,70,nx,.42,nz,...cap,...U,...T],[135,255,177,70,nx,-.52,nz,...tip,...T,...U]);
   }
  }
 }
 return {id:'winter_lights_'+k,tri}
}

function nettoModel(near){
 const tri=[],yellow=[248,191,12],metal=[126,132,137],white=[226,224,214],base=[88,88,84];
 const {box,face}=buildingFrame(tri,...nettoFrontFrame);
 // The shop faces the car park. Left rendered pier, right automatic doors.
 box(-10.63,10.63,-1.23,3.535,.076,.116,white,109);
 box(-10.64,10.64,-1.25,-.61,.092,.08,base);
 face(-5.65,9.74,-.87,2.88,.141,113,[.003,.003,.997,.246]);
 box(-6.48,10.59,2.875,3.55,.37,.325,yellow);
 box(-6.48,-5.65,-1.17,2.88,.32,.26,yellow);
 box(9.74,10.59,-1.17,2.88,.32,.26,yellow);
 box(-10.82,10.82,3.48,3.61,.245,.37,metal,66);
 box(-2.41,2.41,4.14,6.53,.252,.285,metal,66);
 face(-2.33,2.33,4.21,6.46,.27,115,[.005,.004,.995,.483]);
 box(-9.57,-7.46,-.08,2.20,.135,.08,metal,66);
 face(-9.5,-7.53,0,2.13,.151,115,[.684,.661,.994,.993]);
 const side=buildingFrame(tri,...nettoSideFrame);
 for(let j=0;j<3;j++){
  const l=-23.1+j*15.4;
  side.face(l,l+15.4,-1.16,3.50,.056,108,undefined,[155,90,68]);
  side.box(l+.01,l+.115,-1.17,3.51,.153,.12,metal,66)
 }
 side.box(-23.18,23.18,3.44,3.57,.23,.26,metal,66);
 nettoDetails(tri,near);
 const rear=buildingFrame(tri,-168.01,611.802,-.322,-.94675);
 rear.box(-1.88,1.88,4.31,6.23,.22,.26,metal,66);rear.face(-1.8,1.8,4.39,6.15,.24,115,[.005,.004,.995,.483]);
 rear.face(-9.68,1.62,-1.13,1.43,.075,114,[.005,.508,.992,.745]);
 if(near){
  // Yellow rainscreen joints, sliding-door head and the smaller sign over the entrance.
  for(const u of [-5.65,-3.15,-.65,1.85,4.35,6.85,9.35])
   box(u-.009,u+.009,2.88,3.54,.379,.014,[128,103,52]);
  box(5.47,8.96,2.03,2.21,.38,.225,[63,72,78],66);
  face(5.76,8.72,2.21,2.78,.393,115,[.029,.056,.97,.366]);
  for(const u of [5.51,7.21,8.91])
   box(u-.032,u+.032,-.91,2.06,.298,.14,[52,57,60],66);
  for(const y of [.113,.198])box(5.51,8.91,y,y+.027,.241,.029,[154,160,163]);
  box(5.48,8.94,-.956,-.894,.48,.335,[93,102,107],66);
  for(const f of [.076,.158,.228,.299,.365,.466,.568,.636,.715,.796,.873,.95]){
   const u=-5.65+15.39*f;box(u-.025,u+.025,-.88,2.88,.183,.062,metal,66)
  }
  box(-5.67,9.76,2.78,2.875,.202,.085,metal,66);
  for(const u of [-7.3,-5.15,9.29]){
   box(u-.065,u+.065,-1.16,.11,1.13,.13,white);
   for(const y of [-.25,-.085])box(u-.067,u+.067,y,y+.074,1.134,.136,[177,30,25])
  }
  for(const u of [-5,-2,1])box(u-.29,u+.29,2.812,2.868,.354,.1,[112,112,107],66)
  for(const s of [-1,1])for(let i=1;i<30;i++){
   const u=s*i*.352,h=7.83-Math.abs(u)*.407;
   if(h>3.64)box(u-.011,u+.011,3.61,h,.043,.053,[142,150,155],66)
  }
  rear.box(-4.33,-2.16,1.81,2.84,.46,.49,[202,205,202]);
  for(let i=0;i<12;i++)rear.box(-4.19,-2.30,1.94+i*.067,1.967+i*.067,.473,.015,[58,63,61])
 }
 return {tri}
}
function skateDetail(h){
 const id=h.id;
 if(id.startsWith('netto_front_sign'))return null;
 if(/^\d+$/.test(id))return {...h,tri:h.tri.map(t=>[t[0]===64?110:118,...t.slice(1)])};
 if(id.includes('netto_pylon')){
  const tri=h.tri.slice(0,24);
  for(const s of [-1,1])buildingFrame(tri,-111,747.124,.94737*s,-.32013*s).face(-.71,.71,-.205,1.56,.074,115,[.001,.003,.994,.625]);
  return {tri}
 }
 if(id.includes('park_shelter')){
  const tri=h.tri.slice(),f=buildingFrame(tri,-116.81,736.3,.947,-.32);
  for(const s of [-1,1]){
   f.box(-.98,.98,-2.49,-2.406,s*.72+.14,.29,[52,93,155],66);
   for(const u of [-.74,.74])f.box(u-.03,u+.03,-3.04,-2.47,s*.72+.04,.08,[112,124,134],66)
  }
  f.box(-.98,.98,-2.245,-2.18,.346,.69,[48,89,151],66);
  for(const u of [-.74,.74])f.box(u-.03,u+.03,-3.04,-2.225,.06,.12,[112,124,134],66);
  return {tri}
 }
 if(id.includes('park_rules')){
  const tri=h.tri.slice(0,12);
  buildingFrame(tri,-112.599,760.7,.94038,.34014).face(-.454,.454,-2.14,-1.45,.071,115,[.01,.644,.661,.985]);
  return {tri}
 }
 if(id.includes('skate_asphalt')||id.includes('park_entrance')||id.includes('netto_sidewalk')||id.includes('netto_driveway'))
  return {tri:h.tri.map(t=>t[0]===64?[id.includes('asphalt')||id.includes('driveway')?117:119,...t.slice(1)]:t)};
 if(!/bank_|funbox|rail_east|park_quarter/.test(id))return h;
 // Each obstacle uses one continuous projection, including the split at z = 768.
 const high=/north|southwest|quarter/.test(id),base= id.includes('quarter')?-3.025:id.includes('east')?-3.03:-3.19;
 const height=id.includes('quarter')?1.57:id.includes('north')?1.16:id.includes('southwest')?1.39:.45;
 const verts=h.tri.flatMap(t=>[t.slice(7,10),t.slice(10,13),t.slice(13,16)]);
 const U=(p,side)=>side?.947*p[0]-.32*p[2]:.32*p[0]+.947*p[2];
 const ranges=[0,1].map(side=>{const a=verts.map(p=>U(p,side));return[Math.min(...a),Math.max(...a)]});
 return {tri:h.tri.map(t=>{
  if(t[0]!==64)return t;
  if(t[1]>=155||Math.abs(t[5])>.24)return [116,...t.slice(1)];
  const side=Math.abs(t[6])>Math.abs(t[4])?1:0,[l,r]=ranges[side],row=high?.5:.75;
  const uv=[7,10,13].flatMap(o=>{const p=t.slice(o,o+3);return[.008+.984*(U(p,side)-l)/Math.max(.01,r-l),row+.244-.237*Math.min(1,Math.max(0,(p[1]-base)/height))]});
  const A=t.slice(7,10),B=t.slice(10,13),C=t.slice(13,16);
  // Preserve the underside bevel below the original baseline without crossing an atlas row.
  if(Math.abs((uv[0]-uv[2])*(uv[1]-uv[5])-(uv[1]-uv[3])*(uv[0]-uv[4]))<1e-8){
   const min=Math.min(A[1],B[1],C[1]),max=Math.max(A[1],B[1],C[1]);
   if(max-min>.001)for(let j=0;j<3;j++)uv[j*2+1]=row+.244-.035*([A,B,C][j][1]-min)/(max-min)
  }
  // Source banks contain both interior and exterior side faces. Make the skin visible from outside.
  const X=(A[0]+B[0]+C[0])/3,Z=(A[2]+B[2]+C[2])/3;
  const center=verts.reduce((u,p)=>u+p[0]*t[4]+p[2]*t[6],0)/verts.length;
  if(!id.includes('north')&&X*t[4]+Z*t[6]<center-.02)return [114,...t.slice(1,4),-t[4],-t[5],-t[6],...C,...B,...A,...uv.slice(4),...uv.slice(2,4),...uv.slice(0,2)];
  return [114,...t.slice(1),...uv]
 })}
}
function frontsFor(G,p,near){
 const k=p.k,orig=G.J.surveyBuildings?.[k]||[],data=G.facades?.[k];
 const out=orig.map(skateDetail).filter(Boolean);
 if(k==='-2,4')out.push(nettoModel(near));
 if(near&&G.storeHall?.winter&&(k==='0,1'||k==='0,0'))out.push(avenueLights(k));
 if(near&&G.yards?.[k])out.push(...gardenMeshes(G,k));
 if(near&&G.districts?.[k])out.push(...districtMeshes(G,k));
 if(near&&G.avenue){
  const cells=avenueObjects(G,k);
  out.push(...cells.filter((cell,j)=>{
   const [type,x,y,z]=G.avenue.groups[k][j];
   return typeof OldTown==='undefined'||!OldTown.keys.has(k)||!OldTown.replaced(x,z)
  }))
 }
 if(near&&data)for(const d of data.doors){if(typeof OldTown!=='undefined'&&OldTown.keys.has(k)&&OldTown.replaced(d[0],d[1]))continue;const h=smallFront(d);if(h)out.push(h)}
 return out
}

// 1.9.7 • locally hosted CC0 material scans and photographic samples from Basdorf.
// Local image identifiers, original sources, credit and licence are in streets/credits.html.
const streetSheets=['plastered_wall_04','white_plaster_rough_01','red_bricks_02','weathered_plank_siding','clay_roof_tiles_02','grey_roof_tiles_02','asphalt_02','clean_asphalt','rectangular_paving','sparse_grass','gravel_road','brick_wall_08','wooden_gate','grass_ground'];
const localSheets=[
 [11,[[14,170,289,53,35],[15,43,254,45,17],[20,54,230,17,22]]],
 [14,[[16,2,188,42,29],[17,226,411,103,71]]],
 [26,[[18,218,419,199,71],[19,19,397,62,18]]]
];
async function loadStreetSheets(G,map){
 const url=name=>(map.dir||'')+name,gl=G.gl,t=gl.TEXTURE_2D_ARRAY,S=G.touch||G.q.tex<=512?512:768;
 const get=async name=>{const r=await fetch(url(name));if(!r.ok)throw Error('Материалы улиц · '+name);return r};
 const response=await get('streets.json'),{yards,drives,lamps}=await response.json();
 if(typeof OldTown!=='undefined')for(const k of OldTown.keys)for(const yard of yards[k]||[]){
  const [x,,z]=yard.rows[0][0];yard.oldTown=OldTown.garden(x,z)
 }
 G.yards=yards;G.drives=drives;G.streetLights=lamps;G.alive();
 const tex=G.tex(23,t,{an:4});
 gl.texStorage3D(t,Math.floor(Math.log2(S))+1,gl.SRGB8_ALPHA8,S,S,21);
 const cv=document.createElement('canvas');cv.width=cv.height=S;
 const c=cv.getContext('2d',{alpha:false});
 const upload=(i,source)=>{
  gl.activeTexture(gl.TEXTURE0+23);gl.bindTexture(t,tex);
  gl.texSubImage3D(t,0,0,0,i,S,S,1,gl.RGBA,gl.UNSIGNED_BYTE,source);
 };
 const sheets=streetSheets.map((id,i)=>[id,null,i]).concat(localSheets);
 // Limit simultaneous decodes on iPad. Image rows are addressed from the top.
 let next=0;
 async function worker(){
  while(next<sheets.length){
   const [id,rects,i]=sheets[next++];
   const res=await get('streets/'+id+'.webp'),im=await G.img(await res.blob(),rects?0:S);
   G.alive();
   if(rects)for(const [layer,x,y,w,h] of rects){
    const r=im.width/660;
    c.drawImage(im,r*x,r*y,r*w,r*h,0,0,S,S);upload(layer,cv);
   }else upload(i,im);
   G.drop(im);
  }
 }
 await Promise.all([worker(),worker(),worker()]);
 gl.activeTexture(gl.TEXTURE0+23);gl.bindTexture(t,tex);gl.generateMipmap(t);
 cv.width=cv.height=1;
}
function gardenMeshes(G,k){
 const result=[];
 for(const yard of G.yards?.[k]||[]){
  if(yard.oldTown)continue;
  const tri=[],style=yard.type,h=yard.h;
  const metal=style===2?[34,75,59]:[62,68,67],stone=[151,144,129],wood=[126,89,55];
  for(const row of yard.rows){
   const [X,,Z]=row[0],last=row[row.length-1],len=Math.hypot(last[0]-X,last[2]-Z);
   const nx=(last[2]-Z)/len,nz=(X-last[0])/len;
   // A narrow open gate always stays clear between the two runs.
   for(let j=1;j<row.length;j++){
    const [x,y,z]=row[j-1],[u,v,w]=row[j];
    const d=Math.hypot(u-x,w-z),low=Math.min(y,v),high=Math.max(y,v),top=(y+v)*.5+h;
    const frame=buildingFrame(tri,x,z,nx,nz),box=frame.box;
    if(style===0){
     box(-.025,d+.025,low-.08,top+.035*Math.sin(x*11),.245,.49,[77,105,47],121);
     continue
    }
    const masonry=style===4,s=masonry?.126:.043;
    const post=(a,b)=>{
     box(a-s,a+s,b-.08,b+h+.074,s,2*s,masonry?stone:metal,masonry?125:66);
     box(a-s-.012,a+s+.012,b+h+.074,b+h+.10,s+.012,2*s+.024,metal,66)
    };
    post(0,y);
    if(j===row.length-1)post(d,v);
    if(masonry)box(0,d,low-.11,high+.21,.106,.212,stone,125);
    if(style===2||style===3){
     // Thin welded wire and pickets use analytic coverage rather than thousands of rods.
     const bottom=low+.048;
     for(const side of [-1,1]){
      const f=buildingFrame(tri,side>0?x:u,side>0?z:w,nx*side,nz*side);
      f.face(0,d,bottom,top,.008,123,[0,0,1,1],metal)
     }
     for(const b of [top-.042,low+.15])box(0,d,b,b+.035,.021,.042,metal,66)
    }else{
     box(.028,d-.028,masonry?high+.21:low+.053,top,.037,.074,wood,122);
     box(.023,d-.023,top,top+.034,.052,.104,[93,75,62],66);
    }
    if(j===1&&style!==3){
     const f=(dist,a,b,y1,y2,col)=>box(a,b,y1,y2,dist,.038,col,66);
     box(-.136,.178,top-.475,top-.172,.167,.149,metal,66);
     f(.184,-.118,.16,top-.241,top-.215,[159,165,161]);
     f(.185,-.088,.059,top-.354,top-.317,[223,222,210]);
    }
   }
  }
  if(tri.length)result.push({tri})
 }
 return result
}

// Prenzlauer Straße. Locations are separate from the shared procedural sign artwork.
function avenueSigns(cv,data){
 const ctx=cv.getContext('2d'),S=cv.width,uv=data.labels=Object.create(null);
 ctx.save();ctx.fillStyle='#f7f7ef';ctx.fillRect(0,0,S,S);
 const white='#fffef5',red='#c2181e',green='#006735',blue='#0b3158';
 function panel(id,x,y,w,h,bg,fg,text,size){
  ctx.fillStyle=bg;ctx.fillRect(x,y,w,h);
  ctx.font='bold '+size+'px Arial, DejaVu Sans, sans-serif';ctx.textAlign='center';ctx.textBaseline='middle';
  ctx.fillStyle=fg;ctx.fillText(text,x+w/2,y+h*.51,w*.91);
  uv[id]=[x+2,y+2,x+w-2,y+h-2].map(v=>v/S)
 }
 const numbers=Object.values(data.groups).flat().filter(a=>a[0]==='number');
 numbers.forEach((a,i)=>{
  const x=i%9*139,y=Math.floor(i/9)*100;
  panel(a[6],x,y,137,98,blue,white,a[6].replace(';','/'),70);
  ctx.strokeStyle=white;ctx.lineWidth=3;ctx.strokeRect(x+7,y+7,123,84)
 });
 panel('stop',0,610,320,320,red,white,'STOP',111);
 ctx.lineWidth=9;ctx.strokeStyle=white;ctx.beginPath();
 for(let i=0;i<8;i++){let a=(i+.5)*Math.PI/4;ctx.lineTo(160+140*Math.cos(a),770+140*Math.sin(a))}ctx.closePath();ctx.stroke();
 panel('bus',330,610,320,320,'#ffdc10',green,'H',235);
 ctx.beginPath();ctx.arc(490,770,143,0,2*Math.PI);ctx.lineWidth=25;ctx.strokeStyle=green;ctx.stroke();
 panel('Kirche',660,610,585,125,white,blue,'Kirche',87);
 panel('Bahnhof / B109',660,742,585,125,white,blue,'Bahnhof / B109',75);
 panel('fire',0,942,1058,140,'#ddd8c5','#91251f','FEUERWEHR BASDORF',105);
 panel('rescue',0,1090,1058,152,'#33393c','#f63025','RETTUNGSWACHE',119);
 ctx.fillStyle='#33393c';ctx.fillRect(1070,874,175,370);
 ctx.font='bold 44px Arial, sans-serif';ctx.fillStyle='#f63025';
 [...'BASDORF'].forEach((s,i)=>ctx.fillText(s,1156,906+51*i));
 uv.vertical=[1126/S,877/S,1185/S,1240/S];
 ctx.restore()
}
function avenueObjects(G,k){
 const data=G.avenue,metal=[145,153,155],steel=[71,85,84],white=[242,240,232],red=[197,27,28];
 return (data.groups[k]||[]).map(([type,x,y,z,nx,nz,val],idx)=>{
  const tri=[],{box,face,point}=buildingFrame(tri,x,z,nx,nz);
  const post=(a,h,w=.04,col=metal)=>box(a-w,a+w,y-.15,y+h,w,2*w,col,66);
  const board=(key,Y,w,h,d=.108)=>{
   box(-w/2,w/2,Y-h/2,Y+h/2,d,.05,steel,66);
   face(-w/2,w/2,Y-h/2,Y+h/2,d+.009,127,data.labels[key])
  };
  function disk(n,R,H,phase,key,col,d,back=false){
   const uv=data.labels[key],a=uv||[0,0,1,1];
   const edge=t=>[Math.cos(t),Math.sin(t)],P=([u,v])=>point(R*u,y+H+v*R,d);
   const U=([u,v])=>[(a[0]+a[2])/2+(a[2]-a[0])*u*.465,(a[1]+a[3])/2-(a[3]-a[1])*v*.465];
   const s=back?-1:1;
   for(let i=0;i<n;i++){
    const A=edge(phase-s*i*2*Math.PI/n),B=edge(phase-s*(i+1)*2*Math.PI/n),O=[0,0];
    tri.push([uv?127:65,...col,s*nx,0,s*nz,...P(O),...P(A),...P(B),...U(O),...U(A),...U(B)])
   }
  }
  if(type==='number')board(val,y,val.length>3?.57:.41,.29,val==='19'||val==='97a'?.335:.104);
  if(type==='fire'||type==='rescue')stationFront(tri,type,data.labels);
  if(type==='gate'){
   for(const a of [-1.53,1.53]){post(a,1.26,.064,steel);box(a-.078,a+.078,y+1.25,y+1.295,.078,.156,metal,66)}
   for(const s of [-1,1]){
    // Graduated fence wings, following the terrain beside the private drive.
    for(let j=0;j<3;j++){
     const a=1.53+j*1.92,b=a+1.92,h=val[s<0?0:1][j];
     const L=s>0?a:-b,R=s>0?b:-a;
     box(s*b-.045,s*b+.045,h-.13,h+1.19,.045,.09,steel,66);
     for(const l of [.13,1.10])box(L,R,h+l,h+l+.035,.027,.054,steel,66);
     face(L,R,h+.10,h+1.12,.008,123,[0,0,1,1],steel);
     buildingFrame(tri,x,z,-nx,-nz).face(-R,-L,h+.10,h+1.12,.008,123,[0,0,1,1],steel)
    }
    const u=s*.74;
    for(const h of [.16,1.06])box(u-.726,u+.726,y+h,y+h+.059,.038,.076,steel,66);
    for(let j=0;j<=11;j++){let a=u+(j-5.5)*.126;box(a-.017,a+.017,y+.2,y+1.08,.017,.034,steel,66)}
   }
   box(-.13,.13,y+.81,y+.92,.057,.062,metal,66)
  }
  if(type==='mail'){
   post(0,.91,.054);box(-.245,.245,y+.84,y+1.39,.163,.326,[247,184,9],65);
   box(-.256,.256,y+1.38,y+1.41,.204,.381,[243,174,14],65);
   box(-.18,.18,y+1.24,y+1.29,.169,.012,[35,41,40]);
   box(-.13,.13,y+.91,y+1.02,.17,.012,white)
  }
  if(type==='bollard'){post(0,.93,.063,white);for(const h of [.34,.69])box(-.067,.067,y+h,y+h+.16,.067,.134,red,65)}
  if(type==='give_way'||type==='stop'||type==='bus'){
   const bus=type==='bus',stop=type==='stop',n=bus?32:stop?8:3,r=bus?.32:stop?.41:.513,h=bus?2.78:2.52,angle=bus?0:stop?Math.PI/8:-Math.PI/2;
   post(0,h+.09,.034);
   disk(n,r,h,angle,null,metal,.046,true);
   disk(n,r,h,angle,type,red,.057);
   if(type==='give_way')disk(n,r*.698,h,angle,null,white,.068);
   if(bus){
    board(val,y+2.28,.94,.202);
    box(-.18,.18,y+1.12,y+1.74,.1,.072,steel,66);
    box(-.157,.157,y+1.15,y+1.71,.11,.02,white);
    for(let i=0;i<16;i++)box(-.134,i%4?.113:.134,y+1.18+i*.032,y+1.192+i*.032,.118,.013,i%4?[122,130,135]:[46,88,120])
   }
  }
  return {id:'prenz-'+k+'-'+idx,tri}
 })
}

// Street elevations 19 and 97a. Distances in metres from surveyed wall axes.
// The original buildings retain their side walls, roof profiles and collisions.
function stationFront(tri,type,atlas){
 const fire=type==='fire',base=fire?-1.61:-1.76;
 const frame=fire?buildingFrame(tri,-109.4355,1409.209,.5118,-.8592):buildingFrame(tri,-104.262,1309.4955,-.9755,-.2199);
 const red=[151,40,32],dark=[51,57,60],ivory=[221,216,197],steel=[102,107,103],black=[29,30,28],pane=[51,66,73];
 const shape=(f,y)=>(l,r,b,t,d,w,col,m=64)=>f.box(l,r,b+y,t+y,d,w,col,m);
 const box=shape(frame,base);
 function glazing(b,x,y,w,h,trim,split=1){
  b(x-w/2-.065,x+w/2+.065,y-.057,y+h+.06,.216,.066,[119,110,101]);
  b(x-w/2,x+w/2,y,y+h,.263,.082,trim,65);
  const cell=(w-.06)/split;
  for(let i=0;i<split;i++){
   const l=x-w/2+.03+i*cell;
   b(l+.019,l+cell-.019,y+.049,y+h-.05,.315,.071,pane,67);
  }
  b(x-w/2-.09,x+w/2+.09,y-.063,y-.002,.322,.156,[151,145,133],66)
 }
 function portal(x,w,h,cols){
  const l=x-w/2,r=x+w/2;
  box(l-.10,r+.10,-.045,h+.1,.215,.095,black);
  box(l-.11,l,.01,h+.09,.342,.16,fire?ivory:dark);
  box(r,r+.11,.01,h+.09,.342,.16,fire?ivory:dark);
  box(l-.11,r+.11,h,h+.095,.342,.16,fire?ivory:dark);
  const paint=fire?red:[225,224,210];
  box(l+.025,r-.025,.035,h-.028,.236,.026,paint,65);
  const low=fire?.63:1.33,hi=fire?h-.08:2.68,rows=fire?4:2;
  for(let j=0;j<rows;j++){
   const bottom=low+(hi-low)*j/rows,top=low+(hi-low)*(j+1)/rows;
   for(let i=0;i<cols;i++){
    const a=l+.062+i*(w-.124)/cols,b=a+(w-.124)/cols;
    box(a+.031,b-.031,bottom+.027,top-.027,.268,.045,black);
    box(a+.057,b-.057,bottom+.046,top-.046,.308,.057,pane,67)
   }
   box(l+.03,r-.03,bottom-.01,bottom+.012,.277,.049,steel,66)
  }
  for(let j=.15;j<h;j+=.152)if(j<low||j>hi)box(l+.03,r-.03,j,j+.011,.26,.031,fire?[112,33,26]:[162,158,149]);
  box(l+.03,r-.03,0,.075,.252,.026,black);
  box(l,r,-.09,.027,.51,.33,[112,109,104]);
  if(fire)box(r-.39,r-.22,.45,.49,.267,.04,black,66);
  for(const a of [l-.055,r+.055]){
   if(fire){box(a-.044,a+.044,-.055,.61,.59,.088,[116,69,49],66)}
   else for(let j=0;j<7;j++)box(a-.057,a+.057,j*.132,(j+1)*.132,.368,.038,j%2?black:[240,181,37],65)
  }
 }
 if(fire){
  box(-10.072,10.07,-.21,4.89,.184,.206,ivory,129);
  box(-10.08,10.08,-.19,.22,.205,.056,[114,99,85]);
  for(const x of [-7.19,-2.86])portal(x,3.68,3.01,3);
  portal(2.12,2.79,2.77,2);
  for(const x of [-7.70,-5.33,-3.21,1.17,3.65,6.32,8.65])glazing(box,x,3.51,.94,1.05,red);
  glazing(box,8.39,1.17,1.29,1.12,red,2);
  box(5.49,6.68,.38,2.57,.23,.055,black);
  box(5.56,6.61,.43,2.51,.249,.033,red,65);
  box(5.63,6.54,1.25,2.41,.302,.063,pane,67);
  box(6.40,6.46,1.11,1.36,.301,.05,steel,66);
  for(let j=0;j<3;j++)box(5.18+j*.07,6.94-j*.07,-.11,.148*(j+1),1.18-j*.31,1.03-j*.31,[143,120,104]);
  for(const x of [-9.96,-.21,9.97])box(x-.045,x+.045,-.05,4.85,.336,.125,steel,66);
  box(-10.14,10.14,4.75,4.91,.355,.23,[81,74,65],66);
  frame.face(1.54,7.91,base+2.874,base+3.38,.277,127,atlas.fire);
  for(const x of [1.03,8.4]){
   box(x-.24,x+.24,2.91,3.38,.221,.057,x<2?[54,91,69]:[128,48,42]);
   box(x-.16,x+.16,2.84,2.93,.221,.057,x<2?[54,91,69]:[128,48,42]);
   box(x-.054,x+.054,2.94,3.32,.228,.021,[206,165,85],66)
  }

 }else{
  box(-4.85,4.85,-.19,5.61,.187,.203,dark,129);
  for(let i=-12;i<=12;i++)box(i*.386-.009,i*.386+.009,0,5.58,.201,.026,[72,78,79],66);
  box(-4.92,4.92,5.48,5.62,.315,.22,[39,45,49],66);
  portal(-2.33,3.61,3.93,3);portal(2.33,3.61,3.93,3);
  frame.face(-4.19,-.17,base+4.39,base+4.82,.295,127,atlas.rescue);
  frame.face(-.22,.22,base+2.08,base+5.33,.291,127,atlas.vertical);
  const f=buildingFrame(tri,-105.61,1321.7775,-.9755,-.2199),b=shape(f,-1.735);
  b(-7.44,7.44,-.18,3.06,.182,.195,[210,209,197],129);
  b(-7.44,7.44,-.18,.27,.208,.061,[126,122,110]);
  b(-7.53,7.53,2.87,3.10,.345,.23,dark,66);
  for(const x of [-6.12,-3.63,-1.08,1.56,4.24])glazing(b,x,1.08,.92,1.28,[188,185,177]);
  glazing(b,6.44,1.85,.84,.53,[188,185,177]);
  for(const x of [-7.27,7.26])b(x-.052,x+.052,-.02,3.01,.331,.126,steel,66);

 }
}

// Derived from OSM footprints and street centrelines. Finish and offsets are estimates.
function districtSigns(cv,G){
 const g=cv.getContext('2d'),S=cv.width,list=new Set();
 for(const group of Object.values(G.districts))for(const r of group){
  if(r[0]==='street')for(const name of r[4])list.add(name);
  if((r[0]==='wall'||r[0]==='trim')&&r[9])list.add(r[9])
 }
 G.streetUV=new Map();
 const W=Math.floor(S/4),H=Math.min(62,Math.floor(496/Math.max(1,Math.ceil(list.size/4))));
 g.fillStyle='#153960';g.fillRect(0,0,S,S);g.textAlign='center';g.textBaseline='middle';
 let i=0;
 for(const name of list){
  const x=i%4*W,y=Math.floor(i/4)*H;i++;
  g.strokeStyle='#e7eae9';g.lineWidth=1.6;g.strokeRect(x+6,y+5,W-12,H-10);
  g.fillStyle='#fffdf7';g.font='bold '+Math.floor(H*.61)+'px sans-serif';g.fillText(name,x+W/2,y+H*.52,W-24);
  G.streetUV.set(name,[(x+2)/S,(y+2)/S,(x+W-2)/S,(y+H-2)/S])
 }
}
// Meshy generated fittings over enamel / timber. Packed into the free area
// of layer six so these details require no new samplers or texture arrays.
function gatePanels(cv,im,windows){
 const g=cv.getContext('2d');
 g.save();
 const paint=['#728775','#a67b58','#68747b','#ded9cb'];
 for(let i=0;i<4;i++){
  const x=i%2*496,y=504+(i>>1)*372;
  g.fillStyle=paint[i];g.fillRect(x,y,496,372);
  g.drawImage(im,i%2*576,(i>>1)*432,576,432,x,y,496,372);
 }
 // Lower three tiles retain the louvers, painted glazing bars and center divider.
 g.fillStyle='#fff';g.fillRect(996,504,254,744);
 for(let i=0;i<3;i++)g.drawImage(windows,i*416,416,416,416,999,504+i*248,248,248);
 g.restore()
}
function paneUV(p){
 const y=504+p*248;
 return [1003/1254,(y+4)/1254,1243/1254,(y+244)/1254]
}
function gateUV(p){
 const x=p%2*496,y=504+(p>>1)*372;
 return [(x+5)/1254,(y+5)/1254,(x+491)/1254,(y+367)/1254]
}
function districtMeshes(G,k){
 const tri=[],metal=[115,125,124],trim=[209,207,197],dark=[57,65,66];
 for(const [type,x,y,z,a,b,c,d,s,num,jamb] of G.districts[k]){
  if(type==='street'){
   buildingFrame(tri,x,z,1,0).box(-.039,.039,y-.1,y+2.94,.039,.078,metal,66);
   a.forEach((name,i)=>{
    const h=y+2.29+i*.32,w=Math.max(.56,Math.min(.96,name.length*.05+.13));
    for(const dir of [-1,1]){
     const f=buildingFrame(tri,x,z,b[i][1]*dir,-b[i][0]*dir);
     f.box(-w,w,h,h+.28,.07,.031,metal,66);
     f.face(-w,w,h,h+.28,.073,130,G.streetUV.get(name))
    }
   })
  }else if(type==='fence'){
   const L=Math.hypot(a-x,c-z),nx=(c-z)/L,nz=(x-a)/L,f=buildingFrame(tri,x,z,nx,nz),lo=Math.min(y,b),top=(b+y)*.5+1.12;
   if(d){f.box(-.02,L+.02,lo-.09,top+.035*Math.sin(x*11),.21,.42,[77,105,47],121);continue}
   for(const [u,g] of [[0,y],[L,b]]){
    f.box(u-.03,u+.03,g-.08,g+1.17,.03,.06,dark,66);
    f.box(u-.037,u+.037,g+1.17,g+1.19,.037,.074,metal,66)
   }
   f.face(.03,L-.03,lo+.045,top,.009,123,[0,0,1,1],dark);
   buildingFrame(tri,a,c,-nx,-nz).face(.03,L-.03,lo+.045,top,.009,123,[0,0,1,1],dark);
   for(const h of [lo+.15,top-.036])f.box(.019,L-.019,h,h+.036,.02,.04,dark,66)
  }else if(type==='bench'){
   const f=buildingFrame(tri,x,z,a,b),slat=[83,90,81],support=[54,64,62];
   for(const u of [-.79,.79]){
    f.box(u-.043,u+.043,y-.1,y+.42,.18,.08,support,66);
    f.box(u-.043,u+.043,y-.1,y+.88,-.196,.08,support,66);
    f.box(u-.04,u+.04,y+.344,y+.412,.245,.52,metal,66);
    f.box(u-.042,u+.042,y-.035,y+.018,.25,.536,support)
   }
   for(let j=0;j<4;j++)f.box(-1.04,1.04,y+.412,y+.461,.25-j*.116,.1,slat);
   for(let j=0;j<3;j++){
    const H=y+.555+.116*j;
    f.box(-1.04,1.04,H,H+.1,-.147,.056,slat);
    for(const u of [-.79,.79])f.box(u-.01,u+.01,H+.04,H+.06,-.142,.007,metal,66)
   }
  }else if(type==='paint'){
   for(let j=1;j<b.length;j++){
    if(!c&&(j-1)%5>=3)continue;
    const [X,Y,Z]=b[j-1],[u,v,w]=b[j],L=Math.hypot(u-X,w-Z);
    const f=buildingFrame(tri,X,Z,(w-Z)/L,(X-u)/L),h=.5*(Y+v)+.03;
    f.box(0,L,h-.018,h,c?.23:.15,c?.46:.30,[216,215,203])
   }
  }else if(type==='trim'){
   const f=buildingFrame(tri,x,z,...a),r=b*.5-.08,edge=s%4===0?[135,131,117]:[211,207,194];
   let left=-r;
   for(const [l,t,B,T,id,v] of d.slice().sort((u,v)=>u[0]-v[0])){
    const h=y+B,H=y+T,m=v+.072,door=B<.42&&T-B>1.78;
    if(door){
     if(l-.08>left)f.box(left,l-.08,y-.09,y+.22,.026,.057,[126,124,118],129);
     left=t+.08;
     f.box(l-.07,t+.07,H+.082,H+.138,.29,.31,dark,66);
     f.box(l-.02,t+.02,h-.052,h+.002,.18,.2,metal)
    }else if(B>.36){
     if(id<40&&(t-l)>.8&&T-B>.8){
      const style=s%5===0?1:(id%4===1?0:2);
      f.face(l,t,h,H,v+.022,132,paneUV(style),[48+(id*41+s*17+Math.floor(B*7))%200,235,235]);
      f.box(l,t,H-.014,H+.016,v+.088,.11,dark,66)
     }
     f.box(l-.094,t+.094,h-.064,h-.004,v+.154,.184,edge);
     f.box(l-.088,t+.088,h-.069,h-.048,v+.156,.031,metal,66)
    }
    for(const u of [l-.056,t])f.box(u,u+.056,h,H+.023,m,.12,edge,129);
    f.box(l-.069,t+.069,H,H+.07,m+.019,.13,edge,129)
   }
   if(left<r)f.box(left,r,y-.09,y+.22,.026,.057,[126,124,118],129);
   const p=-r+.016;f.box(p-.036,p+.036,y-.014,y+c-.04,.104,.08,metal,66);
   for(let h=.4;h<c-.12;h+=1.55)f.box(p-.044,p+.044,y+h,y+h+.038,.116,.112,dark,66);
   if(num){f.box(jamb+.1,jamb+.46,y+1.4,y+1.61,.062,.07,metal);f.face(jamb+.11,jamb+.45,y+1.415,y+1.595,.067,130,G.streetUV.get(num))}
  }else if(type==='wall'){
   const f=buildingFrame(tri,x,z,...a),r=b*.5-.07,wide=d&&b>=3.25;
   const w=wide?Math.min(2.72,b-.58):1.04,h=Math.min(c-.2,wide?2.16:2.06),o=b>=5.8?-b*.205:0;
   const l=o-w/2,t=o+w/2,edge=s%3===0?dark:trim;
   for(const [L,R] of [[-r,l-.06],[t+.06,r]])if(R>L)f.box(L,R,y-.12,y+.23,.034,.071,[125,121,111],129);
   function frame(L,R,B,T,tex,uv){
    f.box(L-.06,R+.06,B-.04,T+.07,.04,.067,dark);
    f.face(L,R,B,T,.055,tex,uv);
    for(const p of [L-.052,R])f.box(p,p+.052,B,T+.05,.092,.09,edge);
    f.box(L-.06,R+.06,T,T+.063,.11,.11,edge);
    f.box(L-.083,R+.083,B-.044,B+.007,.15,.15,metal)
   }
   const uv=unitUV(wide?4+s%3:d?14:12+s%2);
   if(!wide){uv[0]+=.058;uv[2]-=.058}
   const gate=wide;
   frame(l,t,y-.015,y+h,gate?131:112,gate?gateUV(s%4):uv);
   if(gate){
    // Closed threshold, bottom seal, thin bent flashing and jamb stops.
    f.box(l-.025,t+.025,y-.019,y+.023,.084,.079,[49,48,43]);
    f.box(l-.086,t+.086,y+h+.07,y+h+.087,.195,.14,[104,108,105],66);
    for(const u of [l,t-.019])f.box(u,u+.019,y+.016,y+h,.073,.022,[53,55,54]);
    if(s%4===0){
     const mid=(l+t)/2;
     f.box(mid-.037,mid+.037,y+.72,y+.864,.082,.031,dark,66);
     f.box(mid-.008,mid+.13,y+.807,y+.835,.127,.058,metal,66)
    }
   }
   f.box(l-.11,t+.11,y+h+.073,y+h+.104,.19,.19,metal,66);
   if(b>=5.8){
    const u=b*.24,base=y+(d?1.26:.87),ww=d?.49:.66;
    frame(u-ww,u+ww,base,base+(d?.68:1.13),132,paneUV(d?2:s%3));
   }
   if(!d&&c>5.04&&b>=6)for(const u of [-.26*b,.26*b])frame(u-.61,u+.61,y+3.48,y+4.65,120,unitUV(s%4));
   if(num&&t+.5<r)f.face(t+.1,t+.48,y+1.43,y+1.6,.049,130,G.streetUV.get(num));
   f.box(-r+.026,-r+.096,y-.035,y+c-.04,.103,.071,metal,66);
   for(let i=.36;i<c-.15;i+=1.55)f.box(-r+.019,-r+.103,y+i,y+i+.035,.117,.117,dark,66)
  }
 }
 return tri.length?[{tri}]:[]
}
