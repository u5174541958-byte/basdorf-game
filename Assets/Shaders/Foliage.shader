// Trees, shrubs and hedges near the camera.
Shader "Basdorf/Foliage"{
 Properties{
  [NoScaleOffset]_Leaves("Leaves and bark",2D)="white"{}
  [NoScaleOffset]_LeafNormals("Leaf relief",2D)="bump"{}
  _Tint("Tint, linear",Vector)=(1,1,1,0)
 }
 SubShader{
  Tags{"RenderType"="TransparentCutout" "Queue"="AlphaTest" "DisableBatching"="LODFading"}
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
   #pragma multi_compile _ LOD_FADE_CROSSFADE
   #include "BasdorfUnity.cginc"
   #include "BasdorfLeaf.cginc"
   UNITY_INSTANCING_BUFFER_START(Props)
    UNITY_DEFINE_INSTANCED_PROP(float4,_Tint)
   UNITY_INSTANCING_BUFFER_END(Props)
   struct Source{float4 vertex:POSITION;float3 normal:NORMAL;float4 color:COLOR;float2 uv:TEXCOORD0;UNITY_VERTEX_INPUT_INSTANCE_ID};
   struct Pixel{float4 pos:SV_POSITION;float3 wp:TEXCOORD0;float3 n:TEXCOORD1;float2 uv:TEXCOORD2;float4 paint:TEXCOORD3;UNITY_SHADOW_COORDS(4) UNITY_VERTEX_INPUT_INSTANCE_ID};
   Pixel Vertex(Source v){
    Pixel o;UNITY_INITIALIZE_OUTPUT(Pixel,o);UNITY_SETUP_INSTANCE_ID(v);UNITY_TRANSFER_INSTANCE_ID(v,o);
    float3 w=mul(unity_ObjectToWorld,v.vertex).xyz;w=Sway(w,w.y-unity_ObjectToWorld._m13,v.vertex.xyz,v.color);
    o.wp=w;o.pos=UnityWorldToClipPos(w);o.n=UnityObjectToWorldNormal(v.normal);o.uv=v.uv;o.paint=v.color;UNITY_TRANSFER_SHADOW(o,v.uv);return o;
   }
   float4 Fragment(Pixel i):SV_Target{
    UNITY_SETUP_INSTANCE_ID(i);UNITY_LIGHT_ATTENUATION(atten,i,i.wp);
    #ifdef LOD_FADE_CROSSFADE
    UNITY_APPLY_DITHER_CROSSFADE(i.pos.xy);
    #endif
    bool leaf=i.paint.b>.5;float4 t=tex2D(_Leaves,LeafUV(i.uv));float a=LeafCover(t.a,i.uv,leaf);float2 bend=tex2D(_LeafNormals,LeafUV(i.uv)).rg*2.-1.;
    float d=distance(i.wp,EYE);if(leaf&&d<1.7)clip(smoothstep(.5,1.7,d)-Grain(i.pos.yx+3.));     // leaves do not block the camera
    clip(a-(_BfPlain>.5?.5:.06));
    return float4(LeafColour(i.wp,i.n,t.rgb,leaf?bend:float2(0.,0.),i.paint,UNITY_ACCESS_INSTANCED_PROP(Props,_Tint).rgb,0.,atten),a);
   }
   ENDCG
  }
  Pass{
   Tags{"LightMode"="ShadowCaster"}
   CGPROGRAM
   #pragma target 3.5
   #pragma vertex Vertex
   #pragma fragment Fragment
   #pragma multi_compile_shadowcaster
   #pragma multi_compile_instancing
   #include "UnityCG.cginc"
   #include "BasdorfLeaf.cginc"
   struct Source{float4 vertex:POSITION;float3 normal:NORMAL;float4 color:COLOR;float2 uv:TEXCOORD0;UNITY_VERTEX_INPUT_INSTANCE_ID};
   struct Pixel{V2F_SHADOW_CASTER;float3 uv:TEXCOORD1;};
   Pixel Vertex(Source v){
    Pixel o;UNITY_SETUP_INSTANCE_ID(v);o.uv=float3(v.uv,v.color.b);
    float3 w=mul(unity_ObjectToWorld,v.vertex).xyz;w=Sway(w,w.y-unity_ObjectToWorld._m13,v.vertex.xyz,v.color);v.vertex=mul(unity_WorldToObject,float4(w,1.));
    TRANSFER_SHADOW_CASTER_NORMALOFFSET(o);return o;
   }
   float4 Fragment(Pixel i):SV_Target{float a=tex2D(_Leaves,LeafUV(i.uv.xy)).a;clip(i.uv.z>.5?a-.42:1.);SHADOW_CASTER_FRAGMENT(i)}
   ENDCG
  }
 }
}
