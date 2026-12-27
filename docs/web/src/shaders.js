// ---------- GLSL. Coordinates as in Unity: x east, y up, z north. Colours are linear until tone().
const HEAD=`#version 300 es
precision highp float;precision highp int;precision highp sampler2DArray;precision highp sampler2DArrayShadow;precision highp samplerCube;
layout(std140) uniform Frame{mat4 VP;mat4 SM[3];vec4 cam;vec4 sun;vec4 sunC;vec4 split;vec4 par;vec4 lamp;vec4 lampD;vec4 opt;};
`;
// par: fog density, shadow texel, wind, exposure   opt: normal maps, anti tiling, shadow taps, cascades
const LIGHT=`
uniform sampler2DArrayShadow tS;uniform samplerCube tE;uniform sampler2D tQ;
const vec3 ZEN=vec3(.30,.38,.52),HOR=vec3(.64,.68,.72),GND=vec3(.19,.175,.14);
vec3 amb(vec3 n){float t=n.y;vec3 s=mix(HOR,ZEN,clamp(t*.75+.15,0.,1.))*.92;return mix(GND+HOR*.16,s,smoothstep(-.7,.75,t));}
vec4 nz(vec2 p){return texture(tQ,p/256.);}
float shTap(int i,vec3 q){return texture(tS,vec4(q.xy,float(i),q.z));}
float shadow(vec3 wp,vec3 n){
 if(opt.w<.5)return 1.;float d=distance(wp,cam.xyz);int i=d<split.x?0:d<split.y?1:2;if(float(i)>opt.w-.5||d>split.z)return 1.;
 float nl=clamp(dot(n,sun.xyz),0.,1.);float w=i==0?.012:i==1?.035:.11;vec3 p=wp+n*w*(1.6-nl)*1.3+sun.xyz*w*.8;
 for(;i<int(opt.w+.5);i++){vec3 q=(SM[i]*vec4(p,1.)).xyz*.5+.5;if(q.x<.004||q.y<.004||q.x>.996||q.y>.996||q.z>1.)continue;
  float t=par.y,s;if(opt.z<1.5)s=(shTap(i,q+vec3(-t,-t,0.)*.5)+shTap(i,q+vec3(t,-t,0.)*.5)+shTap(i,q+vec3(-t,t,0.)*.5)+shTap(i,q+vec3(t,t,0.)*.5))*.25;
  else{float r=i==0?1.25:.9;s=0.;for(int a=-1;a<=1;a++)for(int b=-1;b<=1;b++)s+=shTap(i,q+vec3(float(a),float(b),0.)*t*r);s/=9.;}
  float e=i==int(opt.w-.5)?smoothstep(split.z*.82,split.z,d):0.;return mix(s,1.,e);}
 return 1.;}
vec3 fogC(vec3 v){float s=max(dot(v,sun.xyz),0.);return mix(vec3(.60,.70,.80),vec3(.98,.90,.76),.32*s*s*s);}
vec3 tone(vec3 c,vec3 wp){vec3 v=wp-cam.xyz;float d=length(v);v/=max(d,1e-3);float f=1.-exp(-pow(d*par.x,1.35));c=mix(c,fogC(v),f*.97);
 c*=par.w;c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);float l=dot(c,vec3(.3,.59,.11));c=mix(vec3(l),c,.87);return pow(clamp(c,0.,1.),vec3(.4545));}
vec3 beam(vec3 wp,vec3 n){if(lamp.w<.5)return vec3(0.);vec3 l=lamp.xyz-wp;float d=length(l);l/=d;float c=dot(-l,lampD.xyz);return vec3(1.,.93,.80)*smoothstep(.86,.97,c)*max(dot(n,l),0.)*26./(1.+d*d*.16)*smoothstep(42.,14.,d);}
vec3 light(vec3 alb,vec3 n,vec3 wp,float ro,float f0,float ao,float metal,float sh){
 vec3 V=normalize(cam.xyz-wp);float nl=max(dot(n,sun.xyz),0.),nv=max(dot(n,V),.001);vec3 H=normalize(V+sun.xyz);float nh=max(dot(n,H),0.),vh=max(dot(V,H),0.);
 float a=max(ro*ro,.03),a2=a*a,q=nh*nh*(a2-1.)+1.,D=a2/(q*q),k=a*.5+.03,G=.25/((nl*(1.-k)+k)*(nv*(1.-k)+k));vec3 F0=mix(vec3(f0),alb,metal),F=F0+(1.-F0)*pow(1.-vh,5.);vec3 dif=alb*(1.-metal);
 vec3 c=(dif*(1.-F)+min(D*G,60.)*F)*sunC.rgb*nl*sh;c+=dif*amb(n)*ao*mix(vec3(1.),1.+alb*.6,1.-ao);
 vec3 R=reflect(-V,n);vec3 Fr=F0+(max(vec3(1.-ro),F0)-F0)*pow(1.-nv,5.);c+=textureLod(tE,R,ro*6.5).rgb*Fr*ao*mix(1.,sh*.35+.65,ro);
 return c+dif*beam(wp,n);}
vec3 bump(vec3 N,vec3 wp,vec2 uv,vec2 m,float k){vec3 a=dFdx(wp),b=dFdy(wp);vec2 s=dFdx(uv),t=dFdy(uv);vec3 A=cross(b,N),B=cross(N,a);vec3 T=A*s.x+B*t.x,U=A*s.y+B*t.y;float i=max(dot(T,T),dot(U,U));if(i<1e-12)return N;i=inversesqrt(i);return normalize(N-(T*m.x+U*m.y)*i*k);}
`;
const VS_OBJ=HEAD+`
layout(location=0) in vec3 aP;layout(location=1) in ivec4 aN;layout(location=2) in vec2 aU;layout(location=3) in vec4 aC;
layout(location=5) in vec4 iP;layout(location=6) in vec4 iS;layout(location=7) in vec4 iT;layout(location=8) in vec4 iR;
out vec3 vW,vN;out vec2 vU;out vec4 vC;out float vM;out vec4 vT;vec3 qr(vec3 v){return v+2.*cross(iR.xyz,cross(iR.xyz,v)+iR.w*v);}
void main(){float c=cos(iP.w),s=sin(iP.w);vec3 p=aP*iS.xyz,n=vec3(aN.xyz)/127./iS.xyz;p=vec3(p.x*c+p.z*s,p.y,p.z*c-p.x*s);vN=qr(vec3(n.x*c+n.z*s,n.y,n.z*c-n.x*s));vW=qr(p)+iP.xyz;vU=aU;vC=aC;vM=float(aN.w&255);vT=iT;gl_Position=VP*vec4(vW,1.);}`;
const FS_OBJ=HEAD+LIGHT+`
in vec3 vW,vN;in vec2 vU;in vec4 vC;in float vM;in vec4 vT;out vec4 o;
uniform sampler2DArray tA,tN,tX;uniform sampler2D tR;uniform int uCut,uFar;
uniform sampler2D tDetail;
vec2 detailCoord(vec2 p){return clamp(vec2((p.x+614.4)/2457.6,(1843.2-p.y)/2457.6),vec2(.001,.001),vec2(.999,.999));}
vec3 worldDetail(vec2 p,float band){vec2 q=detailCoord(p);return textureLod(tDetail,vec2(q.x,(q.y+band)/3.),0.).rgb;}

const vec4 LAY[20]=vec4[20](vec4(.55,.9,0.,.6),vec4(1.,.85,0.,1.),vec4(1.,.62,0.,1.),vec4(1.1,.8,0.,1.),vec4(.5,.95,0.,1.),vec4(1.,.42,.35,1.),vec4(.5,.85,0.,1.),vec4(1.,.8,0.,1.),vec4(1.,.75,0.,1.),vec4(1.,.6,.1,1.),
 vec4(1.,.85,0.,1.),vec4(1.,.85,0.,1.),vec4(1.,.8,0.,1.),vec4(.6,.8,0.,1.),vec4(.6,.8,0.,1.),vec4(.6,.8,0.,1.),vec4(.9,.8,0.,1.),vec4(.6,.8,0.,1.),vec4(1.2,.9,0.,1.),vec4(1.,.8,0.,1.));
vec3 lin(vec3 c){return c*c*(c*.305+.68)+c*.0125;}
void main(){
 int m=int(vM+.5);vec3 N=normalize(vN);if(uCut==1&&!gl_FrontFacing)N=-N;vec3 tint=lin(vC.rgb)*(m==67?vT.rgb:vec3(1.));float ao=vC.a,ro=.7,f0=.04,me=0.,al=1.;vec3 alb=tint,em=vec3(0.);vec3 n=N;float dist=distance(vW,cam.xyz);
 if(m<32&&uFar==1){int k=m<20?m:m==20?3:m==21?4:m==22?5:m==23?9:19;ro=LAY[k].y;me=LAY[k].z;}
 else if(m<32){
  vec2 uv=vU*32.;bool detailNorth=vW.z>614.35||vW.x>614.35;int original=m;bool ort=m>=20;
  if(detailNorth&&(m<3||ort)){vec3 T=abs(N.y)<.98?normalize(vec3(-N.z,0.,N.x)):vec3(1.,0.,0.);vec3 U=normalize(cross(N,T));float scale=m==0?2.4:m==1?1.05:m==2?1.15:m==20?2.2:m==21?4.:m==22?2.2:m==23?1.6:2.4;uv=vec2(dot(vW,T),dot(vW,U))/scale;}if(ort){m=m==20?3:m==21?4:m==22?5:m==23?9:19;vec3 b=texture(tR,vec2(vW.x+614.4,614.4-vW.z)/1228.8).rgb;tint=lin(b)*vC.r*1.99;}vec4 L=LAY[m];vec3 t=texture(tA,vec3(uv,float(m))).rgb*4.;
  if(m==3||m==19){alb=tint*mix(vec3(dot(t,vec3(.333))),t,.45);}else alb=tint*t;
  if(m==3&&N.y>.20&&N.y<.985){
   vec3 tangent=normalize(vec3(-N.z,0.,N.x));vec3 slope=normalize(cross(N,tangent));
   vec2 tile=vec2(dot(vW,tangent)/.30,dot(vW,slope)/.36);float row=floor(tile.y);
   float seamX=abs(fract(tile.x+mod(row,2.)*.5)-.5),seamY=abs(fract(tile.y)-.5);
   float edge=max(smoothstep(.43,.49,seamX),smoothstep(.435,.49,seamY));float tFade=(1.-smoothstep(20.,57.,dist))*(1.-smoothstep(.12,.45,max(fwidth(tile.x),fwidth(tile.y))));
   float shift=nz(vec2(floor(tile.x+mod(row,2.)*.5),row)*.11).r;
   alb*=mix(1.,(.94+.14*shift)*(1.-edge*.24),tFade);
  }
  if((m==5||m==9)&&abs(N.y)<.22){float ridge=abs(fract(vW.y/.24)-.5);alb*=mix(1.,1.-smoothstep(.42,.49,ridge)*.18,1.-smoothstep(15.,55.,dist));}
  if(m==7||m==8){float grain=nz(vec2((vW.x+vW.z)*29.,vW.y*.8)).g;alb*=mix(1.,.86+.25*grain,1.-smoothstep(16.,65.,dist));}

  ro=L.y;me=L.z;
  if(opt.x>.5&&dist<90.){vec3 q=texture(tN,vec3(uv,float(m))).rgb;n=bump(N,vW,uv,(q.xy*2.-1.),L.x*(1.-smoothstep(45.,90.,dist)));ro=mix(ro,q.z,.5);}
  // weather: large patches, splash zone, streaks
  float a=nz(vec2(vW.x+vW.z,vW.y*.7+vW.x*.3)*1.7).r,b=nz(vec2((vW.x-vW.z)*2.6+vW.x*.7,vW.y*.35)*3.).g;alb*=.93+.14*a;
  if(m<3){alb*=mix(vec3(1.),vec3(.78,.76,.70),(1.-vC.a)*.45+.10*smoothstep(.55,.9,b));
   if(detailNorth&&abs(N.y)<.25){float gy=worldDetail(vW.xz,1.).b*22.-10.;float wallY=vW.y-gy;
    float foot=1.-smoothstep(.20,.62,wallY);float splash=exp(-max(0.,wallY)*1.5);
    float streak=nz(vec2((vW.x+vW.z)*4.,vW.y*.18)).r;
    float grain=nz(vec2(vW.x+vW.z,vW.y)*32.).g;
    alb*=mix(vec3(1.),vec3(.76,.71,.64),splash*(.18+.16*streak));alb*=(.90+.13*grain)*(.89+.16*nz(vW.xz*.55+vW.y*.22).g);
    vec3 concrete=texture(tA,vec3(vec2(vW.x+vW.z,vW.y)/2.6,6.)).rgb*4.*vec3(.17,.165,.155);
    alb=mix(alb,concrete,foot*.86);ro=mix(ro,.92,foot);
   }
  }else if(detailNorth&&ort){float streak=nz(vW.xz*.87+vec2(vW.y*.9,2.)).r;alb*=.87+.24*streak;ro=mix(ro,.78,.18);}
 }else if(m==32){ // window or door set back in its opening; colour channels: width/6, height/6, cell
  vec2 sz=vC.rg*6.;int id=int(vC.b*255.+.5);vec2 cell=vec2(float(id&7),float(id>>3));vec3 T=normalize(cross(N,vec3(0.,1.,0.)));vec3 B=normalize(cross(T,N));if(B.y<0.)B=-B;
  vec3 rd=normalize(vW-cam.xyz);vec3 d=vec3(dot(rd,T),dot(rd,B),-dot(rd,N));vec2 p=vU*sz;float D=id<40?(vW.z>614.35?.145:.11):.05;vec2 e=fwidth(vU);
  float k=D/max(d.z,.04);vec2 h=p+d.xy*k;vec3 s3=vec3(dot(sun.xyz,T),dot(sun.xyz,B),dot(sun.xyz,N));
  if(dist<70.&&(h.x<0.||h.y<0.||h.x>sz.x||h.y>sz.y)){ // reveal
   float tx=d.x>0.?(sz.x-p.x)/d.x:d.x<0.?-p.x/d.x:1e9,ty=d.y>0.?(sz.y-p.y)/d.y:d.y<0.?-p.y/d.y:1e9;alb=vec3(.60,.59,.56);ro=.85;n=tx<ty?T*(-sign(d.x)):B*(-sign(d.y));ao*=.62;if(ty<tx&&d.y<0.)alb=vec3(.42,.41,.39);
   vec3 c=light(alb,n,vW,ro,f0,ao,0.,shadow(vW,N)*(ty<tx&&d.y>0.?0.:.7));o=vec4(tone(c,vW),1.);return;}
  vec2 q=dist<70.?clamp(h/sz,.002,.998):vU;vec4 t=textureGrad(tX,vec3(vec2(cell.x+.012+q.x*.976,cell.y+.012+(1.-q.y)*.976)/8.,0.),vec2(dFdx(vU.x),-dFdx(vU.y))/8.,vec2(dFdy(vU.x),-dFdy(vU.y))/8.);
  float sh=shadow(vW,N);if(s3.z>0.&&dist<70.){vec2 z=q*sz+s3.xy/s3.z*D;if(z.y>sz.y||z.x<0.||z.x>sz.x)sh=0.;}
  float gl=1.-t.a;alb=t.rgb;ro=mix(.45,.06,gl);f0=mix(.04,.09,gl);ao*=mix(.80,1.,gl);
  if(vW.z>614.35){vec2 edge=min(q,1.-q)*sz;float trim=1.-smoothstep(.025,.065,min(edge.x,edge.y));alb*=mix(1.,.65,trim);alb=mix(alb,alb*vec3(.92,.97,1.04),gl*.45);ao*=mix(1.,.85,trim);}
  vec3 c=light(alb,N,vW,ro,f0,ao,0.,sh);o=vec4(tone(c,vW),1.);return;
 }else if(m<40){vec4 t=texture(tX,vec3(vU,float(m-32)));alb=t.rgb*tint;al=t.a;ro=.62;if(uCut==0)al=1.;
 }else if(m==64){ro=.72;float a=nz(vW.xz*5.+vW.y*3.).r;alb*=.94+.12*a;}
 else if(m==65){ro=.38;}else if(m==66){ro=.48;me=.66;float pat=nz(vW.xz*9.+vW.y*7.).g;alb*=.78+.34*pat;ro+=.13*nz(vW.xz*31.+vW.y*11.).r;}
 else if(m==67){ro=.42;vec3 V=normalize(cam.xyz-vW);float f=.04+.96*pow(1.-max(dot(N,V),0.),5.);float sh=shadow(vW,N);vec3 c=light(alb,N,vW,.5,.04,ao,0.,sh);vec3 H=normalize(V+sun.xyz);
  c+=textureLod(tE,reflect(-V,N),.6).rgb*f*ao*1.05+sunC.rgb*sh*pow(max(dot(N,H),0.),900.)*9.;o=vec4(tone(c,vW),1.);return;}
 else if(m==68||m==69){alb=m==68?vec3(.012,.015,.017):tint*.12;ro=.05;f0=.07;}
 else if(m==70){alb=vec3(.75);ro=.12;f0=.08;em=vec3(1.,.95,.85)*(lamp.w>.5&&vT.w>1.5?4.:.05);}
 else if(m==71){ro=.18;f0=.06;em=tint*(vT.w>1.5&&lampD.w>.2?lampD.w*3.5:.10);}
 else if(m==72){ro=.86;}
 else if(m==73){ro=.04;f0=.03;n=normalize(N+vec3(nz(vW.xz*9.+cam.w*.6).r-.5,0.,nz(vW.zx*9.-cam.w*.5).g-.5)*.10);}
 else if(m==74){vec4 t=texture(tX,vec3(vU,6.));alb=t.rgb*tint;al=t.a;ro=.5;}
 else if(m==75){float w=nz(vW.xz*7.).r*.6+nz(vW.zx*31.).g*.4;alb=mix(vec3(.16),vec3(.62,.62,.59),smoothstep(.20,.42,w));al=smoothstep(.16,.30,w);ro=.65;}
 else if(m==76){al=vC.a;ao=1.;ro=.12;f0=.06;}
 if(uCut==1){float w=fwidth(al);if(m!=76)al=clamp((al-.42)/max(w,.02)+.5,0.,1.);if(al<.04)discard;}
 vec3 c=light(alb,n,vW,ro,f0,ao,me,shadow(vW,N))+em;
 o=vec4(tone(c,vW),uCut==1?al:1.);}`;
const VS_GND=HEAD+`
layout(location=0) in vec3 aP;layout(location=1) in vec4 aN;layout(location=5) in vec4 iP;layout(location=6) in vec4 iS;out vec3 vW,vN;out float vK;
void main(){vW=aP*iS.xyz+iP.xyz;vN=aN.xyz;vK=aN.w*127.;gl_Position=VP*vec4(vW,1.);}`;
const FS_GND=HEAD+LIGHT+`
in vec3 vW,vN;in float vK;out vec4 o;uniform sampler2DArray tA,tN;uniform sampler2D tB,t1,t2,tG;uniform float uFar;
uniform sampler2D tDetail;
vec2 detailCoord(vec2 p){return clamp(vec2((p.x+614.4)/2457.6,(1843.2-p.y)/2457.6),vec2(.001,.001),vec2(.999,.999));}
vec3 worldDetail(vec2 p,float band){vec2 q=detailCoord(p);return textureLod(tDetail,vec2(q.x,(q.y+band)/3.),0.).rgb;}
vec3 N2;float RO;
// NORTH_PALETTE — original southern palette, smoothly fade across the existing 614.4 m seam.
float northFade(vec2 p){return smoothstep(614.4,642.4,max(p.y,p.x));}
float northGain(float a,float c,float v,float l,float w,vec2 p){return mix(1.,a*.66+c*.66+v*.54+l*.57+w*.66,northFade(p));}
vec3 lay(int i,vec2 p,float sz,float k,float w,bool two,float far){ // colour ratio, adds normal and roughness
 vec2 uv=p/sz,dx=dFdx(uv),dy=dFdy(uv);vec3 c=textureGrad(tA,vec3(uv,float(i)),dx,dy).rgb,q=vec3(.5,.5,.8);if(far<1.&&opt.x>.5)q=textureGrad(tN,vec3(uv,float(i)),dx,dy).rgb;
 if(two&&opt.y>.5){vec2 u2=vec2(uv.y*.83+uv.x*.56,uv.x*.83-uv.y*.56)*.71+.37;float f=smoothstep(.38,.62,nz(p*1.1).b);c=mix(c,textureGrad(tA,vec3(u2,float(i)),dx*.71,dy*.71).rgb,f);}
 N2+=w*vec3((q.x*2.-1.)*k*(1.-far),0.,(q.y*2.-1.)*k*(1.-far));RO+=w*q.z;return c*4.;}
void main(){
 vec2 p=vW.xz,uv=vec2(p.x+614.4,614.4-p.y)/1228.8;float dist=distance(vW,cam.xyz),far=smoothstep(28.,85.,dist);vec3 N=normalize(vN);N2=vec3(0.);RO=0.;
 vec3 eco=worldDetail(p,1.);float meadow=eco.r;
 if(uFar>0.){vec3 b=worldDetail(p,0.);b=b*b*(b*.305+.68)+b*.0125;
  float variation=nz(p*.12).r*.6+nz(p*.42).g*.4;b*=mix(1.,.85+.30*variation,meadow);
  o=vec4(tone(light(b,N,vW,.86,.035,1.,0.,shadow(vW,N)),vW),1.);return;}
 vec3 base=texture(tB,uv).rgb;base=base*base*(base*.305+.68)+base*.0125;vec4 q1=texture(t1,uv);vec3 d1=(q1.rgb-.5)*5.;vec2 d2=texture(t2,uv).rg;float ds=(q1.a-.5)*5.;
 vec4 n1=nz(p*3.1),n2=nz(p.yx*.62+31.),n3=nz(p*17.);float e=max(.05,fwidth(uv.x)*1228.8*.8),r=(n1.r-.5)*.34+(n3.g-.5)*.16;
 vec2 g=vec2(p.x*.9703+p.y*.2419,p.y*.9703-p.x*.2419); // paving follows the street grid
 float a=smoothstep(-e,e,d1.r),c=smoothstep(-e,e,ds)*(1.-a),v=smoothstep(-e,e,d1.g+r*.45)*(1.-a)*(1.-c),l=smoothstep(-e*3.,e*3.,d1.b+r*1.2)*(1.-a)*(1.-c)*(1.-v);float skirt=smoothstep(0.,24.,max(abs(p.x-500.)-1000.,max(-500.-p.y,p.y-1500.)));
 a*=1.-skirt;c*=1.-skirt;v*=1.-skirt;l*=1.-skirt;
 float w=1.-a-c-v-l,ao=d2.g;base*=northGain(a,c,v,l,w,p);
 base=mix(base,vec3(.11,.156,.056)*(.92+.16*n2.g),skirt);
 vec3 commonBase=a*vec3(.227,.231,.239)+c*vec3(.254,.258,.254)+v*vec3(.220,.216,.202)+l*vec3(.175,.172,.163)+w*vec3(.11,.156,.056);
 base=mix(base,commonBase,a*.80+c*.65+v*.65+l*.60+w*.32);
 if(vK>1.5){vec3 q=lay(6,vec2(p.x+p.y,vW.y*3.+p.x-p.y)*.7,1.6,.5,1.,false,far);vec3 al=vec3(.30,.295,.285)*q*(.82+.36*n1.g);vec3 c0=light(al,normalize(N+N2),vW,.8,.04,ao*.95+.05,0.,shadow(vW,N));o=vec4(tone(c0,vW),1.);return;}
 vec3 alb=vec3(0.),bg=mix(base,vec3(dot(base,vec3(.3,.5,.2))),.72),bp=mix(base,vec3(dot(base,vec3(.3,.5,.2)))*vec3(1.02,1.,.97),.45*(1.-smoothstep(1.12,1.32,base.r/max(base.b,.01))));
 if(a>.004){vec3 q=lay(13,p,2.3,.55,a,true,far);float cr=nz(p*.9+7.).a,pa=smoothstep(.52,.60,n2.r);q*=.90+.20*n2.g;q=mix(q,q*.80,pa*.55);float ck=abs(nz(p*2.2).r-.5)+abs(nz(p*.35).b-.5)*.8;q*=mix(.58,1.,smoothstep(.0,.028,ck));
  // Fine irregular fissures and repaired asphalt, restrained to aged patches.
  float fiss=abs(nz(p*vec2(1.7,2.4)+nz(p*.33).rg*.32).r-.5);float crack=(1.-smoothstep(.007,.026+fwidth(fiss),fiss))*smoothstep(.48,.72,n2.b)*(1.-far);
  q*=1.-crack*.27;alb+=a*bg*q*.74;}
 if(c>.004){vec3 q=lay(12,g,1.7,1.1,c,false,far);alb+=c*mix(base,vec3(dot(base,vec3(.3,.5,.2))),.6)*q*.78;}
 if(v>.004){float red=smoothstep(1.12,1.32,base.r/max(base.b,.01)),ty=d2.r;vec3 q=(ty<.2?red>.5:ty>.55)?lay(11,g.yx,1.55,.9,v,false,far):lay(10,g,1.95,.9,v,false,far);if(ty>.85)q*=mix(vec3(1.),lay(16,p,.62,.8,v*.5,true,far),.8*(1.-far*.7));float ed=smoothstep(.30,.02,d1.g);q*=mix(1.,.70+.4*n3.r,ed*.55);alb+=v*bp*q*(.74+.18*n2.g);}
 if(l>.004){vec3 q=lay(base.r>.19?17:16,p,base.r>.19?2.9:1.7,1.1,l,true,far);alb+=l*base*q*(.76+.22*n1.b);}
 if(w>.004){float f=smoothstep(.35,.72,max(d2.r,eco.g*.77)*smoothstep(.15,.8,-d1.g)+(n1.b-.5)*.5);vec3 q=vec3(1.),s=vec3(1.);if(f<.99)q=lay(14,p,2.7,.7,w*(1.-f),true,far);if(f>.01)s=lay(15,p,2.6,.8,w*f,true,far);float dry=smoothstep(.45,.78,n2.b*.6+n1.g*.4);
  vec3 gr=base*mix(vec3(1.),q,.85)*(.66+.34*n2.r);gr=mix(gr,gr*vec3(1.30,1.10,.86),dry*.5);float edge=max(max(d1.g,d1.r),d1.b);gr=mix(gr,vec3(.17,.135,.085)*(.6+.5*q.r),smoothstep(-.42,-.02,edge+(n3.r-.5)*.35)*.62);
  // Distinct grass species/tones across large open parcels; no fabricated crop rows.
  float meadowNoise=nz(p*.12).r*.6+nz(p*.42).g*.4;
  gr*=mix(vec3(1.),mix(vec3(.80,.91,.72),vec3(1.13,1.06,.87),meadowNoise),meadow);
  vec3 fo=mix(vec3(.105,.078,.045),base*.8,.30)*s;fo*=.85+.30*n1.g;
  alb+=w*mix(gr,fo,f);}
 // Edge paint on the measured two-lane main-road corridor. No paint at side-road mouths.
 vec3 markings=worldDetail(p,2.);float roadD=markings.b*8.;float paintAA=clamp(fwidth(roadD)*.65,.018,.095);float edgePaint=(1.-smoothstep(.05,.05+paintAA,abs(roadD-3.13)))*a*markings.r*northFade(p);
 alb=mix(alb,vec3(.53,.53,.50)*(.72+.28*n3.g),edgePaint*.92);
 // Concrete curb edging only where mapped asphalt actually meets mapped paving.
 // Visual edge on existing terrain; original 3D curb meshes remain intact.
 float kerb=(1.-smoothstep(.08,.18+e*.55,abs(d1.r+.09)))*smoothstep(-.04,.24,d1.g)*(1.-far*.9);
 float kJoint=smoothstep(.46,.49,abs(fract((p.x+p.y)*2.)-.5));
 alb=mix(alb,vec3(.29,.284,.266)*(.83+.22*n1.g)*(1.-.19*kJoint),kerb*.82);
 // Leaf litter, moss and sparse grassy edge variations on natural ground only.
 float moss=smoothstep(.61,.85,nz(p*.66).g)*eco.g*w*(1.-far*.65);
 alb=mix(alb,alb*vec3(.81,1.12,.64),moss*.68);

 vec3 n=normalize(N+N2);float ro=mix(.62,1.,RO);vec3 c0=light(alb,n,vW,ro,.035,ao,0.,shadow(vW,N));o=vec4(tone(c0,vW),1.);}`;
// foliage: leaf cards, bark
const VS_FOL=HEAD+`
layout(location=0) in vec3 aP;layout(location=1) in ivec4 aN;layout(location=2) in vec2 aU;layout(location=3) in vec4 aC;layout(location=5) in vec4 iP;layout(location=6) in vec4 iS;layout(location=7) in vec4 iT;
out vec3 vW,vN;out vec2 vU;out vec4 vC;out vec3 vT;out float vF;uniform sampler2D tB;uniform float uG;
void main(){float c=cos(iP.w),s=sin(iP.w);vec3 p=aP*iS.xyz,n=vec3(aN.xyz)/127./iS.xyz;if(iT.w>.5)p.y*=1.-smoothstep(uG*.55,uG,distance(iP.xyz,cam.xyz));p=vec3(p.x*c+p.z*s,p.y,p.z*c-p.x*s);vN=vec3(n.x*c+n.z*s,n.y,n.z*c-n.x*s);vec3 w=p+iP.xyz;float t=cam.w,h=clamp(p.y*.09,0.,1.);
 w.x+=(sin(t*1.1+w.z*.13+w.x*.21)*.055*h*h+sin(t*3.3+aP.x*3.1+aP.y*2.3)*.022*aC.g)*par.z;w.z+=(cos(t*.9+w.x*.17)*.05*h*h+sin(t*2.9+aP.z*3.7+aP.y)*.02*aC.g)*par.z;vW=w;vU=aU;vC=aC;vT=iT.rgb;vF=iS.w;if(iT.w>.5){vec3 b=textureLod(tB,vec2(iP.x+614.4,614.4-iP.z)/1228.8,1.).rgb;b=b*b*(b*.305+.68)+b*.0125;b*=mix(1.,.66,smoothstep(614.4,642.4,max(iP.z,iP.x)));vT=b*iT.rgb;vF=2.+clamp(aP.y,0.,1.);}gl_Position=VP*vec4(w,1.);}`;
const FS_FOL=HEAD+LIGHT+`
in vec3 vW,vN;in vec2 vU;in vec4 vC;in vec3 vT;in float vF;out vec4 o;uniform sampler2D tL,tLN;uniform int uA2C;
float hash(vec2 p){return fract(52.9829189*fract(dot(p,vec2(.06711056,.00583715))));}
void main(){vec4 t=texture(tL,vU);bool leaf=vC.b>.5;float a=t.a;if(leaf){float w=max(fwidth(a),.03);a=clamp((a*(1.+.35*max(0.,log2(max(length(dFdx(vU)),length(dFdy(vU)))*2048.)*.5))-.45)/w+.5,0.,1.);}else a=1.;
 if(vF<1.){float h=hash(gl_FragCoord.xy);if(vF>0.?h>vF:h<=-vF)discard;}if(leaf&&vF<1.5){float d=distance(vW,cam.xyz);if(d<1.7&&hash(gl_FragCoord.yx+3.)>smoothstep(.5,1.7,d))discard;}if(uA2C==1){if(a<.06)discard;}else if(a<.5)discard;
 vec3 alb=t.rgb*mix(vec3(1.),vT,leaf?1.:.4);if(vF>1.5){float g=dot(t.rgb,vec3(.33,.55,.12))/.085,h=vF-2.;alb=vT*mix(vec3(1.),vec3(1.03,1.04,.86),h)*mix(.50,.86,h)*mix(1.,clamp(g,.4,1.9),.6);}else if(leaf)alb=mix(vec3(dot(alb,vec3(.33,.55,.12))),alb,.78)*vec3(.80,.74,.80);vec3 N=normalize(vN);vec3 V=normalize(cam.xyz-vW);vec3 n=N;if(dot(n,V)<0.&&!leaf)n=-n;float ao=vC.r;
 if(leaf&&opt.x>.5){vec2 q=texture(tLN,vU).rg*2.-1.;n=normalize(n+(q.x*normalize(cross(vec3(0.,1.,0.),V))+vec3(0.,q.y,0.))*.45);}
 float sh=shadow(vW,leaf?sun.xyz:n);float nl=dot(n,sun.xyz);float d=leaf?clamp(nl*.72+.28,0.,1.):max(nl,0.);
 vec3 c=alb*sunC.rgb*d*sh*mix(.55,1.,ao);if(leaf){float b=pow(max(dot(-V,sun.xyz),0.),3.)*.9+max(-nl,0.)*.35;c+=alb*vec3(1.05,1.10,.50)*sunC.rgb*b*sh*(vF>1.5?.12:.42)*ao;}
 c+=alb*amb(n)*ao*(leaf?1.12:1.);vec3 H=normalize(V+sun.xyz);if(leaf&&vF<1.5)c+=sunC.rgb*sh*pow(max(dot(n,H),0.),22.)*.030*ao;c+=alb*beam(vW,n)*.8;o=vec4(tone(c,vW),uA2C==1?a:1.);}`;
// far trees: pre-rendered views on upright cards
const VS_IMP=HEAD+`
layout(location=0) in vec2 aQ;layout(location=5) in vec4 iP;layout(location=6) in vec4 iS;layout(location=7) in vec4 iT;uniform vec4 uM;out vec3 vW;out vec2 vU;out vec4 vR;out vec3 vT;out float vH;out float vF;
void main(){vF=iS.w;vec3 d=cam.xyz-iP.xyz;vec2 v=normalize(d.xz);float a=atan(v.x,v.y)-iP.w;float k=floor(mod(a/6.2831853*8.+.5,8.));vec3 R=vec3(-v.y,0.,v.x);vec3 w=iP.xyz+R*aQ.x*uM.x*iS.x+vec3(0.,aQ.y*uM.y*iS.y-uM.z*iS.y,0.);vW=w;vH=aQ.y;vU=(vec2(k,uM.w)+vec2(aQ.x*.5+.5,aQ.y)*vec2(.98)+.01)/vec2(8.,16.);vR=vec4(R,iP.w);vT=iT.rgb;gl_Position=VP*vec4(w,1.);}`;
const FS_IMP=HEAD+LIGHT+`
in vec3 vW;in vec2 vU;in vec4 vR;in vec3 vT;in float vH;in float vF;out vec4 o;uniform sampler2D tI,tJ;uniform int uA2C;
void main(){if(vF<1.){float h=fract(52.9829189*fract(dot(gl_FragCoord.xy,vec2(.06711056,.00583715))));if(vF>0.?h>vF:h<=-vF)discard;}vec4 t=texture(tI,vU);float a=clamp((t.a-.40)/max(fwidth(t.a),.06)+.5,0.,1.);if(a<(uA2C==1?.06:.5))discard;vec3 q=texture(tJ,vU).rgb*2.-1.;vec3 F=vec3(vR.z,0.,-vR.x);vec3 n=normalize(vR.xyz*q.x+vec3(0.,q.y,0.)+F*max(q.z,.05));
 vec3 alb=t.rgb/max(t.a,.05);alb=alb*alb*vT;alb=mix(vec3(dot(alb,vec3(.33,.55,.12))),alb,.80)*vec3(.80,.74,.80);float ao=mix(.55,1.,vH);float nl=clamp(dot(n,sun.xyz)*.72+.28,0.,1.);float sh=distance(vW,cam.xyz)<split.z?shadow(vW+vec3(0.,.4,0.),sun.xyz):1.;vec3 V=normalize(cam.xyz-vW);
 vec3 c=alb*(sunC.rgb*nl*sh*mix(.6,1.,ao)+amb(n)*ao*1.12)+alb*vec3(1.05,1.10,.50)*sunC.rgb*pow(max(dot(-V,sun.xyz),0.),3.)*.34*sh;o=vec4(tone(c,vW),uA2C==1?a:1.);}`;
const VS_BAKE=`#version 300 es
precision highp float;layout(location=0) in vec3 aP;layout(location=1) in ivec4 aN;layout(location=2) in vec2 aU;layout(location=3) in vec4 aC;uniform vec4 uB,uV;out vec3 vN;out vec2 vU;out vec4 vC;
void main(){float c=uB.x,s=uB.y;vec3 p=vec3(aP.x*c-aP.z*s,aP.y,aP.z*c+aP.x*s);vec3 n=vec3(aN.xyz)/127.;vN=vec3(n.x*c-n.z*s,n.y,n.z*c+n.x*s);vU=aU;vC=aC;gl_Position=vec4(-p.x/uV.x,(p.y+uV.z)/uV.y*2.-1.,-p.z/uV.w,1.);}`;
const FS_BAKE=`#version 300 es
precision highp float;in vec3 vN;in vec2 vU;in vec4 vC;uniform sampler2D tL;layout(location=0) out vec4 a;layout(location=1) out vec4 b;
void main(){vec4 t=texture(tL,vU);if(vC.b>.5&&t.a<.4)discard;vec3 n=normalize(vN);a=vec4(sqrt(t.rgb*mix(.72,1.,vC.r)),1.);b=vec4(vec3(-n.x,n.y,n.z)*.5+.5,1.);}`;
// depth only
const VS_DEP=HEAD+`layout(location=0) in vec3 aP;layout(location=2) in vec2 aU;layout(location=1) in ivec4 aN;layout(location=3) in vec4 aC;layout(location=5) in vec4 iP;layout(location=6) in vec4 iS;layout(location=8) in vec4 iR;uniform mat4 uL;out vec2 vU;out float vB;out float vM;
void main(){vM=float(aN.w&255);float c=cos(iP.w),s=sin(iP.w);vec3 p=aP*iS.xyz;p=vec3(p.x*c+p.z*s,p.y,p.z*c-p.x*s);p+=2.*cross(iR.xyz,cross(iR.xyz,p)+iR.w*p);p+=iP.xyz;vU=aU;vB=aC.b;gl_Position=uL*vec4(p,1.);}`;
const FS_DEP=`#version 300 es
precision highp float;void main(){}`;
const FS_DEPA=`#version 300 es
precision highp float;in vec2 vU;in float vB;uniform sampler2D tL;void main(){if(vB>.5&&texture(tL,vU).a<.42)discard;}`;
const FS_DEPC=`#version 300 es
precision highp float;precision highp sampler2DArray;in vec2 vU;in float vB;in float vM;uniform sampler2DArray tX;void main(){int m=int(vM+.5);if(m==76)discard;float l=m==74?6.:m>32&&m<38?float(m-32):-1.;if(l>=0.&&texture(tX,vec3(vU,l)).a<.4)discard;}`;
const VS_SKY=`#version 300 es
precision highp float;uniform mat4 uI;out vec3 vD;void main(){vec2 p=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);vec4 a=uI*vec4(p,1.,1.);vD=a.xyz;gl_Position=vec4(p,.99999,1.);}`;
const FS_SKY=HEAD+`in vec3 vD;out vec4 o;uniform samplerCube tE;void main(){vec3 d=normalize(vD);vec3 c=textureLod(tE,vec3(d.x,max(d.y,.002),d.z),0.).rgb;float s=max(dot(d,sun.xyz),0.);c+=vec3(1.,.92,.78)*(smoothstep(.99985,.99995,s)*30.);float h=exp(-max(d.y,0.)*16.);vec3 f=mix(vec3(.60,.70,.80),vec3(.98,.90,.76),.32*s*s*s);c=mix(c,f,h*.92);
 c*=par.w;c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);float l=dot(c,vec3(.3,.59,.11));c=mix(vec3(l),c,.87);o=vec4(pow(clamp(c,0.,1.),vec3(.4545)),1.);}`;
// sky once into a cube map: gradient, sun glow, two cloud layers lit by the sun, tree line for reflections
const VS_CUBE=`#version 300 es
precision highp float;out vec2 q;void main(){q=vec2(gl_VertexID==1?3.:-1.,gl_VertexID==2?3.:-1.);gl_Position=vec4(q,0.,1.);}`;
const FS_CUBE=`#version 300 es
precision highp float;in vec2 q;out vec4 o;uniform int uF;uniform vec3 uS;uniform sampler2D tQ;
vec3 dir(){vec3 v=uF==0?vec3(1.,-q.y,-q.x):uF==1?vec3(-1.,-q.y,q.x):uF==2?vec3(q.x,1.,q.y):uF==3?vec3(q.x,-1.,-q.y):uF==4?vec3(q.x,-q.y,1.):vec3(-q.x,-q.y,-1.);return normalize(v);}
float N(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return texture(tQ,(i+f+.5)/256.).r;}
float fb(vec2 p){float a=.5,s=0.;for(int i=0;i<6;i++){s+=a*N(p);p=mat2(1.6,1.2,-1.2,1.6)*p+17.3;a*=.5;}return s;}
float den(vec2 p){float w=fb(p*.55+3.);float d=fb(p*1.35+w*1.7);return smoothstep(.47,.74,d*.72+w*.38);}
void main(){vec3 d=dir();float y=max(d.y,0.),s=max(dot(d,uS),0.);vec3 c=mix(vec3(.66,.76,.86),vec3(.13,.29,.60),pow(y,.52));c+=vec3(1.,.86,.62)*(.20*pow(s,6.)+.35*pow(s,60.));
 if(d.y>.015){vec2 p=d.xz/(d.y+.13)*1.25;float a=den(p);vec2 l=uS.xz/(uS.y+.13)*.16;float t=den(p+l)*.6+den(p+l*2.4)*.4;float lit=exp(-t*2.1);vec3 cl=mix(vec3(.52,.58,.68),vec3(1.45,1.38,1.26),lit)*(1.+.8*pow(s,8.)*(1.-a));float k=a*smoothstep(.02,.16,d.y);c=mix(c,cl,k*.94);
  float ci=smoothstep(.50,.85,fb(p*vec2(.6,2.6)*.8+40.));c=mix(c,vec3(1.05,1.06,1.08),ci*.25*(1.-a)*smoothstep(.1,.4,d.y));}
 float an=atan(d.x,d.z);float tl=.008+.018*N(vec2(an*22.+90.,3.))+.016*N(vec2(an*90.+90.,9.));if(d.y<tl){float k=smoothstep(tl,tl-.012,d.y);vec3 g=mix(vec3(.05,.075,.03),vec3(.16,.17,.15),smoothstep(-.02,-.25,d.y));c=mix(c,g,k);}
 o=vec4(c,1.);}`;
// the finished picture goes from its own buffer to the page; uK: used part of the buffer, uH: half a pixel
const FS_OUT=`#version 300 es
precision highp float;in vec2 q;out vec4 o;uniform sampler2D tF;uniform vec4 uK;void main(){o=vec4(texture(tF,min((q*.5+.5)*uK.xy,uK.xy-uK.zw)).rgb,1.);}`;
// two ground masks into four plus two channels
const FS_MASK=`#version 300 es
precision highp float;uniform sampler2D tP,tF;layout(location=0) out vec4 a;layout(location=1) out vec4 b;void main(){ivec2 p=ivec2(gl_FragCoord.xy);vec4 x=texelFetch(tP,p,0),y=texelFetch(tF,p,0);a=vec4(x.rgb,y.r);b=vec4(y.gb,0.,1.);}`;
// colour and separate transparency into one picture
const FS_JOIN=`#version 300 es
precision highp float;uniform sampler2D tP,tF;uniform int uA;out vec4 o;void main(){ivec2 p=ivec2(gl_FragCoord.xy);o=vec4(texelFetch(tP,p,0).rgb,uA>0?texelFetch(tF,p,0).r:1.);}`;
// one size of a photo into its place on the sheet; the tone is the same as in the compressed version
const FS_TILE=`#version 300 es
precision highp float;uniform sampler2D tP;uniform ivec4 uL;out vec4 o;void main(){vec3 c=texelFetch(tP,ivec2(gl_FragCoord.xy)-uL.yz,uL.x).rgb*255.;o=vec4(max(c-vec3(3.5,1.5,3.5),0.)*vec3(1.0282,1.0119,1.0282)/255.,1.);}`;
