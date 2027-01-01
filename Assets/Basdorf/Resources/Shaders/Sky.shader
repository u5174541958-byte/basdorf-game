// Generated from the shaders of the browser edition by tools/unity/shaders. Change them there and run mkunity.py again.
// Sky, clouds at dusk, sun, moon and stars behind everything.
Shader "Basdorf/Sky"{
 Properties{
 }
 SubShader{
  Tags{"Queue"="Geometry" "RenderType"="Opaque"}
  Pass{
   Cull Off
   ZWrite Off
   ZTest LEqual
   HLSLPROGRAM
   #pragma target 5.0
   #pragma vertex Vert
   #pragma fragment Frag
   #include "SkySurface.hlsl"
   float4 _BfRayR,_BfRayU,_BfRayF;
   struct V2F{float4 pos:SV_Position;float3 d:TEXCOORD0;};
   V2F Vert(uint id:SV_VertexID){V2F o;float2 p=float2(id==1?3.:-1.,id==2?3.:-1.);o.d=_BfRayF.xyz+_BfRayR.xyz*p.x+_BfRayU.xyz*p.y;
    #if UNITY_REVERSED_Z
    o.pos=float4(p,0.,1.);
    #else
    o.pos=float4(p,1.,1.);
    #endif
    return o;}
   float4 Frag(V2F i):SV_Target{gl_FragCoord=i.pos;vD=i.d;Main();return o;}
   ENDHLSL
  }
  Pass{
   Cull Off
   ZWrite Off
   ZTest Always
   HLSLPROGRAM
   #pragma target 5.0
   #pragma vertex Vert
   #pragma fragment Frag
   #include "CubeSurface.hlsl"
   struct V2F{float4 pos:SV_Position;float2 q:TEXCOORD0;};
   V2F Vert(uint id:SV_VertexID){V2F o;float2 p=float2(id==1?3.:-1.,id==2?3.:-1.);o.pos=float4(p,.5,1.);
    #if UNITY_UV_STARTS_AT_TOP
    p.y=-p.y;
    #endif
    o.q=p;return o;}
   float4 Frag(V2F i):SV_Target{gl_FragCoord=i.pos;q=i.q;Main();return o;}
   ENDHLSL
  }
 }
}
