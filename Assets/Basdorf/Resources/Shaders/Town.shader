// Generated from the shaders of the browser edition by tools/unity/shaders. Change them there and run mkunity.py again.
// Walls, roofs, fences, signs, vehicles, lamps. Render states and the numbers uCut, uFar, uPull come from the material (View.cs).
Shader "Basdorf/Town"{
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

   #include "TownSurface.hlsl"
   float uPull;
   struct V2F{float4 pos:SV_Position;float3 w:TEXCOORD0;float3 n:TEXCOORD1;float2 u:TEXCOORD2;nointerpolation float m:TEXCOORD3;float4 c:TEXCOORD4;nointerpolation float4 t:TEXCOORD5;};
   V2F Vert(Corner v,uint id:SV_InstanceID){
    V2F o;float3 n=Normal8(v.n);o.m=Number8(v.n);o.t=float4(1.,1.,1.,0.);
    if(_BfThing>.5){Thing q=_BfThings[(uint)(_BfFirst+.5)+id];o.w=Turn(Yaw(v.p*q.S.xyz,q.P.w))+q.P.xyz;o.n=Turn(Yaw(n/q.S.xyz,q.P.w));o.t=q.T;}
    else{o.w=ServicePane(Town(v.p));o.n=n;}
    o.u=SignUV(o.m,v.u);o.c=v.c;o.pos=mul(VP,float4(o.w+(cam.xyz-o.w)*uPull,1.));return o;
   }
   float4 Frag(V2F i,bool face:SV_IsFrontFace):SV_Target{
    gl_FragCoord=i.pos;gl_FrontFacing=face;vW=i.w;vN=i.n;vU=i.u;vM=i.m;vC=i.c;vT=i.t;Main();return o;
   }
   ENDHLSL
  }
 }
}
