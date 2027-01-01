// Pictures of every tree from eight sides, taken once at the start. They stand for the trees that are far away (Cards.shader).
Shader "Basdorf/Plates"{
 SubShader{
  Pass{
   Cull Off
   ZWrite On
   ZTest LEqual
   HLSLPROGRAM
   #pragma target 5.0
   #pragma vertex Vert
   #pragma fragment Frag
   #include "Plant.hlsl"
   float4x4 _BfPlate;float4 _BfPlateR,_BfPlateE;
   struct V2F{float4 pos:SV_Position;float3 w:TEXCOORD0;float3 n:TEXCOORD1;float2 u:TEXCOORD2;float4 c:TEXCOORD3;nointerpolation float m:TEXCOORD4;};
   V2F Vert(Corner v){V2F o;o.w=v.p;o.n=Normal8(v.n);o.u=v.u;o.c=v.c;o.m=Number8(v.n);o.pos=mul(_BfPlate,float4(v.p,1.));return o;}
   struct Out{float4 a:SV_Target0;float4 b:SV_Target1;};
   Out Frag(V2F i){
    Plant o=Grown(i.m,i.w,normalize(i.n),i.u,i.c,i.w.y,0.);if(!BARK(i.m)&&o.a<.5)discard;float3 n=o.n;n=float3(dot(n,_BfPlateR.xyz),n.y,dot(n,_BfPlateE.xyz));if(BARK(i.m)&&n.z<0.)n.z=-n.z;
    Out q;q.a=float4(sqrt(saturate(o.alb)),1.);q.b=float4(n*.5+.5,saturate(o.ao));return q;
   }
   ENDHLSL
  }
  Pass{ // half size, colours weighted with what is there
   Cull Off
   ZWrite Off
   ZTest Always
   HLSLPROGRAM
   #pragma target 5.0
   #pragma vertex Vert
   #pragma fragment Frag
   Texture2D tIn;float4 _BfPlateR;
   float4 Vert(uint id:SV_VertexID):SV_Position{return float4(id==1?3.:-1.,id==2?3.:-1.,.5,1.);}
   float4 Frag(float4 p:SV_Position):SV_Target{int2 q=int2(p.xy-_BfPlateR.xy)*2;float4 s=0.;for(int i=0;i<4;i++)s+=tIn.Load(int3(q+int2(i&1,i>>1),0));return s*.25;}
   ENDHLSL
  }
 }
}
