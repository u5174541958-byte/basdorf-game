// Generated from the shaders of the browser edition by tools/unity/shaders. Change them there and run mkunity.py again.
#include "Basdorf.hlsl"
TextureCube tE;SamplerState samplertE;
Texture2D tQ;SamplerState samplertQ;
static float3 vD;
static float4 o;
float cloudLayer(float2 p){
 float2 f=frac(p);return tQ.SampleLevel(samplertQ,(floor(p)+f*f*(3.-2.*f)+.5)/256.,0.).g;
}
float3 lastLight(float3 d){
 float y=clamp(d.y,0.,1.);
 float2 p=d.xz*float2(1.86,2.25)/(y+.17);
 float2x2 turn=float2x2(1.54,1.33,-1.33,1.54);
 float a=cloudLayer(p);p=mul(p,turn)+9.3;
 float b=cloudLayer(p+a*.74);p=mul(p,turn)-5.8;
 float c=cloudLayer(p+b*.64),e=cloudLayer(mul(p,turn)+12.);
 float layer=smoothstep(.22,.80,.49*a+.275*b+.158*c+.077*e);
 float horizon=exp(-y*5.2);
 float3 openSky=lerp(float3(.107,.161,.267),float3(.242,.303,.404),horizon);
 float3 lowCloud=lerp(float3(.062,.084,.137),float3(.135,.171,.249),horizon);
 float3 sky=lerp(openSky,lowCloud,layer);
 float afterglow=pow(max(0.,dot(d.xz,float2(-.82,-.572))),3.)*horizon;
 return sky+float3(.086,.054,.032)*afterglow*(1.-.56*layer);
}
void Main(){float3 d=normalize(vD);float3 c=tE.SampleLevel(samplertE,float3(d.x,max(d.y,.002),d.z),0.).rgb;float s=max(dot(d,sun.xyz),0.);float night=1.-smoothstep(.09,1.35,sunC.g);
 if(sunC.w>.5){c=lastLight(d);}else{
 c+=float3(1.,.92,.78)*(smoothstep(.99985,.99995,s)*30.)*(1.-night);float h=exp(-max(d.y,0.)*16.);float3 f=lerp(float3(.60,.70,.80),float3(.98,.90,.76),.32*s*s*s);c=lerp(c,f,h*.92);
 float day=smoothstep(.07,1.9,sunC.g),dusk=smoothstep(.16,1.20,sunC.g)*(1.-smoothstep(1.38,2.4,sunC.g));
 c*=lerp(float3(.044,.066,.126),((float3)(1.)),day);
 if(night>.0){
  float moon=1.-smoothstep(.007,.009,length(d-sun.xyz));
  c+=night*float3(.75,.85,1.)*(moon*3.7+.17*pow(s,350.)+.053*pow(s,22.));
  c+=night*float3(.051,.026,.014)*exp(-abs(d.y)*10.);
  c+=night*float3(.115,.060,.028)*pow(clamp(.18-d.z*.82,0.,1.),1.6)*exp(-max(d.y,0.)*4.2);
  
  float2 st=d.xz/(1.+max(d.y,0.))*390.;
  float2 id=floor(st);
  float3 noise=frac(id.xyx*float3(.1031,.1030,.0973));
  noise+=dot(noise,noise.yzx+33.33);
  float seed=frac((noise.x+noise.y)*noise.z);
  float2 dist=(frac(st)-.24-.5*frac(id*float2(.7331,.7214)))/max(fwidth(st),((float2)(.08)));
  c+=float3(.235,.29,.39)*smoothstep(.994,1.,seed)*exp(-dot(dist,dist)*2.8)*smoothstep(.06,.32,d.y)*night;
 }
 c+=float3(1.03,.29,.048)*dusk*(.19+.81*s*s)*exp(-abs(d.y)*4.3);
 c+=float3(1.,.59,.213)*dusk*(.84*pow(s,46.)+2.75*pow(s,530.));
 c*=lerp(((float3)(1.)),float3(.78,.925,1.075),smoothstep(.025,.56,d.y)*day);
 }
 c*=par.w;c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);float l=dot(c,float3(.3,.59,.11));c=max(((float3)(0.)),lerp(((float3)(l)),c,sunC.w>.5||night>.3||sunC.r>3.5?.87:1.14));float3 g=pow(clamp(c,0.,1.),((float3)(.4545)));if(sunC.g>1.9&&sunC.r<3.5)g=lerp(g,g*g*(3.-2.*g),.30);o=float4(g,1.);}
