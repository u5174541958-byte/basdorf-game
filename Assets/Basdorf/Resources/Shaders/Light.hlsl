// Light of the sun, the sky, the lamps and the surroundings on a surface; air between it and the camera.
#ifndef BASDORF_LIGHT
#define BASDORF_LIGHT
#include "Basdorf.hlsl"
#define PI 3.14159265
Texture2D<float> _BfShadow0,_BfShadow1,_BfShadow2;SamplerComparisonState sampler_LinearClampCompare;
TextureCube tE;                                      // sky without the sun disc, coarser mips = blurred
TextureCube tTownCube;                               // houses and trees around the camera, alpha = something is there
StructuredBuffer<float4> _BfSH;                      // light of the sky from every direction, nine numbers per colour
Texture2D tCloudShade;                               // shadows of the clouds on the ground
Texture3D tFog;                                      // light and transparency of the air in front of the camera
float4 _BfFogGrid;                                   // near, log2(far/near), slices, 1 = there
float4 _BfAir;                                       // density at the ground, 1/height over which it thins out, clarity of the sun glow, 1 = clouds throw shadows
float3 _BfAirC,_BfAirS;                              // colour of the haze, colour towards the sun
float4 _BfFx;                                        // reflections of the picture, light from wall to wall, town cube, lamp light

float Luma1(float3 c){return dot(c,float3(.2126,.7152,.0722));}
float3 Ambient(float3 n){
 float3 a=_BfSH[0].rgb+_BfSH[1].rgb*n.y+_BfSH[2].rgb*n.z+_BfSH[3].rgb*n.x;
 a+=_BfSH[4].rgb*n.x*n.y+_BfSH[5].rgb*n.y*n.z+_BfSH[6].rgb*(3.*n.z*n.z-1.)+_BfSH[7].rgb*n.x*n.z+_BfSH[8].rgb*(n.x*n.x-n.y*n.y);return max(a,0.);
}
// ---- shadow of the sun
float3 ShadowAt(int i,float3 w){return mul(_BfSM[i],float4(w,1.)).xyz;}
float ShadowRaw(int i,float2 u){return i==0?_BfShadow0.SampleLevel(sampler_PointClamp,u,0):i==1?_BfShadow1.SampleLevel(sampler_PointClamp,u,0):_BfShadow2.SampleLevel(sampler_PointClamp,u,0);}
float ShadowTap(int i,float3 q){return i==0?_BfShadow0.SampleCmpLevelZero(sampler_LinearClampCompare,q.xy,q.z):i==1?_BfShadow1.SampleCmpLevelZero(sampler_LinearClampCompare,q.xy,q.z):_BfShadow2.SampleCmpLevelZero(sampler_LinearClampCompare,q.xy,q.z);}
float2 Vogel(int i,int n,float turn){float r=sqrt((i+.5)/n),a=i*2.39996323+turn;float s,c;sincos(a,s,c);return float2(c,s)*r;}
/// quick: one soft sample, for air and for glass
float SunFast(float3 w){
 if(opt.w<.5)return 1.;
 for(int i=0;i<(int)(opt.w+.5);i++){float3 q=ShadowAt(i,w);if(all(q.xy>.004)&&all(q.xy<.996)&&q.z>0.)return ShadowTap(i,float3(q.xy,q.z+.0006));}
 return 1.;
}
/// the wider the gap between an edge and its shadow, the softer the shadow
float Sun(float3 w,float3 n,float noise){
 if(opt.w<.5)return 1.;float d=distance(w,cam.xyz);int last=(int)(opt.w-.5);float fade=smoothstep(split.z*.86,split.z,d);if(fade>=1.)return 1.;
 int i=d<split.x*(.92+.08*noise)?0:d<split.y*(.92+.08*noise)?1:2;float nl=saturate(dot(n,sun.xyz));
 [loop]for(;i<=last;i++){
  float R=i==0?split.x:i==1?split.y:split.z;R*=i==last?1.:1.12;float texel=2.*R*par.y;                     // metres
  float3 p=w+n*texel*(1.1+1.6*(1.-nl))+sun.xyz*texel*.7;float3 q=ShadowAt(i,p);if(any(q.xy<.006)||any(q.xy>.994)||q.z<=0.)continue;
  float range=2.*R+180.,turn=noise*6.2831853,found=0.,sum=0.;float search=min(.24,.9*R*.011)/(2.*R);
  int S=opt.z>1.5?10:0;[loop]for(int a=0;a<S;a++){float z=ShadowRaw(i,q.xy+Vogel(a,S,turn)*search);if(z>q.z+.0002){sum+=z;found+=1.;}}
  if(S>0&&found<.5)return 1.;
  float gap=S>0?(sum/found-q.z)*range:3.;float soft=clamp(gap*.0052,texel*.62,.30)/(2.*R);
  int T=opt.z>1.5?16:6;float lit=0.;[loop]for(int b=0;b<T;b++)lit+=ShadowTap(i,float3(q.xy+Vogel(b,T,turn+1.7)*soft,q.z+.00012));
  return lerp(lit/T,1.,fade);
 }
 return 1.;
}
float CloudShade(float3 w){if(_BfAir.w<.5)return 1.;float2 u=(w.xz+sun.xz/max(sun.y,.12)*(700.-w.y))/9000.+.5;return tCloudShade.SampleLevel(sampler_LinearRepeat,u,0).r;}
// ---- what a surface does with light
float Ggx(float nh,float a2){float q=nh*nh*(a2-1.)+1.;return a2/(PI*q*q);}
float Smith(float nl,float nv,float a2){return .5/max(nl*sqrt(nv*nv*(1.-a2)+a2)+nv*sqrt(nl*nl*(1.-a2)+a2),1e-5);}
float3 Schlick(float3 f0,float c){float k=1.-c;float k2=k*k;return f0+(saturate(50.*f0.g)-f0)*(k2*k2*k);}
float3 EnvBrdf(float3 f0,float ro,float nv){float4 r=ro*float4(-1.,-.0275,-.572,.022)+float4(1.,.0425,1.04,-.04);float a=min(r.x*r.x,exp2(-9.28*nv))*r.x+r.y;float2 k=float2(-1.04,1.04)*a+r.zw;return f0*k.x+saturate(50.*f0.g)*k.y;}
/// light L with unit strength; sunny = apparent size of the light
void Shine(float3 N,float3 V,float3 L,float3 dif,float3 f0,float ro,float size,inout float3 d,inout float3 s,float3 c){
 float nl=saturate(dot(N,L));if(nl<=0.)return;float3 H=normalize(V+L);float nv=saturate(abs(dot(N,V))+1e-4),nh=saturate(dot(N,H)),lh=saturate(dot(L,H));
 float a=max(ro*ro,.0016),b=saturate(a+size);float a2=b*b,k=a/b;float3 F=Schlick(f0,lh);
 // rough surfaces throw more light back to where it comes from
 float e=.5*ro+2.*lh*lh*ro;float q=1.-nl,r=1.-nv;float q5=q*q*q*q*q,r5=r*r*r*r*r;float burley=(1.+(e-1.)*q5)*(1.+(e-1.)*r5)*lerp(1.,1./1.51,ro);
 d+=c*nl*burley*dif*(1.-F);s+=c*nl*PI*min(Ggx(nh,a2)*k*k,900.)*Smith(nl,nv,a2)*F;
}
float4 _BfHeadR,_BfHeadU;                            // to the right, half the distance of the lamps; up, 1 = main beam
float Pattern(float h,float v){
 float a=-.010+clamp(h*.268,0.,.026),d=a-v,low=smoothstep(-.004,.004,d)*(exp(-pow((h-.03)/.13,2.)-max(d,0.)/.022)+.38*exp(-pow(h/.60,2.)-max(d,0.)/.09)+.17*exp(-pow(h/.85,2.)-max(d,0.)/.30))+.0004;
 return low+_BfHeadU.w*(1.5*exp(-(h*h+v*v*1.6)/.0060)+.35*exp(-(h*h+v*v*2.)/.05));}
// own headlamps: what stands in the way
Texture2D<float> _BfLampMap;float4x4 _BfLampM;float _BfLampS;
float LampShade(float3 w){if(_BfLampS<.5)return 1.;float4 q=mul(_BfLampM,float4(w,1.));if(q.w<.5)return 1.;float3 p=q.xyz/q.w;if(any(abs(p.xy-.5)>.497))return 1.;float r=.0008+.0016/q.w,s=0.,a=frac(sin(dot(w.xz,float2(12.9898,78.233)))*437.5)*6.283;[unroll]for(int i=0;i<6;i++)s+=_BfLampMap.SampleCmpLevelZero(sampler_LinearClampCompare,p.xy+Vogel(i,6,a)*float2(r,r*2.),p.z*1.005);return s/6.;}
float3 Beam(float3 w,float3 n,out float3 L){
 L=float3(0.,1.,0.);if(lamp.w<.02)return 0.;float s=0.;float3 m=0.;
 [unroll]for(int i=0;i<2;i++){float3 r=w-(lamp.xyz+_BfHeadR.xyz*_BfHeadR.w*(i*2.-1.));float z=dot(r,lampD.xyz),d2=dot(r,r);if(z<.05||d2>16000.)continue;float k=Pattern(dot(r,_BfHeadR.xyz)/z,dot(r,_BfHeadU.xyz)/z)*230./(d2+6.)*(1.-smoothstep(70.,126.,sqrt(d2)))*smoothstep(.12,.55,z/sqrt(d2));s+=k;m-=r/sqrt(d2)*k;}
 if(s>0.)L=normalize(m);return float3(.95,.97,1.)*s*lamp.w*(s>.00002?LampShade(w+n*.03):1.);}
// indicators, brake lights, reversing lights of the car of the player: place and reach, direction, colour
float4 _BfSmallP[10],_BfSmallD[10],_BfSmallC[10];float _BfSmallN;
void Small(float3 w,float3 n,float3 V,float3 dif,float3 F0,float ro,inout float3 D,inout float3 S){
 [loop]for(int i=0;i<(int)(_BfSmallN+.5);i++){float3 L=_BfSmallP[i].xyz-w;float d2=dot(L,L),R=_BfSmallP[i].w;if(d2>R*R)continue;float d=sqrt(d2);L/=max(d,.02);float f=1.-d2/(R*R);Shine(n,V,L,dif,F0,ro,.06,D,S,_BfSmallC[i].rgb*(smoothstep(-.15,.75,dot(-L,_BfSmallD[i].xyz))*f*f/(d2+.06)));}
}
// lamps of cars and trains: the nearest ones
float4 _BfBeamP[8],_BfBeamD[8];float _BfBeamN;
void Beams(float3 w,float3 n,float3 V,float3 dif,float3 F0,float ro,inout float3 D,inout float3 S){
 [loop] for(int i=0;i<(int)(_BfBeamN+.5);i++){
  float3 L=_BfBeamP[i].xyz-w;float k=_BfBeamP[i].w,d2=dot(L,L),far=42.*sqrt(k);if(d2>far*far)continue;float d=sqrt(d2);L/=max(d,.05);float c=dot(-L,_BfBeamD[i].xyz);if(c<.80)continue;
  float up=-L.y,low=_BfBeamD[i].w>.5?lerp(.05,1.,smoothstep(.030,-.025,up)):1.;      // dipped lights leave everything above them dark
  Shine(n,V,L,dif,F0,ro,.02,D,S,float3(1.,.95,.86)*(low*smoothstep(.80,.975,c)*2.9*k/(1.+d2*.055/k)*(1.-smoothstep(far*.35,far,d))));
 }
}
float Glow(float c,float g){return (1.-g*g)/pow(max(1.+g*g-2.*g*c,1e-3),1.5)*.25;}
#include "Lamps.hlsl"
// ---- air
float Haze(float y0,float dy,float d){                // thickness of the air along a ray of length d
 float k=_BfAir.y,a=exp(-max(y0,-20.)*k),t=dy*k;return _BfAir.x*a*d*(abs(t)>1e-4?(1.-exp(-t))/t:1.);}
float3 HazeColor(float3 v){float c=dot(v,sun.xyz);return _BfAirC+_BfAirS*(Glow(c,.62)*.8+Glow(c,.1)*.2);}
/// light of a point of the town as it arrives at the camera
float3 Through(float3 c,float3 w,float2 uv){
 float3 r=w-cam.xyz;float d=length(r);float z=dot(r,_BfRayF.xyz),T=1.;float3 S=0.;float from=0.;
 if(_BfFogGrid.w>.5){float k=log2(max(z,_BfFogGrid.x)/_BfFogGrid.x)/_BfFogGrid.y;float4 f=tFog.SampleLevel(sampler_LinearClamp,float3(uv,saturate(k)-.5/_BfFogGrid.z),0);S=f.rgb;T=f.a;from=_BfFogGrid.x*exp2(_BfFogGrid.y)/max(z,.01);}
 if(from<1.){float3 v=r/max(d,1e-3);float a=exp(-Haze(cam.y+r.y*from,r.y*(1.-from),d*(1.-from)));S+=T*(1.-a)*HazeColor(v);T*=a;}
 return c*T+S;
}
/// everything at once for things that are drawn over the finished picture: panes, car windows
float3 Forward(float3 w,float3 n,float3 alb,float ro,float f0,float metal,float ao,float3 em,float mirror,out float3 spec){
 float3 V=normalize(cam.xyz-w);if(dot(n,V)<0.)n=-n;float3 F0=lerp((float3)f0,alb,metal),dif=alb*(1.-metal),d=0.,s=0.;
 Shine(n,V,sun.xyz,dif,F0,ro,.006,d,s,_BfKey.rgb*SunFast(w+n*.05)*CloudShade(w));float3 L;float3 b=Beam(w,n,L);if(lamp.w>.02)Shine(n,V,L,dif,F0,ro,.02,d,s,b);
 if(_BfSky.x>.001)Lamps(w,n,V,dif,F0,ro,ao,d,s);d+=dif*Ambient(n)*ao;
 float3 R=reflect(-V,n);float3 e=tE.SampleLevel(sampler_TrilinearClamp,R,ro*6.).rgb;if(_BfFx.z>.5){float4 h=tTownCube.SampleLevel(sampler_TrilinearClamp,R,ro*5.);e=lerp(e,h.rgb/max(h.a,1e-3),saturate(h.a*1.2));}
 s+=e*EnvBrdf(F0,ro,saturate(dot(n,V)))*ao*mirror;spec=s;return d+em;
}
#endif
