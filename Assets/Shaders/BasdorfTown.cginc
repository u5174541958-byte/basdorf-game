// Vertex and fragment stage for buildings, furniture and vehicles. BF_CUT: 0 solid, 1 painted or cut out by alpha.
#include "BasdorfUnity.cginc"
UNITY_INSTANCING_BUFFER_START(Props)
 UNITY_DEFINE_INSTANCED_PROP(float4,_Tint)
UNITY_INSTANCING_BUFFER_END(Props)
struct TownVertex{float4 vertex:POSITION;float3 normal:NORMAL;float4 color:COLOR;float2 uv:TEXCOORD0;float2 kind:TEXCOORD1;UNITY_VERTEX_INPUT_INSTANCE_ID};
struct TownPixel{float4 pos:SV_POSITION;float3 wp:TEXCOORD0;float3 n:TEXCOORD1;float3 uv:TEXCOORD2;float4 paint:TEXCOORD3;UNITY_SHADOW_COORDS(4) UNITY_VERTEX_INPUT_INSTANCE_ID};
TownPixel Vertex(TownVertex v){
 TownPixel o;UNITY_INITIALIZE_OUTPUT(TownPixel,o);UNITY_SETUP_INSTANCE_ID(v);UNITY_TRANSFER_INSTANCE_ID(v,o);
 o.pos=UnityObjectToClipPos(v.vertex);o.wp=mul(unity_ObjectToWorld,v.vertex).xyz;o.n=UnityObjectToWorldNormal(v.normal);
 o.uv=float3(v.uv,v.kind.x);o.paint=v.color;UNITY_TRANSFER_SHADOW(o,v.uv);return o;
}
float4 Fragment(TownPixel i,fixed face:VFACE):SV_Target{
 UNITY_SETUP_INSTANCE_ID(i);UNITY_LIGHT_ATTENUATION(atten,i,i.wp);
 #ifdef LOD_FADE_CROSSFADE
 UNITY_APPLY_DITHER_CROSSFADE(i.pos.xy);
 #endif
 float3 N=normalize(i.n);int m=(int)(i.uv.z+.5);
 #if BF_CUT
 if(face<0)N=-N;
 #endif
 float4 c=TownColour(i.wp,N,i.uv.xy,i.paint,m,UNITY_ACCESS_INSTANCED_PROP(Props,_Tint),atten,BF_CUT);
 #if BF_CUT
 clip(c.a-.04);
 if(_BfPlain>.5&&m==76)clip(c.a-Grain(i.pos.xy));        // no multisampling: dots instead of coverage
 return c;
 #else
 return float4(c.rgb,1.);
 #endif
}
