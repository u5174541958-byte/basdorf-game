Shader "Basdorf/Contact" {
 SubShader {
  Tags { "Queue"="Transparent" "RenderType"="Transparent" }
  Pass {
   ZWrite Off Blend SrcAlpha OneMinusSrcAlpha Cull Off
   CGPROGRAM
   #pragma vertex vert
   #pragma fragment frag
   #include "UnityCG.cginc"
   struct outputVertex { float4 pos:SV_POSITION;float2 uv:TEXCOORD0; };
   outputVertex vert(appdata_img i){outputVertex o;o.pos=UnityObjectToClipPos(i.vertex);o.uv=i.texcoord.xy;return o;}
   fixed4 frag(outputVertex i):SV_Target{
    half2 p=abs(i.uv*2-1);
    half falloff=saturate(1-dot(p*p,p*p));
    return fixed4(.025,.028,.033,.49*falloff*falloff);
   }
   ENDCG
  }
 }
}
