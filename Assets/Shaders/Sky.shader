// Sky picture, sun disc and haze at the horizon.
Shader "Basdorf/Sky"{
 Properties{[NoScaleOffset]_SkyMap("Sky",2D)="grey"{}}
 SubShader{
  Tags{"Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox"}
  Cull Off
  ZWrite Off
  Pass{
   CGPROGRAM
   #pragma target 3.5
   #pragma vertex Vertex
   #pragma fragment Fragment
   #include "BasdorfUnity.cginc"
   struct Pixel{float4 pos:SV_POSITION;float3 d:TEXCOORD0;};
   Pixel Vertex(float4 vertex:POSITION){Pixel o;o.pos=UnityObjectToClipPos(vertex);o.d=vertex.xyz;return o;}
   float4 Fragment(Pixel i):SV_Target{
    float3 d=normalize(i.d);float3 c=SkyColour(normalize(float3(d.x,max(d.y,.002),d.z)),0.);
    c+=float3(1.,.92,.78)*(smoothstep(.99985,.99995,dot(d,SUN_DIR))*30.);
    return float4(Film(lerp(c,Haze(d),exp(-max(d.y,0.)*16.)*.92)),1.);
   }
   ENDCG
  }
 }
}
