// Generated from the shaders of the browser edition by tools/unity/shaders. Change them there and run mkunity.py again.
#include "Basdorf.hlsl"
Texture2D tF;SamplerState samplertF;
float4 uK;
float uPass_f;
#define uPass ((int)(uPass_f+.5))
static float2 q;
static float4 o;
float3 tap(float2 p){return tF.Sample(samplertF,clamp(p,uK.zw,uK.xy-uK.zw)).rgb;}
float3 selectBright(float2 p){
 float3 c=tap(p);
 return c*c*smoothstep(.52,.96,max(c.r,max(c.g,c.b)))*1.8;
}
void Main(){
 float2 uv=(q*.5+.5)*uK.xy;
 float2 r=uK.zw*2.;
 if(uPass==0){
  o=float4((selectBright(uv+r)+selectBright(uv-r)+selectBright(uv+float2(r.x,-r.y))+selectBright(uv-float2(r.x,-r.y)))*.25,1.);
 }else{
  float2 stepUV=(uPass==1?float2(r.x,0.):float2(0.,r.y));
  
  float3 c=tap(uv)*.205;
  c+=.174*(tap(uv+stepUV*1.36)+tap(uv-stepUV*1.36));
  c+=.109*(tap(uv+stepUV*3.35)+tap(uv-stepUV*3.35));
  c+=.074*(tap(uv+stepUV*5.36)+tap(uv-stepUV*5.36));
  c+=.0405*(tap(uv+stepUV*8.15)+tap(uv-stepUV*8.15));
  o=float4(c,1.);
 }
}
