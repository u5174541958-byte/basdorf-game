// What every shader of the town shares: camera, light, shadow maps, headlamps, the buffer of surfaces. Set once per picture by View.cs.
#ifndef BASDORF_FRAME
#define BASDORF_FRAME
#include "UnityShaderVariables.cginc"
float4x4 _BfVP,_BfVP0,_BfVPOld,_BfSM[3],_BfL;      // picture with and without the sub-pixel shift, last picture, shadow maps
float4 _BfCam,_BfCamOld,_BfSun,_BfSunC,_BfSplit,_BfPar,_BfLamp,_BfLampD,_BfOpt,_BfSig[10];
float4 _BfKey;                                     // light of the sun or the moon (divided by pi); w: 1 = moon
float4 _BfSky;                                     // darkness, day, 0, 1 = clouds are drawn
float4 _BfTime;                                    // number of the picture, seconds since the last one
float4 _BfSize,_BfZ;                               // width, height, 1/width, 1/height; depth -> metres
float4 _BfRayR,_BfRayU,_BfRayF;                    // view ray of a pixel: F+R*x+U*y with x,y from -1 to 1
float4 _BfWet;                                     // wet surfaces, puddles, rain, wind
#define VP _BfVP
#define cam _BfCam
#define sun _BfSun
#define sunC _BfSunC
#define split _BfSplit
#define par _BfPar
#define lamp _BfLamp
#define lampD _BfLampD
#define opt _BfOpt
#define GMod(x,y) ((x)-(y)*floor((x)/(y)))
static float4 gl_FragCoord;static bool gl_FrontFacing;
SamplerState sampler_LinearClamp,sampler_PointClamp,sampler_LinearRepeat,sampler_TrilinearClamp;
float bfDark(){return _BfSky.x;}
float bfDay(){return _BfSky.y;}
/// noise that looks even on the screen and changes with every picture
float Dither(float2 p){p+=5.588238*fmod(_BfTime.x,64.);return frac(52.9829189*frac(dot(p,float2(.06711056,.00583715))));}
float hsh(){return .04+.92*Dither(gl_FragCoord.xy);}
// ---- surfaces: light of its own; colour, openness; normal, roughness, sun reaches it; metal, mirror strength, light shines through, kind
struct Surface{float4 light:SV_Target0;float4 alb:SV_Target1;float4 nor:SV_Target2;float4 mat:SV_Target3;};
#define KPLAIN 0.
#define KLEAF 1.
#define KGLASS 2.
#define KCOAT 3.
#define KGROUND 4.
#define KWATER 5.
#define KLIT 6.
float2 Oct(float3 n){n/=abs(n.x)+abs(n.y)+abs(n.z);float2 e=n.y>=0.?n.xz:(1.-abs(n.zx))*float2(n.x>=0.?1.:-1.,n.z>=0.?1.:-1.);return e*.5+.5;}
float3 Unoct(float2 e){e=e*2.-1.;float3 n=float3(e.x,1.-abs(e.x)-abs(e.y),e.y);float t=saturate(-n.y);n.x+=n.x>=0.?-t:t;n.z+=n.z>=0.?-t:t;return normalize(n);}
Surface Pack(float3 em,float3 alb,float ao,float3 n,float ro,float mask,float metal,float f0,float through,float kind,float al){
 // edges of normals that are finer than a pixel make a surface rougher, otherwise highlights glitter
 float3 a=ddx(n),b=ddy(n);float v=min(.18,.5*(dot(a,a)+dot(b,b)));ro=sqrt(saturate(ro*ro+v*(1.-ro)));
 Surface s;s.light=float4(min(max(em,0.),6.e4),al);s.alb=float4(saturate(alb),saturate(ao));s.nor=float4(Oct(n),saturate(ro),saturate(mask));s.mat=float4(saturate(metal),saturate(f0*5.),saturate(through),(kind+.5)/8.);
 return s;
}
/// painted on other surfaces: colour, normal and roughness are mixed, the rest stays as it is
Surface Over(Surface s,float al){s.light.a=s.alb.a=s.nor.a=s.mat.a=al;return s;}
// The upper 8 bit channels of a vertex: normal with an offset of 128, then a number.
struct Corner{float3 p:POSITION;float4 n:NORMAL;float4 c:COLOR;float2 u:TEXCOORD0;};
float3 Normal8(float4 n){return (n.xyz*255.-128.)/127.;}
float Number8(float4 n){return floor(n.w*255.+.5);}
// Things that stand in the town in large numbers: place and heading, size and fade, tint
struct Thing{float4 P,S,T;};
StructuredBuffer<Thing> _BfThings;float _BfFirst,_BfThing;float4 _BfTurn;
float3 Turn(float3 v){return v+2.*cross(_BfTurn.xyz,cross(_BfTurn.xyz,v)+_BfTurn.w*v);}
float3 Yaw(float3 p,float a){float c=cos(a),s=sin(a);return float3(p.x*c+p.z*s,p.y,p.z*c-p.x*s);}
float3 Town(float3 p){return mul(unity_ObjectToWorld,float4(p,1.)).xyz;}
// The glazed service window of REWE is drawn by its own shader: the old pane collapses to a point.
float3 ServicePane(float3 p){float3 c=float3(187.355,2.72,-317.335),d=abs(p-c);return all(abs(d-float3(.18,.725,.78))<.012)?c:p;}
float2 SignUV(float m,float2 u){return m>=33.&&m<40.?clamp(m==37.?abs(u):u,.00145,.99855):u;}
// ---- wind: gusts run over the land from west to east, trees sway slowly, leaves flutter
float Gust(float2 p){float t=_BfCam.w;p-=float2(3.4,1.2)*t;float a=sin(p.x*.11+sin(p.y*.07)*1.7),b=sin(p.x*.37+p.y*.21+a*1.3),c=sin(p.y*.53-p.x*.19+t*.7);return saturate((.42+.30*a+.18*b+.10*c)*(.35+_BfWet.w*1.9));}
float3 Sway(float3 w,float h,float leaf,float chance){
 float t=_BfCam.w,g=Gust(w.xz),k=.30+_BfWet.w*1.5,b=saturate(h*.07);b*=b;w.x+=(.10*g+.035*sin(t*.9+w.z*.1))*b*k*2.;w.z+=.04*sin(t*.75+w.x*.13)*b*k*2.;
 float f=leaf*(.35+g)*k;float3 q=float3(sin(t*(2.1+chance)+w.x*1.7+chance*40.),sin(t*(2.9+chance)+w.z*2.3+chance*17.),cos(t*(2.4+chance)+w.y*1.9+chance*29.));return w+q*f*.035;
}
/// inside of the two supermarkets nothing grows
bool InShop(float3 w){
 if(!(w.x>178.&&w.x<317.&&w.z>-417.&&w.z<-271.&&w.y<6.))return false;
 if(w.z<-366.){float2 l=w.xz-float2(263.27209,-399.96909),r=float2(dot(l,float2(.22225,-.97499)),dot(l,float2(.97499,.22225)));return abs(r.x)<10.74&&r.y>-.6&&r.y<46.73||r.x<-9.&&r.x>-13.71&&(abs(r.y-13.5)<1.77||abs(r.y-39.1)<1.77)||r.x>9.&&r.x<13.6&&abs(r.y-25.2)<1.77;}
 float2 l=w.xz-float2(231.9,-323.94),r=float2(dot(l,float2(.97499,.22225)),dot(l,float2(-.22225,.97499)));return r.x>-42.3&&r.x<30.7&&r.y>-4.59&&r.y<39.58;
}
#endif
