# light 2.0.5: rooms behind the windows, small lamps, points of light, shine on damp asphalt
import sys
D=sys.argv[1] if len(sys.argv)>1 else '/home/claude/w205/browser-2.0.2/dist/'
s=open(D+'index.html',encoding='utf8').read()
def once(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:160]);s=s.replace(a,b)
once('<script src="roads.js?v=205"></script>','<script src="roads.js?v=205"></script><script src="lite.js?v=205"></script>')
once("await Roads.prep(map);","await Promise.all([Roads.prep(map),Lite.prep(map)]);")
once("  let ix=inIndex(J.get('si')),buf=b;","  Lite.seed(p,!!J.a.wr,b,n);let ix=inIndex(J.get('si')),buf=b;")
once("  const mend=Fix.tris(p,!!J.a.wr);if(mend)extra.push(mend);\n","  const mend=Fix.tris(p,!!J.a.wr);if(mend)extra.push(mend);\n  const lit=Lite.tris(p,!!J.a.wr);if(lit)extra.push(lit);\n")
once("buf.byteLength/20-(mend?mend.tri.length*3:0)","buf.byteLength/20-(mend?mend.tri.length*3:0)-(lit?lit.tri.length*3:0)")
# ---- light list: kind 32 = small lamp with its own colour, reach and side
once("lights.push(...nettoLighting(),...Roads.lights());const wall=walls.padEnd(64*lights.length,'\\xf0');","lights.push(...nettoLighting(),...Roads.lights());const wall=walls.padEnd(64*lights.length,'\\xf0')+Lite.walls();lights.push(...Lite.posts(),...Lite.lamps());this.cityList=lights;")
once("const [x,y,z,k]=lights[i],r=k===5","const [x,y,z,k]=lights[i],r=k===32?lights[i][4]:k===5")
once("for(const i of rows)table.push(...lights[i],base+i*16,0,0,0);","for(const i of rows){const q=lights[i];if(q[3]===32)table.push(...q);else table.push(...q,base+i*16,0,0,0)}")
once("for(let j=4;j<table.length;j+=8)table[j]+=start;","for(let j=4;j<table.length;j+=8)if(table[j-1]!==32)table[j]+=start;")
once("  int slot=int(list.x)+j*2;vec4 src=cityRead(slot);int kind=int(src.w);\n","""  int slot=int(list.x)+j*2;vec4 src=cityRead(slot);int kind=int(src.w);
  if(kind==32){
   vec3 Q=src.xyz-p;float q2=dot(Q,Q);vec4 e=cityRead(slot+1);
   if(q2<e.x*e.x){
    Q/=sqrt(q2+.002);float f=1.-q2/(e.x*e.x);f*=f;
    if(e.w>=0.)f*=smoothstep(-.16,.03,dot(p.xz-src.xz,vec2(cos(e.w),sin(e.w))));
    vec3 tint=vec3(mod(floor(e.y/65536.),256.),mod(floor(e.y/256.),256.),mod(e.y,256.))/255.;tint*=tint;
    float b=max(dot(n,Q),0.),hh=max(dot(n,normalize(V+Q)),0.);
    sum+=tint*e.z*f/(q2+.55)*(base*(b*.93+.07)+pow(hh,mix(14.,90.,gloss))*(.012+.24*gloss*gloss)*b);
   }
   continue;
  }
""")
once("  if(sunC.w>.5 && kind<7){\n","  if(kind<8&&sunC.w<.5)power*=1.85;\n  if(sunC.w>.5 && kind<7){\n")
once("['🌙 Ночь',[.04,.05,.09],.61,'']","['🌙 Ночь',[.04,.05,.09],.80,'']")
# ---- new street lamps: model, light, collision
once("...(this.G.streetLights?.[p.k]||[]),...(J.a.wr&&this.G.trailEdge?.[p.k]||[])];","...(this.G.streetLights?.[p.k]||[]),...Lite.inst(p.k),...(J.a.wr&&this.G.trailEdge?.[p.k]||[])];")
once("  for(const [,x,y,z] of G.streetLights?.[p.k]||[])put(","  if(typeof Lite!=='undefined')Lite.solid(p.k,put);\n  for(const [,x,y,z] of G.streetLights?.[p.k]||[])put(")
# ---- rooms behind the panes
once("vec3 lin(vec3 c){return c*c*(c*.305+.68)+c*.0125;}\n","""vec3 lin(vec3 c){return c*c*(c*.305+.68)+c*.0125;}
// a room seen through a window: h on the pane (metres from its lower left corner), d into the house, r = which room
vec3 room(vec2 h,vec2 sz,vec3 d,float r,vec3 glow){
 float fl=sz.y>1.85?.04:.88,H=2.52,x0=-.45-1.1*fract(r*7.3),x1=sz.x+.45+1.1*fract(r*3.1),Z=2.9+1.5*fract(r*5.7);
 vec3 o=vec3(h.x,h.y+fl,0.);vec3 t=vec3(d.x>0.?(x1-o.x)/d.x:d.x<0.?(x0-o.x)/d.x:1e5,d.y>0.?(H-o.y)/d.y:d.y<0.?-o.y/d.y:1e5,Z/max(d.z,.02));
 float k=min(t.x,min(t.y,t.z));vec3 q=o+d*k,lp=vec3(mix(x0,x1,.38+.24*fract(r*13.)),1.92,Z*.55);
 vec3 n=k==t.z?vec3(0.,0.,-1.):k==t.y?vec3(0.,-sign(d.y),0.):vec3(-sign(d.x),0.,0.);
 vec3 a=mix(vec3(.74,.67,.55),mix(vec3(.60,.66,.64),vec3(.70,.58,.50),fract(r*17.)),fract(r*9.1));
 if(k==t.y)a=d.y>0.?vec3(.80,.79,.76):mix(vec3(.26,.155,.085),vec3(.33,.30,.27),step(.6,fract(r*4.3)))*(.86+.14*step(.5,fract(q.x*5.)));
 else{
  float u=k==t.z?(q.x-x0)/(x1-x0):q.z/Z,w=k==t.z?x1-x0:Z,y=q.y,side=k==t.z?0.:3.+sign(d.x);
  float e=fract(r*(11.+side*3.)),high=e>.55?1.95:.82,l=.07+.16*fract(r*23.+side),b=l+.34+.2*e;
  float box=step(l,u)*step(u,b)*step(y,high);
  vec3 wood=mix(vec3(.23,.13,.070),vec3(.62,.60,.55),step(.62,fract(r*31.+side)));
  float grid=step(.035,abs(fract(y*(high>1.?2.6:2.4))-.5)*.4)*step(.02,abs(fract((u-l)/(b-l)*2.)-.5));
  vec3 book=mix(wood*.6,.24+.40*cos(vec3(0.,2.1,4.2)+floor(u*w*17.)*2.7+r*40.),step(.35,fract(y*2.6))*step(1.,high)*step(.3,fract(r*37.)));
  a=mix(a,mix(wood*.45,book,grid),box);
  float pu=abs(u-(b+.93)*.5),pv=abs(y-1.52),pw=.07+.05*fract(r*41.);
  float frame=step(pu,pw)*step(pv,.27);a=mix(a,mix(vec3(.10,.08,.06),.45+.35*cos(vec3(.6,1.9,3.6)+r*60.+q.y*3.),step(pu,pw-.015)*step(pv,.24)),frame);
  a*=mix(.70,1.,smoothstep(0.,.12,min(min(u,1.-u)*w,y)));
 }
 vec3 L=lp-q;float r2=dot(L,L),e=max(dot(n,L),0.)/sqrt(r2)/(r2*.50+.55)+.085+.05*max(n.y,0.);
 vec3 c=a*e*glow*2.15;float s=dot(lp-o,d);vec3 m=o+d*s-lp;float shade=smoothstep(.215,.175,length(m*vec3(1.,1.55,1.)));
 if(s>0.&&s<k)c=mix(c,glow*(1.5+.9*smoothstep(-.05,-.14,m.y)),shade);
 return c+glow*.045/(dot(m,m)*7.+.6);
}
// candle arch, star or a frame of small lamps in the window
vec3 festive(vec2 h,vec2 sz,int k,float px,float r){
 vec3 c=vec3(0.);float w=max(.011,px*.75),g=.0003+px*px*.12;
 if(k==1){vec2 m=vec2(sz.x*(sz.x>1.1?.26:.5),.06);float S=min(.34,sz.x*.38);
  for(int i=0;i<7;i++){float a=3.14159*(float(i)+.5)/7.;vec2 q=h-m-vec2(cos(a)*S,sin(a)*S*.80);float d=dot(q,q);c+=vec3(1.,.56,.20)*(2.6*exp(-d/(w*w))+.0011/(d+.0026+g));}
  vec2 q=(h-m)/vec2(S,S*.80);float a=abs(length(q)-.86);c*=1.-.55*step(0.,q.y)*(1.-smoothstep(.05,.09,a));}
 else if(k==2){vec2 q=h-vec2(sz.x*.5,sz.y*.62);float l=length(q),a=atan(q.y,q.x),R=.085+.105*pow(abs(cos(a*4.)),3.);vec3 t=r>.5?vec3(1.,.50,.13):vec3(1.,.17,.06);
  c+=t*(1.5*smoothstep(R+px,R-px-.01,l)*(.62+.38*abs(cos(a*8.)))+.010/(l*l+.030));}
 else if(k==3){vec2 e=min(h,sz-h);float m=min(e.x,e.y),u=e.x<e.y?h.y:h.x;vec2 q=vec2(m-.055,(fract(u*8.)-.5)/8.);float d=dot(q,q);
  c+=vec3(1.,.66,.31)*(1.9*exp(-d/(w*w*.7))+.00045/(d+.0018+g));}
 return c;
}
""")
once("  vec2 sz=vC.rg*6.;int id=int(vC.b*255.+.5);","  int st=int(vC.a*255.+.5);ao=1.;vec2 sz=vC.rg*6.;int id=int(vC.b*255.+.5);")
i=s.index("  if(id<40 && sunC.g<1.6){\n   float evening=");j=s.index("  o=vec4(tone(c,vW),1.);return;\n }else if(m<40)",i)
s=s[:i]+"""  float nightly=darkness();
  if(nightly>.10&&gl>.01){
   int L=st&3;float on=L==0?0.:L==2?(sunC.w>.5||sunC.g>.4?1.:0.):1.,E=smoothstep(.10,.80,nightly),r=fract(float(st>>2)*.0173+float(id)*.137+sz.x*.71);
   if(sunC.g>1.&&fract(r*7.7)>.45)on=0.;
   int tn=(st>>2)&3;vec3 glow=tn==0?vec3(1.,.55,.215):tn==1?vec3(1.,.66,.34):tn==2?vec3(1.,.44,.125):vec3(1.,.86,.66);
   if(L==3){float f=cam.w*1.7+r*50.;vec4 z=textureLod(tQ,vec2(floor(f)+.5,floor(f)*7.+.5)/256.,0.),y=textureLod(tQ,vec2(floor(f)+1.5,floor(f)*7.+7.5)/256.,0.);vec3 v=mix(z,y,smoothstep(.0,.35,fract(f))).rgb;glow=mix(vec3(.24,.42,.95),vec3(.75,.62,.60),v.r*.6)*(.30+.75*v.g);}
   float lum=dot(t.rgb,vec3(.3,.5,.2)),cloth=smoothstep(.045,.16,lum);vec3 s0=vec3(0.);
   if(on>0.){
    if(id<13||id==14||id==15||id==25||id==26||id>=30){float nearRoom=1.-smoothstep(34.,52.,dist);vec3 far_=glow*.34;s0=dist<52.&&d.z>.02?mix(far_,room(clamp(h,vec2(0.),sz),sz,d,r,glow),nearRoom):far_;s0=mix(s0,alb*glow*1.30,cloth*.88);}
    else if(id==13)s0=glow*(.30+.8*lum);
    else s0=glow*(alb*2.6+.10)+alb*1.1;                          // shop windows
    s0*=1.15*E*on;
   }
   int de=(st>>4)&3;if(de>0&&id<40&&dist<110.&&nightly>.3)s0+=festive(h,sz,de,max(e.x*sz.x,e.y*sz.y),r)*E*(1.-smoothstep(80.,110.,dist));
   c+=s0*gl*(1.-.35*pow(clamp(1.-abs(dot(rd,N)),0.,1.),4.));
  }
"""+s[j:]
# ---- damp ground: sharp images of the strong lamps
once("uniform highp sampler2D tRoad;\nfloat lineMask(","""uniform highp sampler2D tRoad;
uniform int uGN;uniform vec4 uGL[28];
vec3 wetShine(vec3 P,vec3 n,float a){
 vec3 V=normalize(cam.xyz-P),s=vec3(0.);float a2=a*a;
 for(int i=0;i<uGN;i++){vec3 L=uGL[i*2].xyz-P;float r2=dot(L,L);L*=inversesqrt(r2);float nl=dot(n,L);if(nl<=0.)continue;vec3 H=normalize(V+L);float nh=clamp(dot(n,H),0.,1.),q=nh*nh*(a2-1.)+1.,D=min(a2/(3.1416*q*q),90.),F=.02+.98*pow(1.-max(dot(V,H),0.),5.);
  s+=uGL[i*2+1].rgb*uGL[i*2].w*D*F/(4.*max(nl,.05)*max(dot(n,V),.05)+.10)*nl/(r2+3.);}
 return s;
}
float lineMask(""")
once("  c0+=textureLod(tE,reflect(-V,n),4.).rgb*weight*(.026+.055*darkness())*mix(.56,1.,sh);\n }","""  c0+=textureLod(tE,reflect(-V,n),4.).rgb*weight*(.026+.055*darkness())*mix(.56,1.,sh);
 }
 if(uGN>0&&dist<150.){
  // damp asphalt and paving after dark: a thin film everywhere, puddles in the low spots
  float hard=clamp(a+c*.8+v*.55,0.,1.);
  if(hard>.05){
   float pool=smoothstep(.535,.60,nz(p*.31+vec2(17.,4.)).r*.55+nz(p*.93+vec2(3.,51.)).g*.45)*smoothstep(0.,.35,hard)*(1.-smoothstep(45.,90.,dist))*(1.-shelter*.8);
   vec3 flatN=normalize(mix(n,N,pool*.94+.05));float rough=mix(.30+.10*n3.g,.055,pool);
   c0*=1.-.30*pool*hard;
   c0+=wetShine(vW,flatN,rough)*hard*ao*mix(.55,1.,pool);
   if(pool>.01){vec3 V=normalize(cam.xyz-vW);float f=.02+.98*pow(1.-max(dot(V,flatN),0.),5.);c0+=textureLod(tE,reflect(-V,flatN),2.).rgb*vec3(.10,.13,.22)*f*pool*hard;}
  }
 }""")
# ---- the glow of Berlin over the southern horizon
once("  c+=night*vec3(.051,.026,.014)*exp(-abs(d.y)*10.);\n","  c+=night*vec3(.051,.026,.014)*exp(-abs(d.y)*10.);\n  c+=night*vec3(.115,.060,.028)*pow(clamp(.18-d.z*.82,0.,1.),1.6)*exp(-max(d.y,0.)*4.2);\n")
# ---- drawing
once("  gl.useProgram(this.P.gnd);gl.uniform1f(ug.uFar,0);","  gl.useProgram(this.P.gnd);Lite.shine(this,cam,this.P.gnd);gl.uniform1f(ug.uFar,0);")
once("  if(rz){rz.clipControlEXT(rz.LOWER_LEFT_EXT,rz.NEGATIVE_ONE_TO_ONE_EXT);gl.clearDepth(1);gl.depthFunc(gl.LEQUAL)}\n  this.show(","  Lite.draw(this,cam);\n  if(rz){rz.clipControlEXT(rz.LOWER_LEFT_EXT,rz.NEGATIVE_ONE_TO_ONE_EXT);gl.clearDepth(1);gl.depthFunc(gl.LEQUAL)}\n  this.show(")
open(D+'index.html','w',encoding='utf8').write(s);print('light patched')
