// Lawns and meadows: every blade is a strip of its own, drawn in tufts around the camera.
Shader "Basdorf/Grass"{
 Properties{
  [HideInInspector]_Cull("",Float)=0
 }
 SubShader{
  Pass{
   Cull [_Cull]
   HLSLPROGRAM
   #pragma target 5.0
   #pragma vertex Vert
   #pragma fragment Frag
   #include "Meadow.hlsl"
   float uG;float4 _BfWalk;                          // how far grass grows around the camera; what treads on it: place, radius
   struct V2F{float4 pos:SV_Position;float3 w:TEXCOORD0;float3 n:TEXCOORD1;float3 x:TEXCOORD2;nointerpolation float3 t:TEXCOORD3;float2 k:TEXCOORD4;};
   V2F Vert(Corner v,uint id:SV_InstanceID){
    V2F o;Thing q=_BfThings[(uint)(_BfFirst+.5)+id];float d=distance(q.P.xyz,cam.xyz),far=1.-smoothstep(uG*.60,uG,d);float s=v.c.r,h=q.S.y*far;float3 c=Yaw(float3(v.p.x*q.S.x,v.p.y*h,v.p.z*q.S.z),q.P.w),X=Yaw(Normal8(v.n),q.P.w);
    float ab=v.c.g*6.2831853;float3 B=Yaw(float3(cos(ab),0.,sin(ab)),q.P.w);c+=B*(h*(.16+.62*frac(v.c.b*7.31))*s*s);float half_=v.c.a*q.T.w;half_=max(half_,v.c.a*d*_BfRayU.w*.95);                          // never thinner than a pixel
    float3 w=q.P.xyz+c;float g=Gust(w.xz);float2 to=normalize(float2(.94,.34));w.xz+=to*(g-.25)*s*s*h*.85;w.y-=g*g*s*s*h*.22;w.xz+=sin(_BfCam.w*(3.1+v.c.b*2.)+v.c.b*40.)*.05*s*s*h*(.3+g);
    float3 e=w-_BfWalk.xyz;float r=length(e.xz),p=saturate(1.-r/max(_BfWalk.w,.01))*step(abs(e.y),.7);w.xz+=e.xz/max(r,.05)*p*s*h*.9;w.y-=p*p*s*h*.75;
    o.n=normalize(float3(0.,1.,0.)-B*(.10+.28*s)+float3(to.x,0.,to.y)*g*.18);o.x=X;w+=X*half_;
    o.w=w;o.t=q.T.rgb*lerp(.86,1.16,v.c.b);o.k=float2(s,v.u.x);o.pos=far<=.01?float4(0.,0.,0.,-1.):mul(VP,float4(w,1.));return o;
   }
   Surface Frag(V2F i){
    gl_FragCoord=i.pos;float s=i.k.x;float3 alb=MeadowTint(i.w.xz)*i.t;alb*=lerp(.78,1.20,s);alb=lerp(alb,alb*float3(1.22,1.08,.80),smoothstep(.72,1.,s)*.45);float3 n=normalize(i.n+i.x*i.k.y*.0);
    return Pack(0.,alb,lerp(.40,1.,s),n,.48,1.,1.,.04,.62,KLEAF,1.);
   }
   ENDHLSL
  }
 }
}
