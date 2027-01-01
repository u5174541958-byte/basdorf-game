// Sales floor, store rooms and shop front, with sliding entrance and three emergency doors. The rooms bring their own light with them.
Shader "Basdorf/Rewe"{
 Properties{
  [HideInInspector]_Cull("",Float)=0
 }
 SubShader{
  HLSLINCLUDE
   #pragma target 5.0
   #include "ReweSurface.hlsl"
   float uOpen;float3 uFire;
   struct Face{float3 p:POSITION;float3 n:NORMAL;float4 q:TEXCOORD0;float3 a:TEXCOORD1;};
   struct V2F{float4 pos:SV_Position;float3 P_:TEXCOORD0;float3 N_:TEXCOORD1;float3 A_:TEXCOORD2;float3 V_:TEXCOORD3;float2 tex_:TEXCOORD4;nointerpolation int2 k:TEXCOORD5;float3 w:TEXCOORD6;float3 nw:TEXCOORD7;};
   V2F Vert(Face v){
    V2F o;float3 p=v.p,n=v.n;float2 pr=v.q.zw;o.k=int2((int)(pr.x+.5),pr.y<1.5?0:1+((int)(pr.y+.5)-2)/2);
    if(pr.y<1.5)p.x+=pr.y*uOpen;
    else{int code=(int)(pr.y+.5)-2,i=code/2;float e=code%2==0?-1.:1.;float2 pv=i==0?float2(-31.5+e*1.04,33.35):i==1?float2(-2.43+e*1.04,39.13):float2(29.87,15.25+e*1.04);float a=uFire[i]*1.5707963*e*(i==2?1.:-1.),c=cos(a),s=sin(a);p.xz-=pv;p.xz=pv+float2(c*p.x-s*p.z,s*p.x+c*p.z);n.xz=float2(c*n.x-s*n.z,s*n.x+c*n.z);}
    o.P_=p;o.N_=n;o.A_=v.a;o.tex_=v.q.xy;float3 w=float3(231.9+.97499*p.x-.22225*p.z,1.04+p.y,-323.94+.22225*p.x+.97499*p.z);float3 d=cam.xyz-w;o.V_=float3(dot(d.xz,float2(.97499,.22225)),d.y,dot(d.xz,float2(-.22225,.97499)));o.w=w;o.nw=float3(n.x*.97499-n.z*.22225,n.y,n.x*.22225+n.z*.97499);o.pos=mul(VP,float4(w,1.));return o;
   }
  ENDHLSL
  Pass{
   Cull [_Cull]
   HLSLPROGRAM
   #pragma vertex Vert
   #pragma fragment Frag
   Surface Frag(V2F i,bool face:SV_IsFrontFace){gl_FragCoord=i.pos;gl_FrontFacing=face;P=i.P_;N=i.N_;A=i.A_;V=i.V_;tex=i.tex_;kind=i.k.x;leaf=i.k.y;Main();bool lit=gM.z>5.5;return Pack(gE.rgb,gA.rgb,gA.a,lit?normalize(i.nw):normalize(gN.xyz),gN.w,gM.w,gM.x,gM.y,0.,gM.z,1.);}
   ENDHLSL
  }
  Pass{ // panes
   Cull [_Cull]
   ZWrite Off
   Blend SrcAlpha OneMinusSrcAlpha
   HLSLPROGRAM
   #pragma vertex Vert
   #pragma fragment Frag
   #include "Light.hlsl"
   float4 Frag(V2F i,bool face:SV_IsFrontFace):SV_Target{gl_FragCoord=i.pos;gl_FrontFacing=face;P=i.P_;N=i.N_;A=i.A_;V=i.V_;tex=i.tex_;kind=i.k.x;leaf=i.k.y;Main();return float4(Through(gE.rgb,i.w,i.pos.xy*_BfSize.zw),gE.a);}
   ENDHLSL
  }
 }
}
