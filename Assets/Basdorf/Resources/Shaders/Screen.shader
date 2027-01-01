// Generated from the shaders of the browser edition by tools/unity/shaders. Change them there and run mkunity.py again.
// Glow of lamps and signs, contact shadows, sharpness, light around the sun. Used through CommandBuffer.Blit. The picture is kept in display values; only the last step turns it into linear light for the back buffer.
Shader "Basdorf/Screen"{
 Properties{
 }
 SubShader{
  Tags{"Queue"="Geometry" "RenderType"="Opaque"}
  Pass{
   Cull Off
   ZWrite Off
   ZTest Always
   HLSLPROGRAM
   #pragma target 5.0
   #pragma vertex Vert
   #pragma fragment Frag
   #include "UnityShaderVariables.cginc"
   #include "GlowSurface.hlsl"
   struct V2F{float4 pos:SV_Position;float2 q:TEXCOORD0;};
   V2F Vert(float4 p:POSITION,float2 u:TEXCOORD0){V2F o;o.pos=mul(unity_MatrixVP,mul(unity_ObjectToWorld,float4(p.xyz,1.)));o.q=u*2.-1.;return o;}
   float4 Frag(V2F i):SV_Target{gl_FragCoord=i.pos;q=i.q;Main();return o;}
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
   #include "OutSurface.hlsl"
   struct V2F{float4 pos:SV_Position;float2 q:TEXCOORD0;};
   V2F Vert(float4 p:POSITION,float2 u:TEXCOORD0){V2F o;o.pos=mul(unity_MatrixVP,mul(unity_ObjectToWorld,float4(p.xyz,1.)));o.q=u*2.-1.;return o;}
   float _BfLinear;
   float3 Lin(float3 c){return lerp(c/12.92,pow(max((c+.055)/1.055,1e-5),2.4),step(.04045,c));}
   float4 Frag(V2F i):SV_Target{gl_FragCoord=i.pos;q=i.q;Main();return float4(_BfLinear>.5?Lin(o.rgb):o.rgb,1.);}
   ENDHLSL
  }
 }
}
