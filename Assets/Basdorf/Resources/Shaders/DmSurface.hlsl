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
Texture2D products;SamplerState samplerproducts;
Texture2D labels;SamplerState samplerlabels;
Texture2D shade;SamplerState samplershade;
static float3 P;
static float3 N;
static float3 A;
static float3 V;
static int leaf;
static float2 tex;
static int kind;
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
float rand(float2 v){float3 a=frac(v.xyx*.1031);a+=dot(a,a.yzx+33.33);return frac((a.x+a.y)*a.z);}
float grain(float2 p){float2 f=frac(p);f=f*f*(3.-2.*f);float2 i=floor(p);return lerp(lerp(rand(i),rand(i+float2(1,0)),f.x),lerp(rand(i+float2(0,1)),rand(i+1.),f.x),f.y);}
float3 bumpG(float3 N,float3 a,float3 b,float2 s,float2 t,float2 m,float k){float3 A=cross(b,N),B=cross(N,a);float3 T=A*s.x+B*t.x,U=A*s.y+B*t.y;float i=max(dot(T,T),dot(U,U));if(i<1e-12)return N;i=rsqrt(i);return normalize(N-(T*m.x+U*m.y)*i*k);}
void Main(){
float3 _dxP=ddx(P),_dyP=ddy(P);float2 _dxtex=ddx(tex),_dytex=ddy(tex);
float3 n=normalize(N);
float3 v=normalize(V);
float3 r=reflect(-v,n);
bool outdoorLeaf=leaf!=0&&kind!=8&&(leaf==2?P.x+V.x>9.92:P.x+V.x< -9.92);
if(kind>=14||outdoorLeaf){float3 wp=float3(263.27209+.22225*P.x+.97499*P.z,-.56+P.y,-399.96909-.97499*P.x+.22225*P.z);float3 wn=normalize(float3(.22225*n.x+.97499*n.z,n.y,-.97499*n.x+.22225*n.z));if(dot(n,v)<0.){wn=-wn;}float3 albedo=A;if(kind==16||kind==17){float2 _g0x,_g0y;{float3 _sP=P;float2 _stex=tex;P=_sP+_dxP;tex=_stex+_dxtex;{_g0x=tex;}P=_sP+_dyP;tex=_stex+_dytex;{_g0y=tex;}P=_sP;tex=_stex;}albedo*=products.SampleGrad(samplerproducts,tex,(_g0x-(tex)),(_g0y-(tex))).rgb;}if(kind==20){float2 grid=float2((P.x+10.36)/2.96,(P.y-3.13)/.395);float2 edge=.5-abs(frac(grid)-.5);float2 _g1x,_g1y;{float3 _sP=P;float2 _stex=tex;P=_sP+_dxP;tex=_stex+_dxtex;{float2 grid=float2((P.x+10.36)/2.96,(P.y-3.13)/.395);_g1x=grid;}P=_sP+_dyP;tex=_stex+_dytex;{float2 grid=float2((P.x+10.36)/2.96,(P.y-3.13)/.395);_g1y=grid;}P=_sP;tex=_stex;}float2 aa=max(((float2)(.001)),(abs((_g1x-(grid)))+abs((_g1y-(grid)))));float2 seam=1.-smoothstep(((float2)(.0)),aa+float2(.004,.012),edge);float3 _gc18albedo=albedo;albedo*=float3(1.,.959,.924)*(.93+.076*rand(floor(grid))-.323*max(seam.x,seam.y));}float3 _gc19albedo=albedo;if(kind==19){float3 _gc20albedo=albedo;albedo*=.65+.49*grain(P.xz*36.+P.y*11.);}float metal=kind==15?.59:0.;float3 res=light(albedo,wn,wp,kind==15?.34:.72,.04,1.,metal,shadow(wp,wn));float3 _gc23res=res;if(outdoorLeaf){float3 _gc24res=res;res+=albedo*float3(.143,.126,.094)*smoothstep(0.,2.34,P.y);}if(kind==17){res+=albedo*(.043+darkness()*.52);}if(kind==18){res+=albedo*(.19+darkness()*4.8);}o=float4(tone(res,wp),1.);return;}
float nv=abs(dot(n,v));
float f=pow(1.-min(nv,1.),4.);
float3 col=A;
float3 emit=((float3)(0.));
float alpha=1.;
float spec=0.;
float2 grid=float2((P.x+8.67)/1.925,(P.z-1.01)/2.02);
float2 g=frac(grid+.5)-.5;
float pool=exp(-4.*dot(g,g));
float wall=max(abs(P.x/9.58),abs((P.z-22.5)/22.5));
float3 lighting=lerp(float3(1.,.943,.873),float3(.865,.925,1.),smoothstep(30.,36.,P.z));
lighting*=(.488+.235*pool+.078*n.y-.116*abs(n.x))*(1.-.174*smoothstep(.86,1.,wall))*(.64+.36*smoothstep(0.,.74,P.y)+.36*step(.95,n.y)*(1.-smoothstep(0.,.74,P.y)));
lighting+=float3(.053,.073,.095)*exp(-.31*abs(P.z-9.4));
lighting+=float3(.131,.148,.166)*(1.-darkness())*(1.-smoothstep(.0,7.2,P.x+10.3))*(1.-step(32.45,P.z));
if(n.y<-.93&&P.y>3.64){float2 tile=frac((P.xz+.3)/.606);lighting*=.99-.11*(1.-smoothstep(.002,.012,min(tile.x,tile.y)));}
float _gc48alpha=alpha;
if(kind==1){float2 _g2x,_g2y;{float3 _sP=P;float2 _stex=tex;P=_sP+_dxP;tex=_stex+_dxtex;{_g2x=float2((P.x+11.)/22.,(P.z+5.)/51.);}P=_sP+_dyP;tex=_stex+_dytex;{_g2y=float2((P.x+11.)/22.,(P.z+5.)/51.);}P=_sP;tex=_stex;}float ao=shade.SampleGrad(samplershade,float2((P.x+11.)/22.,(P.z+5.)/51.),(_g2x-(float2((P.x+11.)/22.,(P.z+5.)/51.))),(_g2y-(float2((P.x+11.)/22.,(P.z+5.)/51.)))).r;float noise=grain(P.xz*93.);float2 div=abs(frac(P.xz/1.206)-.5);float grout=smoothstep(.494,.5,max(div.x,div.y))*(1.-smoothstep(4.,12.,length(V)));float3 _gc53col=col;col*=ao*(.903+.105*noise+.067*grain(P.xz*24.)-.091*smoothstep(.75,.96,noise)-.134*grout);float2 q=P.xz+r.xz*3.57/max(.05,r.y);float2 a=frac((q+float2(8.67,-1.01))/float2(1.925,2.02)+.5)-.5;float _gc56spec=spec;spec=(.012+.046*f+.084*exp(-82.*dot(a,a)))*ao;} else {float _gc57alpha=alpha;if(kind==2){float2 xy=abs(n.y)>.6?P.xz:float2(P.x+P.z,P.y);float3 _gc59col=col;col*=.79+.24*grain(xy*float2(2.6,64.))+.11*sin(41.*xy.y+3.*grain(xy*float2(1.7,22.)));} else {float _gc60alpha=alpha;if(kind==3||kind==4){float2 _g3x,_g3y;{float3 _sP=P;float2 _stex=tex;P=_sP+_dxP;tex=_stex+_dxtex;{_g3x=tex;}P=_sP+_dyP;tex=_stex+_dytex;{_g3y=tex;}P=_sP;tex=_stex;}col*=products.SampleGrad(samplerproducts,tex,(_g3x-(tex)),(_g3y-(tex))).rgb;lighting=kind==4?float3(.964,.987,1.):float3(.93,.919,.89)*(.794+.157*pool);spec=.027*f;} else {float _gc64alpha=alpha;if(kind==5){float2 _g4x,_g4y;{float3 _sP=P;float2 _stex=tex;P=_sP+_dxP;tex=_stex+_dxtex;{_g4x=tex;}P=_sP+_dyP;tex=_stex+_dytex;{_g4y=tex;}P=_sP;tex=_stex;}col*=labels.SampleGrad(samplerlabels,tex,(_g4x-(tex)),(_g4y-(tex))).rgb;lighting=((float3)(1.08));} else {float _gc67alpha=alpha;float3 _gc67col=col;float3 _gc67emit=emit;if(kind==6){emit=col;col*=.13;} else {float _gc70alpha=alpha;float3 _gc70col=col;if(kind==7||kind==13){spec=.018+.109*f+.34*pow(max(0.,dot(r,normalize(float3(.25,1.,-.14)))),21.);lighting+=.109*n.y;if(kind==13){lighting*=.77+.31*max(0.,dot(n,normalize(float3(-.7,.56,-.38))));spec+=.126*pow(max(0.,cos(6.*r.x+2.1*r.z)),39.)*(1.-abs(n.y));}} else {float _gc76alpha=alpha;float3 _gc76col=col;if(kind==8){float strip=pow(max(0.,cos(4.*r.x+P.z)),35.);float _gc78alpha=alpha;alpha=.062+.32*f+.083*strip;float3 _gc79col=col;col=lerp(float3(.41,.671,.816),((float3)(1.)),strip);lighting=((float3)(1.));} else {float3 _gc81col=col;if(kind==10){float3 _gc82col=col;col*=.89+.13*grain(P.xz*140.);}}}}}}}}
if(kind==0&&n.y<-.92&&P.y>3.5){lighting+=float3(.14,.123,.1)*exp(-32.*dot(g,g));}
float3 _gc85col=col;
if(kind==10){float3 _gc86col=col;col*=.91+.083*cos(P.z*284.);}
float3 lit_=col*lighting+emit+((float3)(spec));
lit_=lerp(lit_,float3(.42,.41,.395),min(.09,length(V)*.0023));
o=float4(pow(clamp(lit_,0.,1.),((float3)(.4545))),alpha);
}
