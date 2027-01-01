// Generated from the shaders of the browser edition by tools/unity/shaders. Change them there and run mkunity.py again.
#include "Basdorf.hlsl"
Texture2D tQ;SamplerState samplertQ;
float uF_f;
#define uF ((int)(uF_f+.5))
float3 uS;
static float2 q;
static float4 o;
float3 dir(){float3 v=uF==0?float3(1.,-q.y,-q.x):uF==1?float3(-1.,-q.y,q.x):uF==2?float3(q.x,1.,q.y):uF==3?float3(q.x,-1.,-q.y):uF==4?float3(q.x,-q.y,1.):float3(-q.x,-q.y,-1.);return normalize(v);}
float N(float2 p){float2 i=floor(p),f=frac(p);f=f*f*(3.-2.*f);return tQ.Sample(samplertQ,(i+f+.5)/256.).r;}
float fb(float2 p){float a=.5,s=0.;for(int i=0;i<6;i++){s+=a*N(p);p=mul(p,float2x2(1.6,1.2,-1.2,1.6))+17.3;a*=.5;}return s;}
float den(float2 p){float w=fb(p*.55+3.);float d=fb(p*1.35+w*1.7);return smoothstep(.509,.738,d*.72+w*.38);}
void Main(){float3 d=dir();float y=max(d.y,0.),s=max(dot(d,uS),0.);float3 c=lerp(float3(.67,.80,.96),float3(.043,.166,.47),pow(y,.396));c+=float3(1.,.86,.62)*(.20*pow(s,6.)+.35*pow(s,60.));
 if(d.y>.015){float2 p=d.xz/(d.y+.13)*1.25;float a=den(p);float2 l=uS.xz/(uS.y+.13)*.16;float t=den(p+l)*.6+den(p+l*2.4)*.4;float lit_=exp(-t*2.1);float3 cl=lerp(float3(.52,.58,.68),float3(1.45,1.38,1.26),lit_)*(1.+.8*pow(s,8.)*(1.-a));float k=a*smoothstep(.02,.16,d.y);c=lerp(c,cl,k*.94);
  float ci=smoothstep(.50,.85,fb(p*float2(.6,2.6)*.8+40.));c=lerp(c,float3(1.05,1.06,1.08),ci*.25*(1.-a)*smoothstep(.1,.4,d.y));}
 
 if(uS.y>.18&&uS.y<.21){
  float h=exp(-3.9*y),toward=pow(s,5.),veil=smoothstep(.46,1.12,c.r);
  float3 clear=lerp(float3(.062,.121,.345),float3(1.21,.423,.138),h);
  clear+=float3(.79,.343,.092)*toward*(.45+h);
  float3 cloud=lerp(float3(.29,.214,.345),float3(1.42,.543,.221),clamp(.64*toward+.8*h,0.,1.));
  c=lerp(clear,cloud,veil)*(.88+.24*c.b);
 }
 float an=atan2(d.x,d.z);float tl=.008+.018*N(float2(an*22.+90.,3.))+.016*N(float2(an*90.+90.,9.));if(d.y<tl){float k=(1.-smoothstep(tl-.012,tl,d.y));float3 g=lerp(float3(.05,.075,.03),float3(.16,.17,.15),(1.-smoothstep(-.25,-.02,d.y)));c=lerp(c,g,k);}
 o=float4(c,1.);}
