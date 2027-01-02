// Dents of the own cars. _BfDent: place in the car, reach; _BfDentD: how far the sheet is pushed in, how badly it is scratched.
#ifndef BF_DENTS
#define BF_DENTS
float4 _BfDent[10],_BfDentD[10];float _BfDentN;
float3 Dent(float3 p){[loop]for(int i=0;i<(int)(_BfDentN+.5);i++){float3 d=(p-_BfDent[i].xyz)*float3(1.,.8,1.);float r=_BfDent[i].w,k=saturate(1.-dot(d,d)/(r*r));if(k>0.)p+=_BfDentD[i].xyz*(k*k*(.72+.28*sin(p.x*37.+p.y*61.+p.z*29.)));}return p;}
float Scratch(float3 l){float s=0.;[loop]for(int i=0;i<(int)(_BfDentN+.5);i++){float3 d=l-_BfDent[i].xyz;float r=_BfDent[i].w*1.1,k=saturate(1.-dot(d,d)/(r*r));if(k<=0.)continue;float2 c=floor(float2(l.y*230.+sin(l.z*3.+l.x*2.)*2.,(l.z+l.x)*5.));float n=frac(sin(dot(c,float2(12.9898,78.233)))*43758.547);s=max(s,smoothstep(.93-.45*k,1.,n)*saturate(k*1.6)*_BfDentD[i].w);}return s;}
#endif
