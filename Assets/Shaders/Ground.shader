// Terrain, carriageways, pavements and kerbs in one mesh; borders come from signed distances in _Classes1/_Classes2.
Shader "Basdorf/Ground"{
 Properties{
  _ZoneAt("Middle of the zone",Vector)=(0,0,0,0)
  [NoScaleOffset]_Albedo("Surfaces",2DArray)=""{}
  [NoScaleOffset]_Relief("Relief, roughness",2DArray)=""{}
  [NoScaleOffset]_GroundColour("Ground colours",2D)="grey"{}
  [NoScaleOffset]_Classes1("Asphalt, pavers, loose",2D)="black"{}
  [NoScaleOffset]_Classes2("Setts, forest, sky light",2D)="black"{}
  [NoScaleOffset]_Noise("Noise",2D)="grey"{}
  [NoScaleOffset]_SkyMap("Sky",2D)="grey"{}
 }
 SubShader{
  Tags{"RenderType"="Opaque" "Queue"="Geometry+5"}
  Pass{
   Tags{"LightMode"="ForwardBase"}
   CGPROGRAM
   #pragma target 3.5
   #pragma vertex Vertex
   #pragma fragment Fragment
   #pragma multi_compile_fwdbase nolightmap nodirlightmap nodynlightmap novertexlight
   #include "BasdorfUnity.cginc"
   struct Source{float4 vertex:POSITION;float3 normal:NORMAL;float2 uv:TEXCOORD0;float2 kind:TEXCOORD1;};
   struct Pixel{float4 pos:SV_POSITION;float3 wp:TEXCOORD0;float4 n:TEXCOORD1;UNITY_SHADOW_COORDS(2)};
   Pixel Vertex(Source v){
    Pixel o;UNITY_INITIALIZE_OUTPUT(Pixel,o);o.pos=UnityObjectToClipPos(v.vertex);o.wp=mul(unity_ObjectToWorld,v.vertex).xyz;
    o.n=float4(UnityObjectToWorldNormal(v.normal),v.kind.x);UNITY_TRANSFER_SHADOW(o,v.uv);return o;
   }
   float4 Fragment(Pixel i):SV_Target{UNITY_LIGHT_ATTENUATION(atten,i,i.wp);return float4(GroundColour(i.wp,normalize(i.n.xyz),i.n.w,atten),1.);}
   ENDCG
  }
  Pass{
   Tags{"LightMode"="ShadowCaster"}
   CGPROGRAM
   #pragma target 3.5
   #pragma vertex Vertex
   #pragma fragment Fragment
   #pragma multi_compile_shadowcaster
   #include "UnityCG.cginc"
   struct Pixel{V2F_SHADOW_CASTER;};
   Pixel Vertex(appdata_base v){Pixel o;TRANSFER_SHADOW_CASTER_NORMALOFFSET(o);return o;}
   float4 Fragment(Pixel i):SV_Target{SHADOW_CASTER_FRAGMENT(i)}
   ENDCG
  }
 }
}
