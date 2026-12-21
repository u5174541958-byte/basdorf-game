Shader "Basdorf/Architecture" {
 Properties {
 _MainTex("Layout",2D)="white"{}
 _Grain("Detail",2D)="white"{}
 _Relief("Normal",2D)="bump"{}
 _Rough("Roughness",2D)="gray"{}
 _Tile("Roof",Float)=0
 }
 SubShader {
 Tags {"RenderType"="Opaque"}
 Cull Off
 CGPROGRAM
 #pragma surface surf Standard fullforwardshadows addshadow vertex:vert
 #pragma target 3.0
 sampler2D _MainTex,_Grain,_Relief,_Rough;
 half _Tile;
 struct Input { float2 uv_MainTex; float4 tint; float facing:VFACE; float3 viewDir; };
 void vert(inout appdata_full v,out Input o){
  UNITY_INITIALIZE_OUTPUT(Input,o);o.tint=v.color;
  #ifndef UNITY_COLORSPACE_GAMMA
  o.tint.rgb=GammaToLinearSpace(o.tint.rgb);
  #endif
 }
 void surf(Input i,inout SurfaceOutputStandard o){
  float2 uv=i.uv_MainTex;
  half3 paint=tex2D(_MainTex,uv).rgb;
  half3 grain=tex2D(_Grain,uv).rgb;
  half rough=tex2D(_Rough,uv).r;
  half3 normal=UnpackNormal(tex2D(_Relief,uv));
  half gray=dot(grain,half3(.28,.57,.15));
  half pane=smoothstep(.012,.07,paint.b-paint.r)*(1-_Tile);
  half3 stucco=paint*i.tint.rgb*lerp(1.0,.58+gray,.66);
  half3 tile=i.tint.rgb*(.29+gray*1.36);
  half grazing=pow(1-saturate(abs(normalize(i.viewDir).z)),3);
  half3 paneColor=paint*.62+half3(.09,.15,.21)*(.25+grazing);
  o.Albedo=lerp(lerp(stucco,tile,_Tile),paneColor,pane);
  o.Normal=normalize(lerp(half3(0,0,1),normal,lerp(.41,.87,_Tile)*(1-pane)));
  o.Normal.z*=i.facing>0?1:-1;
  o.Smoothness=lerp(.62*(1-rough),.9,pane);o.Metallic=pane*.22;o.Alpha=1;
 }
 ENDCG
 }
 FallBack "Diffuse"
}
