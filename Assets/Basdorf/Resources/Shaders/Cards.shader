// Generated from the shaders of the browser edition by tools/unity/shaders. Change them there and run mkunity.py again.
// Trees far away: pictures from eight sides on upright cards, one mesh per map part. The card fades in where the tree model fades out.
Shader "Basdorf/Cards"{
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

   #include "CardSurface.hlsl"
   float _BfReach;
   struct Card{float3 p:POSITION;float4 t:COLOR;float4 q:TEXCOORD0;float4 s:TEXCOORD1;};     // place; tint/2; side, height, heading, row; half width, height, foot, size
   struct V2F{float4 pos:SV_Position;float3 w:TEXCOORD0;float2 u:TEXCOORD1;nointerpolation float4 r:TEXCOORD2;nointerpolation float3 t:TEXCOORD3;float h:TEXCOORD4;nointerpolation float f:TEXCOORD5;};
   V2F Vert(Card v){
    V2F o;float3 P0=Town(v.p);float3 d=cam.xyz-P0;float2 e=normalize(d.xz);float a=atan2(e.x,e.y)-v.q.z;float k=floor(GMod(a/6.2831853*8.+.5,8.));float3 R=float3(-e.y,0.,e.x);
    float3 w=P0+R*v.q.x*v.s.x+float3(0.,v.q.y*v.s.y-v.s.z,0.);o.w=w;o.h=v.q.y;o.u=(float2(k,v.q.w)+float2(v.q.x*.5+.5,v.q.y)*.98+.01)/float2(8.,16.);o.r=float4(R,v.q.z);o.t=v.t.rgb*2.;
    float t=length(d)/_BfReach/sqrt(max(.25,v.s.w)),g=(92.-t)/5.52,f=1.;                       // same distances as the models (linden1 ... spruce2)
    if(t>=92.){g=(900.-t)/54.;f=g<1.?max(.02,g):1.;if(t>900.)f=0.;}else if(g>.5)f=g<1.?-(g*2.-1.):0.;
    o.f=f;o.pos=f==0.?float4(0.,0.,0.,-1.):mul(VP,float4(w,1.));return o;
   }
   float4 Frag(V2F i):SV_Target{gl_FragCoord=i.pos;gl_FrontFacing=true;vW=i.w;vU=i.u;vR=i.r;vT=i.t;vH=i.h;vF=i.f;Main();return o;}
   ENDHLSL
  }
 }
}
