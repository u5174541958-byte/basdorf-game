// Generated from the shaders of the browser edition by tools/unity/shaders. Change them there and run mkunity.py again.
// Depth for the three shadow maps: town, cut-outs, things, leaves.
Shader "Basdorf/Shadow"{
 Properties{
 }
 SubShader{
  Tags{"Queue"="Geometry" "RenderType"="Opaque"}
  Pass{
   Cull Off
   ZWrite On
   ZTest LEqual
   ColorMask 0
   Offset 1.5,2
   HLSLPROGRAM
   #pragma target 5.0
   #pragma vertex Vert
   #pragma fragment Frag
   #include "Basdorf.hlsl"
   struct V2F{float4 pos:SV_Position;nointerpolation float m:TEXCOORD0;};
   V2F Vert(Corner v){V2F o;o.m=Number8(v.n);o.pos=mul(_BfL,float4(ServicePane(Town(v.p)),1.));return o;}
   void Frag(V2F i){if((int)(i.m+.5)==123)discard;}
   ENDHLSL
  }
  Pass{
   Cull Off
   ZWrite On
   ZTest LEqual
   ColorMask 0
   Offset 1.5,2
   HLSLPROGRAM
   #pragma target 5.0
   #pragma vertex Vert
   #pragma fragment Frag
   #include "Basdorf.hlsl"
   Texture2DArray tX;SamplerState samplertX;
   struct V2F{float4 pos:SV_Position;nointerpolation float m:TEXCOORD0;float2 u:TEXCOORD1;};
   V2F Vert(Corner v){V2F o;o.m=Number8(v.n);o.u=SignUV(o.m,v.u);o.pos=mul(_BfL,float4(ServicePane(Town(v.p)),1.));return o;}
   void Frag(V2F i){int m=int(i.m+.5);if(m==76||m==170)discard;float l=m==74?6.:m>32&&m<38?float(m-32):-1.;if(l>=0.&&tX.Sample(samplertX,float3(i.u,l)).a<.4)discard;}
   ENDHLSL
  }
  Pass{
   Cull Off
   ZWrite On
   ZTest LEqual
   ColorMask 0
   Offset 1.5,2
   HLSLPROGRAM
   #pragma target 5.0
   #pragma vertex Vert
   #pragma fragment Frag
   #include "Basdorf.hlsl"
   struct V2F{float4 pos:SV_Position;nointerpolation float m:TEXCOORD0;};
   V2F Vert(Corner v,uint id:SV_InstanceID){V2F o;Thing q=_BfThings[(uint)(_BfFirst+.5)+id];o.m=Number8(v.n);o.pos=mul(_BfL,float4(ServicePane(Turn(Yaw(v.p*q.S.xyz,q.P.w))+q.P.xyz),1.));return o;}
   void Frag(V2F i){if((int)(i.m+.5)==123)discard;}
   ENDHLSL
  }
  Pass{
   Cull Off
   ZWrite On
   ZTest LEqual
   ColorMask 0
   Offset 1.5,2
   HLSLPROGRAM
   #pragma target 5.0
   #pragma vertex Vert
   #pragma fragment Frag
   #include "Basdorf.hlsl"
   Texture2D tL;SamplerState samplertL;
   struct V2F{float4 pos:SV_Position;float3 u:TEXCOORD0;};
   V2F Vert(Corner v,uint id:SV_InstanceID){V2F o;Thing q=_BfThings[(uint)(_BfFirst+.5)+id];o.u=float3(v.u,v.c.b);o.pos=mul(_BfL,float4(Turn(Yaw(v.p*q.S.xyz,q.P.w))+q.P.xyz,1.));return o;}
   void Frag(V2F i){if(i.u.z>.5&&tL.Sample(samplertL,i.u.xy).a<.42)discard;}
   ENDHLSL
  }
 }
}
