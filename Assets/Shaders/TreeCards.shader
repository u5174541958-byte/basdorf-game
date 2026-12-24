// Far trees: eight drawn views of every tree model on an upright card that turns to the camera.
// Mesh: x -1..1, y 0..1; second coordinate = width, height, third = depth of the root, row in the picture.
Shader "Basdorf/Tree Cards"{
 Properties{
  [NoScaleOffset]_Trees("Tree views",2D)="black"{}
  [NoScaleOffset]_TreeNormals("Normals of the views",2D)="bump"{}
  _Tint("Tint, linear",Vector)=(1,1,1,0)
 }
 SubShader{
  Tags{"RenderType"="TransparentCutout" "Queue"="AlphaTest" "DisableBatching"="True" "ForceNoShadowCasting"="True" "IgnoreProjector"="True"}
  Cull Off
  Pass{
   Tags{"LightMode"="ForwardBase"}
   AlphaToMask On
   CGPROGRAM
   #pragma target 3.5
   #pragma vertex Vertex
   #pragma fragment Fragment
   #pragma multi_compile_instancing
   #pragma multi_compile _ LOD_FADE_CROSSFADE
   #include "BasdorfUnity.cginc"
   sampler2D _Trees,_TreeNormals;
   UNITY_INSTANCING_BUFFER_START(Props)
    UNITY_DEFINE_INSTANCED_PROP(float4,_Tint)
   UNITY_INSTANCING_BUFFER_END(Props)
   struct Source{float4 vertex:POSITION;float2 size:TEXCOORD0;float2 row:TEXCOORD1;UNITY_VERTEX_INPUT_INSTANCE_ID};
   struct Pixel{float4 pos:SV_POSITION;float3 wp:TEXCOORD0;float3 uv:TEXCOORD1;float3 right:TEXCOORD2;UNITY_VERTEX_INPUT_INSTANCE_ID};
   Pixel Vertex(Source v){
    Pixel o;UNITY_INITIALIZE_OUTPUT(Pixel,o);UNITY_SETUP_INSTANCE_ID(v);UNITY_TRANSFER_INSTANCE_ID(v,o);
    float4x4 m=unity_ObjectToWorld;float3 root=float3(m._m03,m._m13,m._m23);float sx=length(float3(m._m00,m._m10,m._m20)),sy=length(float3(m._m01,m._m11,m._m21));
    float2 d=normalize(EYE.xz-root.xz+float2(1e-4,0.));float turn=atan2(d.x,d.y)-atan2(-m._m20,m._m00);
    float k=turn/6.2831853*8.+.5;k=floor(k-8.*floor(k/8.));float3 right=float3(-d.y,0.,d.x);
    float3 w=root+right*(v.vertex.x*v.size.x*sx)+float3(0.,(v.vertex.y*v.size.y-v.row.x)*sy,0.);
    o.wp=w;o.pos=UnityWorldToClipPos(w);o.right=right;
    o.uv=float3((float2(k,v.row.y)+float2(v.vertex.x*.5+.5,v.vertex.y)*.98+.01)/float2(8.,16.),v.vertex.y);return o;
   }
   float4 Fragment(Pixel i):SV_Target{
    UNITY_SETUP_INSTANCE_ID(i);
    #ifdef LOD_FADE_CROSSFADE
    UNITY_APPLY_DITHER_CROSSFADE(i.pos.xy);
    #endif
    float4 t=tex2D(_Trees,i.uv.xy);float a=saturate((t.a-.40)/max(fwidth(t.a),.06)+.5);clip(a-(_BfPlain>.5?.5:.06));
    float3 bend=tex2D(_TreeNormals,i.uv.xy).rgb*2.-1.;
    return float4(CardColour(i.wp,t.rgb/max(t.a,.05),bend,normalize(i.right),UNITY_ACCESS_INSTANCED_PROP(Props,_Tint).rgb,i.uv.z,1.),a);
   }
   ENDCG
  }
 }
}
