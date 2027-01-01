// Generated from the shaders of the browser edition by tools/unity/shaders. Change them there and run mkunity.py again.
// Terrain, carriageways, pavements. uFar = 1: coarse ground of parts that are not loaded.
Shader "Basdorf/Ground"{
 Properties{
  [HideInInspector]_Cull("",Float)=2
  [HideInInspector]_ZW("",Float)=1
  [HideInInspector]_Src("",Float)=1
  [HideInInspector]_Dst("",Float)=0
  [HideInInspector]_A2C("",Float)=0
  [HideInInspector]_OF("",Float)=0
  [HideInInspector]_OU("",Float)=0
 }
 SubShader{
  Tags{"Queue"="Geometry" "RenderType"="Opaque"}
  Pass{
   Cull [_Cull]
   ZWrite [_ZW]
   ZTest LEqual
   Blend [_Src] [_Dst]
   AlphaToMask [_A2C]
   Offset [_OF],[_OU]
   HLSLPROGRAM
   #pragma target 5.0
   #pragma vertex Vert
   #pragma fragment Frag

   #include "GroundSurface.hlsl"
   struct V2F{float4 pos:SV_Position;float3 w:TEXCOORD0;float3 n:TEXCOORD1;nointerpolation float k:TEXCOORD2;};
   V2F Vert(Corner v){V2F o;o.w=Town(v.p);o.n=Normal8(v.n);o.k=Number8(v.n);o.pos=mul(VP,float4(o.w,1.));return o;}
   float4 Frag(V2F i):SV_Target{gl_FragCoord=i.pos;gl_FrontFacing=true;vW=i.w;vN=i.n;vK=i.k;Main();return float4(o.rgb,1.);}
   ENDHLSL
  }
 }
}
