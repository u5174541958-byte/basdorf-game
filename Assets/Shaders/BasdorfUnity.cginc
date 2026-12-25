// Unity side of BasdorfSurface.cginc: textures, camera, sun and headlamps.
#ifndef BASDORF_UNITY_INCLUDED
#define BASDORF_UNITY_INCLUDED
#include "UnityCG.cginc"
#include "AutoLight.cginc"

UNITY_DECLARE_TEX2DARRAY(_Albedo);
UNITY_DECLARE_TEX2DARRAY(_Relief);
UNITY_DECLARE_TEX2DARRAY(_Atlas);
sampler2D _RoofColour,_GroundColour,_Classes1,_Classes2,_Noise,_SkyMap;
float4 _ZoneAt;                 // middle of the zone that the pictures belong to
float4 _BfLamp,_BfLampDir;      // headlamps of the player's car, set by Basdorf.cs
float _BfPlain;                 // 1 on low quality: no relief, no second paving layer

float3 SunDirection(){float3 s=_WorldSpaceLightPos0.xyz;return dot(s,s)>.1?normalize(s):float3(-.5935,.6691,-.4472);}
float2 SkyUV(float3 d){return float2(atan2(d.x,d.z)*.15915494+.5,asin(clamp(d.y,-1.,1.))*.31830989+.5);}
float3 SkyColour(float3 d,float lod){return tex2Dlod(_SkyMap,float4(SkyUV(d),0.,lod)).rgb*2.;}   // stored at half brightness
float Grain(float2 p){return frac(52.9829189*frac(dot(p,float2(.06711056,.00583715))));}

#define CONST static const
#define EYE _WorldSpaceCameraPos.xyz
#define SUN_DIR SunDirection()
#define LAMP _BfLamp
#define LAMP_DIR _BfLampDir
#define SECONDS _Time.y
#define PLAIN _BfPlain
#define TILE(uv,l,a,b) _Albedo.SampleGrad(sampler_Albedo,float3((uv),(l)),a,b).rgb
#define BUMPS(uv,l,a,b) _Relief.SampleGrad(sampler_Relief,float3((uv),(l)),a,b).rgb
#define ATLAS(uv,l,a,b) _Atlas.SampleGrad(sampler_Atlas,float3((uv).x,1.-(uv).y,(l)),a,b)
#define NOISE(p) tex2D(_Noise,(p))
#define NOISEG(p,a,b) tex2Dgrad(_Noise,(p),a,b)
#define SKY(d,l) SkyColour(d,l)
#define MAP_UV(p) (((p)-_ZoneAt.xz+614.4)/1228.8)
#define ROOF_MAP(p,a,b) tex2Dgrad(_RoofColour,MAP_UV(p),(a)/1228.8,(b)/1228.8).rgb
#define GROUND_MAP(p) tex2D(_GroundColour,MAP_UV(p)).rgb
#define CLASSES1(p) tex2D(_Classes1,MAP_UV(p)).rgb
#define CLASSES2(p) tex2D(_Classes2,MAP_UV(p)).rgb
#include "BasdorfSurface.cginc"
#endif
