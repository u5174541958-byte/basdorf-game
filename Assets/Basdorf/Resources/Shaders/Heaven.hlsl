// The sky: thin layers of air, sun, moon, stars, clouds.
#ifndef BASDORF_HEAVEN
#define BASDORF_HEAVEN
#include "Light.hlsl"
Texture2D tSkyView;SamplerState sampler_Linear_RepeatU_ClampV;
float4 _BfDisc,_BfMoon,_BfStars;                     // light of the sun disc; direction of the moon and its brightness; strength of the stars, turn of the sky
float2 SkyUv(float3 v){float l=asin(clamp(v.y,-1.,1.))/(.5*PI);return float2(atan2(v.x,v.z)/(2.*PI),.5+.5*sign(l)*sqrt(abs(l)));}
float3 SkyLight(float3 v){return tSkyView.SampleLevel(sampler_Linear_RepeatU_ClampV,SkyUv(v),0).rgb;}
float Hash3(float3 p){p=frac(p*.1031);p+=dot(p,p.zyx+31.32);return frac((p.x+p.y)*p.z);}
float3 Stars(float3 v){
 if(_BfStars.x<.001||v.y<-.02)return 0.;float a=_BfStars.y,c=cos(a),s=sin(a);float3 k=float3(.79,0.,.61);v=v*c+cross(float3(0.,.795,.607),v)*s+float3(0.,.795,.607)*dot(float3(0.,.795,.607),v)*(1.-c);
 float3 sum=0.;[unroll]for(int i=0;i<2;i++){float R=i==0?150.:260.;float3 q=v*R,g=floor(q);float h=Hash3(g+i*17.);if(h>(i==0?.988:.985)){float3 o=float3(Hash3(g+3.1),Hash3(g+7.7),Hash3(g+1.3))*.6+.2;float d=length(frac(q)-o);float b=Hash3(g+5.5);b=b*b*b*b*(i==0?5.:1.6)+.12;sum+=b*exp(-d*d*(i==0?95.:60.))*lerp(float3(1.,.82,.66),float3(.72,.84,1.),Hash3(g+9.));}}
 return sum*_BfStars.x*smoothstep(-.02,.25,v.y);
}
float3 Moon(float3 v){
 float c=dot(v,_BfMoon.xyz);if(_BfMoon.w<=0.||c<.9985)return _BfMoon.w*max(0.,Glow(c,.9))*.0006*float3(.8,.9,1.);float3 x=normalize(cross(float3(0.,1.,0.),_BfMoon.xyz)),y=cross(_BfMoon.xyz,x);float2 p=float2(dot(v,x),dot(v,y))/.0062;float r=dot(p,p);if(r>1.)return 0.;
 float3 n=float3(p,sqrt(1.-r));float l=saturate(dot(n,normalize(float3(-.55,.25,.72))));float m=Hash3(floor(float3(p*5.,3.)))*.25+Hash3(floor(float3(p*2.3+4.,9.)))*.35;return _BfMoon.w*(l*.9+.02)*(1.-.45*m)*float3(1.,.97,.9)*smoothstep(1.,.93,r);
}
/// sky behind everything, without clouds
float3 Sky(float3 v){
 float3 c=SkyLight(v);float s=dot(v,sun.xyz);
 if(_BfDisc.x>0.&&_BfKey.w<.5){float a=acos(min(s,1.));c+=_BfDisc.rgb*smoothstep(.0062,.0044,a)*(.45+.55*sqrt(saturate(1.-a*a/(.0062*.0062))));}
 return c+Stars(v)+Moon(v);
}
#endif
