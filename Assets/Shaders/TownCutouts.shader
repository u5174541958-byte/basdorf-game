// Fences, lettering and clear sheets cut out by alpha coverage, visible from both sides.
Shader "Basdorf/Town Cutouts"{
 Properties{
  _ZoneAt("Middle of the zone",Vector)=(0,0,0,0)
  [NoScaleOffset]_Albedo("Surfaces",2DArray)=""{}
  [NoScaleOffset]_Relief("Relief, roughness",2DArray)=""{}
  [NoScaleOffset]_Atlas("Windows, signs",2DArray)=""{}
  [NoScaleOffset]_RoofColour("Roof colours",2D)="grey"{}
  [NoScaleOffset]_Noise("Noise",2D)="grey"{}
  [NoScaleOffset]_SkyMap("Sky",2D)="grey"{}
  _Tint("Paint, linear",Vector)=(1,1,1,0)
 }
 SubShader{
  Tags{"RenderType"="TransparentCutout" "Queue"="AlphaTest"}
  Cull Off
  Pass{
   Tags{"LightMode"="ForwardBase"}
   AlphaToMask On
   CGPROGRAM
   #pragma target 3.5
   #pragma vertex Vertex
   #pragma fragment Fragment
   #pragma multi_compile_fwdbase nolightmap nodirlightmap nodynlightmap novertexlight
   #define BF_CUT 1
   #include "BasdorfTown.cginc"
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
   UNITY_DECLARE_TEX2DARRAY(_Atlas);
   struct Source{float4 vertex:POSITION;float3 normal:NORMAL;float2 uv:TEXCOORD0;float2 kind:TEXCOORD1;};
   struct Pixel{V2F_SHADOW_CASTER;float3 uv:TEXCOORD1;};
   Pixel Vertex(Source v){Pixel o;o.uv=float3(v.uv.x,1.-v.uv.y,v.kind.x);TRANSFER_SHADOW_CASTER_NORMALOFFSET(o);return o;}
   float4 Fragment(Pixel i):SV_Target{
    int m=(int)(i.uv.z+.5);float l=m==74?6.:m>32&&m<38?m-32.:0.;
    float a=UNITY_SAMPLE_TEX2DARRAY(_Atlas,float3(i.uv.xy,l)).a;
    clip(m==76?-1.:l>.5?a-.4:1.);                          // clear sheets throw no shadow
    SHADOW_CASTER_FRAGMENT(i)
   }
   ENDCG
  }
 }
}
