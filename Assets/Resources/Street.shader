Shader "Basdorf/Street" {
 Properties {
 _MainTex("Plan",2D)="white"{}
 _Road("Asphalt",2D)="white"{}
 _RoadN("Asphalt N",2D)="bump"{}
 _RoadR("Asphalt R",2D)="gray"{}
 _Grass("Grass",2D)="white"{}
 _GrassN("Grass N",2D)="bump"{}
 _GrassR("Grass R",2D)="gray"{}
 _Stone("Pavers",2D)="white"{}
 _StoneN("Pavers N",2D)="bump"{}
 _StoneR("Pavers R",2D)="gray"{}
 }
 SubShader {
 Tags {"RenderType"="Opaque"}
 CGPROGRAM
 #pragma surface surf Standard fullforwardshadows
 #pragma target 3.0
 sampler2D _MainTex,_Road,_RoadN,_RoadR,_Grass,_GrassN,_GrassR,_Stone,_StoneN,_StoneR;
 struct Input { float2 uv_MainTex;float3 worldPos; };
 void surf(Input IN,inout SurfaceOutputStandard o){
 float3 m=tex2D(_MainTex,IN.uv_MainTex).rgb;
 #ifndef UNITY_COLORSPACE_GAMMA
 m=LinearToGammaSpace(m);
 #endif
 half grass=smoothstep(.09,.2,m.g-m.b);
 half stone=smoothstep(.52,.64,m.r)*(1-grass);
 half paint=smoothstep(.77,.88,m.r);
 float2 p=IN.worldPos.xz;
 float2 a=p/5.2,b=p/3.7,c=p/3.0;
 half3 rd=tex2D(_Road,a).rgb,gr=tex2D(_Grass,b).rgb,st=tex2D(_Stone,c).rgb;
 half3 col=lerp(lerp(rd*lerp(.74,1.25,saturate((m.r-.34)*5)),gr*half3(.79,1.04,.67),grass),st*half3(.83,.96,1.04),stone);
 o.Albedo=lerp(col,half3(.81,.8,.73),paint*.94);
 half3 n=lerp(lerp(UnpackNormal(tex2D(_RoadN,a)),UnpackNormal(tex2D(_GrassN,b)),grass),UnpackNormal(tex2D(_StoneN,c)),stone);
 o.Normal=normalize(lerp(half3(0,0,1),n,.65));
 o.Smoothness=.65*(1-lerp(lerp(tex2D(_RoadR,a).r,tex2D(_GrassR,b).r,grass),tex2D(_StoneR,c).r,stone));o.Alpha=1;
 }
 ENDCG
 }
 FallBack "Diffuse"
}
