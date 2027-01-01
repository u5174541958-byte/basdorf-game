// Generated from the shaders of the browser edition by tools/unity/shaders. Change them there and run mkunity.py again.
#include "Basdorf.hlsl"

Texture2D _BfShadow0,_BfShadow1,_BfShadow2;SamplerComparisonState sampler_BfShadow0;
float shTap(int i,float3 q){float s;if(i==0)s=_BfShadow0.SampleCmpLevelZero(sampler_BfShadow0,q.xy,q.z);else if(i==1)s=_BfShadow1.SampleCmpLevelZero(sampler_BfShadow0,q.xy,q.z);else s=_BfShadow2.SampleCmpLevelZero(sampler_BfShadow0,q.xy,q.z);return s;}
float3 shPos(int i,float3 p){return mul(_BfSM[i],float4(p,1.)).xyz;}
#if UNITY_REVERSED_Z
#define SHBEYOND(z) ((z)<0.)
#else
#define SHBEYOND(z) ((z)>1.)
#endif
TextureCube tE;SamplerState samplertE;
Texture2D tQ;SamplerState samplertQ;
Texture2D tCity;SamplerState samplertCity;
Texture2D tL;SamplerState samplertL;
Texture2D tLN;SamplerState samplertLN;
float uA2C_f;
#define uA2C ((int)(uA2C_f+.5))
static float3 vW;
static float3 vN;
static float2 vU;
static float4 vC;
static float3 vT;
static float vF;
static float4 o;
static const float3 ZEN=float3(.235,.325,.47),HOR=float3(.49,.555,.65),GND=float3(.195,.161,.116);
float3 amb(float3 n){float t=n.y;float3 s=lerp(HOR,ZEN,clamp(t*.75+.15,0.,1.))*.99;float3 irradiance=lerp(GND+HOR*.14,s,smoothstep(-.7,.75,t));
 
 if(sunC.w>.5)return irradiance*float3(.525,.608,.745)+float3(.026,.029,.037)*(1.-abs(t));
 {float k=smoothstep(1.9,2.2,sunC.g)*(1.-step(3.5,sunC.r));irradiance=lerp(irradiance,((float3)(dot(irradiance,float3(.3,.59,.11))))*float3(.97,1.,1.06),.42*k)+k*float3(.085,.074,.050)*(1.-abs(t))*.9;irradiance*=1.+.42*k;}
 float evening=smoothstep(.25,1.,sunC.g)*(1.-smoothstep(1.5,2.3,sunC.g));
 float3 cold=lerp(float3(.38,.50,.66),float3(.97,1.01,1.06),smoothstep(.08,1.8,sunC.g));
 return irradiance*cold+evening*(float3(.067,.039,.033)+float3(.038,.052,.104)*max(t,0.));}
float4 nz(float2 p){return tQ.Sample(samplertQ,p/256.);}
float shadow(float3 wp,float3 n){
 if(opt.w<.5)return 1.;float d=distance(wp,cam.xyz);int i=d<split.x?0:d<split.y?1:2;if(float(i)>opt.w-.5||d>split.z)return 1.;
 float nl=clamp(dot(n,sun.xyz),0.,1.);float w=i==0?.012:i==1?.035:.11;float3 p=wp+n*w*(1.6-nl)*1.3+sun.xyz*w*.8;
 for(;i<int(opt.w+.5);i++){float3 q=shPos(i,p);if(q.x<.004||q.y<.004||q.x>.996||q.y>.996||SHBEYOND(q.z))continue;
  float t=par.y,s;if(opt.z<1.5)s=(shTap(i,q+float3(-t,-t,0.)*.5)+shTap(i,q+float3(t,-t,0.)*.5)+shTap(i,q+float3(-t,t,0.)*.5)+shTap(i,q+float3(t,t,0.)*.5))*.25;
  else{float r=i==0?1.38:1.04;s=0.;for(int a=-1;a<=1;a++)for(int b=-1;b<=1;b++)s+=shTap(i,q+float3(float(a),float(b),0.)*t*r);s/=9.;}
  float e=i==int(opt.w-.5)?smoothstep(split.z*.82,split.z,d):0.;return lerp(s,1.,e);}
 return 1.;}
float3 fogC(float3 v){float s=max(dot(v,sun.xyz),0.);
 float3 haze=lerp(float3(.46,.62,.82),float3(1.,.858,.62),.58*s*s*s);
 if(sunC.r>3.5)return lerp(float3(.49,.413,.44),float3(1.68,.655,.233),.28+.72*s*s*s);
 if(sunC.w>.5)return float3(.19,.236,.314)+float3(.047,.036,.023)*s*s;
 return haze*lerp(float3(.036,.064,.125),((float3)(1.)),smoothstep(.07,1.9,sunC.g));}
float3 tone(float3 c,float3 wp){float3 v=wp-cam.xyz;float d=length(v);v/=max(d,1e-3);float depth=max(0.,d-4.);
 float low=exp(-.043*max(wp.y-3.,0.));
 float density=par.x*(1.12+.58*low)*(sunC.r>3.5?1.53:1.);
 float noon=smoothstep(1.9,2.2,sunC.g)*(1.-step(3.5,sunC.r));
 float f=1.-exp(-depth*density*lerp(1.,.33,noon)-noon*depth*depth*5.2e-7);
 float3 scatter=fogC(v)*lerp(1.,.90,noon);
 c=lerp(max(c,((float3)(0.))),scatter,f*.986);
 c*=par.w;
 
 float3 aces=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);
 float Y=dot(c,float3(.2126,.7152,.0722)),lum=(Y*(2.51*Y+.03))/(Y*(2.43*Y+.59)+.14);
 float3 film=lerp(aces,c*(lum/max(.0001,Y)),.155);
 float3 g=pow(clamp(film,0.,1.),((float3)(.4545)));
 g=lerp(g,g*g*(3.-2.*g),.42*noon);
 return lerp(((float3)(dot(g,float3(.3,.59,.11)))),g,1.+.10*noon);}
float3 beam(float3 wp,float3 n){if(lamp.w<.5)return ((float3)(0.));float3 l=lamp.xyz-wp;float d=length(l);l/=d;float c=dot(-l,lampD.xyz);return float3(1.,.93,.80)*smoothstep(.86,.97,c)*max(dot(n,l),0.)*26./(1.+d*d*.16)*(1.-smoothstep(14.,42.,d));}
float darkness(){return sunC.w>.5?.90:1.-smoothstep(.12,1.79,sunC.g);}
float4 cityRead(int i){return tCity.Load(int3(int2(i&255,i>>8),0));}
float wallDist(int index,int bin){
 bin=bin&63;return cityRead(index+(bin>>2))[bin&3];
}
float3 streetLight(float3 p,float3 n,float3 base,float gloss,float ao){
 float night=darkness();
 if(night<.001)return ((float3)(0.));
 int2 tile=((int2)(floor((p.xz+640.)*.1)));
 if(any(((tile)<(((int2)(0)))))||any(((tile)>(((int2)(255))))))return ((float3)(0.));
 float2 list=tCity.Load(int3(tile,0)).xy;
 if(list.y<.5)return ((float3)(0.));
 float3 V=normalize(cam.xyz-p),sum=((float3)(0.));
 for(int j=0;j<int(list.y);j++){
  int slot=int(list.x)+j*2;float4 src=cityRead(slot);int kind=int(src.w);
  if(kind==32){
   float3 Q=src.xyz-p;float q2=dot(Q,Q);float4 e=cityRead(slot+1);
   if(q2<e.x*e.x){
    Q/=sqrt(q2+.002);float f=1.-q2/(e.x*e.x);f*=f;
    if(e.w>=0.)f*=smoothstep(-.16,.03,dot(p.xz-src.xz,float2(cos(e.w),sin(e.w))));
    float3 tint=float3(GMod(floor(e.y/65536.),256.),GMod(floor(e.y/256.),256.),GMod(e.y,256.))/255.;tint*=tint;
    float b=max(dot(n,Q),0.),hh=max(dot(n,normalize(V+Q)),0.);
    sum+=tint*e.z*f/(q2+.55)*(base*(b*.93+.07)+pow(hh,lerp(14.,90.,gloss))*(.012+.24*gloss*gloss)*b);
   }
   continue;
  }
  float3 L=src.xyz-p;float r2=dot(L,L),freq=kind==5||kind==7?24.:kind<7||kind==18?17.:kind<=9||kind==19?6.:kind==12||kind==14?15.:10.;
  if(r2>=freq*freq)continue;
  float r=sqrt(r2+.004);L/=r;
  float fall=1.-r2/(freq*freq);fall*=fall;
  float nl=max(dot(n,L),0.);
  if(kind<8){
   if(L.y<-.28)continue;
   if(kind!=6)fall*=smoothstep(-.05,.28,L.y);
   if(r>1.){
    float angle=atan2(-L.z,-L.x+.00001)*10.185916;
    int offset=int(cityRead(slot+1).x);
    float d=length(src.xz-p.xz);
    float a=wallDist(offset,int(floor(angle))),b=wallDist(offset,int(floor(angle))+1);
    float shade=lerp(smoothstep(a+.07,a+.73,d),smoothstep(b+.07,b+.73,d),frac(angle));
    fall*=1.-shade*.98;
   }
  }
  if(kind>=12)fall*=smoothstep(-.05,.48,L.y);
  if(kind==15)fall*=smoothstep(-.71,-.32,dot(src.xz-p.xz,float2(.97499,.22225)));
  float power=kind==15?13.:kind==12?57.:kind==13?26.:kind==14?108.:kind==5?208.:kind==7?173.:kind==1?28.:kind==6?35.:kind<7?89.:kind==8?3.7:kind==9?4.6:kind==10?16.:8.;
  float3 col=kind==9?float3(1.,.049,.021):kind==11?float3(1.,.62,.12):kind==5||kind==6||kind==1?float3(1.,.59,.248):kind==7||kind==13?float3(.86,.917,1.):kind==10?float3(1.,.83,.56):float3(1.,.775,.489);
  if(kind==7&&src.x>165.&&src.x<300.&&src.z< -327.&&src.z> -401.)
    col=lerp(float3(.96,.94,.86),float3(1.,.72,.35),step(-370.,src.z));
  if(kind==15){col=float3(1.,.59,.208);power=21.;}
  
  if(kind==10&&src.z>650.&&src.z<660.&&src.x< -140.)power=1.15;
  if(kind==16||kind==17||kind==19){
   float2 axis=kind==16?float2(.32178,.94681):float2(.94766,-.31934);
   float outwards=dot(p.xz-src.xz,axis);
   fall*=smoothstep(-.765,-.49,outwards);
   fall*=smoothstep(.15,.83,L.y);
   power=kind==16?19.:kind==17?19.5:5.2;
   col=kind==16?float3(1.,.82,.52):kind==17?float3(1.,.727,.352):float3(1.,.457,.114);
  }
  if(kind==18){power=136.;col=src.x> -145.?float3(1.,.562,.207):float3(1.,.835,.564);}
  if(kind<8&&sunC.w<.5)power*=1.85;
  if(sunC.w>.5 && kind<7){
   power*=.83;col=lerp(col,float3(1.,.53,.174),.58);
  }
  float illuminance=fall*power/(r2+(kind<8?5.:2.6));
  float h=max(dot(n,normalize(V+L)),0.);
  float spec=pow(h,lerp(18.,112.,gloss))*(.016+.29*gloss*gloss);
  sum+=col*illuminance*(base*(nl*.94+.06)+spec*nl);
 }
 return sum*night*lerp(.28,1.,ao);
}
static float SHEEN=1.;
float noonLight(){return smoothstep(1.9,2.2,sunC.g)*(1.-step(3.5,sunC.r));}
float3 light(float3 alb,float3 n,float3 wp,float ro,float f0,float ao,float metal,float sh){
 float3 V=normalize(cam.xyz-wp);float nl=max(dot(n,sun.xyz),0.),nv=max(dot(n,V),.001);float3 H=normalize(V+sun.xyz);float nh=max(dot(n,H),0.),vh=max(dot(V,H),0.);
 float a=max(ro*ro,.03),a2=a*a,q=nh*nh*(a2-1.)+1.,D=a2/(q*q),k=a*.5+.03,G=.25/((nl*(1.-k)+k)*(nv*(1.-k)+k));float3 F0=lerp(((float3)(f0)),alb,metal),F=F0+(1.-F0)*pow(clamp(1.-vh,0.,1.),5.);float3 dif=alb*(1.-metal);
 float3 c=(dif*(1.-F*SHEEN)+min(D*G,60.)*F*SHEEN)*sunC.rgb*nl*sh;c+=dif*amb(n)*ao*lerp(float3(.81,.87,.96),((float3)(1.)),sh)*lerp(((float3)(1.)),1.+alb*.44,1.-ao);
 float3 R=reflect(-V,n);float3 Fr=F0+(max(((float3)(1.-ro)),F0)-F0)*pow(clamp(1.-nv,0.,1.),5.);c+=tE.SampleLevel(samplertE,R,ro*6.5).rgb*Fr*ao*SHEEN*lerp(1.,.135,darkness())*lerp(1.,sh*.35+.65,ro);
 return c+dif*beam(wp,n)+streetLight(wp,n,dif,1.-ro,ao);}
float3 bump(float3 N,float3 wp,float2 uv,float2 m,float k){float3 a=ddx(wp),b=ddy(wp);float2 s=ddx(uv),t=ddy(uv);float3 A=cross(b,N),B=cross(N,a);float3 T=A*s.x+B*t.x,U=A*s.y+B*t.y;float i=max(dot(T,T),dot(U,U));if(i<1e-12)return N;i=rsqrt(i);return normalize(N-(T*m.x+U*m.y)*i*k);}
float hash(float2 p){return frac(52.9829189*frac(dot(p,float2(.06711056,.00583715))));}
float3 bumpG(float3 N,float3 a,float3 b,float2 s,float2 t,float2 m,float k){float3 A=cross(b,N),B=cross(N,a);float3 T=A*s.x+B*t.x,U=A*s.y+B*t.y;float i=max(dot(T,T),dot(U,U));if(i<1e-12)return N;i=rsqrt(i);return normalize(N-(T*m.x+U*m.y)*i*k);}
void Main(){
float3 _dxvW=ddx(vW),_dyvW=ddy(vW);float2 _dxvU=ddx(vU),_dyvU=ddy(vU);
if(vW.x>178.&&vW.x<317.&&vW.z> -417.&&vW.z< -271.&&vW.y<6.){if(vW.z< -366.){float2 l=vW.xz-float2(263.27209,-399.96909);float2 r=float2(dot(l,float2(.22225,-.97499)),dot(l,float2(.97499,.22225)));if((abs(r.x)<10.74&&r.y> -.6&&r.y<46.73)||(r.x< -9.&&r.x> -13.71&&(abs(r.y-13.5)<1.77||abs(r.y-39.1)<1.77))||
      (r.x>9.&&r.x<13.6&&abs(r.y-25.2)<1.77)){discard;}} else {float2 l=vW.xz-float2(231.9,-323.94);float2 r=float2(dot(l,float2(.97499,.22225)),dot(l,float2(-.22225,.97499)));if(r.x> -42.3&&r.x<30.7&&r.y> -4.59&&r.y<39.58){discard;}}}
float2 _g0x,_g0y;{float3 _svW=vW;float2 _svU=vU;vW=_svW+_dxvW;vU=_svU+_dxvU;{_g0x=vU;}vW=_svW+_dyvW;vU=_svU+_dyvU;{_g0y=vU;}vW=_svW;vU=_svU;}
float4 t=tL.SampleGrad(samplertL,vU,(_g0x-(vU)),(_g0y-(vU)));
bool leaf=vC.b>.5;
float a=t.a;
float3 _g1x,_g1y;{float3 _svW=vW;float2 _svU=vU;vW=_svW+_dxvW;vU=_svU+_dxvU;{_g1x=vW;}vW=_svW+_dyvW;vU=_svU+_dyvU;{_g1y=vW;}vW=_svW;vU=_svU;}
float3 _g2x,_g2y;{float3 _svW=vW;float2 _svU=vU;vW=_svW+_dxvW;vU=_svU+_dxvU;{_g2x=vW;}vW=_svW+_dyvW;vU=_svU+_dyvU;{_g2y=vW;}vW=_svW;vU=_svU;}
float3 card=normalize(cross((_g2x-(vW)),(_g1y-(vW))));
if(leaf){float w=max(fwidth(a),.03);float2 _g4x,_g4y;{float3 _svW=vW;float2 _svU=vU;vW=_svW+_dxvW;vU=_svU+_dxvU;{_g4x=vU;}vW=_svW+_dyvW;vU=_svU+_dyvU;{_g4y=vU;}vW=_svW;vU=_svU;}float2 _g5x,_g5y;{float3 _svW=vW;float2 _svU=vU;vW=_svW+_dxvW;vU=_svU+_dxvU;{_g5x=vU;}vW=_svW+_dyvW;vU=_svU+_dyvU;{_g5y=vU;}vW=_svW;vU=_svU;}a=clamp((a*(1.+.35*max(0.,log2(max(length((_g5x-(vU))),length((_g4y-(vU))))*2048.)*.5))-.45)/w+.5,0.,1.);float _gc18a=a;if(vF<1.5){float _gc19a=a;a*=smoothstep(.07,.33,abs(dot(card,normalize(cam.xyz-vW))));}} else {a=1.;}
if(vF<1.){float h=hash(gl_FragCoord.xy);if(vF>0.?h>vF:h<=-vF){discard;}}
if(leaf&&vF<1.5){float d=distance(vW,cam.xyz);if(d<1.7&&hash(gl_FragCoord.yx+3.)>smoothstep(.5,1.7,d)){discard;}}
if(uA2C==1){if(a<.06){discard;}} else {if(a<.5){discard;}}
float3 alb=t.rgb*lerp(((float3)(1.)),abs(vT.r-vT.g)>.4&&!leaf?((float3)(.8)):vT,leaf?1.:.4);
if(vF>1.5){float g=dot(t.rgb,float3(.33,.55,.12))/.085;float h=vF-2.;float2 _g6x,_g6y;{float3 _svW=vW;float2 _svU=vU;vW=_svW+_dxvW;vU=_svU+_dxvU;{_g6x=vW.xz*.46;}vW=_svW+_dyvW;vU=_svU+_dyvU;{_g6y=vW.xz*.46;}vW=_svW;vU=_svU;}float clump=tQ.SampleGrad(samplertQ,(vW.xz*.46)/256.,(_g6x-(vW.xz*.46))/256.,(_g6y-(vW.xz*.46))/256.).r;float3 stalk=lerp(float3(.065,.094,.037),float3(.129,.157,.062),clump);alb=lerp(vT,stalk,.48)*lerp(float3(.81,.79,.68),float3(1.17,1.19,1.),h)*lerp(.69,.9,h)*lerp(1.,clamp(g,.4,1.9),.35)*lerp(1.,.70,1.-darkness())*lerp(((float3)(1.)),float3(.93,1.,.86),1.-darkness());} else {if(leaf){alb=lerp(((float3)(dot(alb,float3(.33,.55,.12)))),alb,.86)*float3(.79,.85,.76);}}
float3 N=normalize(vN);
float3 V=normalize(cam.xyz-vW);
float3 n=N;
float3 _gc46n=n;
if(dot(n,V)<0.&&!leaf){n=-n;}
float ao=vF>1.5?lerp(.71,.96,vC.r):vC.r;
if(leaf&&vF<1.5&&opt.x>.5){float2 _g7x,_g7y;{float3 _svW=vW;float2 _svU=vU;vW=_svW+_dxvW;vU=_svU+_dxvU;{_g7x=vU;}vW=_svW+_dyvW;vU=_svU+_dyvU;{_g7y=vU;}vW=_svW;vU=_svU;}float2 q=tLN.SampleGrad(samplertLN,vU,(_g7x-(vU)),(_g7y-(vU))).rg*2.-1.;n=normalize(n+(q.x*normalize(cross(float3(0.,1.,0.),V))+float3(0.,q.y,0.))*.45);}
if(vF>1.5){n=normalize(lerp(n,float3(0.,1.,0.),.68));}
float sh=shadow(vW,leaf?sun.xyz:n);
float nl=dot(n,sun.xyz);
float d=leaf?clamp(nl*.72+.28,0.,1.):max(nl,0.);
float3 c=alb*sunC.rgb*d*sh*lerp(.55,1.,ao);
float3 _gc58c=c;
if(leaf){float b=pow(max(dot(-V,sun.xyz),0.),3.)*.9+max(-nl,0.)*.35;float3 _gc60c=c;c+=alb*float3(1.05,1.10,.50)*sunC.rgb*b*sh*(vF>1.5?.12:.42)*ao;}
if(leaf&&vF<1.5){float forward=pow(max(dot(-V,sun.xyz),0.),5.);c+=alb*sunC.rgb*float3(1.06,1.22,.60)*(.32*forward+.092)*sh*ao;c+=alb*float3(.050,.080,.036)*(1.-darkness())*lerp(.45,1.,ao)*1.5;}
float inner=leaf&&vF<1.5?lerp(.36,1.,ao):ao;
c+=alb*amb(n)*inner*(leaf?vF<1.5?lerp(1.24,1.62,(1.-darkness())):1.24:1.);
float3 H=normalize(V+sun.xyz);
if(leaf&&vF<1.5){c+=sunC.rgb*sh*pow(max(dot(n,H),0.),22.)*.030*ao;}
c+=alb*beam(vW,n)*.8+streetLight(vW,n,alb*.65,0.,ao);
o=float4(tone(c,vW),uA2C==1?a:1.);
}
