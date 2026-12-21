Shader "Basdorf/Daylight" {
 SubShader { Tags { "Queue"="Background" "RenderType"="Background" "PreviewType"="Skybox" }
 Cull Off ZWrite Off
 Pass {
 CGPROGRAM
 #pragma vertex vert
 #pragma fragment frag
 #include "UnityCG.cginc"
 struct v2f {float4 pos:SV_POSITION;float3 dir:TEXCOORD0;};
 v2f vert(float4 v:POSITION){v2f o;o.pos=UnityObjectToClipPos(v);o.dir=v.xyz;return o;}
 float h(float2 p){float3 x=frac(p.xyx*.1031);x+=dot(x,x.yzx+33.33);return frac((x.x+x.y)*x.z);}
 float noise(float2 p){float2 i=floor(p),f=frac(p);f=f*f*(3-2*f);
 return lerp(lerp(h(i),h(i+float2(1,0)),f.x),lerp(h(i+float2(0,1)),h(i+1),f.x),f.y);}
 half4 frag(v2f i):SV_Target{
 float3 d=normalize(i.dir);float y=saturate(d.y);
 float2 uv=d.xz*2.15/(y+.09)+float2(_Time.y*.011,0);
 float f=.54*noise(uv)+.26*noise(uv*2.05)+.13*noise(uv*4.2)+.07*noise(uv*8.55);
 float3 sky=lerp(float3(.78,.84,.88),float3(.18,.42,.71),pow(y,.56));
 sky=lerp(sky,float3(.98,.97,.95),smoothstep(.48,.74,f)*smoothstep(.01,.26,y));
 float s=saturate(dot(d,normalize(float3(-.59,.67,-.45))));
 sky+=float3(1,.88,.69)*(.33*pow(s,22)+pow(s,1550));
 #ifndef UNITY_COLORSPACE_GAMMA
 sky=GammaToLinearSpace(sky);
 #endif
 return half4(sky,1);
 }
 ENDCG
 }
 }
}
