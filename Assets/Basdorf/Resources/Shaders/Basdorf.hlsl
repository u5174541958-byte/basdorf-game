// What every shader of the town shares: camera, sun, shadow maps, headlamps. Set once per picture by View.cs.
#ifndef BASDORF_FRAME
#define BASDORF_FRAME
#include "UnityShaderVariables.cginc"
float4x4 _BfVP,_BfSM[3],_BfL;
float4 _BfCam,_BfSun,_BfSunC,_BfSplit,_BfPar,_BfLamp,_BfLampD,_BfOpt,_BfSig[10];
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
#endif
