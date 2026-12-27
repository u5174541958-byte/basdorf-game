// Grass blades around the camera, placed by PlantField.cs; they take the colour of the ground below.
Shader "Basdorf/Grass"{
 Properties{
  _ZoneAt("Middle of the zone",Vector)=(0,0,0,0)
  [NoScaleOffset]_Leaves("Leaves and blades",2D)="white"{}
  [NoScaleOffset]_LeafNormals("Leaf relief",2D)="bump"{}
  [NoScaleOffset]_GroundColour("Ground colours",2D)="grey"{}
 }
 SubShader{
  Tags{"RenderType"="TransparentCutout" "Queue"="AlphaTest" "ForceNoShadowCasting"="True"}
  Cull Off
  Pass{
   Tags{"LightMode"="ForwardBase"}
   AlphaToMask On
   CGPROGRAM
   #pragma target 3.5
   #pragma vertex Vertex
   #pragma fragment Fragment
   #pragma multi_compile_fwdbase nolightmap nodirlightmap nodynlightmap novertexlight
   #pragma multi_compile_instancing
   #include "BasdorfUnity.cginc"
   #include "BasdorfLeaf.cginc"
   float _BfGrassRange;
   struct Source{float4 vertex:POSITION;float3 normal:NORMAL;float4 color:COLOR;float2 uv:TEXCOORD0;UNITY_VERTEX_INPUT_INSTANCE_ID};
   struct Pixel{float4 pos:SV_POSITION;float3 wp:TEXCOORD0;float3 n:TEXCOORD1;float3 uv:TEXCOORD2;float4 paint:TEXCOORD3;float3 tint:TEXCOORD4;UNITY_SHADOW_COORDS(5)};
   Pixel Vertex(Source v){
    Pixel o;UNITY_INITIALIZE_OUTPUT(Pixel,o);UNITY_SETUP_INSTANCE_ID(v);
    float3 root=float3(unity_ObjectToWorld._m03,unity_ObjectToWorld._m13,unity_ObjectToWorld._m23);float3 w=mul(unity_ObjectToWorld,v.vertex).xyz;
    w.y=root.y+(w.y-root.y)*(1.-smoothstep(_BfGrassRange*.55,_BfGrassRange,distance(root,EYE)));w=Sway(w,w.y-root.y,v.vertex.xyz,v.color);
    float3 r=frac(sin(dot(root.xz,float2(12.9898,78.233)))*float3(43758.5453,22578.1459,19642.3490));
    o.tint=tex2Dlod(_GroundColour,float4(MAP_UV(root.xz),0.,1.)).rgb*(float3(.94,.96,.92)+float3(.12,.08,.10)*r);
    o.tint*=lerp(1.,.66,smoothstep(614.4,642.4,root.z));
    o.wp=w;o.pos=UnityWorldToClipPos(w);o.n=UnityObjectToWorldNormal(v.normal);o.uv=float3(v.uv,1.+saturate(v.vertex.y));o.paint=v.color;UNITY_TRANSFER_SHADOW(o,v.uv);return o;
   }
   float4 Fragment(Pixel i):SV_Target{
    UNITY_LIGHT_ATTENUATION(atten,i,i.wp);float4 t=tex2D(_Leaves,LeafUV(i.uv.xy));float a=LeafCover(t.a,i.uv.xy,i.paint.b>.5);clip(a-(_BfPlain>.5?.5:.06));
    return float4(LeafColour(i.wp,i.n,t.rgb,tex2D(_LeafNormals,LeafUV(i.uv.xy)).rg*2.-1.,i.paint,i.tint,i.uv.z,atten),a);
   }
   ENDCG
  }
 }
}
