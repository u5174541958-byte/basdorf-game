// Generated from the shaders of the browser edition by tools/unity/shaders. Change them there and run mkunity.py again.
#include "Basdorf.hlsl"
Texture2D tF;SamplerState samplertF;
Texture2D tHalo;SamplerState samplertHalo;
float4 uK;
float4 uLens;
float4 uSolar;
#if UNITY_REVERSED_Z
#define TURNED
#endif
Texture2DMS<float> tPM;Texture2D<float> tP;float _BfDepthMS;
float DepthAt(float2 uv){int3 p=int3((int2)(uv*.5/uK.zw),0);return _BfDepthMS>.5?tPM.Load(p.xy,0):tP.Load(p);}
static float2 q;
static float4 o;
#define TURNED






float depthAt(float2 uv){
 float z=DepthAt(clamp(uv,uK.zw,uK.xy-uK.zw));
#ifdef TURNED
 return .12/(z*(1.-uLens.x)+uLens.x);
#else
 return .12/(1.-z*(1.-uLens.x));
#endif
}
float corner(float2 uv,float2 offset,float z,float pixel){
 float ra=depthAt(uv+offset*2.*uK.zw),rb=depthAt(uv-offset*2.*uK.zw);
 float a=z-ra,b=z-rb;
 float span=length(offset)*pixel;
 float h1=a*rsqrt(a*a+span*span),h2=b*rsqrt(b*b+span*span);
 float fade=1.-smoothstep(.26,1.10,max(abs(a),abs(b)));
 return max(0.,h1+h2-.072)*fade;
}
float contact(float2 uv){
 float z=depthAt(uv);
 if(z>58.||z<.42)return 1.;
 float pixel=z*uLens.y,r=clamp(.44/pixel,3.,30.),turn=frac(52.9829189*frac(dot(gl_FragCoord.xy,float2(.06711056,.00583715)))),step_=frac(52.9829189*frac(dot(gl_FragCoord.yx+7.,float2(.06711056,.00583715))));
 int dirs=uLens.z>2.5?6:4,rings=uLens.z>2.5?4:3;float occ=0.,sum=0.;
 for(int i=0;i<dirs;i++){float a=(float(i)+turn)*3.14159265/float(dirs);float2 d=float2(cos(a),sin(a));
  for(int k=0;k<rings;k++){float t=(float(k)+.35+.65*step_)/float(rings),w=1.25-t;occ+=w*corner(uv,round(d*max(1.,r*t)),z,pixel);sum+=w;}}
 return 1.-min(.46,occ/sum*1.05)*smoothstep(.42,.95,z)*(1.-smoothstep(24.,58.,z));
}
void Main(){
 float2 uv=clamp((q*.5+.5)*uK.xy,uK.zw,uK.xy-uK.zw);
 float3 c=tF.Sample(samplertF,uv).rgb;
 if(uLens.z>0.5){
  float2 dx=float2(uK.z*2.,0.),dy=float2(0.,uK.w*2.);
  float3 n=tF.Sample(samplertF,min(uv+dy,uK.xy-uK.zw)).rgb,s=tF.Sample(samplertF,uv-dy).rgb;
  float3 e=tF.Sample(samplertF,min(uv+dx,uK.xy-uK.zw)).rgb,w=tF.Sample(samplertF,uv-dx).rgb;
  float3 span=max(max(n,s),max(w,e))-min(min(n,s),min(w,e));
  float k=1.-smoothstep(.12,.49,max(span.r,max(span.g,span.b)));
  c+=clamp(c-.25*(n+s+e+w),((float3)(-.064)),((float3)(.064)))*k*lerp(.52,.26,uK.x);
 }
 if(uLens.z>=1.5)c*=contact(uv);
 if(uLens.w>0.){
  float3 bloom=tHalo.Sample(samplertHalo,q*.5+.5).rgb;
  c+=(1.-c)*bloom*uLens.w;
 }
 
 if(uSolar.z>0.&&uLens.z>1.5){
  float2 ray=uSolar.xy-(q*.5+.5);
  float radius=dot(ray,ray);
  if(radius<.32){
   float openLight=0.;
   for(int i=0;i<8;i++){
    float2 u=uv+ray*uK.xy*(float(i)+.5)*.076;
    float z=DepthAt(clamp(u,uK.zw,uK.xy-uK.zw));
#ifdef TURNED
    z=1.-z;
#endif
    openLight+=smoothstep(.999933,1.,z);
   }
   float3 hue=lerp(float3(1.,.94,.73),float3(1.,.49,.17),uSolar.w);
   c+=(1.-c)*hue*uSolar.z*openLight*pow(1.-radius/.32,3.)*.034;
  }
 }
 
 c+=c*(1.-c)*(c-.45)*.255;
 c*=1.-.058*smoothstep(.42,2.,dot(q,q));
 o=float4(clamp(c,0.,1.),1.);
}
