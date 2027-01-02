// A car with its own pictures: paint, leather, rubber, lamps with working optics, instruments, glass. Written for Coach.cs.
Shader "Basdorf/Coach"{
 SubShader{
  Cull Off
  HLSLINCLUDE
   #pragma target 5.0
   #include "Basdorf.hlsl"
   Texture2D tA,tB,tConsole,tCluster;SamplerState sampler_tA;Texture2D<float> tEye;float4x4 _BfNow,_BfWas;float4 _BfOn,_BfOn2,_BfOn3,_BfCabin;float tA_Dial;   // low, high, day, parking; left, right, brake, reverse; somebody inside, power, cabin
   #include "Dents.hlsl"
   struct In{float3 p:POSITION;float4 n:NORMAL;float4 t:TANGENT;float4 c:COLOR;float2 u:TEXCOORD0;};
   struct V2F{float4 pos:SV_Position;float3 w:TEXCOORD0;float3 n:TEXCOORD1;float4 t:TEXCOORD2;float2 u:TEXCOORD3;nointerpolation float3 c:TEXCOORD4;};
   V2F Vert(In v){V2F o;v.p=Dent(v.p);o.w=mul(_BfNow,float4(v.p,1.)).xyz;o.n=mul((float3x3)_BfNow,v.n.xyz);o.t=float4(mul((float3x3)_BfNow,v.t.xyz),v.t.w);o.u=v.u;o.c=floor(v.c.xyz*255.+.5);o.pos=mul(VP,float4(o.w,1.));return o;}
   float3 Screen(float3 l){l=saturate(l);return l/(1.06-.9*l)*.9/clamp(tEye.Load(int3(0,0,0)).r,.1,8.);}
   #include "Mirror.hlsl"
   float4 _BfPaint;   // other colour of the body, w: how much of it
   float Luma(float3 c){return dot(c,float3(.2126,.7152,.0722));}
   /// light of a lamp as it is seen from the camera: a lens is bright only inside of its beam
   float3 Shines(int id,bool right,float3 w,float3 n,float3 alb){
    float3 V=normalize(cam.xyz-w),F=_BfNow._m02_m12_m22,U=_BfNow._m01_m11_m21;float f=dot(V,F),u=dot(V,U),blink=right?_BfOn2.y:_BfOn2.x;float3 amber=float3(1.,.36,.02),white=float3(.90,.96,1.),red=float3(1.,.018,.008);float shape=.25+.75*saturate(Luma(alb)*1.6);
    if(id==1)return _BfOn.x*white*(.8+9.*smoothstep(.80,.985,f)*(.10+.90*smoothstep(.035,-.02,u)));
    if(id==2)return white*(_BfOn.y*(1.+22.*smoothstep(.90,.995,f))+_BfOn.x*.12);
    if(id==3)return white*max(_BfOn.z,_BfOn.w*.35)*(.9+3.5*smoothstep(-.1,.9,f));
    if(id==4)return blink>.5?amber*shape*6.:white*shape*(_BfOn.z*1.9+_BfOn.w*.8);
    if(id==5)return amber*blink*3.5*shape;
    if(id==6){float r=saturate(alb.r*1.3-(alb.g+alb.b)*.7);return red*r*(_BfOn.w*.9+_BfOn2.z*4.2);}
    if(id==7)return amber*blink*6.*shape;if(id==8)return white*_BfOn2.w*3.*shape;if(id==9)return red*_BfOn2.z*5.;if(id==10)return float3(1.,.95,.85)*_BfOn.w*1.2;
    return 0.;
   }
   bool Box(float2 u,float a,float b,float c,float d){return u.x>a&&u.y>b&&u.x<c&&u.y<d;}
  ENDHLSL
  Pass{ // 0: into the buffer of surfaces
   ZWrite On
   ZTest LEqual
   HLSLPROGRAM
   #pragma vertex Vert
   #pragma fragment Frag
   #include "Light.hlsl"
   Surface Frag(V2F i,bool face:SV_IsFrontFace){
    gl_FragCoord=i.pos;float4 a=tA.Sample(sampler_tA,i.u),b=tB.Sample(sampler_tA,i.u);int cl=(int)i.c.z,id=(int)i.c.x;if(cl==4&&a.a<.35)discard;
    float3 N=normalize(i.n),T=normalize(i.t.xyz),B=cross(N,T)*i.t.w;float2 q=b.xy*2.-1.;float3 n=normalize(T*q.x+B*q.y+N*sqrt(saturate(1.-dot(q,q))));if(dot(N,cam.xyz-i.w)<0.)n=-n;
    float ao=cl==4?1.:a.a,ro=max(b.z,.05),me=b.w,f0=.04;float3 alb=a.rgb,em=0.;
    if(cl==1){me=0.;ro=.06;f0=.045;ao=lerp(1.,ao,.6);alb=lerp(alb*.86,_BfPaint.rgb*lerp(.75,1.,saturate(Luma(alb)*1.3)),_BfPaint.w);}
    if(cl==2){em=Shines(id,i.c.y>127.,i.w,n,alb);me*=.9;if(id==1||id==2){ro=.04;me=0.;alb=.03;f0=.06;}}
    if(cl==3){
     float on=_BfOn3.y;float2 u=i.u;em=Screen(alb*alb*1.5)*on;me=0.;ro=.5;
     if(tA_Dial>.5&&Box(u,.10,.30,.27,.53)){float m=saturate(Luma(alb)*26.-.12);
      if(Box(u,.1264,.3240,.1590,.3580))em=Screen(float3(.03,.75,.16)*m*_BfOn2.x);else if(Box(u,.2180,.3240,.2500,.3580))em=Screen(float3(.03,.75,.16)*m*_BfOn2.y);
      else if(Box(u,.1710,.3200,.2070,.3480))em=Screen((_BfOn.y>.5?float3(.06,.22,1.):float3(.03,.6,.12))*m*max(_BfOn.x,_BfOn.y)*on);
      else if(Box(u,.1735,.4735,.2065,.5160)){em=Screen(tCluster.Sample(sampler_LinearClamp,float2(.5+(u.x-.1735)/.033*.125,(u.y-.4735)/.0425*.32)).rgb)*on;alb=.01;}}}
    if(cl==5){em=_BfOn3.x>.5?Screen(tConsole.Sample(sampler_LinearClamp,saturate(i.u)).rgb):0.;alb=.01;me=0.;ro=.16;f0=.016;}
    if(cl==6){em=Screen(tCluster.Sample(sampler_LinearClamp,float2(saturate(i.u.x)*.5,saturate(i.u.y))).rgb)*_BfOn3.y;alb=.008;me=0.;ro=.12;}
    float3 o=i.w-_BfNow._m03_m13_m23,l=float3(dot(o,_BfNow._m00_m10_m20),dot(o,_BfNow._m01_m11_m21),dot(o,_BfNow._m02_m12_m22));
    if(_BfOn3.w>.5&&cl!=1&&cl!=2&&abs(l.x)<.74&&l.y>.20&&l.y<1.215&&l.z>-1.25&&l.z<.80){float3 up=normalize(n+float3(0.,.5,0.));float3 c=max(alb,.012)*(1.-me*.6);em+=c*(Ambient(up)*.55+_BfOn3.x*.30/clamp(tEye.Load(int3(0,0,0)).r,.1,8.))*ao;
     float3 L=float3(0.,1.17,.16)-l;float d=length(L);float3 nl=float3(dot(n,_BfNow._m00_m10_m20),dot(n,_BfNow._m01_m11_m21),dot(n,_BfNow._m02_m12_m22));em+=c*_BfCabin.rgb*(.55*(.25+.75*saturate(dot(nl,L/d)))/(d*d+.25));}
    if(cl==10){alb=.88;me=1.;ro=.05;ao=1.;em=0.;}
    if(cl==1&&_BfDentN>.5){float k=Scratch(l);alb=lerp(alb,float3(.30,.30,.31),k);ro=lerp(ro,.55,k);}
    {float3 k;if((cl==10||cl==0&&abs(l.x)<.123&&l.y>1.083&&l.y<1.204&&l.z>.20&&l.z<.31&&dot(n,_BfNow._m02_m12_m22)<-.70&&me>.4)&&Mirror(i.w,cam.xyz,k)){em=Screen(k);alb=.01;me=0.;ro=.10;f0=.02;}}
    return Pack(em,alb,ao,n,ro,1.,me,f0,0.,KPLAIN,1.);
   }
   ENDHLSL
  }
  Pass{ // 1: glass, with all light at once
   ZWrite Off
   ZTest LEqual
   Blend One OneMinusSrcAlpha
   HLSLPROGRAM
   #pragma vertex Vert
   #pragma fragment Frag
   #include "Light.hlsl"
   float4 Frag(V2F i):SV_Target{
    gl_FragCoord=i.pos;int cl=(int)i.c.z;float3 N=normalize(i.n),s;float al=cl==7?.34:cl==8?.05:.03,inside=dot(N,cam.xyz-i.w)<0.?1.:0.;if(inside>.5)al*=.35;
    float3 c=Forward(i.w,N,(float3).012,.03,.045,0.,1.,0.,inside>.5?.25:1.,s),r=c*al+s;float2 uv=i.pos.xy*_BfSize.zw;float3 k=Through(0.,i.w,uv),t=Through(1.,i.w,uv)-k;al=saturate(max(al,Luma1(s)*.35));return float4(r*t+k*al,al);
   }
   ENDHLSL
  }
  Pass{ // 2: shadow
   ZWrite On
   ZTest LEqual
   ColorMask 0
   Offset 1,1.5
   HLSLPROGRAM
   #pragma vertex VertS
   #pragma fragment Frag
   float4 VertS(In v):SV_Position{return mul(_BfL,mul(_BfNow,float4(v.p,1.)));}
   void Frag(){}
   ENDHLSL
  }
  Pass{ // 3: how far it has gone since the last picture
   ZWrite Off
   ZTest LEqual
   Offset -1,-1
   HLSLPROGRAM
   #pragma vertex VertM
   #pragma fragment Frag
   struct M2F{float4 pos:SV_Position;float3 a:TEXCOORD0;float3 b:TEXCOORD1;};
   M2F VertM(In v){M2F o;float4 w=float4(mul(_BfNow,float4(v.p,1.)).xyz,1.),p=float4(mul(_BfWas,float4(v.p,1.)).xyz,1.);o.pos=mul(VP,w);o.a=mul(_BfVP0,w).xyw;o.b=mul(_BfVPOld,p).xyw;return o;}
   float4 Frag(M2F i):SV_Target{float2 x=i.b.xy/max(i.b.z,1e-3)-i.a.xy/max(i.a.z,1e-3);
   #if UNITY_UV_STARTS_AT_TOP
    x.y=-x.y;
   #endif
    return float4(x*.5,0.,0.);}
   ENDHLSL
  }
 }
}
