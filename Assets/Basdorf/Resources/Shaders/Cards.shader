// Trees far away: pictures from eight sides on upright cards, one mesh per map part. The card fades in where the tree model fades out.
Shader "Basdorf/Cards"{
 SubShader{
  HLSLINCLUDE
   #pragma target 5.0
   #include "Basdorf.hlsl"
   Texture2D tI,tJ;SamplerState samplertI;float _BfReach;
   struct Card{float3 p:POSITION;float4 t:COLOR;float4 q:TEXCOORD0;float4 s:TEXCOORD1;};     // place; tint/2; side, height, heading, row; half width, height, foot, size
   struct V2F{float4 pos:SV_Position;float3 w:TEXCOORD0;float2 u:TEXCOORD1;nointerpolation float4 r:TEXCOORD2;nointerpolation float3 t:TEXCOORD3;nointerpolation float f:TEXCOORD4;};
   V2F Card8(Card v,bool all){
    V2F o;float3 P0=Town(v.p);float3 d=cam.xyz-P0;float2 e=normalize(d.xz+1e-4);float a=atan2(e.x,e.y)-v.q.z;float k=floor(GMod(a/6.2831853*8.+.5,8.));float3 R=float3(-e.y,0.,e.x);
    float3 w=P0+R*v.q.x*v.s.x+float3(0.,v.q.y*v.s.y-v.s.z,0.);o.w=w;o.u=(float2(k,v.q.w)+float2(v.q.x*.5+.5,v.q.y)*.98+.01)/float2(8.,16.);o.r=float4(R,v.q.z);o.t=v.t.rgb*2.;
    float t=length(d)/_BfReach/sqrt(max(.25,v.s.w)),g=(104.-t)/6.24,f=1.;                      // same distances as the models (tools/unity/plants/pack.py)
    if(t>=104.){g=(900.-t)/54.;f=g<1.?max(.02,g):1.;if(t>900.)f=0.;}else if(g>.5)f=g<1.?-(g*2.-1.):0.;if(all)f=t>600.||t<4.?0.:1.;
    o.f=f;o.pos=f==0.?float4(0.,0.,0.,-1.):mul(VP,float4(w,1.));return o;
   }
   void Look(V2F i,out float3 alb,out float3 n,out float a,out float ao){
    float4 t=tI.Sample(samplertI,i.u),q=tJ.Sample(samplertI,i.u);float k=1./max(t.a,.02);a=saturate((t.a-.30)/max(fwidth(t.a),.25)+.5);q*=k;q.xyz=q.xyz*2.-1.;float3 F=float3(i.r.z,0.,-i.r.x);n=normalize(i.r.xyz*q.x+float3(0.,q.y,0.)+F*q.z);
    alb=t.rgb*k;alb=alb*alb*i.t;ao=q.w;
   }
  ENDHLSL
  Pass{
   Cull Off
   HLSLPROGRAM
   #pragma vertex Vert
   #pragma fragment Frag
   V2F Vert(Card v){return Card8(v,false);}
   Surface Frag(V2F i){gl_FragCoord=i.pos;if(InShop(i.w))discard;float h=Dither(i.pos.xy+7.);if(i.f<1.&&(i.f>0.?h>i.f:h<=-i.f))discard;float3 alb,n;float a,ao;Look(i,alb,n,a,ao);if(a<hsh())discard;return Pack(0.,alb,ao,n,.6,1.,0.,.035,.45,KLEAF,1.);}
   ENDHLSL
  }
  Pass{ // in the reflection cube
   Cull Off
   HLSLPROGRAM
   #pragma vertex Vert
   #pragma fragment Frag
   #include "Light.hlsl"
   V2F Vert(Card v){return Card8(v,true);}
   float4 Frag(V2F i):SV_Target{float3 alb,n;float a,ao;Look(i,alb,n,a,ao);if(a<.5)discard;float l=saturate(dot(n,sun.xyz)*.6+.4);return float4(alb*(_BfKey.rgb*l*SunFast(i.w+float3(0.,.5,0.))+Ambient(n)*ao),1.);}
   ENDHLSL
  }
 }
}
