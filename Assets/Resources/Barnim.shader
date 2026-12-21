Shader "Basdorf/Barnim" {
 Properties {
 _MainTex("Surface",2D)="white"{}
 _Gloss("Gloss",Range(0,1))=.23
 _Metal("Metal",Range(0,1))=0
 _Glow("Light",Float)=0
 }
 SubShader {
 Tags {"RenderType"="Opaque"}
 Cull Off
 CGPROGRAM
 #pragma surface surf Standard fullforwardshadows addshadow vertex:vert
 #pragma target 3.0
 sampler2D _MainTex;
 half _Gloss,_Metal,_Glow;
 struct Input {float2 uv_MainTex; float4 tint; float facing:VFACE;};
 void vert(inout appdata_full v,out Input o){
 UNITY_INITIALIZE_OUTPUT(Input,o);
 o.tint=v.color;
 #ifndef UNITY_COLORSPACE_GAMMA
 o.tint.rgb=GammaToLinearSpace(o.tint.rgb);
 #endif
 }
 void surf(Input IN,inout SurfaceOutputStandard o){
 fixed4 c=tex2D(_MainTex,IN.uv_MainTex);
 clip(c.a-.31);
 o.Albedo=c.rgb*IN.tint.rgb;
 o.Normal=half3(0,0,IN.facing>0?1:-1);
 o.Smoothness=_Gloss;o.Metallic=_Metal;o.Emission=o.Albedo*_Glow;o.Alpha=1;
 }
 ENDCG
 }
 FallBack "Diffuse"
}
