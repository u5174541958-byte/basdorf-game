// What sliding tyres leave: dark marks on the road (into the colour of the ground) and smoke.
Shader "Basdorf/Tyres"{
 SubShader{
  Tags{"Queue"="Transparent"}
  HLSLINCLUDE
   #pragma target 5.0
   #include "Light.hlsl"
  ENDHLSL
  Pass{
   Cull Off
   ZWrite Off
   ZTest LEqual
   Offset -2,-4
   Blend DstColor Zero
   HLSLPROGRAM
   #pragma vertex Vert
   #pragma fragment Frag
   struct Mark{float3 a;float sa;float3 b;float sb;float3 side;float at;};StructuredBuffer<Mark> _BfMarks;
   struct V2F{float4 pos:SV_Position;float3 q:TEXCOORD0;};
   V2F Vert(uint id:SV_VertexID){V2F o;Mark m=_BfMarks[id/6u];uint n=id%6u;float2 e=float2(n==1||n==2||n==4?1.:-1.,n==2||n==4||n==5?1.:0.);float3 p=lerp(m.a,m.b,e.y)+m.side*e.x;p.y+=.012;o.q=float3(e.x,lerp(m.sa,m.sb,e.y),m.at+length(m.b-m.a)*e.y);o.pos=m.sa+m.sb<.01?float4(0.,0.,0.,-1.):mul(VP,float4(p,1.));return o;}
   float4 Frag(V2F i):SV_Target{float x=abs(i.q.x),g=.72+.28*smoothstep(.10,.22,abs(frac(x*2.2+.1)-.5));float s=saturate(i.q.y)*smoothstep(1.,.72,x)*g*(.86+.14*sin(i.q.z*31.));return float4((1.-s*.66).xxx,1.);}
   ENDHLSL
  }
  Pass{
   Cull Off
   ZWrite Off
   ZTest LEqual
   Blend One OneMinusSrcAlpha
   HLSLPROGRAM
   #pragma vertex Vert
   #pragma fragment Frag
   struct Puff{float3 p;float size;float a,turn,low,grey;};StructuredBuffer<Puff> _BfPuffs;
   struct V2F{float4 pos:SV_Position;float2 q:TEXCOORD0;float h:TEXCOORD1;nointerpolation float4 c:TEXCOORD2;nointerpolation float turn:TEXCOORD3;};
   V2F Vert(uint id:SV_VertexID){V2F o;Puff m=_BfPuffs[id/6u];uint n=id%6u;float2 e=float2(n==1||n==2||n==4?1.:-1.,n==2||n==4||n==5?1.:-1.);float3 z=normalize(m.p-cam.xyz),x=normalize(cross(float3(0.,1.,0.),z)),y=cross(z,x);float3 p=m.p+(x*e.x+y*e.y)*m.size;
    float3 L,l=Ambient(float3(0.,1.,0.))*.62+_BfKey.rgb*.16;l+=Beam(m.p,float3(0.,1.,0.),L)*.20;o.q=e;o.h=(p.y-m.low)*2.6;o.c=float4(l*m.grey,m.a);o.turn=m.turn;o.pos=m.a<.004?float4(0.,0.,0.,-1.):mul(VP,float4(p,1.));return o;}
   float N(float2 p){float2 i=floor(p),f=frac(p);f=f*f*(3.-2.*f);float4 h=frac(sin(float4(dot(i,float2(127.1,311.7)),dot(i+float2(1.,0.),float2(127.1,311.7)),dot(i+float2(0.,1.),float2(127.1,311.7)),dot(i+1.,float2(127.1,311.7))))*43758.55);return lerp(lerp(h.x,h.y,f.x),lerp(h.z,h.w,f.x),f.y);}
   float4 Frag(V2F i):SV_Target{float r=length(i.q);if(r>1.)discard;float s=sin(i.turn),k=cos(i.turn);float2 q=float2(i.q.x*k-i.q.y*s,i.q.x*s+i.q.y*k);float n=N(q*2.1+i.turn*7.)*.6+N(q*4.7-i.turn*3.)*.4;float a=i.c.a*pow(1.-r,1.1)*smoothstep(.22,.72,n+.25*(1.-r))*saturate(i.h);return float4(i.c.rgb*a,a);}
   ENDHLSL
  }
 }
}
