// Rain: streaks that fall around the camera, rings where drops hit the ground. _BfRain: share of the drops, radius around the camera without rain (roof, car), share of splashes.
Shader "Basdorf/Rain"{
 SubShader{
  Tags{"Queue"="Transparent"}
  HLSLINCLUDE
   #pragma target 5.0
   #include "Light.hlsl"
   float4 _BfRain;
   float3 H3(uint n){uint3 s=uint3(n*1664525u+1013904223u,n*22695477u+1u,n*1103515245u+12345u);s^=s>>16;s*=0x45d9f3bu;s^=s>>15;s*=0x2c1b3c6du;s^=s>>13;return (s&0xffffffu)/16777216.;}
   /// light that a drop catches: sky all round, lamps of cars near by
   float3 Lit(float3 p){float3 c=Ambient(float3(0.,1.,0.))*.60+_BfKey.rgb*.05,L;c+=Beam(p,float3(0.,1.,0.),L)*.22;[loop] for(int i=0;i<(int)(_BfBeamN+.5);i++){float3 l=_BfBeamP[i].xyz-p;float d=length(l);c+=float3(1.,.95,.86)*_BfBeamP[i].w*smoothstep(.84,.97,dot(-l/max(d,.1),_BfBeamD[i].xyz))*6./(1.+d*d*.16)*step(d,40.);}return c;}
  ENDHLSL
  Pass{
   Cull Off
   ZWrite Off
   ZTest LEqual
   Blend One OneMinusSrcAlpha
   HLSLPROGRAM
   #pragma vertex Vert
   #pragma fragment Frag
   struct V2F{float4 pos:SV_Position;float2 q:TEXCOORD0;nointerpolation float4 c:TEXCOORD1;};
   V2F Vert(uint id:SV_VertexID){
    V2F o;uint k=id/6u,n=id%6u;float3 h=H3(k),B=k%3u==0u?float3(9.,9.,9.):float3(30.,18.,30.);float t=_BfCam.w,sp=lerp(7.6,9.6,frac(h.x*7.31+h.y*3.7));float3 v=float3(1.9*(_BfWet.w*2.+.3),-sp,.7*(_BfWet.w*2.+.3));
    float3 p=h*B+v*t-cam.xyz;p=(frac(p/B)-.5)*B+cam.xyz;float3 d3=p-cam.xyz;float d=length(d3),len=(.20+.26*h.y)*.9;float3 dir=normalize(v),side=normalize(cross(dir,d3));float w=max(.0011,d*_BfRayU.w*.62);
    float2 e=float2(n==1||n==2||n==4?1.:-1.,n==2||n==4||n==5?1.:-1.);p+=side*e.x*w+dir*e.y*len*.5;
    float a=saturate((d-.45)*1.6)*(1.-smoothstep(.36,.5,max(max(abs(d3.x)/B.x,abs(d3.z)/B.z),abs(d3.y)/B.y)))*step(h.z,_BfRain.x)*smoothstep(_BfRain.y,_BfRain.y+1.2,length(d3.xz));
    o.q=e;o.c=float4(Lit(p),a*min(1.,.0011/w*2.2)*.34);o.pos=a<.003?float4(0.,0.,0.,-1.):mul(VP,float4(p,1.));return o;
   }
   float4 Frag(V2F i):SV_Target{float a=i.c.a*(1.-i.q.x*i.q.x)*(1.-i.q.y*i.q.y);return float4(i.c.rgb*a*1.15,a*.55);}
   ENDHLSL
  }
  Pass{
   Cull Off
   ZWrite Off
   ZTest Always
   Blend One OneMinusSrcAlpha
   HLSLPROGRAM
   #pragma vertex Vert
   #pragma fragment Frag
   Texture2D<float> _BfDepth;Texture2D _BfG2;
   struct V2F{float4 pos:SV_Position;float2 q:TEXCOORD0;nointerpolation float4 c:TEXCOORD1;nointerpolation float f:TEXCOORD2;};
   V2F Vert(uint id:SV_VertexID){
    V2F o;uint k=id/6u,n=id%6u;float3 g=H3(k*7u+3u);float t=_BfCam.w*2.6+g.x*17.;uint c=(uint)t;float f=frac(t);float3 h=H3(k*131u+c*7919u);o.q=0.;o.c=0.;o.f=f;o.pos=float4(0.,0.,0.,-1.);if(g.z>_BfRain.z)return o;
    // near places more often than far ones: the lower half of the picture
    float2 uv=float2(h.x,h.y*h.y*.62);uint2 px=min((uint2)(uv*_BfSize.xy),(uint2)_BfSize.xy-1u);float z=_BfDepth.Load(int3(px,0));if(z<=1e-6)return o;
    float e=_BfZ.y/(z+_BfZ.x);float3 ray=_BfRayF.xyz+_BfRayR.xyz*(uv.x*2.-1.)+_BfRayU.xyz*(uv.y*2.-1.);float3 w=cam.xyz+ray*e;float d=distance(w,cam.xyz);float4 g2=_BfG2.Load(int3(px,0));float3 N=Unoct(g2.xy);if(d>19.||N.y<.72||g2.z>.62||h.z>d*d*.016||length(w.xz-cam.xz)<_BfRain.y)return o;
    float2 q=float2(n==1||n==2||n==4?1.:-1.,n==2||n==4||n==5?1.:-1.);float r=lerp(.008,.034+.022*h.z,f);float3 X=normalize(cross(N,float3(0.,0.,1.))),Z=cross(X,N);o.q=q;o.c=float4(Lit(w),(1.-f)*saturate(1.-d/19.)*.42);o.pos=mul(VP,float4(w+N*.012+(X*q.x+Z*q.y)*r,1.));return o;
   }
   float4 Frag(V2F i):SV_Target{float d=length(i.q);if(d>1.||_BfDepth.Load(int3(i.pos.xy,0))>i.pos.z*1.004)discard;float a=(smoothstep(.55,.86,d)*smoothstep(1.,.90,d)+(1.-smoothstep(0.,.42,d))*step(i.f,.28)*.8)*i.c.a;return float4(i.c.rgb*a*.75,a*.35);}
   ENDHLSL
  }
 }
}
