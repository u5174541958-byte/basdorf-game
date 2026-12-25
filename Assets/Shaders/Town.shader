// Walls, roofs, trim, vehicles, lamps. Drawn front sided; the material number sits in the second texture coordinate.
Shader "Basdorf/Town"{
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
  Tags{"RenderType"="Opaque" "Queue"="Geometry"}
  Pass{
   Tags{"LightMode"="ForwardBase"}
   CGPROGRAM
   #pragma target 3.5
   #pragma vertex Vertex
   #pragma fragment Fragment
   #pragma multi_compile_fwdbase nolightmap nodirlightmap nodynlightmap novertexlight
   #pragma multi_compile_instancing
   #pragma multi_compile _ LOD_FADE_CROSSFADE
   #define BF_CUT 0
   #include "BasdorfTown.cginc"
   ENDCG
  }
  Pass{
   Tags{"LightMode"="ShadowCaster"}
   Cull Off
   CGPROGRAM
   #pragma target 3.5
   #pragma vertex Vertex
   #pragma fragment Fragment
   #pragma multi_compile_shadowcaster
   #pragma multi_compile_instancing
   #include "UnityCG.cginc"
   struct Pixel{V2F_SHADOW_CASTER;};
   Pixel Vertex(appdata_base v){Pixel o;UNITY_SETUP_INSTANCE_ID(v);TRANSFER_SHADOW_CASTER_NORMALOFFSET(o);return o;}
   float4 Fragment(Pixel i):SV_Target{SHADOW_CASTER_FRAGMENT(i)}
   ENDCG
  }
 }
}
