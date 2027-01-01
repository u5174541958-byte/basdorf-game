// Generated from the shaders of the browser edition by tools/unity/shaders. Change them there and run mkunity.py again.
// Points of light: street lamps, doors, strings of lights, signals far away. Six corners per point from a buffer.
Shader "Basdorf/Halo"{
 SubShader{
  Tags{"Queue"="Transparent"}
  Pass{
   Cull Off
   ZWrite Off
   ZTest LEqual
   Blend One OneMinusSrcColor
   HLSLPROGRAM
   #pragma target 5.0
   #pragma vertex Vert
   #pragma fragment Frag
   #include "Basdorf.hlsl"
   struct Spark{float4 p;uint a,b;};
   StructuredBuffer<Spark> _BfSparks;float4 uV,_BfSize;float _BfFirst2;
   struct V2F{float4 pos:SV_Position;float2 q:TEXCOORD0;nointerpolation float3 c:TEXCOORD1;nointerpolation float2 k:TEXCOORD2;};
   float4 U8(uint v){return float4(v&255,(v>>8)&255,(v>>16)&255,v>>24)/255.;}
   V2F Vert(uint id:SV_VertexID){
    V2F o;Spark s=_BfSparks[id/6+(uint)(_BfFirst2+.5)];float4 aP=s.p,aC=U8(s.a),aK=U8(s.b);uint n=id%6;float2 e=float2(n==1||n==2||n==4?1.:-1.,n==2||n==4||n==5?1.:-1.);
    float3 w=aP.xyz,d3=cam.xyz-w;float d=length(d3);w+=d3/max(d,.01)*min(.26,d*.25)*min(1.,aP.w*1.6);float4 c=mul(VP,float4(w,1.));
    float m=floor(aK.x*255.+.5),f=aK.y,t=cam.w,g=1.;
    if(m==1.)g=.35+.65*step(.5,frac(t*.7+f));else if(m==2.)g=.12+.88*smoothstep(.0,.35,abs(frac(t*.16+f)*2.-1.)-.30);else if(m==4.)g=.55+.45*sin(t*(5.+f*9.)+f*40.);else if(m==5.)g=.86+.14*sin(t*31.+f*9.)*sin(t*17.);
    float px=aP.w*uV.x/max(c.w,.3),s_=max(px,uV.y),size=min(s_,uV.w),k=px/s_;
    o.c=aC.rgb*aC.rgb*g*aK.z*uV.z*min(1.,k*k*2.2)*exp(-d*par.x*1.35);o.k=float2(clamp((s_-3.)/9.,0.,1.),smoothstep(260.,20.,s_));
    c.xy+=e*size*_BfSize.zw*c.w;o.q=e;o.pos=d<.35||c.w<.05||max(max(o.c.r,o.c.g),o.c.b)<.002?float4(0.,0.,0.,-1.):c;return o;
   }
   float4 Frag(V2F i):SV_Target{
    float r=dot(i.q,i.q);if(r>1.)discard;float a=1.-r,h=.030/(r+.030)*a*a,core=exp(-r*95.)*1.7;float3 vC=i.c;float2 vK=i.k;
    float3 c=lerp(vC*a*1.25,vC*(h*.95+.075*a*a*a)*vK.y+lerp(vC,(float3)(dot(vC,(float3)(.34))),.45)*core,vK.x);return float4(c*(1.+.6*vK.y),1.);
   }
   ENDHLSL
  }
 }
}
