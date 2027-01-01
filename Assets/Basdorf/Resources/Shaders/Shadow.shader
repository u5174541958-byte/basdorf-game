// Depth for the shadow maps: town, cut-outs, things, leaves.
Shader "Basdorf/Shadow"{
 SubShader{
  Cull Off
  ZWrite On
  ZTest LEqual
  ColorMask 0
  Offset 1,1.5
  HLSLINCLUDE
   #pragma target 5.0
   #include "Basdorf.hlsl"
   struct V2F{float4 pos:SV_Position;nointerpolation float m:TEXCOORD0;float3 u:TEXCOORD1;};
   V2F Vert(Corner v){V2F o;o.m=Number8(v.n);o.u=float3(SignUV(o.m,v.u),0.);o.pos=mul(_BfL,float4(ServicePane(Town(v.p)),1.));return o;}
   V2F VertT(Corner v,uint id:SV_InstanceID){V2F o;Thing q=_BfThings[(uint)(_BfFirst+.5)+id];o.m=Number8(v.n);o.u=float3(v.u,v.c.b);o.pos=mul(_BfL,float4(ServicePane(Turn(Yaw(v.p*q.S.xyz,q.P.w))+q.P.xyz),1.));return o;}
   V2F VertL(Corner v,uint id:SV_InstanceID){V2F o;Thing q=_BfThings[(uint)(_BfFirst+.5)+id];o.m=Number8(v.n);o.u=float3(v.u,v.c.b);float3 p=Yaw(v.p*q.S.xyz,q.P.w);o.pos=mul(_BfL,float4(Sway(p+q.P.xyz,p.y,v.c.b*v.c.g,v.c.a),1.));return o;}
  ENDHLSL
  Pass{
   HLSLPROGRAM
   #pragma vertex Vert
   #pragma fragment Frag
   void Frag(V2F i){if((int)(i.m+.5)==123)discard;}
   ENDHLSL
  }
  Pass{
   HLSLPROGRAM
   #pragma vertex Vert
   #pragma fragment Frag
   #include "CutRule.hlsl"
   void Frag(V2F i){int m=(int)(i.m+.5);if(m==98)discard;CutRule(i.m,i.u.xy);}
   ENDHLSL
  }
  Pass{
   HLSLPROGRAM
   #pragma vertex VertT
   #pragma fragment Frag
   void Frag(V2F i){if((int)(i.m+.5)==123)discard;}
   ENDHLSL
  }
  Pass{
   HLSLPROGRAM
   #pragma vertex VertL
   #pragma fragment Frag
   Texture2DArray tLeafA;SamplerState samplertLeafA;
   void Frag(V2F i){if(i.m<31.5&&tLeafA.Sample(samplertLeafA,float3(i.u.x,1.-i.u.y,i.m)).a<.45)discard;}
   ENDHLSL
  }
 }
}
