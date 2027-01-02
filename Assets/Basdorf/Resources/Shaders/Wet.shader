// The windows of the own cars in the rain: drops that bend the picture behind them, drops that run, wipers, breath on the inside that the blower takes away. Drawn over the glass, place on it in metres.
Shader "Basdorf/Wet"{
 SubShader{
  Tags{"Queue"="Transparent"}
  Pass{
   Cull Off
   ZWrite Off
   ZTest LEqual
   Offset -1,-1
   Blend One OneMinusSrcAlpha
   HLSLPROGRAM
   #pragma target 5.0
   #pragma vertex Vert
   #pragma fragment Frag
   #include "Light.hlsl"
   Texture2D tBack,tSoft;float4x4 _BfCar;float4 _BfWetA,_BfWetB,_BfWetC,_BfWetD;   // A: water, seconds, speed m/s, breath in front; B: lowest glass, lower edge in front, stretch in front, breath elsewhere; C: seconds in this stroke, half a stroke, stroke and pause, wipers run; D: pivots x x, shortest and longest reach
   struct In{float3 p:POSITION;float4 n:NORMAL;};
   struct V2F{float4 pos:SV_Position;float3 w:TEXCOORD0;float3 l:TEXCOORD1;float3 n:TEXCOORD2;};
   V2F Vert(In v){V2F o;o.w=mul(_BfCar,float4(v.p,1.)).xyz;o.l=v.p;o.n=v.n.xyz;o.pos=mul(VP,float4(o.w,1.));return o;}
   float3 H3(float2 p){uint2 q=uint2(int2(p)+32768);uint n=q.x*1664525u+q.y*22695477u+1013904223u;uint3 s=uint3(n,n*747796405u+1u,n*2891336453u+7u);s^=s>>16;s*=0x45d9f3bu;s^=s>>15;s*=0x2c1b3c6du;s^=s>>13;return (s&0xffffffu)/16777216.;}
   static const float A0=.05,A1=1.78;
   float Since(float2 d){float r=length(d),f=(atan2(d.y,d.x)-A0)/(A1-A0);if(r<_BfWetD.z||r>_BfWetD.w||f<0.||f>1.)return 99.;float h=_BfWetC.y,a=_BfWetC.x-f*h,b=_BfWetC.x-(2.*h-f*h);if(a<0.)a=99.;if(b<0.)b=99.;float m=min(a,b);return m<98.?m:_BfWetC.x+_BfWetC.z-(2.*h-f*h);}
   /// one net of drops; xy: where in the drop, z: strength
   float3 Still(float2 q,float cell,float seed,float age,float R){
    float2 g=q/cell,c=floor(g);float3 h=H3(c+seed*97.);float life=_BfWetA.y*(.035+.07*h.z)+h.x*19.,f=frac(life);float3 k=H3(c+seed*97.+floor(life)*13.);if(k.z>R*1.25)return 0.;
    float grow=saturate(f*9.)*saturate((1.-f)*7.)*saturate(age*(.5+1.6*k.y)-.05);float r=lerp(.13,.40,k.y*k.y)*grow;float2 d=(frac(g)-.5-(k.xy-.5)*.5)*float2(1.,.86);float e=length(d);return r<.03||e>r?0.:float3(d/r,smoothstep(1.,.80,e/r));
   }
   float4 Frag(V2F i):SV_Target{
    gl_FragCoord=i.pos;if(i.l.y<_BfWetB.x)discard;float3 n=normalize(cross(ddx(i.l),ddy(i.l)));bool side=abs(n.x)>.62,front=!side&&i.l.z>0.;float2 q=side?float2(i.l.z,i.l.y-.9):float2(i.l.x,(i.l.y-_BfWetB.y)*(front?_BfWetB.z:1.6));
    float2 uv=i.pos.xy*_BfSize.zw,gs=float2(ddx(q.x),ddy(q.x)),gt=float2(ddx(q.y),ddy(q.y));float px=max(length(gs),length(gt))+1e-6;float2 ds=gs/(length(gs)+1e-9),dt=gt/(length(gt)+1e-9);float R=_BfWetA.x,age=99.;
    float2 d1=q-float2(_BfWetD.x,-.03),d2=q-float2(_BfWetD.y,-.03);if(front&&_BfWetC.w>.5)age=min(Since(d1),Since(d2));
    // breath: from the upper edge down, the blower frees the lower part first
    float breath=front?_BfWetA.w:_BfWetB.w,wave=.05*sin(q.x*5.+1.)+.04*sin(q.x*13.);float e=1.42*(1.-breath),f=front?smoothstep(e-.34,e+.05,q.y/.62+wave):breath;f*=.80;
    float3 soft=tSoft.SampleLevel(sampler_LinearClamp,uv,4.).rgb*.55+tSoft.SampleLevel(sampler_LinearClamp,uv,5.5).rgb*.30,sky=Ambient(float3(0.,1.,0.));float3 c=(soft+sky*.045)*f;float a=f;
    if(R>.004){
     float3 b=0.;if(px<.006){b=Still(q,.0125,1.,age,R);float3 b2=Still(q+.37,.0235,2.,age-.35,R);if(b2.z>b.z)b=b2;}
     // drops that run: down when the car stands, up in the wind
     float v=_BfWetA.z,way=v>15.?-1.:1.;float cw=.046,col=floor(q.x/cw);float3 h=H3(float2(col,way*7.+3.));float run=_BfWetA.y*(.05+.13*h.y)*(1.+max(0.,v-15.)*.12)+h.x*9.,at=frac(run),n0=floor(run);float3 k=H3(float2(col,n0));
     if(k.x<R*.85){float top=.80,yy=way>0.?top*(1.-at):top*at-.02;float xx=(col+.5+(k.y-.5)*.5)*cw+.0035*sin(q.y*70.+k.z*9.);float2 d=float2(q.x-xx,(q.y-yy)*.72);float r=lerp(.0045,.0078,k.z),l=length(d);float back=(q.y-yy)*way;
      if(l<r&&age>.25)b=float3(d/r,smoothstep(1.,.8,l/r));else if(back>0.&&back<.16&&abs(d.x)<r*.62&&age>.25){float2 g=float2(d.x/(r*.8),frac(q.y/.011)-.5);float s=length(g*float2(1.,1.5)),z=.52*(1.-back/.16);b=s<z?float3(g/z,smoothstep(1.,.7,s/z)):b*smoothstep(0.,1.,back/.16);}}
     if(b.z>0.){float2 o=b.x*ds+b.y*dt;float far=min(.075,.016/px*.0016+.03);float3 p=tBack.SampleLevel(sampler_LinearClamp,uv-o*float2(far*_BfSize.y*_BfSize.z,far),0.).rgb;float l=length(b.xy);p*=lerp(1.06,.42,smoothstep(.45,1.,l))*(1.-.22*b.y);p+=sky*(.05+.55*smoothstep(.20,.0,length(b.xy-float2(-.25,.42))));float m=b.z*.93;c=lerp(c,p,m);a=lerp(a,1.,m);}
     // water that the blade leaves behind
     if(age<.5&&front){float s=frac(length(age<98.?(Since(d1)<Since(d2)?d1:d2):q)*61.);float m=smoothstep(.82,.97,s)*(1.-age*2.)*.22*R;c=lerp(c,soft*1.15+sky*.03,m);a=lerp(a,1.,m);}
    }
    if(front&&_BfWetC.w>.5&&_BfWetC.x<2.*_BfWetC.y){ // arms and blades
     float u=_BfWetC.x/_BfWetC.y;u=u>1.?2.-u:u;u=u*u*(3.-2.*u);float w=A0+(A1-A0)*(_BfWetC.x/_BfWetC.y>1.?2.-_BfWetC.x/_BfWetC.y:_BfWetC.x/_BfWetC.y);float2 t=float2(cos(w),sin(w));float m=0.;
     [unroll]for(int j=0;j<2;j++){float2 d=j==0?d1:d2;float l=dot(d,t),s=abs(dot(d,float2(-t.y,t.x)));m=max(m,step(_BfWetD.z,l)*step(l,_BfWetD.w)*smoothstep(.0068+px,.0068,s));m=max(m,step(0.,l)*step(l,(_BfWetD.z+_BfWetD.w)*.55)*smoothstep(.0058+px,.0058,abs(dot(d,float2(-t.y,t.x))+.011)));}
     float3 k=sky*.018;c=lerp(c,k,m);a=lerp(a,1.,m);
    }
    if(a<.003)discard;return float4(c,a);
   }
   ENDHLSL
  }
 }
}
