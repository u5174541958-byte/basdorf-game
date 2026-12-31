# puts the street module into the web edition (index.html of 2.0.3 -> 2.0.4)
import sys
D=sys.argv[1] if len(sys.argv)>1 else '/home/claude/w204/browser-2.0.2/dist/'
s=open(D+'index.html',encoding='utf8').read()
def once(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:120]);s=s.replace(a,b)
once('<script src="yards.js?v=203"></script>','<script src="yards.js?v=204"></script><script src="roads.js?v=204"></script>')
# ---- shader: signs with reflecting sheeting, lamps of the signals, soft marks on the asphalt
once(" else if(m==169){ // timber",""" else if(m==166){ // signs, caps and plates from the eighth layer of the atlas; the sheeting throws the headlamps back
  vec3 t=texture(tX,vec3(vU,7.)).rgb;alb=t*tint;al=1.;ro=.5;
  if(lamp.w>.5){vec3 d=vW-lamp.xyz;float r=length(d);float c=dot(d/r,lampD.xyz),b=smoothstep(.80,.96,c)*(1.-smoothstep(34.,105.,r))*smoothstep(1.5,5.,r)*max(0.,-dot(N,d/r));em=alb*b*(.10+1.15*darkness())*step(abs(N.y),.6);}
 }
 else if(m==167){ // lamp of a signal: number of the lamp, colour, picture on its glass
  int id=int(vC.r*255.+.5),k=int(vC.g*255.+.5);float on=float((uSig[id>>5]>>(id&31))&1);vec3 t=texture(tX,vec3(vU,7.)).rgb;
  vec3 c=k==0?vec3(1.,.045,.02):k==1?vec3(1.,.42,.02):k==2?vec3(.02,1.,.36):k==6?vec3(.12,1.,.10):vec3(1.,.93,.72);
  alb=mix(vec3(.010,.011,.011),c*.055+.006,t.g)*(k==6?.35:1.);ro=.22;f0=.05;al=1.;
  em=c*t.g*on*(k==6?2.6:4.2)*mix(1.,.62,darkness());if(k>0&&k<6)em*=.82;
 }
 else if(m==168){ // flat marks on the asphalt: kind and strength in the fourth channel, vU across and along
  int q=int(vC.a*255.+.5),k=q>>5;float s=float(q&31)/31.,u=vU.x,v=vU.y,fw=max(length(dFdx(vW.xz)),length(dFdy(vW.xz)));vec2 w=vW.xz;ao=1.;ro=.86;float ends=smoothstep(0.,.05,v)*smoothstep(1.,.95,v);
  vec4 n1=textureLod(tQ,w*1.7/256.,0.),n2=textureLod(tQ,w*9./256.,0.),n3=textureLod(tQ,w*53./256.,0.);
  if(k==0){ // open crack with branches
   float e=abs(u-.5+(n1.r-.5)*.52+(n2.g-.5)*.34),a=.030+.075*n2.b*n1.g,f=fwidth(u)*.7;al=(1.-smoothstep(a-.01,a+.02+f,e))*min(1.,a*2./max(f*1.3,.001));al=max(al,(1.-smoothstep(.0,.42,e))*.22*n3.r)*s*ends*(1.-smoothstep(.03,.09,fw));alb=vec3(.012,.011,.010);
  }else if(k==1){ // joint poured with bitumen
   float e=abs(u-.5)*2.+(n2.r-.5)*.34;al=(1.-smoothstep(.78,1.,e))*(.55+.45*s)*(1.-.35*smoothstep(.06,.2,fw))*smoothstep(0.,.02,v)*smoothstep(1.,.98,v);alb=vec3(.017,.017,.018)*(.8+.5*n3.g);ro=.38;f0=.05;
  }else if(k==2){al=1.;alb=vec3(.012,.011,.010);ro=.95;}
  else if(k==3){ // rubber left by tyres
   float e=abs(u-.5)*2.;al=(1.-smoothstep(.45,1.,e+(n2.r-.5)*.3))*s*.62*(.55+.45*n1.g)*smoothstep(0.,.35,v)*smoothstep(1.,.9,v)*(.7+.5*smoothstep(.12,.0,abs(fract(u*4.)-.5)));alb=vec3(.014,.014,.015);ro=.6;
  }else if(k==4){ // newer asphalt
   vec3 t=texture(tA,vec3(w/1.9,13.)).rgb*4.;float e=min(min(u,1.-u),min(v,1.-v)*3.);alb=t*mix(vec3(.105,.107,.112),vec3(.062,.064,.069),s)*(.86+.28*n1.r)*(.93+.14*n3.g);al=smoothstep(0.,.02+fwidth(u),e)*.97;ro=.82;
  }else if(k==5){ // sand, dust and needles in the gutter
   float e=1.-abs(u-.5)*2.,g=smoothstep(.30,.72,n1.r*.55+n2.g*.35+e*.32);al=g*s*.72*smoothstep(0.,.45,e+n2.r*.25)*smoothstep(0.,.08,v)*smoothstep(1.,.92,v);alb=mix(vec3(.205,.168,.112),vec3(.098,.070,.040),smoothstep(.45,.75,n2.b))*(.62+.75*n3.r);ro=.96;
  }else if(k==6){ // oil and grease
   float d=length(vec2(u,v)-.5)*2.+(n1.g-.5)*.8+(n2.r-.5)*.3;al=(1.-smoothstep(.15,.95,d))*s*.66;alb=vec3(.013,.013,.014);ro=.30;f0=.06;
  }else{ // chewing gum and drops where people wait
   vec2 g=w*7.5,c=floor(g);vec4 r=texelFetch(tQ,ivec2(c)&ivec2(255),0);float d=length(fract(g)-.5-(r.gb-.5)*.55),z=.09+.12*r.r;al=step(r.a,.34)*(1.-smoothstep(z-.03,z+.02,d))*s*.8*(1.-smoothstep(.02,.07,fw));alb=r.g>.45?vec3(.045,.043,.041):vec3(.36,.35,.32);
  }
 }
 else if(m==172){ // level crossing: panels, asphalt, paving and ballast meet along exact lines; the channels carry distances
  float bd=(vC.r*255.-128.)/50.,rd=(vC.g*255.-128.)/50.,wk=(vC.b*255.-128.)/50.;vec2 w=vU*32.,g=vec2(vW.x*.9703+vW.z*.2419,vW.z*.9703-vW.x*.2419);
  float fw=max(length(dFdx(vW.xz)),length(dFdy(vW.xz))),a=max(fw*.6,.006),fine=1.-smoothstep(.02,.10,fw),R=smoothstep(-.02-a,-.02+a,rd);float av=vC.a*255.,tt=step(127.5,av);if(av-128.*tt<64.||wk<-2.53&&rd<-.02)discard;float W=smoothstep(-.30-a,-.30+a,wk),n1=nz(vW.xz*1.3).r,n2=nz(vW.xz*11.).g;
  vec3 A=texture(tA,vec3(g/2.4,13.)).rgb*4.*lin(vec3(mix(.286,.463,tt)))*(.9+.2*n1),P=texture(tA,vec3(g/1.55,10.)).rgb*4.*vec3(.40,.38,.34),C=texture(tA,vec3(w/2.4,6.)).rgb*4.*vec3(.262,.256,.230)*(.82+.22*n1+.1*n2),K=texture(tA,vec3(g/1.15,16.)).rgb*4.*vec3(.23,.20,.155);
  C*=1.-.70*fine*(1.-smoothstep(.005,.010+fw,abs(fract(w.x/1.2)-.5)*1.2));
  alb=mix(mix(K,P,W),A,R);float on=max(R,W);alb=mix(alb,C,smoothstep(a,-a,bd)*on);alb*=1.-.78*fine*on*(1.-smoothstep(.006,.015+fw,abs(bd)));ro=.86;ao=1.;al=1.;
 }
 else if(m==171){ // road paint: crisp edges, fine chips, thin where the wheels run
  float fw=max(length(dFdx(vW.xz)),length(dFdy(vW.xz))),e=min(vU.x,1.-vU.x),u=fwidth(vU.x);vec4 n1=textureLod(tQ,vW.xz*2.3/256.,0.),n2=textureLod(tQ,vW.xz*17./256.,0.),n3=textureLod(tQ,vW.xz*61./256.,0.);
  float wear=n1.r*.42+n2.g*.33+n3.b*.25,fine=1.-smoothstep(.015,.09,fw),chip=smoothstep(.285,.31,wear);al=mix(.93,chip,fine)*smoothstep(-u*.5,u*.75,e+.0);alb=tint*(.60+.14*n1.g+.10*n3.g)*mix(1.,.80+.24*n2.r,.6);ro=.58;ao=1.;
 }
 else if(m==169){ // timber""")
once("if(m!=76&&m!=170)al=clamp(","if(m!=76&&m!=170&&(m<166||m>168)&&m!=171)al=clamp(")
once('uniform sampler2D tR;uniform int uCut,uFar;','uniform sampler2D tR;uniform int uCut,uFar;uniform highp int uSig[4];')
# ---- yellow edge lines of the old shader give way to the measured markings
once("float edgePaint=(1.-smoothstep(.05,.05+paintAA,abs(roadD-3.13)))*a*markings.r*northFade(p);","float edgePaint=0.;")
# ---- the picture of the signs is the eighth layer of the atlas
once("const Z=this.packer,nt=TJ.count,nx=TJ.atlas,tot=nt*2+nx+3,","const Z=this.packer,nt=TJ.count,nx=TJ.atlas+1,tot=nt*2+nx+3,")
once("tick()},true);this.alive();this.buildGeo(openPart(raw));","tick()},true);await Roads.prep(map);this.alive();this.buildGeo(openPart(raw));")
# lamps above the zebra crossing and in the bus shelters join the light list of the town
once("lights.push(...nettoLighting());","lights.push(...nettoLighting(),...Roads.lights());const wall=walls.padEnd(64*lights.length,'\\xf0');")
once("table.length+walls.length)/1024)","table.length+wall.length)/1024)")
once("for(let j=0;j<walls.length;j++)pixels[header.length+table.length+j]=walls.charCodeAt(j)*.1;","for(let j=0;j<wall.length;j++)pixels[header.length+table.length+j]=wall.charCodeAt(j)*.1;")
once("blob=k=>{const[o,l,t]=TJ[k];","blob=k=>{if(k==='x'+TJ.atlas)return Roads.picture();const[o,l,t]=TJ[k];")
# ---- hooks beside those of the yards
once('await Yards.load(this,map);this.alive();tick("Дворы и заборы");','await Yards.load(this,map);this.alive();tick("Дворы и заборы");\n  Roads.load(this,map);this.alive();tick("Дороги и знаки");')
once("if(!f&&this.yard)Yards.cells(this,P,o,boxIn);return o}","if(!f&&this.yard)Yards.cells(this,P,o,boxIn);if(!f&&this.roads)Roads.cells(this,P,o,boxIn);return o}")
once("if(!this.jobs.length&&typeof Yards!=='undefined')Yards.tick(this.G,x,z);","if(!this.jobs.length&&typeof Yards!=='undefined'){this.turn=!this.turn;if(this.turn||!this.G.roads)Yards.tick(this.G,x,z);else Roads.tick(this.G,x,z)}")
once("if(J.a.wr&&typeof Yards!=='undefined')Yards.hide(p,ix);","if(J.a.wr&&typeof Yards!=='undefined'){Yards.hide(p,ix);if(G.roads)Roads.hide(p,ix)}")
once("if(J.a.wr&&typeof Yards!=='undefined')Yards.props(this.G,p,L);","if(J.a.wr&&typeof Yards!=='undefined'){Yards.props(this.G,p,L);if(this.G.roads)Roads.props(this.G,p,L)}")
once("inPlanes(J.get('gn'),new Uint8Array(b),12,8);const ix=","inPlanes(J.get('gn'),new Uint8Array(b),12,8);if(G.roads)Roads.ground(p,new Uint8Array(b));const ix=")
once("if(typeof Yards!=='undefined')Yards.mask(G,p);N.s=","if(typeof Yards!=='undefined'){Yards.mask(G,p);if(G.roads)Roads.mask(G,p)}N.s=")
once("if(typeof Yards!=='undefined')await Yards.fill(G,x,z)}","if(typeof Yards!=='undefined'){await Yards.fill(G,x,z);if(G.roads)await Roads.fill(G,x,z)}}")
once("dropNear(p){if(p.ym)Yards.drop(this.G,p);","dropNear(p){if(p.ym)Yards.drop(this.G,p);if(p.rm)Roads.drop(this.G,p);")
once("clear(){for(const p of this.list){if(p.ym)Yards.drop(this.G,p);","clear(){for(const p of this.list){if(p.ym)Yards.drop(this.G,p);if(p.rm)Roads.drop(this.G,p);")
once("if(yards)Yards.solid(G,p,put,seg,flat);","if(yards){Yards.solid(G,p,put,seg,flat);if(G.roads)Roads.solid(G,p,put,seg)}")
once(" floor(x,z,y){let h=this.G.ground(x,z);"," floor(x,z,y){let h=this.G.ground(x,z);if(this.G.roads)h+=Roads.lift(x,z);")
once("const G=this.G,h=(u,v)=>G.ground(c.x+fz*u+fx*v,c.z-fx*u+fz*v);","const G=this.G,h=(u,v)=>{const a=c.x+fz*u+fx*v,b=c.z-fx*u+fz*v;return G.ground(a,b)+(G.roads?Roads.lift(a,b):0)};")
once("const cam=game.camera(dt);G.frame(cam,dt);drivingUI(cam,dt);","const cam=game.camera(dt);if(G.roads)Roads.step(G,dt,game);G.frame(cam,dt);drivingUI(cam,dt);")
once("gl.useProgram(this.P.obj);const uo=this.P.obj.u,ug=this.P.gnd.u;","gl.useProgram(this.P.obj);const uo=this.P.obj.u,ug=this.P.gnd.u;if(this.roads)gl.uniform1iv(uo['uSig[0]']||uo.uSig,Roads.sig);")
# ---- credits, menu, version
once("</p><p>Частный сектор: у каждого дома","</p><p>Дороги: разметка снята по аэрофото от 1 мая 2026 года (© GeoBasis-DE/LGB, dl-de/by-2-0, данные изменены), места знаков, светофоров, остановок и переездов — по уличным снимкам KartaView (CC BY-SA 4.0, только для просмотра, сами снимки в игру не вошли) и по OpenStreetMap (© участники OpenStreetMap, ODbL). Знаки нарисованы заново по немецким нормам, шрифт DINish (SIL OFL 1.1). Трещины, заплатки, люки, шкафы, наклейки, листья и номера фонарей расставлены для игры.</p><p>Частный сектор: у каждого дома")
once('</div></fieldset><button id="driveDemo" class="b">','</div></fieldset><fieldset><legend>Дороги</legend><div class="shopLinks" style="grid-template-columns:1fr 1fr"><button class="b" id="roadCross">Светофор</button><button class="b" id="roadZebra">Зебра</button><button class="b" id="roadRail">Переезд</button><button class="b" id="roadStop" style="grid-column:auto">Остановка</button></div></fieldset><button id="driveDemo" class="b">')
once("  ['yardHedge',66.6,-113.6,171.3,-1,[65.4,-105.7,171.3]]\n","  ['yardHedge',66.6,-113.6,171.3,-1,[65.4,-105.7,171.3]],\n  ['roadCross',__CROSS__],\n  ['roadZebra',__ZEBRA__],\n  ['roadRail',__RAIL__],\n  ['roadStop',__STOP__]\n")
V=dict(CROSS='71.3,276.9,-38.7,2,[70.2,258.6,-16.7]',ZEBRA='107.9,99.2,-53.0,2,[104.5,83.9,-8.5]',RAIL='-105.3,792.0,-41.5,2,[-104.7,775.8,-19.3]',STOP='138.3,1482.4,74.8,2,[122.0,1481.2,73.5]')
for k_,v in V.items():s=s.replace(f'__{k_}__',v)
s=s.replace('2.0.3 WEB PREVIEW','2.0.4 WEB PREVIEW').replace('2.0.3 Web Preview','2.0.4 Web Preview').replace('Technical 2.0.3 — Web Preview','Technical 2.0.4 — Web Preview')
open(D+'index.html','w',encoding='utf8').write(s);print('patched',D,s.count('2.0.4'),s.count('2.0.3'))
