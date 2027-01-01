// What leaves, twigs and bark are made of. Used by the trees themselves (Leaf.shader) and by the pictures of trees for the distance (Plates.shader).
#ifndef BASDORF_PLANT
#define BASDORF_PLANT
#include "Basdorf.hlsl"
Texture2DArray tLeafA,tLeafB,tBarkA,tBarkB;SamplerState samplertLeafA,samplertBarkA;
#define BARK(m) ((m)>=32.)
struct Plant{float3 alb,n;float a,ao,thin,ro;};
/// m: picture; w, n: place and normal; u: place in the picture; c: openness, way along the twig, leaf, chance; h: height above the foot of the tree; bias: sharper pictures
Plant Grown(float m,float3 w,float3 n,float2 u,float4 c,float h,float bias){
 Plant o;float3 dx=ddx(w),dy=ddy(w);float2 ux=ddx(u),uy=ddy(u);float3 A=cross(dy,n),B=cross(n,dx),T=A*ux.x+B*uy.x,K=A*ux.y+B*uy.y;float i=rsqrt(max(max(dot(T,T),dot(K,K)),1e-16));T*=i;K*=i;
 if(BARK(m)){
  float3 q=float3(u*32.,m-32.);float4 a=tBarkA.SampleBias(samplertBarkA,q,bias),b=tBarkB.SampleBias(samplertBarkA,q,bias);int k=(int)(m-31.5);o.alb=a.rgb;
  if(k==5)o.alb*=lerp(float3(.92,.95,.96),float3(1.75,1.12,.74),smoothstep(3.5,9.,h+(a.a-.5)*2.5));                     // the upper trunk of a Scots pine is orange
  if(k==4)o.alb=lerp(float3(.060,.052,.045)*(.5+a.a),o.alb,smoothstep(.1,1.3,h+(a.a-.5)*1.4));                          // the foot of a birch is black and rough
  o.n=normalize(n+(T*(b.x*2.-1.)+K*(b.y*2.-1.))*1.15);o.a=1.;o.ao=c.r*lerp(.45,1.,b.a);o.thin=0.;o.ro=b.b;
 }else{
  float3 q=float3(u.x,1.-u.y,m);float4 a=tLeafA.SampleBias(samplertLeafA,q,bias),b=tLeafB.SampleBias(samplertLeafA,q,bias);o.alb=a.rgb*(m<7.5?1.32:m<12.5?1.1:.92)*lerp(float3(.80,.84,.86),float3(1.20,1.16,1.06),c.a);o.a=a.a;
  o.n=normalize(n+(T*(b.x*2.-1.)+K*(b.y*2.-1.))*.62);o.ao=c.r*lerp(.55,1.,b.a);o.thin=b.b;o.ro=.50;
 }
 return o;
}
#endif
