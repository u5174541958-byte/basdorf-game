// Terrain, carriageways, pavements. uFar = 1: coarse ground of parts that are not loaded, and the ground in the reflection cube.
Shader "Basdorf/Ground"{
 Properties{
  [HideInInspector]_Cull("",Float)=2
 }
 SubShader{
  HLSLINCLUDE
   #pragma target 5.0
   #include "Land.hlsl"
   struct V2F{float4 pos:SV_Position;float3 w:TEXCOORD0;float3 n:TEXCOORD1;nointerpolation float k:TEXCOORD2;};
   V2F Vert(Corner v){V2F o;o.w=Town(v.p);o.n=Normal8(v.n);o.k=Number8(v.n);o.pos=mul(VP,float4(o.w,1.));return o;}
   /// slope of the rings that drops leave on standing water
   float2 Ring(float2 p,float t){float2 g=floor(p),f=frac(p)-.5;float a=frac(sin(dot(g,float2(127.1,311.7)))*43758.5453),u=frac(t+a);float2 h=frac(sin(dot(g,float2(269.5,183.3))+floor(t+a)*float2(37.3,91.7))*43758.5453)-.5;f-=h*.5;float d=length(f),r=u*.45;return f/max(d,.01)*(sin((d-r)*52.)*smoothstep(.10,0.,abs(d-r))*(1.-u));}
   /// rain darkens and smooths hard ground, water stands in the low spots
   void Soak(inout float3 alb,inout float3 n,inout float ro,inout float f0,float3 N){
    float w=_BfWet.x*gW.x,p=saturate(_BfWet.y*gW.y*1.3);alb*=lerp(1.,.52,w*saturate(1.2-dot(alb,(float3).33)));ro=lerp(ro,min(ro,.34),w*.8);n=normalize(lerp(n,N,p*.96));ro=lerp(ro,.035,p);f0=lerp(f0,.021,p);alb*=1.-.35*p;float l=distance(vW,cam.xyz);if(_BfWet.z>.02&&l<26.){float t=_BfCam.w;float2 q=Ring(vW.xz*3.1,t*1.3)+Ring(vW.xz*4.7+3.3,t*1.7+.4)+Ring(vW.xz*7.9+8.1,t*1.9+.7)*.7;n=normalize(n+float3(q.x,0.,q.y)*(_BfWet.z*(.30*p+.05*w)*(1.-l/26.)));}
   }
  ENDHLSL
  Pass{
   Cull [_Cull]
   HLSLPROGRAM
   #pragma vertex Vert
   #pragma fragment Frag
   Surface Frag(V2F i){gl_FragCoord=i.pos;gl_FrontFacing=true;vW=i.w;vN=i.n;vK=i.k;Main();float3 a=gA.rgb,n=gN.xyz;float r=gN.w,f=gM.y;Soak(a,n,r,f,normalize(i.n));return Pack(gE.rgb,a,gA.a,n,r,gM.w,gM.x,f,0.,gM.z,1.);}
   ENDHLSL
  }
  Pass{
   Cull [_Cull]
   HLSLPROGRAM
   #pragma vertex Vert
   #pragma fragment Frag
   #include "Light.hlsl"
   float4 Frag(V2F i):SV_Target{gl_FragCoord=i.pos;gl_FrontFacing=true;vW=i.w;vN=i.n;vK=i.k;Main();float3 s;float3 c=Forward(vW,normalize(i.n),gA.rgb,.9,.03,0.,1.,0.,.3,s);return float4(min(c+s,20.),1.);}
   ENDHLSL
  }
 }
}
