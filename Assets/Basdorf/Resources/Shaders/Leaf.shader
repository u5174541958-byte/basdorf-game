// Generated from the shaders of the browser edition by tools/unity/shaders. Change them there and run mkunity.py again.
// Trees, shrubs, hedges near the camera and blades of grass (tint.w = 1).
Shader "Basdorf/Leaf"{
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

   #include "LeafSurface.hlsl"
   Texture2D tB;SamplerState samplertB;float uG;
   struct V2F{float4 pos:SV_Position;float3 w:TEXCOORD0;float3 n:TEXCOORD1;float2 u:TEXCOORD2;float4 c:TEXCOORD3;nointerpolation float3 t:TEXCOORD4;float f:TEXCOORD5;};
   V2F Vert(Corner v,uint id:SV_InstanceID){
    V2F o;Thing q=_BfThings[(uint)(_BfFirst+.5)+id];float3 p=v.p*q.S.xyz,n=Normal8(v.n)/q.S.xyz;if(q.T.w>.5)p.y*=1.-smoothstep(uG*.55,uG,distance(q.P.xyz,cam.xyz));
    p=Yaw(p,q.P.w);o.n=Yaw(n,q.P.w);float3 w=p+q.P.xyz;float t=cam.w,h=clamp(p.y*.09,0.,1.);
    w.x+=(sin(t*1.1+w.z*.13+w.x*.21)*.055*h*h+sin(t*3.3+v.p.x*3.1+v.p.y*2.3)*.022*v.c.g)*par.z;w.z+=(cos(t*.9+w.x*.17)*.05*h*h+sin(t*2.9+v.p.z*3.7+v.p.y)*.02*v.c.g)*par.z;
    o.w=w;o.u=v.u;o.c=v.c;o.t=q.T.rgb;o.f=q.S.w;
    if(q.T.w>.5){float3 b=tB.SampleLevel(samplertB,float2(q.P.x+614.4,1843.2-q.P.z)/2457.6,1.).rgb;b=b*b*(b*.305+.68)+b*.0125;b*=lerp(1.,.66,smoothstep(614.4,642.4,max(q.P.z,q.P.x)));o.t=b*q.T.rgb;o.f=2.+clamp(v.p.y,0.,1.);}
    o.pos=mul(VP,float4(w,1.));return o;
   }
   float4 Frag(V2F i,bool face:SV_IsFrontFace):SV_Target{gl_FragCoord=i.pos;gl_FrontFacing=face;vW=i.w;vN=i.n;vU=i.u;vC=i.c;vT=i.t;vF=i.f;Main();return o;}
   ENDHLSL
  }
 }
}
