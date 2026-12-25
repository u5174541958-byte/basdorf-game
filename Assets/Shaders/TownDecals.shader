// Windows, doors, posters and road paint: 12-18 mm in front of their wall, drawn after it without writing depth, so nothing flickers.
Shader "Basdorf/Town Decals"{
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
  Tags{"RenderType"="Opaque" "Queue"="Geometry+20" "ForceNoShadowCasting"="True"}
  Pass{
   Tags{"LightMode"="ForwardBase"}
   ZWrite Off
   Offset -1,-3
   Blend SrcAlpha OneMinusSrcAlpha
   CGPROGRAM
   #pragma target 3.5
   #pragma vertex Vertex
   #pragma fragment Fragment
   #pragma multi_compile_fwdbase nolightmap nodirlightmap nodynlightmap novertexlight
   #define BF_CUT 1
   #include "BasdorfTown.cginc"
   ENDCG
  }
 }
}
