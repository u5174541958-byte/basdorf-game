// Flat drawing for the map, the car display and the small map: colour times picture, or letters from a font texture.
Shader "Basdorf/Ink"{
 Properties{[HideInInspector]_MainTex("",2D)="white"{} [HideInInspector]_Letters("",Float)=0 [HideInInspector]_Strength("",Float)=1}
 SubShader{
  Tags{"Queue"="Overlay"}
  Pass{
   Cull Off
   ZWrite Off
   ZTest Always
   Blend SrcAlpha OneMinusSrcAlpha,One OneMinusSrcAlpha
   HLSLPROGRAM
   #pragma target 4.5
   #pragma vertex Vert
   #pragma fragment Frag
   #include "UnityShaderVariables.cginc"
   Texture2D _MainTex;SamplerState sampler_MainTex;float _Letters;
   struct V2F{float4 pos:SV_Position;float4 c:COLOR;float2 u:TEXCOORD0;};
   float3 Lin(float3 c){return lerp(c/12.92,pow(max((c+.055)/1.055,1e-5),2.4),step(.04045,c));}
   V2F Vert(float4 p:POSITION,float4 c:COLOR,float2 u:TEXCOORD0){V2F o;o.pos=mul(unity_MatrixVP,mul(unity_ObjectToWorld,float4(p.xyz,1.)));o.c=c;o.u=u;return o;}
   float4 Frag(V2F i):SV_Target{float4 t=_MainTex.Sample(sampler_MainTex,i.u);float3 c=Lin(i.c.rgb);return _Letters>.5?float4(c,i.c.a*t.a):float4(c*t.rgb,i.c.a*t.a);}
   ENDHLSL
  }
  // a finished picture with see-through parts over the screen: its colours are already multiplied by alpha
  Pass{
   Cull Off
   ZWrite Off
   ZTest Always
   Blend One OneMinusSrcAlpha
   HLSLPROGRAM
   #pragma target 4.5
   #pragma vertex Vert
   #pragma fragment Frag
   #include "UnityShaderVariables.cginc"
   Texture2D _MainTex;SamplerState sampler_MainTex;float _Strength;
   struct V2F{float4 pos:SV_Position;float2 u:TEXCOORD0;};
   V2F Vert(float4 p:POSITION,float2 u:TEXCOORD0){V2F o;o.pos=mul(unity_MatrixVP,mul(unity_ObjectToWorld,float4(p.xyz,1.)));o.u=u;return o;}
   float4 Frag(V2F i):SV_Target{return _MainTex.Sample(sampler_MainTex,i.u)*_Strength;}
   ENDHLSL
  }
 }
}
