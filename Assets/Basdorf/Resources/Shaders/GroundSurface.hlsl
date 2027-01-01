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
Texture2DArray tA;SamplerState samplertA;
Texture2DArray tN;SamplerState samplertN;
Texture2DArray tStreet;SamplerState samplertStreet;
Texture2D tB;SamplerState samplertB;
Texture2D t1;SamplerState samplert1;
Texture2D t2;SamplerState samplert2;
Texture2D tG;SamplerState samplertG;
Texture2D tDetail;SamplerState samplertDetail;
Texture2D tTrail;SamplerState samplertTrail;
Texture2D tRoad;SamplerState samplertRoad;
float uFar;
float uGN_f;
#define uGN ((int)(uGN_f+.5))
float4 uGL[28];
static float3 vW;
static float3 vN;
static float vK;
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
float2 detailCoord(float2 p){return clamp(float2((p.x+614.4)/2457.6,(1843.2-p.y)/2457.6),float2(.001,.001),float2(.999,.999));}
float3 worldDetail(float2 p,float band){float2 q=detailCoord(p);return tDetail.SampleLevel(samplertDetail,float2(q.x,(q.y+band)/3.),0.).rgb;}
float3 wetShine(float3 P,float3 n,float a){
 float3 V=normalize(cam.xyz-P),s=((float3)(0.));float a2=a*a;
 for(int i=0;i<uGN;i++){float3 L=uGL[i*2].xyz-P;float r2=dot(L,L);L*=rsqrt(r2);float nl=dot(n,L);if(nl<=0.)continue;float3 H=normalize(V+L);float nh=clamp(dot(n,H),0.,1.),q=nh*nh*(a2-1.)+1.,D=min(a2/(3.1416*q*q),90.),F=.02+.98*pow(1.-max(dot(V,H),0.),5.);
  s+=uGL[i*2+1].rgb*uGL[i*2].w*D*F/(4.*max(nl,.05)*max(dot(n,V),.05)+.10)*nl/(r2+3.);}
 return s;
}
float lineMask(float d,float halfWidth,float pixel){
 return 1.-smoothstep(max(.0,halfWidth-pixel),halfWidth+pixel,abs(d));
}
float3 roadFixtures(float3 col,float2 p,float pixel,float grit){
 float2 cell=float2(p.x+614.4,1843.2-p.y)/4.8;
 int2 tile=((int2)(floor(cell)));
 int id=tile.y*512+tile.x;
 float4 tag=floor(tRoad.Load(int3(int2(id%1024,1024+id/1024),0))*255.+.5);
 if(tag.w<.5)return col;
 float angle=tag.z*.01231997119;
 float2 v=(frac(cell)*4.8-(tag.xy-68.)*.04)*float2(1.,-1.);
 float2 q=mul(v,float2x2(cos(angle),-sin(angle),sin(angle),cos(angle)));
 float fw=clamp(pixel*.4,.002,.07);
 if(tag.w<1.5){
  
  float r=length(q);
  if(r>.55)return col;
  float ring=lineMask(r-.344,.025,fw);
  float tread=lineMask(frac((q.x+q.y)*23.)-.5,.09,fw*23.)+lineMask(frac((q.x-q.y)*23.)-.5,.09,fw*23.);
  float3 iron=float3(.064,.056,.049)*(.87+grit*.28+.38*tread*(1.-smoothstep(.012,.036,pixel)));
  iron*=1.-.72*lineMask(r-.292,.011,fw);
  iron*=1.-.91*lineMask(length(abs(q)-float2(.238,.0)),.019,fw);
  col*=1.-.26*lineMask(r-.366,.071,fw);
  return lerp(col,lerp(iron,float3(.118,.107,.094)*(.7+grit*.62),ring),lineMask(r,.368,fw));
 }
 if(tag.w<2.5){
  float2 size=float2(1.05+.6*frac(tag.z*.317),.44+.29*frac(tag.z*.153));
  float2 d=abs(q)-size;
  float rim=max(d.x,d.y)+.034*(grit-.5);
  float3 cold=col*float3(.69,.71,.74)*(.92+.17*grit);
  return lerp(col,cold,1.-smoothstep(-fw,fw,rim))*(1.-.41*lineMask(rim,.018,fw));
 }
 float2 d=abs(q)-float2(.32,.204);
 float edge=max(d.x,d.y);
 float3 steel=float3(.078,.073,.064)*(.76+.41*grit);
 float slots=lineMask(frac(q.x*14.+.5)-.5,.30,fw*14.)*lineMask(q.y,.157,fw)*lineMask(q.x,.274,fw);
 steel*=1.-.9*slots*(1.-lineMask(q.y,.012,fw));
 return lerp(col,steel,lineMask(max(abs(q.x),abs(q.y)+.116),.32,fw))*(1.-.48*lineMask(edge,.011,fw));
}
static float3 N2;
static float RO;
float northFade(float2 p){return smoothstep(614.4,642.4,max(p.y,p.x));}
float northGain(float a,float c,float v,float l,float w,float2 p){return lerp(1.,a*.66+c*.66+v*.54+l*.57+w*.66,northFade(p));}
float3 layG(int i,float2 p,float2 px,float2 py,float sz,float k,float w,bool two,float far){ 
 float2 uv=p/sz,dx=px/sz,dy=py/sz;float3 c=tA.SampleGrad(samplertA,float3(uv,float(i)),dx,dy).rgb,q=float3(.5,.5,.8);if(far<1.&&opt.x>.5)q=tN.SampleGrad(samplertN,float3(uv,float(i)),dx,dy).rgb;
 if(two&&opt.y>.5){float2 u2=float2(uv.y*.83+uv.x*.56,uv.x*.83-uv.y*.56)*.71+.37;
 float2x2 twist=float2x2(.56,.83,.83,-.56)*.71;
 float f=smoothstep(.38,.62,tQ.SampleGrad(samplertQ,p*1.1/256.,px*1.1/256.,py*1.1/256.).b);c=lerp(c,tA.SampleGrad(samplertA,float3(u2,float(i)),mul(dx,twist),mul(dy,twist)).rgb,f);
 if(far<1.){float3 q2=tN.SampleGrad(samplertN,float3(u2,float(i)),mul(dx,twist),mul(dy,twist)).rgb;
 q2.xy=mul(((q2.xy-.5)/.71),transpose(twist))+.5;q=lerp(q,q2,f);}}
 N2+=w*float3((q.x*2.-1.)*k*(1.-far),0.,(q.y*2.-1.)*k*(1.-far));RO+=w*q.z;return c*4.;}
float3 bumpG(float3 N,float3 a,float3 b,float2 s,float2 t,float2 m,float k){float3 A=cross(b,N),B=cross(N,a);float3 T=A*s.x+B*t.x,U=A*s.y+B*t.y;float i=max(dot(T,T),dot(U,U));if(i<1e-12)return N;i=rsqrt(i);return normalize(N-(T*m.x+U*m.y)*i*k);}
void Main(){
float3 _dxvW=ddx(vW),_dyvW=ddy(vW);
if(vW.x>255.&&vW.x<315.&&vW.z> -413.&&vW.z< -375.&&cam.y<42.){float2 rel=vW.xz-float2(263.27209,-399.96909);float2 f=float2(dot(rel,float2(.22225,-.97499)),dot(rel,float2(.97499,.22225)));if(abs(f.x)<9.59&&f.y>.11&&f.y<45.15){float2 c=cam.xz-float2(263.27209,-399.96909);if(abs(dot(c,float2(.22225,-.97499))+19.5)<=68.5&&abs(dot(c,float2(.97499,.22225))-8.)<=78.){discard;}}}
float2 p=vW.xz;
float2 uv=float2(p.x+614.4,1843.2-p.y)/2457.6;
float dist=distance(vW,cam.xyz);
float far=smoothstep(28.,85.,dist);
float3 N=normalize(vN);
N2=((float3)(0.));
RO=0.;
float4 trail=tTrail.SampleLevel(samplertTrail,detailCoord(p),0.);
float3 eco=worldDetail(p,1.);
float meadow=eco.r;
if(uFar>0.){float3 b=worldDetail(p,0.);b=b*b*(b*.305+.68)+b*.0125;float2 _g0x,_g0y;{float3 _svW=vW;vW=_svW+_dxvW;{float2 p=vW.xz;_g0x=p*.42;}vW=_svW+_dyvW;{float2 p=vW.xz;_g0y=p*.42;}vW=_svW;}float2 _g1x,_g1y;{float3 _svW=vW;vW=_svW+_dxvW;{float2 p=vW.xz;_g1x=p*.12;}vW=_svW+_dyvW;{float2 p=vW.xz;_g1y=p*.12;}vW=_svW;}float variation=tQ.SampleGrad(samplertQ,(p*.12)/256.,(_g1x-(p*.12))/256.,(_g1y-(p*.12))/256.).r*.6+tQ.SampleGrad(samplertQ,(p*.42)/256.,(_g0x-(p*.42))/256.,(_g0y-(p*.42))/256.).g*.4;b*=lerp(1.,.85+.30*variation,meadow);b=lerp(b,float3(.166,.121,.072),trail.r*trail.b*.72);o=float4(tone(light(b,N,vW,.86,.035,1.,0.,shadow(vW,N)),vW),1.);return;}
float2 _g2x,_g2y;{float3 _svW=vW;vW=_svW+_dxvW;{float2 p=vW.xz;float2 uv=float2(p.x+614.4,1843.2-p.y)/2457.6;_g2x=uv;}vW=_svW+_dyvW;{float2 p=vW.xz;float2 uv=float2(p.x+614.4,1843.2-p.y)/2457.6;_g2y=uv;}vW=_svW;}
float3 base=tB.SampleGrad(samplertB,uv,(_g2x-(uv)),(_g2y-(uv))).rgb;
base=base*base*(base*.305+.68)+base*.0125;
float2 _g3x,_g3y;{float3 _svW=vW;vW=_svW+_dxvW;{float2 p=vW.xz;float2 uv=float2(p.x+614.4,1843.2-p.y)/2457.6;_g3x=uv;}vW=_svW+_dyvW;{float2 p=vW.xz;float2 uv=float2(p.x+614.4,1843.2-p.y)/2457.6;_g3y=uv;}vW=_svW;}
float4 q1=t1.SampleGrad(samplert1,uv,(_g3x-(uv)),(_g3y-(uv)));
float3 d1=(q1.rgb-.5)*5.;
float2 _g4x,_g4y;{float3 _svW=vW;vW=_svW+_dxvW;{float2 p=vW.xz;float2 uv=float2(p.x+614.4,1843.2-p.y)/2457.6;_g4x=uv;}vW=_svW+_dyvW;{float2 p=vW.xz;float2 uv=float2(p.x+614.4,1843.2-p.y)/2457.6;_g4y=uv;}vW=_svW;}
float2 d2=t2.SampleGrad(samplert2,uv,(_g4x-(uv)),(_g4y-(uv))).rg;
float ds=(q1.a-.5)*5.;
float2 _g5x,_g5y;{float3 _svW=vW;vW=_svW+_dxvW;{float2 p=vW.xz;_g5x=p*3.1;}vW=_svW+_dyvW;{float2 p=vW.xz;_g5y=p*3.1;}vW=_svW;}
float4 n1=tQ.SampleGrad(samplertQ,(p*3.1)/256.,(_g5x-(p*3.1))/256.,(_g5y-(p*3.1))/256.);
float2 _g6x,_g6y;{float3 _svW=vW;vW=_svW+_dxvW;{float2 p=vW.xz;_g6x=p.yx*.62+31.;}vW=_svW+_dyvW;{float2 p=vW.xz;_g6y=p.yx*.62+31.;}vW=_svW;}
float4 n2=tQ.SampleGrad(samplertQ,(p.yx*.62+31.)/256.,(_g6x-(p.yx*.62+31.))/256.,(_g6y-(p.yx*.62+31.))/256.);
float2 _g7x,_g7y;{float3 _svW=vW;vW=_svW+_dxvW;{float2 p=vW.xz;_g7x=p*17.;}vW=_svW+_dyvW;{float2 p=vW.xz;_g7y=p*17.;}vW=_svW;}
float4 n3=tQ.SampleGrad(samplertQ,(p*17.)/256.,(_g7x-(p*17.))/256.,(_g7y-(p*17.))/256.);
float _g8x,_g8y;{float3 _svW=vW;vW=_svW+_dxvW;{float2 p=vW.xz;float2 uv=float2(p.x+614.4,1843.2-p.y)/2457.6;_g8x=uv.x;}vW=_svW+_dyvW;{float2 p=vW.xz;float2 uv=float2(p.x+614.4,1843.2-p.y)/2457.6;_g8y=uv.x;}vW=_svW;}
float e=max(.05,(abs((_g8x-(uv.x)))+abs((_g8y-(uv.x))))*2457.6*.8);
float r=(n1.r-.5)*.34+(n3.g-.5)*.16;
if(max(p.x,p.y)>500.05 && abs(d1.r)<.68 && dist<85.){float filtered=(t1.SampleLevel(samplert1,uv,1.).r-.5)*5.;float fade=smoothstep(500.05,502.2,max(p.x,p.y))*(1.-smoothstep(48.,85.,dist));float3 _gc40d1=d1;d1.r+=clamp(filtered-d1.r,-.046,.046)*fade*(1.-smoothstep(.28,.68,abs(d1.r)))*.84;}
float2 g=float2(p.x*.9703+p.y*.2419,p.y*.9703-p.x*.2419);
float a=smoothstep(-e,e,d1.r);
float c=smoothstep(-e,e,ds)*(1.-a);
float v=smoothstep(-e,e,d1.g+r*.45)*(1.-a)*(1.-c);
float l=smoothstep(-e*3.,e*3.,d1.b+r*1.2)*(1.-a)*(1.-c)*(1.-v);
float skirt=smoothstep(0.,24.,max(abs(p.x-500.)-1000.,max(-500.-p.y,p.y-1500.)));
float _gc47a=a;
a*=1.-skirt;
float _gc48c=c;
c*=1.-skirt;
float _gc49v=v;
v*=1.-skirt;
float _gc50l=l;
l*=1.-skirt;
float w=max(0.,1.-a-c-v-l);
float ao=lerp(d2.g,1.,.58*noonLight());
float shelter=opt.y>.5?tG.SampleLevel(samplertG,detailCoord(p),0.).g:0.;
float _gc54ao=ao;
ao*=1.-lerp(.43,.12,noonLight()*(1.-smoothstep(60.,110.,dist)))*shelter;
float3 _gc55base=base;
base*=northGain(a,c,v,l,w,p);
base=lerp(base,float3(.11,.156,.056)*(.92+.16*n2.g),skirt);
float3 commonBase=a*float3(.227,.231,.239)+c*float3(.254,.258,.254)+v*float3(.220,.216,.202)+l*float3(.175,.172,.163)+w*float3(.11,.156,.056);
base=lerp(base,commonBase,a*.80+c*.65+v*.65+l*.60+w*.32);
if(vK>1.5){float2 _g9x,_g9y;{float3 _svW=vW;vW=_svW+_dxvW;{float2 p=vW.xz;_g9x=float2(p.x+p.y,vW.y*3.+p.x-p.y)*.7;}vW=_svW+_dyvW;{float2 p=vW.xz;_g9y=float2(p.x+p.y,vW.y*3.+p.x-p.y)*.7;}vW=_svW;}float3 q=layG(6,float2(p.x+p.y,vW.y*3.+p.x-p.y)*.7,(_g9x-(float2(p.x+p.y,vW.y*3.+p.x-p.y)*.7)),(_g9y-(float2(p.x+p.y,vW.y*3.+p.x-p.y)*.7)),1.6,.5,1.,false,far);float3 al=float3(.30,.295,.285)*q*(.82+.36*n1.g);float3 c0=light(al,normalize(N+N2),vW,.8,.04,ao*.95+.05,0.,shadow(vW,N));o=float4(tone(c0,vW),1.);return;}
float3 alb=((float3)(0.));
float3 bg=lerp(base,((float3)(dot(base,float3(.3,.5,.2)))),.72);
float3 bp=lerp(base,((float3)(dot(base,float3(.3,.5,.2))))*float3(1.02,1.,.97),.45*(1.-smoothstep(1.12,1.32,base.r/max(base.b,.01))));
if(a>.004){float2 _g10x,_g10y;{float3 _svW=vW;vW=_svW+_dxvW;{float2 p=vW.xz;_g10x=p;}vW=_svW+_dyvW;{float2 p=vW.xz;_g10y=p;}vW=_svW;}float3 q=layG(13,p,(_g10x-(p)),(_g10y-(p)),2.3,.55,a,true,far);float2 _g11x,_g11y;{float3 _svW=vW;vW=_svW+_dxvW;{float2 p=vW.xz;_g11x=p*.9+7.;}vW=_svW+_dyvW;{float2 p=vW.xz;_g11y=p*.9+7.;}vW=_svW;}float cr=tQ.SampleGrad(samplertQ,(p*.9+7.)/256.,(_g11x-(p*.9+7.))/256.,(_g11y-(p*.9+7.))/256.).a;float pa=smoothstep(.52,.60,n2.r);q*=.90+.20*n2.g;q=lerp(q,q*.80,pa*.55);float2 _g12x,_g12y;{float3 _svW=vW;vW=_svW+_dxvW;{float2 p=vW.xz;_g12x=p*.35;}vW=_svW+_dyvW;{float2 p=vW.xz;_g12y=p*.35;}vW=_svW;}float2 _g13x,_g13y;{float3 _svW=vW;vW=_svW+_dxvW;{float2 p=vW.xz;_g13x=p*2.2;}vW=_svW+_dyvW;{float2 p=vW.xz;_g13y=p*2.2;}vW=_svW;}float ck=abs(tQ.SampleGrad(samplertQ,(p*2.2)/256.,(_g13x-(p*2.2))/256.,(_g13y-(p*2.2))/256.).r-.5)+abs(tQ.SampleGrad(samplertQ,(p*.35)/256.,(_g12x-(p*.35))/256.,(_g12y-(p*.35))/256.).b-.5)*.8;q*=lerp(.58,1.,smoothstep(.0,.028,ck));float2 _g14x,_g14y;{float3 _svW=vW;vW=_svW+_dxvW;{float2 p=vW.xz;_g14x=p*.33;}vW=_svW+_dyvW;{float2 p=vW.xz;_g14y=p*.33;}vW=_svW;}float2 _g15x,_g15y;{float3 _svW=vW;vW=_svW+_dxvW;{float2 p=vW.xz;_g15x=p*float2(1.7,2.4)+tQ.SampleGrad(samplertQ,(p*.33)/256.,(_g14x-(p*.33))/256.,(_g14y-(p*.33))/256.).rg*.32;}vW=_svW+_dyvW;{float2 p=vW.xz;_g15y=p*float2(1.7,2.4)+tQ.SampleGrad(samplertQ,(p*.33)/256.,(_g14x-(p*.33))/256.,(_g14y-(p*.33))/256.).rg*.32;}vW=_svW;}float fiss=abs(tQ.SampleGrad(samplertQ,(p*float2(1.7,2.4)+tQ.SampleGrad(samplertQ,(p*.33)/256.,(_g14x-(p*.33))/256.,(_g14y-(p*.33))/256.).rg*.32)/256.,(_g15x-(p*float2(1.7,2.4)+tQ.SampleGrad(samplertQ,(p*.33)/256.,(_g14x-(p*.33))/256.,(_g14y-(p*.33))/256.).rg*.32))/256.,(_g15y-(p*float2(1.7,2.4)+tQ.SampleGrad(samplertQ,(p*.33)/256.,(_g14x-(p*.33))/256.,(_g14y-(p*.33))/256.).rg*.32))/256.).r-.5);float _g16x,_g16y;{float3 _svW=vW;vW=_svW+_dxvW;{float2 p=vW.xz;_g16x=p.x;}vW=_svW+_dyvW;{float2 p=vW.xz;_g16y=p.x;}vW=_svW;}float crack=(1.-smoothstep(.007,.026+min(.4,.9*(abs((_g16x-(p.x)))+abs((_g16y-(p.x))))),fiss))*smoothstep(.48,.72,n2.b)*(1.-far);q*=1.-crack*.27;float3 _gc79alb=alb;alb+=a*bg*q*.74;}
if(c>.004){float2 _g17x,_g17y;{float3 _svW=vW;vW=_svW+_dxvW;{float2 p=vW.xz;float2 g=float2(p.x*.9703+p.y*.2419,p.y*.9703-p.x*.2419);_g17x=g;}vW=_svW+_dyvW;{float2 p=vW.xz;float2 g=float2(p.x*.9703+p.y*.2419,p.y*.9703-p.x*.2419);_g17y=g;}vW=_svW;}float3 q=layG(12,g,(_g17x-(g)),(_g17y-(g)),1.7,1.1,c,false,far);float3 _gc82alb=alb;alb+=c*lerp(base,((float3)(dot(base,float3(.3,.5,.2)))),.6)*q*.78;}
if(v>.004){float red=smoothstep(1.12,1.32,base.r/max(base.b,.01));float ty=d2.r;float2 _g18x,_g18y;{float3 _svW=vW;vW=_svW+_dxvW;{float2 p=vW.xz;float2 g=float2(p.x*.9703+p.y*.2419,p.y*.9703-p.x*.2419);_g18x=g;}vW=_svW+_dyvW;{float2 p=vW.xz;float2 g=float2(p.x*.9703+p.y*.2419,p.y*.9703-p.x*.2419);_g18y=g;}vW=_svW;}float2 _g19x,_g19y;{float3 _svW=vW;vW=_svW+_dxvW;{float2 p=vW.xz;float2 g=float2(p.x*.9703+p.y*.2419,p.y*.9703-p.x*.2419);_g19x=g.yx;}vW=_svW+_dyvW;{float2 p=vW.xz;float2 g=float2(p.x*.9703+p.y*.2419,p.y*.9703-p.x*.2419);_g19y=g.yx;}vW=_svW;}float3 q=(ty<.2?red>.5:ty>.55)?layG(11,g.yx,(_g19x-(g.yx)),(_g19y-(g.yx)),1.55,.9,v,false,far):layG(10,g,(_g18x-(g)),(_g18y-(g)),1.95,.9,v,false,far);if(ty>.85){float2 _g20x,_g20y;{float3 _svW=vW;vW=_svW+_dxvW;{float2 p=vW.xz;_g20x=p;}vW=_svW+_dyvW;{float2 p=vW.xz;_g20y=p;}vW=_svW;}q*=lerp(((float3)(1.)),layG(16,p,(_g20x-(p)),(_g20y-(p)),.62,.8,v*.5,true,far),.8*(1.-far*.7));}float ed=smoothstep(.30,.02,d1.g);q*=lerp(1.,.70+.4*n3.r,ed*.55);float joint=min(abs(frac(g.x*5.)-.5),abs(frac(g.y*9.+floor(g.x*5.)*.5)-.5));float3 _gc92q=q;q*=1.-.13*(1.-smoothstep(.013,.055+e*.08,joint))*northFade(p)*(1.-far);float3 _gc93alb=alb;alb+=v*bp*q*(.78+.18*n2.g);}
if(l>.004){float2 _g21x,_g21y;{float3 _svW=vW;vW=_svW+_dxvW;{float2 p=vW.xz;_g21x=p;}vW=_svW+_dyvW;{float2 p=vW.xz;_g21y=p;}vW=_svW;}float3 q=layG(base.r>.19?17:16,p,(_g21x-(p)),(_g21y-(p)),base.r>.19?2.9:1.7,1.1,l,true,far);float3 _gc96alb=alb;alb+=l*base*q*(.76+.22*n1.b);}
if(w>.004){float f=smoothstep(.35,.72,max(d2.r,eco.g*.77)*smoothstep(.15,.8,-d1.g)+(n1.b-.5)*.5);float3 q=((float3)(1.));float3 s=((float3)(1.));if(f<.99){float2 _g22x,_g22y;{float3 _svW=vW;vW=_svW+_dxvW;{float2 p=vW.xz;_g22x=p;}vW=_svW+_dyvW;{float2 p=vW.xz;_g22y=p;}vW=_svW;}q=layG(14,p,(_g22x-(p)),(_g22y-(p)),2.7,.7,w*(1.-f),true,far);}if(f>.01){float2 _g23x,_g23y;{float3 _svW=vW;vW=_svW+_dxvW;{float2 p=vW.xz;_g23x=p;}vW=_svW+_dyvW;{float2 p=vW.xz;_g23y=p;}vW=_svW;}s=layG(15,p,(_g23x-(p)),(_g23y-(p)),2.6,.8,w*f,true,far);}float dry=smoothstep(.45,.78,n2.b*.6+n1.g*.4);float3 gr=base*lerp(((float3)(1.)),q,.85)*(.66+.34*n2.r);gr=lerp(gr,gr*float3(1.30,1.10,.86),dry*.5);float edge=max(max(d1.g,d1.r),d1.b);gr=lerp(gr,float3(.17,.135,.085)*(.6+.5*q.r),smoothstep(-.42,-.02,edge+(n3.r-.5)*.35)*.62);float2 _g24x,_g24y;{float3 _svW=vW;vW=_svW+_dxvW;{float2 p=vW.xz;_g24x=p*.42;}vW=_svW+_dyvW;{float2 p=vW.xz;_g24y=p*.42;}vW=_svW;}float2 _g25x,_g25y;{float3 _svW=vW;vW=_svW+_dxvW;{float2 p=vW.xz;_g25x=p*.12;}vW=_svW+_dyvW;{float2 p=vW.xz;_g25y=p*.12;}vW=_svW;}float meadowNoise=tQ.SampleGrad(samplertQ,(p*.12)/256.,(_g25x-(p*.12))/256.,(_g25y-(p*.12))/256.).r*.6+tQ.SampleGrad(samplertQ,(p*.42)/256.,(_g24x-(p*.42))/256.,(_g24y-(p*.42))/256.).g*.4;gr*=lerp(((float3)(1.)),lerp(float3(.80,.91,.72),float3(1.13,1.06,.87),meadowNoise),meadow);float3 fo=lerp(float3(.105,.078,.045),base*.8,.30)*s;fo*=.85+.30*n1.g;float3 _gc114alb=alb;alb+=w*lerp(gr,fo,f);}
float2 _g26x,_g26y;{float3 _svW=vW;vW=_svW+_dxvW;{float2 p=vW.xz;_g26x=p;}vW=_svW+_dyvW;{float2 p=vW.xz;_g26y=p;}vW=_svW;}
float2 dx=(_g26x-(p));
float2 _g27x,_g27y;{float3 _svW=vW;vW=_svW+_dxvW;{float2 p=vW.xz;_g27x=p;}vW=_svW+_dyvW;{float2 p=vW.xz;_g27y=p;}vW=_svW;}
float2 dy=(_g27y-(p));
float2 edgeDir=float2(ddx(d1.b),ddy(d1.b));
float footprint=max(length(dx),length(dy));
float aa=clamp(.65*length(edgeDir),.014,.38);
float soft=1.-smoothstep(-.4,.02,max(max(d1.r,d1.g),ds));
float tf=trail.r*soft*(1.-skirt);
if(tf>.004 && d1.b>-.96){float wid=max(.36,trail.g*2.5);float4 climate=tQ.SampleLevel(samplertQ,(p*.084+float2(91.,4.))/256.,0.);float wav=(n2.g-.5)*.19+(n1.r-.5)*.14+(n3.b-.5)*.068;float margin=d1.b+wav;float amount=tf*smoothstep(-.69-aa,-.18+aa,margin);float nearGrain=1.-smoothstep(.04,.21,footprint);float outer=1.-smoothstep(-.41-aa,.11+aa,margin);float track=smoothstep(1.02,1.43,wid)*(1.-smoothstep(1.94,2.4,wid));float off=max(0.,wid-d1.b);float offset=min(wid*.53,.76)+(n2.b-.5)*.077;float groove=off-offset+wav*.26;float rim=abs(groove);float rut=1.-smoothstep(.084-aa,.265+aa,rim);float foot=smoothstep(-.065-aa,.53*wid+aa,margin);float wear=lerp(foot,foot*(.20+.80*rut),track);float tuft=track*(1.-smoothstep(.02,.36+aa,off))*smoothstep(.3,.72,climate.r*.51+n1.b*.23+n2.r*.26);float wet=smoothstep(.42,.79,.43*climate.g+.26*n2.b+.15*n1.r+.16*trail.a);float fringe=1.-smoothstep(-.16-aa,.32+aa,margin-.085*trail.a);float duff=clamp(fringe+.19*trail.a*(1.-wear)+tuft*.76,0.,1.);float2x2 rot=float2x2(.8,.6,-.6,.8);float2 u=mul(p,rot)/1.36;float3 sand=tA.SampleGrad(samplertA,float3(u,17.),mul(dx,rot)/1.36,mul(dy,rot)/1.36).rgb*4.;float3 stone=tA.SampleGrad(samplertA,float3(p/.93,16.),dx/.93,dy/.93).rgb*4.;float3 litter=tA.SampleGrad(samplertA,float3(p/2.42,15.),dx/2.42,dy/2.42).rgb*4.;float grit=.17+.38*smoothstep(.34,.79,n1.b*.47+n2.r*.53)+.22*(1.-wear);float3 loam=lerp(float3(.166,.108,.060),float3(.316,.225,.137),wear);loam*=lerp(sand,stone,grit)*(.81+.23*n2.r+.18*n3.g);loam*=1.-wet*(.28+.18*rut*track);loam*=1.-.18*track*rut;float3 humus=lerp(float3(.126,.079,.039),float3(.087,.070,.033),trail.a);float3 soil=lerp(loam,humus*litter*(.82+.31*n1.b),duff);soil=lerp(soil,litter*float3(.105,.127,.046),tuft*.69);soil=lerp(soil,alb,outer*.84);if(nearGrain>.01){float2 leafGrid=p*4.4;float4 seed=tQ.Load(int3(((int2)(floor(leafGrid)))&((int2)(255)),0));float angle=seed.r*6.283185;float cs=cos(angle);float sn=sin(angle);float2 blade=mul((frac(leafGrid)-.5-(seed.gb-.5)*.40),float2x2(cs,sn,-sn,cs));blade/= .68+.54*seed.g;float t=blade.x/.189;float line_=abs(blade.y+.026*t*t);float fw=clamp(footprint*2.6,.006,.12);float radius=.106*max(0.,1.-t*t)*(1.+.26*t)*(.95+.05*sin(25.*t));float shape=max(line_-radius,abs(blade.x)-.189);shape=min(shape,max(line_-.006,abs(blade.x-.193)-.043));float count=step(seed.a,.022+.33*duff+.105*(1.-wear))*nearGrain;float3 tint=lerp(float3(.14,.059,.022),float3(.41,.208,.052),seed.b);float3 _gc172tint=tint;tint*=.86+.25*step(.0,blade.y)+.20*(1.-smoothstep(.0,.012+fw,line_));float3 _gc173soil=soil;soil*=1.-.31*count*(1.-smoothstep(.0,.038+fw,shape));soil=lerp(soil,tint,count*(1.-smoothstep(-fw,fw,shape)));}if(far<1. && opt.x>.5){float2 rough=tN.SampleGrad(samplertN,float3(p/.93,16.),dx/.93,dy/.93).rg*2.-1.;float2 bed=tN.SampleGrad(samplertN,float3(p/2.42,15.),dx/2.42,dy/2.42).rg*2.-1.;float2 micro=lerp(rough*(.35+.66*grit),bed*.81,duff);float2 gradient=float2(edgeDir.x*dy.y-edgeDir.y*dx.y,edgeDir.y*dx.x-edgeDir.x*dy.x);gradient*=sign(dx.x*dy.y-dy.x*dx.y)/max(.0000001,length(gradient));micro+=gradient*track*sign(groove)*rut*(1.-rut)*.61;N2=lerp(N2,float3(micro.x,0.,micro.y)*(1.-far),amount*(1.-outer));}RO=lerp(RO,.84-.34*wet+.10*duff,amount);float3 _gc184alb=alb;alb=lerp(alb,soil,amount);}
float districts=smoothstep(500.05,502.2,max(p.x,p.y))*(1.-skirt);
if(districts>.0 && dist<145.){float effect=districts*(1.-smoothstep(90.,145.,dist));effect*=smoothstep(0.,1.3,max(abs(p.x+125.)-17.,abs(p.y-750.)-25.));float wx=p.x;float centre=428.25+.224*clamp(wx-505.,0.,135.)+.2634*clamp(wx-640.,0.,180.)
              +.369*clamp(wx-820.,0.,135.)+.315*clamp(wx-955.,0.,270.)
              +.3444*clamp(wx-1225.,0.,135.)+.412*clamp(wx-1360.,0.,45.)+.493*max(0.,wx-1405.);float wald=(1.-smoothstep(6.8,9.8,abs(p.y-centre)))*smoothstep(500.,510.,wx);float4 nzRoad=tQ.SampleLevel(samplertQ,(p*1.71+n1.rg*.34+n3.rg*.069)/256.,0.);float nearEdge=1.-smoothstep(.03,.85,abs(d1.r));if(a>.003){float4 axis=tRoad.SampleLevel(samplertRoad,detailCoord(p)*float2(1.,.8),0.);float halfRoad=axis.b*5.93023;float lateral=length((axis.rg*255.-128.)*.05);float fit=smoothstep(.15,.88,axis.a);float trunk=smoothstep(3.43,3.94,halfRoad)*fit;float lane=clamp(halfRoad*.50,1.22,1.68);float stripe=abs(lateral-lane)-.765+.058*(n2.r-.5);float grainFade=1.-smoothstep(.027,.155,footprint);float trace=(1.-smoothstep(.062,.36,abs(stripe)))*fit;float sweep=(1.-smoothstep(.006,.078,lateral))*fit;float weather=clamp(.19+.62*n2.g+.19*n1.r-.13*trunk-.16*wald,0.,1.);float2x2 rot=float2x2(.8,-.6,.6,.8);float3 tar=tStreet.SampleGrad(samplertStreet,float3(p/3.52,7.),dx/3.52,dy/3.52).rgb;float3 repair=tStreet.SampleGrad(samplertStreet,float3(mul(p,rot)/5.6,6.),mul(dx,rot)/5.6,mul(dy,rot)/5.6).rgb;float3 sampleRoad=tStreet.SampleGrad(samplertStreet,float3(abs(frac(p/5.48)*2.-1.),wald>.45?18.:17.),dx/2.74,dy/2.74).rgb;float3 asphalt=lerp(tar*2.06,repair*.79,.09+.49*weather);asphalt*=lerp(((float3)(1.)),sampleRoad*1.79,.49);float micro=tQ.SampleLevel(samplertQ,(p*72.+15.)/256.,0.).g;float aggregate=(micro-.5)*grainFade;float nearRoad=1.-smoothstep(27.,67.,dist);float stain=tQ.SampleLevel(samplertQ,p*.135/256.,0.).r;float join=abs(nzRoad.r-.5)+.004;float seal=(1.-smoothstep(.004,.016+.09*footprint,join))*smoothstep(.49,.73,n2.b)*nearRoad*(1.-.52*wald);float wear=(.78+.19*stain+.115*n2.r+.10*n3.b+.54*aggregate)*(1.-.158*trace-.128*sweep-.22*seal);float old=.76-.18*trunk-.08*wald+.095*(stain-.5);float3 mixRoad=lerp(alb,asphalt,.81)*old*wear;float fine=tStreet.SampleGrad(samplertStreet,float3(mul(p,rot)/1.61,7.),mul(dx,rot)/1.61,mul(dy,rot)/1.61).g;mixRoad*=1.+clamp(fine*2.2-.27,-.16,.19)*grainFade;mixRoad=lerp(mixRoad,((float3)(dot(mixRoad,float3(.2126,.7152,.0722)))),.48);float side=smoothstep(-.12,.025,d1.g);float shoulder=1.-smoothstep(-.07,.197,d1.r+.084*(n1.b-.5)+.054*(n3.g-.5));float gutter=side*shoulder;mixRoad=lerp(mixRoad,float3(.168,.146,.11)*(.47+.67*n3.r+.35*n1.g),shoulder*(1.-side)*.66);mixRoad*=1.-gutter*.43;mixRoad*=1.-.31*side*lineMask(d1.r-.112,.009,.011+footprint*.16)*nearRoad;if(footprint<.19 && dist<42.){mixRoad=lerp(mixRoad,roadFixtures(mixRoad,p,footprint,n3.g),1.-smoothstep(.067,.19,footprint));}float3 _gc232alb=alb;alb=lerp(alb,mixRoad,a*effect);RO*=1.-effect*a*(.19*trace+.05*trunk);}if(v>.003){float3 paver=tStreet.SampleGrad(samplertStreet,float3(g/2.32,8.),dx/2.32,dy/2.32).rgb;paver=lerp(paver,((float3)(dot(paver,float3(.3,.57,.13)))),.74);float3 walk=lerp(alb,paver*float3(.96,.977,1.),.69);float3 bitumen=tStreet.SampleGrad(samplertStreet,float3(g/1.82,7.),dx/1.82,dy/1.82).rgb;float3 _gc239walk=walk;walk=lerp(walk,bitumen*float3(1.82,1.85,1.90)*(.87+.25*n3.g),wald*.91);walk*=.92+.11*n2.r-.135*(1.-smoothstep(.02,.24,d1.g));float3 _gc241alb=alb;alb=lerp(alb,walk,v*effect);}if(w>.02 && nearEdge>.001 && l<.05){float3 grass=tStreet.SampleGrad(samplertStreet,float3(p/2.85,eco.g>.33?13.:9.),dx/2.85,dy/2.85).rgb;float3 dust=tStreet.SampleGrad(samplertStreet,float3(p/2.6,10.),dx/2.6,dy/2.6).rgb;float3 localGrass=tStreet.SampleGrad(samplertStreet,float3(p/1.9,19.),dx/1.9,dy/1.9).rgb;float3 grassTint=lerp(grass*float3(.81,1.32,.69),localGrass*.61,.27+.18*wald);float3 _gc247alb=alb;alb=lerp(alb,lerp(grassTint,dust*float3(1.22,1.38,1.56),smoothstep(-.44,-.06,d1.r+r*.66)),nearEdge*w*effect*.79);}}
float3 markings=worldDetail(p,2.);
float roadD=markings.b*8.;
float paintAA=clamp(fwidth(roadD)*.65,.018,.095);
float edgePaint=0.;
float scuff=1.-districts*(.084+.26*(1.-smoothstep(.1,.45,n3.g))+.096*n2.b);
float3 _gc253alb=alb;
alb=lerp(alb,float3(.53,.53,.50)*(.72+.28*n3.g),edgePaint*.92*scuff);
float kerb=(1.-smoothstep(.08,.18+e*.55,abs(d1.r+.09)))*smoothstep(-.04,.24,d1.g)*(1.-far*.9);
float kJoint=smoothstep(.46,.49,abs(frac((p.x+p.y)*2.)-.5));
alb=lerp(alb,float3(.29,.284,.266)*(.83+.22*n1.g)*(1.-.19*kJoint),kerb*.82*(1.-districts*.51));
float2 _g31x,_g31y;{float3 _svW=vW;vW=_svW+_dxvW;{float2 p=vW.xz;_g31x=p*.66;}vW=_svW+_dyvW;{float2 p=vW.xz;_g31y=p*.66;}vW=_svW;}
float moss=smoothstep(.61,.85,tQ.SampleGrad(samplertQ,(p*.66)/256.,(_g31x-(p*.66))/256.,(_g31y-(p*.66))/256.).g)*eco.g*w*(1.-far*.65);
alb=lerp(alb,alb*float3(.81,1.12,.64),moss*.68);
float field=tQ.SampleLevel(samplertQ,p*.076/256.,0.).g;
float grain=clamp(n3.r-.5,-.45,.45);
float lawn=w*(1.-tf)*(1.-smoothstep(95.,178.,dist));
float3 plant=lerp(float3(.054,.084,.021),float3(.151,.174,.067),clamp(.12+field*.71+n2.g*.23,0.,1.));
float wood=clamp(eco.g*1.62+shelter*.19,0.,1.);
float3 soil=lerp(plant,float3(.097,.070,.032)*(.76+n2.r*.42)*(1.+.75*noonLight()*smoothstep(.2,.9,wood)),wood);
alb=lerp(alb,soil*(.79+.42*n1.g+.44*grain),lawn*.55);
alb*=1.-.13*shelter*(1.-noonLight());
float track=a*(1.-smoothstep(.095,.42,footprint));
alb*=1.-track*(.10+.14*field-.07*n2.r);
{float lm=dot(alb,((float3)(.33)));alb=lerp(alb,lerp(((float3)(lm)),alb,.72)*float3(.985,1.,1.02),a);float k=lerp(.45,1.,noonLight());alb*=lerp(1.,.150*(1.-exp(-lm/.150))/max(lm,.001),a*k)*(1.-.17*v*smoothstep(.08,.28,lm));}
float3 n=normalize(N+N2*(.88-.28*a));
float ro=clamp(lerp(.62,1.,RO)*(1.-.39*darkness()*a)-track*(.083+.101*n2.b),.26,.98);
if(p.x> -169.&&p.x< -139.&&p.y>651.&&p.y<668.){float2 rel=p-float2(-153.258,655.603);float2 uv=float2(dot(rel,float2(-.94681,.32178)),dot(rel,float2(.32178,.94681)));float walk=(1.-smoothstep(10.47,10.64,abs(uv.x)))*smoothstep(-.17,.03,uv.y)*(1.-smoothstep(5.2,7.,uv.y));float3 block=tStreet.SampleGrad(samplertStreet,float3(uv/2.5,12.),dx/2.5,dy/2.5).rgb;float2 q=uv/float2(.22,.112);q.x+=.5*GMod(floor(q.y),2.);float2 edge=abs(frac(q)-.5);float joint=smoothstep(.439,.486,max(edge.x,edge.y))*(1.-smoothstep(7.,23.,distance(cam.xyz,vW)));float3 col=lerp(float3(.189,.173,.155),((float3)(dot(block,float3(.31,.56,.13)))),.43)*(.91+.15*n3.g-.22*joint);alb=lerp(alb,col,walk);ro=lerp(ro,.66,walk);}
float3 _gc287alb=alb;
if(vW.x>171.&&vW.x<273.&&vW.z> -363.&&vW.z< -308.){float2 delta=vW.xz-float2(231.9,-323.94);float2 q=float2(dot(delta,float2(.97499,.22225)),dot(delta,float2(-.22225,.97499)));float3 _gc290alb=alb;if(q.x> -41.97&&q.x< -26.28&&q.y> -5.38&&q.y<.59){float2 tile=q/float2(.242,.149);tile.x+=.5*GMod(floor(tile.y),2.);float2 edge=abs(frac(tile)-.5);float gap=smoothstep(.455,.5,max(edge.x,edge.y))*(1.-smoothstep(6.,17.,dist));float3 slab=float3(.29,.259,.211)*(.78+.36*n2.r+.174*n3.g-.286*gap);float weight=smoothstep(-5.38,-4.76,q.y);float3 _gc297alb=alb;alb=lerp(alb,slab,weight);n=normalize(lerp(n,float3(0.,1.,0.),weight*.846));ro=.81;}float wet=smoothstep(-27.,-16.,q.y)*(1.-smoothstep(-4.,-.45,q.y))*smoothstep(-53.,-48.,q.x)*(1.-smoothstep(26.,32.,q.x));ro=lerp(ro,.32+.19*n3.r,darkness()*wet*(.44+.28*n2.g));if(q.y> -6.&&q.y<0.&&abs(q.x)<7.){float2 d=abs(q-(q.x< -1.5?float2(-5.45,-4.555):float2(2.38,-4.52)));float foot=length(max(((float2)(0.)),d-float2(.32,.24)));float bin=min(length(q-float2(-3.76,-1.54)),length(q-float2(1.57,-1.82)));ao*=.55+.45*smoothstep(0.,.38,min(foot,bin-.14));}}
float sh=shadow(vW,N);
{float k=noonLight();SHEEN=lerp(1.,lerp(.16,.46,a),k);ro=lerp(ro,max(ro,.86),k);}
float3 c0=light(alb,n,vW,ro,.035,ao,0.,sh);
SHEEN=1.;
if(opt.y>.5&&a>.1&&dist<82.){float3 V=normalize(cam.xyz-vW);float sheen=pow(clamp(1.-dot(V,n),0.,1.),4.);float weight=a*sheen*ao*(1.-shelter*.58)*(1.-smoothstep(53.,82.,dist));c0+=tE.SampleLevel(samplertE,reflect(-V,n),4.).rgb*weight*(.026+.055*darkness())*lerp(.56,1.,sh);}
if(uGN>0&&dist<150.){float hard=clamp(a+c*.8+v*.55,0.,1.);if(hard>.05){float2 _g32x,_g32y;{float3 _svW=vW;vW=_svW+_dxvW;{float2 p=vW.xz;_g32x=p*.93+float2(3.,51.);}vW=_svW+_dyvW;{float2 p=vW.xz;_g32y=p*.93+float2(3.,51.);}vW=_svW;}float2 _g33x,_g33y;{float3 _svW=vW;vW=_svW+_dxvW;{float2 p=vW.xz;_g33x=p*.31+float2(17.,4.);}vW=_svW+_dyvW;{float2 p=vW.xz;_g33y=p*.31+float2(17.,4.);}vW=_svW;}float pool=smoothstep(.535,.60,tQ.SampleGrad(samplertQ,(p*.31+float2(17.,4.))/256.,(_g33x-(p*.31+float2(17.,4.)))/256.,(_g33y-(p*.31+float2(17.,4.)))/256.).r*.55+tQ.SampleGrad(samplertQ,(p*.93+float2(3.,51.))/256.,(_g32x-(p*.93+float2(3.,51.)))/256.,(_g32y-(p*.93+float2(3.,51.)))/256.).g*.45)*smoothstep(0.,.35,hard)*(1.-smoothstep(45.,90.,dist))*(1.-shelter*.8);float3 flatN=normalize(lerp(n,N,pool*.94+.05));float rough=lerp(.30+.10*n3.g,.055,pool);float3 _gc324c0=c0;c0*=1.-.30*pool*hard;c0+=wetShine(vW,flatN,rough)*hard*ao*lerp(.55,1.,pool);if(pool>.01){float3 V=normalize(cam.xyz-vW);float f=.02+.98*pow(1.-max(dot(V,flatN),0.),5.);c0+=tE.SampleLevel(samplertE,reflect(-V,flatN),2.).rgb*float3(.10,.13,.22)*f*pool*hard;}}}
o=float4(tone(c0,vW),1.);
}
