// How far things that move by themselves (cars, trains, people) have gone on the screen since the last picture.
Shader "Basdorf/Moving"{
 SubShader{
  Pass{
   Cull Off
   ZWrite Off
   ZTest LEqual
   Offset -1,-1
   HLSLPROGRAM
   #pragma target 5.0
   #pragma vertex Vert
   #pragma fragment Frag
   #include "Basdorf.hlsl"
   float4 _BfOldP,_BfOldTurn,_BfOldS;
   struct V2F{float4 pos:SV_Position;float3 a:TEXCOORD0;float3 b:TEXCOORD1;};
   V2F Vert(Corner v,uint id:SV_InstanceID){
    V2F o;Thing q=_BfThings[(uint)(_BfFirst+.5)+id];float3 w=Turn(Yaw(v.p*q.S.xyz,q.P.w))+q.P.xyz,p=Yaw(v.p*q.S.xyz,q.P.w);p=p+2.*cross(_BfOldTurn.xyz,cross(_BfOldTurn.xyz,p)+_BfOldTurn.w*p)+_BfOldP.xyz;
    o.pos=mul(VP,float4(w,1.));o.a=mul(_BfVP0,float4(w,1.)).xyw;o.b=mul(_BfVPOld,float4(p,1.)).xyw;return o;
   }
   float4 Frag(V2F i):SV_Target{float2 x=i.b.xy/max(i.b.z,1e-3)-i.a.xy/max(i.a.z,1e-3);
   #if UNITY_UV_STARTS_AT_TOP
    x.y=-x.y;
   #endif
    return float4(x*.5,0.,0.);}
   ENDHLSL
  }
 }
}
