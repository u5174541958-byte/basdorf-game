// Trees, shrubs, hedges and herbs near the camera.
Shader "Basdorf/Leaf"{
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
   #include "Plant.hlsl"
   struct V2F{float4 pos:SV_Position;float3 w:TEXCOORD0;float3 n:TEXCOORD1;float2 u:TEXCOORD2;float4 c:TEXCOORD3;nointerpolation float4 t:TEXCOORD4;float2 f:TEXCOORD5;};
   V2F Vert(Corner v,uint id:SV_InstanceID){
    V2F o;Thing q=_BfThings[(uint)(_BfFirst+.5)+id];float3 p=v.p*q.S.xyz;p=Yaw(p,q.P.w);o.n=Yaw(Normal8(v.n)/q.S.xyz,q.P.w);o.w=Sway(p+q.P.xyz,p.y,v.c.b*v.c.g,v.c.a);o.u=v.u;o.c=v.c;o.t=float4(q.T.rgb,Number8(v.n));o.f=float2(q.S.w,p.y);o.pos=mul(VP,float4(o.w,1.));return o;
   }
   Surface Frag(V2F i){
    gl_FragCoord=i.pos;if(InShop(i.w))discard;float h=Dither(i.pos.xy+7.);if(i.f.x<1.&&(i.f.x>0.?h>i.f.x:h<=-i.f.x))discard;float3 V=cam.xyz-i.w;float d=length(V);V/=d;
    Plant o=Grown(i.t.w,i.w,normalize(i.n),i.u,i.c,i.f.y,-.6);bool leaf=!BARK(i.t.w);float3 alb=o.alb*(leaf?i.t.rgb:lerp((float3)1.,i.t.rgb,.35));
    if(leaf){float3 card=normalize(cross(ddx(i.w),ddy(i.w)));float a=saturate((o.a-.5)/max(fwidth(o.a),.06)+.5)*smoothstep(.05,.24,abs(dot(card,V)))*smoothstep(.45,1.5,d);if(a<hsh())discard;}
    else if(dot(o.n,V)<0.)o.n=-o.n;
    return Pack(0.,alb,o.ao,o.n,o.ro,1.,0.,.04,o.thin,leaf?KLEAF:KPLAIN,1.);
   }
   ENDHLSL
  }
 }
}
