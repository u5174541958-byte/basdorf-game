// From light to picture: mean of many slightly shifted pictures (smooth edges), glow, brightness that adapts like an eye, colours of a film.
Shader "Basdorf/Lens"{
 SubShader{
  Cull Off
  ZWrite Off
  ZTest Always
  HLSLINCLUDE
   #pragma target 5.0
   #include "Basdorf.hlsl"
   Texture2D<float> _BfDepth;Texture2D tIn,tOld,tGlow,tEye,tMove;float4 _BfK,_BfLens;
   struct V2F{float4 pos:SV_Position;};
   V2F Vert(uint id:SV_VertexID){V2F o;o.pos=float4(id==1?3.:-1.,id==2?3.:-1.,.5,1.);return o;}
   float Luma(float3 c){return dot(c,float3(.2126,.7152,.0722));}
   float3 ToY(float3 c){return float3(dot(c,float3(.25,.5,.25)),dot(c,float3(.5,0.,-.5)),dot(c,float3(-.25,.5,-.25)));}
   float3 FromY(float3 c){return float3(c.x+c.y-c.z,c.x+c.z,c.x-c.y-c.z);}
  ENDHLSL
  Pass{ // 0: mean over time
   HLSLPROGRAM
   #pragma vertex Vert
   #pragma fragment Frag
   float3 Soft(float3 c){return c/(1.+max(c.r,max(c.g,c.b)));}
   float3 Hard(float3 c){return c/max(1.-max(c.r,max(c.g,c.b)),1e-4);}
   float3 Cubic(float2 uv){ // sharp reading of the last picture
    float2 s=uv*_BfSize.xy,c=floor(s-.5)+.5,f=s-c,f2=f*f,f3=f2*f;float2 w0=-.5*f3+f2-.5*f,w1=1.5*f3-2.5*f2+1.,w2=-1.5*f3+2.*f2+.5*f,w3=.5*f3-.5*f2,w12=w1+w2;float2 a=(c-1.)*_BfSize.zw,b=(c+w2/w12)*_BfSize.zw,d=(c+2.)*_BfSize.zw;
    float3 r=Soft(tOld.SampleLevel(sampler_LinearClamp,float2(b.x,a.y),0).rgb)*w12.x*w0.y+Soft(tOld.SampleLevel(sampler_LinearClamp,float2(a.x,b.y),0).rgb)*w0.x*w12.y+Soft(tOld.SampleLevel(sampler_LinearClamp,b,0).rgb)*w12.x*w12.y+Soft(tOld.SampleLevel(sampler_LinearClamp,float2(d.x,b.y),0).rgb)*w3.x*w12.y+Soft(tOld.SampleLevel(sampler_LinearClamp,float2(b.x,d.y),0).rgb)*w12.x*w3.y;
    float W=w12.x*w0.y+w0.x*w12.y+w12.x*w12.y+w3.x*w12.y+w12.x*w3.y;return max(r/W,0.);
   }
   float4 Frag(V2F i):SV_Target{
    int2 p=int2(i.pos.xy),M=int2(_BfSize.xy)-1;float3 c=Soft(max(tIn.Load(int3(p,0)).rgb,0.)),y=ToY(c);if(_BfK.x<.5)return float4(Hard(c),1.);
    float3 m=0.,m2=0.;float best=-1.;int2 bp=p;[loop]for(int a=-1;a<=1;a++)[loop]for(int b=-1;b<=1;b++){int2 q=clamp(p+int2(a,b),0,M);float3 t=ToY(Soft(max(tIn.Load(int3(q,0)).rgb,0.)));m+=t;m2+=t*t;float d=_BfDepth.Load(int3(q,0));if(d>best){best=d;bp=q;}}
    m/=9.;float3 dev=sqrt(max(m2/9.-m*m,0.));float2 uv=i.pos.xy*_BfSize.zw;float2 bu=(bp+.5)*_BfSize.zw,mv;float4 g=tMove.Load(int3(bp,0));
    if(g.x>-90.)mv=g.xy;else{float2 q=bu*2.-1.;float3 r=_BfRayF.xyz+_BfRayR.xyz*q.x+_BfRayU.xyz*q.y;float3 w=best<=0.?r*1.e5:cam.xyz+r*(_BfZ.y/(best+_BfZ.x));float4 o=mul(_BfVPOld,float4(w,best<=0.?0.:1.)),n=mul(_BfVP0,float4(w,best<=0.?0.:1.));float2 x=o.xy/o.w-n.xy/n.w;
    #if UNITY_UV_STARTS_AT_TOP
     x.y=-x.y;
    #endif
     mv=x*.5;}
    float2 o=uv+mv;if(any(o<0.)||any(o>1.))return float4(Hard(c),1.);float3 h=ToY(Cubic(o));float speed=length(mv*_BfSize.xy);
    float k=lerp(1.35,.95,saturate(speed*.25));float3 e=dev*k+1e-4,v=h-m;float3 u=abs(v/e);float t=max(u.x,max(u.y,u.z));if(t>1.)h=m+v/t;
    float w=lerp(.055,.14,saturate(speed*.06));w=max(w,_BfK.y);return float4(Hard(max(FromY(lerp(h,y,w)),0.)),1.);
   }
   ENDHLSL
  }
  Pass{ // 1: smaller, for the glow
   HLSLPROGRAM
   #pragma vertex Vert
   #pragma fragment Frag
   float4 Frag(V2F i):SV_Target{
    float2 u=i.pos.xy*_BfK.xy,t=_BfK.zw;float3 s=0.;float W=0.;const float2 o[13]={float2(-2,-2),float2(0,-2),float2(2,-2),float2(-1,-1),float2(1,-1),float2(-2,0),float2(0,0),float2(2,0),float2(-1,1),float2(1,1),float2(-2,2),float2(0,2),float2(2,2)};const float k[13]={.03125,.0625,.03125,.125,.125,.0625,.125,.0625,.125,.125,.03125,.0625,.03125};
    [unroll]for(int a=0;a<13;a++){float3 c=max(tIn.SampleLevel(sampler_LinearClamp,u+o[a]*t,0).rgb,0.);float w=k[a];if(_BfLens.x>.5)w/=1.+Luma(c)*_BfLens.y;s+=c*w;W+=w;}return float4(s/W,1.);
   }
   ENDHLSL
  }
  Pass{ // 2: back up, added to the next larger one
   Blend One One
   HLSLPROGRAM
   #pragma vertex Vert
   #pragma fragment Frag
   float4 Frag(V2F i):SV_Target{float2 u=i.pos.xy*_BfK.xy,t=_BfK.zw;float3 s=0.;[unroll]for(int a=-1;a<=1;a++)[unroll]for(int b=-1;b<=1;b++)s+=tIn.SampleLevel(sampler_LinearClamp,u+float2(a,b)*t,0).rgb*(2-abs(a))*(2-abs(b));return float4(s/16.*_BfLens.x,1.);}
   ENDHLSL
  }
  Pass{ // 3: brightness, adapts over time
   HLSLPROGRAM
   #pragma vertex Vert
   #pragma fragment Frag
   float4 Frag(V2F i):SV_Target{
    float s=0.,W=0.;[loop]for(int x=0;x<16;x++)[loop]for(int y=0;y<9;y++){float2 u=(float2(x,y)+.5)/float2(16.,9.);float l=Luma(tIn.SampleLevel(sampler_TrilinearClamp,u,5).rgb);float2 c=u-float2(.5,.42);float w=exp(-dot(c,c)*3.);s+=log2(max(l,1e-4))*w;W+=w;}
    float mean=exp2(s/W),want=clamp(_BfK.x/max(mean,1e-4),_BfK.y,_BfK.z);float old=tOld.Load(int3(0,0,0)).r;if(_BfK.w>=1.||!(old>0.))return want;return lerp(old,want,_BfK.w);
   }
   ENDHLSL
  }
  Pass{ // 4: the picture
   HLSLPROGRAM
   #pragma vertex VertB
   #pragma fragment Frag
   struct V2B{float4 pos:SV_Position;float2 uv:TEXCOORD0;};
   V2B VertB(float4 p:POSITION,float2 u:TEXCOORD0){V2B o;o.pos=mul(unity_MatrixVP,mul(unity_ObjectToWorld,float4(p.xyz,1.)));o.uv=u;return o;}
   float4 _BfGrade,_BfTint;                          // saturation, contrast in the dark, darkest tone of the straight part, share of the glow
   /// film curve after Hajime Uchimura: soft in the dark, straight in the middle, rounded in the light
   float3 Film(float3 x){
    float l=Luma(x);x=max(l+(x-l)*_BfGrade.x,0.);float m=_BfGrade.z,c=_BfGrade.y;const float L=.35;float l0=(1.-m)*L,S0=m+l0,C2=1./(1.-S0);
    float3 w0=1.-smoothstep(0.,m,x),w2=step(S0,x),w1=1.-w0-w2;return saturate(m*pow(max(x,0.)/m,c)*w0+x*w1+(1.-(1.-S0)*exp(-C2*(x-S0)))*w2);
   }
   float3 Shown(float3 c){return lerp(c*12.92,1.055*pow(max(c,1e-9),1./2.4)-.055,step(.0031308,c));}
   float3 Lin(float3 c){return lerp(c/12.92,pow(max((c+.055)/1.055,1e-5),2.4),step(.04045,c));}
   float _BfLinear;
   float4 Frag(V2B i):SV_Target{
    float2 uv=i.uv,t=_BfK.xy;float3 c=tIn.SampleLevel(sampler_LinearClamp,uv,0).rgb;
    if(_BfLens.z>0.){ // sharper where there is no strong edge
     float3 a=tIn.SampleLevel(sampler_LinearClamp,uv+float2(0.,t.y),0).rgb,b=tIn.SampleLevel(sampler_LinearClamp,uv-float2(0.,t.y),0).rgb,d=tIn.SampleLevel(sampler_LinearClamp,uv+float2(t.x,0.),0).rgb,e=tIn.SampleLevel(sampler_LinearClamp,uv-float2(t.x,0.),0).rgb;
     float lc=Luma(c),la=Luma(a),lb=Luma(b),ld=Luma(d),le=Luma(e),lo=min(lc,min(min(la,lb),min(ld,le))),hi=max(lc,max(max(la,lb),max(ld,le)));float amp=sqrt(saturate(min(lo,max(hi*1.6,.02)-hi*.6)/max(hi,1e-4)));float w=-amp*_BfLens.z*.2;c=max((c+(a+b+d+e)*w)/(1.+4.*w),0.);}
    float ex=tEye.Load(int3(0,0,0)).r;c=lerp(c,tGlow.SampleLevel(sampler_LinearClamp,uv,0).rgb,_BfGrade.w);c*=ex*_BfTint.rgb;
    float2 q=uv-.5;c*=1.-dot(q,q)*_BfLens.w;c=Shown(Film(c));
    float n=Dither(i.pos.xy);c+=(n-.5)/255.;return float4(_BfLinear>.5?Lin(saturate(c)):saturate(c),1.);
   }
   ENDHLSL
  }
  Pass{ // 5: one layer as a picture, for the check
   HLSLPROGRAM
   #pragma vertex Vert
   #pragma fragment Frag
   float4 Frag(V2F i):SV_Target{uint w,h;tIn.GetDimensions(w,h);float2 s;s=i.pos.xy;float4 c=tIn.Load(int3(min(int2(s),int2(w,h)-1),0));if(_BfK.x>2.5)c=frac(c.rrrr*4.);else if(_BfK.x>1.5)c=c.aaaa;else if(_BfK.x>.5)c=c/(.18+c)*.82;return float4(c.rgb,1.);}
   ENDHLSL
  }
 }
}
