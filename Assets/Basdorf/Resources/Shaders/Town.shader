// Walls, roofs, fences, signs, vehicles, lamps. What a surface is made of comes from TownSurface.hlsl (written by tools/unity/shaders), light is added later (Deferred.shader).
// Render states and the numbers uCut, uFar, uHash, uPull come from the material (View.cs).
Shader "Basdorf/Town"{
 Properties{
  [HideInInspector]_Cull("",Float)=2
  [HideInInspector]_ZW("",Float)=1
  [HideInInspector]_Src("",Float)=1
  [HideInInspector]_Dst("",Float)=0
  [HideInInspector]_SrcA("",Float)=1
  [HideInInspector]_DstA("",Float)=0
  [HideInInspector]_OF("",Float)=0
  [HideInInspector]_OU("",Float)=0
 }
 SubShader{
  HLSLINCLUDE
   #pragma target 5.0
   #include "TownSurface.hlsl"
   float uPull;
   struct V2F{float4 pos:SV_Position;float3 w:TEXCOORD0;float3 n:TEXCOORD1;float2 u:TEXCOORD2;nointerpolation float m:TEXCOORD3;float4 c:TEXCOORD4;nointerpolation float4 t:TEXCOORD5;};
   V2F Vert(Corner v,uint id:SV_InstanceID){
    V2F o;float3 n=Normal8(v.n);o.m=Number8(v.n);o.t=float4(1.,1.,1.,0.);
    if(_BfThing>.5){Thing q=_BfThings[(uint)(_BfFirst+.5)+id];if(_BfDentN>.5&&q.T.w>1.5&&q.T.w<2.5)v.p=Dent(v.p);o.w=Turn(Yaw(v.p*q.S.xyz,q.P.w))+q.P.xyz;o.n=Turn(Yaw(n/q.S.xyz,q.P.w));o.t=q.T;}
    else{o.w=ServicePane(Town(v.p));o.n=n;}
    o.u=SignUV(o.m,v.u);o.c=v.c;o.pos=mul(VP,float4(o.w+(cam.xyz-o.w)*uPull,1.));return o;
   }
  ENDHLSL
  Pass{ // 0: into the buffer of surfaces
   Cull [_Cull]
   ZWrite [_ZW]
   ZTest LEqual
   Blend [_Src] [_Dst],[_SrcA] [_DstA]
   Offset [_OF],[_OU]
   HLSLPROGRAM
   #pragma vertex Vert
   #pragma fragment Frag
   Surface Frag(V2F i,bool face:SV_IsFrontFace){
    gl_FragCoord=i.pos;gl_FrontFacing=face;vW=i.w;vN=i.n;vU=i.u;vM=i.m;vC=i.c;vT=i.t;Main();
    Surface s=Pack(gE.rgb,gA.rgb,gA.a,gN.xyz,gN.w,gM.w,gM.x,gM.y,0.,gM.z,1.);if(uCut==1&&uHash==0)s=Over(s,gE.a);return s;
   }
   ENDHLSL
  }
  Pass{ // 1: with all light at once: panes of glass, and the town in the reflection cube
   Cull [_Cull]
   ZWrite [_ZW]
   ZTest LEqual
   Blend One [_Dst]
   HLSLPROGRAM
   #pragma vertex Vert
   #pragma fragment Frag
   #include "Light.hlsl"
   float4 Frag(V2F i,bool face:SV_IsFrontFace):SV_Target{
    gl_FragCoord=i.pos;gl_FrontFacing=face;vW=i.w;vN=i.n;vU=i.u;vM=i.m;vC=i.c;vT=i.t;Main();float3 s;float al=uFar==1?1.:saturate(gE.a);
    float3 c=Forward(vW,normalize(gN.xyz),gA.rgb,max(gN.w,.03),gM.y,gM.x,gA.a,gE.rgb,uFar==1?.3:1.,s);if(uFar==1)return float4(min(c+s,20.),1.);
    float3 r=c*al+s;float2 uv=i.pos.xy*_BfSize.zw;float3 k=Through(0.,vW,uv),t=Through(1.,vW,uv)-k;al=saturate(max(al,Luma1(s)*.35));return float4(r*t+k*al,al);
   }
   ENDHLSL
  }
 }
}
