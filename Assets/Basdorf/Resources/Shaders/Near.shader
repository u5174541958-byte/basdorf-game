// What the picture itself knows about light: openness and light from wall to wall (after Therrien, Levesque and Gilet, 2023), mirror images on glass, paint and wet streets.
Shader "Basdorf/Near"{
 SubShader{
  Cull Off
  ZWrite Off
  ZTest Always
  HLSLINCLUDE
   #pragma target 5.0
   #include "Basdorf.hlsl"
   #define PI 3.14159265
   Texture2D<float> _BfDepth,tHalfZ;Texture2D<float4> _BfG1,_BfG2,_BfG3;Texture2D tOld,tOldHalf,tNew,tLast;float4 _BfNearSize,_BfStep,_BfReachN; // size of the half picture; direction of the smoothing; reach, strength of the light, 1 = last picture is usable
   struct V2F{float4 pos:SV_Position;};
   V2F Vert(uint id:SV_VertexID){V2F o;o.pos=float4(id==1?3.:-1.,id==2?3.:-1.,.5,1.);return o;}
   float Metres(float d){return d<=0.?2.e4:_BfZ.y/(d+_BfZ.x);}
   float3 Ray(float2 uv){float2 q=uv*2.-1.;return _BfRayF.xyz+_BfRayR.xyz*q.x+_BfRayU.xyz*q.y;}
   float3 Project(float4x4 m,float3 w){float4 c=mul(m,float4(w,1.));float2 u=c.xy/max(c.w,1e-4);
   #if UNITY_UV_STARTS_AT_TOP
    u.y=-u.y;
   #endif
    return float3(u*.5+.5,c.w);}
  ENDHLSL
  Pass{ // 0: distance, half size
   HLSLPROGRAM
   #pragma vertex Vert
   #pragma fragment Frag
   float Frag(V2F i):SV_Target{int2 p=int2(i.pos.xy)*2,m=int2(_BfSize.xy)-1;float a=Metres(_BfDepth.Load(int3(min(p,m),0))),b=Metres(_BfDepth.Load(int3(min(p+int2(1,0),m),0))),c=Metres(_BfDepth.Load(int3(min(p+int2(0,1),m),0))),d=Metres(_BfDepth.Load(int3(min(p+1,m),0)));return ((int)i.pos.x+(int)i.pos.y)&1?max(max(a,b),max(c,d)):min(min(a,b),min(c,d));}
   ENDHLSL
  }
  Pass{ // 1: openness and light
   HLSLPROGRAM
   #pragma vertex Vert
   #pragma fragment Frag
   uint Bits(float a,float b){int s=(int)round(saturate(min(a,b))*32.),n=(int)round((saturate(max(a,b))-saturate(min(a,b)))*32.);return n<=0?0u:(n>=32?0xffffffffu:((1u<<n)-1u))<<s;}
   float4 Frag(V2F i):SV_Target{
    int2 hp=int2(i.pos.xy);float z=tHalfZ.Load(int3(hp,0));if(z>900.)return float4(0.,0.,0.,1.);float2 uv=i.pos.xy*_BfNearSize.zw;int2 fp=min(int2(uv*_BfSize.xy),int2(_BfSize.xy)-1);
    float3 P=Ray(uv)*z,V=-normalize(P),N=Unoct(_BfG2.Load(int3(fp,0)).xy);P+=N*z*.0012+V*z*.001;float noise=Dither(i.pos.xy),n2=frac(noise*7.3+.37);
    float2 shift=0.;bool old=_BfReachN.z>.5;if(old){float3 q=Project(_BfVPOld,cam.xyz+P);shift=q.xy-uv;}
    float px=_BfReachN.x/z/length(_BfRayU.xyz)*.5;px=min(px,.32);float3 sum=0.;float open=0.;const int SL=2,ST=7;float asp=_BfSize.y*_BfSize.z;
    float3 rx=normalize(_BfRayR.xyz),ry=normalize(_BfRayU.xyz);if(px*_BfNearSize.y<1.3)return float4(0.,0.,0.,1.);
    [loop]for(int s=0;s<SL;s++){
     float a=(s+noise)*PI/SL;float2 w=float2(cos(a),sin(a));float3 dir=rx*w.x+ry*w.y,ortho=dir-dot(dir,V)*V,axis=normalize(cross(dir,V)),pn=N-axis*dot(N,axis);float pl=max(length(pn),1e-4);
     float n=sign(dot(ortho,pn))*acos(clamp(dot(pn,V)/pl,-1.,1.));uint occ=0u;
     [unroll]for(int side=0;side<2;side++){float sg=side?1.:-1.;
      [loop]for(int k=0;k<ST;k++){
       float t=(k+n2)/ST;t=t*t*.96+.004+1.2*_BfNearSize.w/px*(k==0?1.:0.);float2 u=uv+w*float2(asp,1.)*sg*t*px;if(any(u<0.)||any(u>1.))break;
       int2 q=int2(u*_BfNearSize.xy);float zs=tHalfZ.Load(int3(q,0));if(zs>5000.)continue;float3 D=Ray((q+.5)*_BfNearSize.zw)*zs-P;float len=length(D);if(len<1e-4)continue;float3 H=D/len;
       float thick=.28+zs*.012;float2 fb=float2(dot(H,V),dot(normalize(D-V*thick),V));fb=sg*acos(clamp(fb,-1.,1.));fb=(fb-n+PI*.5)/PI;uint b=Bits(fb.x,fb.y),fresh=b&~occ;occ|=b;
       if(old&&fresh!=0u&&_BfReachN.y>0.){float nl=dot(N,H);if(nl>0.){int2 fq=min(int2(u*_BfSize.xy),int2(_BfSize.xy)-1);float3 Ns=Unoct(_BfG2.Load(int3(fq,0)).xy);float back=saturate(dot(Ns,-H)*4.+.4);if(back>0.){float2 o=u+shift;if(all(o>0.)&&all(o<1.))sum+=min(tOldHalf.SampleLevel(sampler_LinearClamp,o,1.).rgb,8.)*(countbits(fresh)/32.)*nl*back;}}}
      }}
     open+=1.-countbits(occ)/32.;
    }
    sum*=1.5708/SL*_BfReachN.y;open=saturate(open/SL);float far=smoothstep(140.,260.,z);return float4(lerp(sum,0.,far),lerp(pow(open,1.15),1.,far));
   }
   ENDHLSL
  }
  Pass{ // 2: mixed with the last pictures
   HLSLPROGRAM
   #pragma vertex Vert
   #pragma fragment Frag
   Texture2D<float> tLastZ;
   float4 Frag(V2F i):SV_Target{
    int2 p=int2(i.pos.xy);float z=tHalfZ.Load(int3(p,0));float4 c=tNew.Load(int3(p,0)),lo=c,hi=c,m=0.,m2=0.;float W=0.;
    [loop]for(int x=-2;x<=2;x++)[loop]for(int y=-2;y<=2;y++){int2 q=clamp(p+int2(x,y),0,int2(_BfNearSize.xy)-1);float w=exp(-abs(tHalfZ.Load(int3(q,0))-z)/max(z*.02,.02));float4 t=tNew.Load(int3(q,0));m+=t*w;m2+=t*t*w;W+=w;}
    m/=W;float4 dev=sqrt(max(m2/W-m*m,0.));if(_BfReachN.z<.5)return m;
    float3 w=cam.xyz+Ray(i.pos.xy*_BfNearSize.zw)*z,o=Project(_BfVPOld,w);if(any(o.xy<0.)||any(o.xy>1.))return m;float zo=tLastZ.SampleLevel(sampler_PointClamp,o.xy,0);if(abs(zo-o.z)>.06*o.z+.06)return m;
    float4 h=tLast.SampleLevel(sampler_LinearClamp,o.xy,0);h=clamp(h,m-dev*1.6-.01,m+dev*1.6+.01);return lerp(h,lerp(m,c,.3),.10);
   }
   ENDHLSL
  }
  Pass{ // 3: smoothed along surfaces
   HLSLPROGRAM
   #pragma vertex Vert
   #pragma fragment Frag
   float4 Frag(V2F i):SV_Target{
    int2 p=int2(i.pos.xy);float z=tHalfZ.Load(int3(p,0));float4 s=tNew.Load(int3(p,0))*.30;float W=.30;int2 m=int2(_BfNearSize.xy)-1;float2 k=_BfSize.xy*_BfNearSize.zw;float3 n=Unoct(_BfG2.Load(int3(min(int2((p+.5)*k),int2(_BfSize.xy)-1),0)).xy);
    [loop]for(int j=-3;j<=3;j++){if(j==0)continue;int2 q=p+int2(_BfStep.xy)*j;if(any(q<0)||any(q>m))continue;float zq=tHalfZ.Load(int3(q,0));float3 nq=Unoct(_BfG2.Load(int3(min(int2((q+.5)*k),int2(_BfSize.xy)-1),0)).xy);float w=exp(-j*j*.16)*exp(-abs(zq-z)/max(z*.012,.015))*pow(saturate(dot(n,nq)),8.)*.30;s+=tNew.Load(int3(q,0))*w;W+=w;}
    return s/W;
   }
   ENDHLSL
  }
  Pass{ // 4: mirror images
   HLSLPROGRAM
   #pragma vertex Vert
   #pragma fragment Frag
   float4 Frag(V2F i):SV_Target{
    int3 p=int3(i.pos.xy,0);float d=_BfDepth.Load(p);if(d<=0.)return 0.;float4 g2=_BfG2.Load(p),g3=_BfG3.Load(p);float ro=g2.z;int kind=(int)(g3.a*8.);if(ro>.55||kind==1||kind==6)return 0.;
    float2 uv=i.pos.xy*_BfSize.zw;float z=Metres(d);float3 r=Ray(uv),w=cam.xyz+r*z,V=-normalize(r),N=Unoct(g2.xy);float noise=Dither(i.pos.xy);
    float3 R=reflect(-V,N);if(dot(R,N)<.01)R=normalize(R+N*.06);float facing=saturate(1.-dot(R,V)*1.0);if(facing<=.02)return 0.;
    float t=.04+.004*z,last=0.,g=1.;float3 o=w+N*(.01+.0015*z);bool hit=false;float2 u=0.;float zr=0.;const int ST=40;float grow=1.17;t*=1.+noise*.35;
    [loop]for(int k=0;k<ST;k++){
     float3 q=Project(_BfVP,o+R*t);if(q.z<.1||any(q.xy<0.)||any(q.xy>1.))break;float zs=Metres(_BfDepth.Load(int3(q.xy*_BfSize.xy,0)));float gap=q.z-zs;
     if(gap>0.&&gap<(t-last)*1.1+.06+zs*.012){
      float a=last,b=t;[loop]for(int j=0;j<6;j++){float c=(a+b)*.5;float3 e=Project(_BfVP,o+R*c);float ze=Metres(_BfDepth.Load(int3(e.xy*_BfSize.xy,0)));if(e.z>ze)b=c;else a=c;}
      float3 e=Project(_BfVP,o+R*b);float ze=Metres(_BfDepth.Load(int3(e.xy*_BfSize.xy,0)));if(abs(e.z-ze)<.10+ze*.015&&ze<5000.){hit=true;u=e.xy;zr=b;}if(hit)break;
     }
     last=t;t=t*grow+.02*z*.1;if(t>260.)break;
    }
    if(!hit)return 0.;float3 wp=cam.xyz+Ray(u)*Metres(_BfDepth.Load(int3(u*_BfSize.xy,0)));float2 ou=Project(_BfVPOld,wp).xy;if(_BfReachN.z<.5||any(ou<0.)||any(ou>1.))return 0.;
    float2 e=min(u,1.-u);float sure=smoothstep(0.,.06,e.x)*smoothstep(0.,.06,e.y)*smoothstep(.02,.22,facing)*smoothstep(.55,.34,ro);float mip=log2(max(1.,ro*ro*zr/(z+zr)*_BfSize.y*.9));
    float3 c=mip<.35?tOld.SampleLevel(sampler_LinearClamp,ou,0).rgb:tOldHalf.SampleLevel(sampler_TrilinearClamp,ou,max(0.,mip-1.)).rgb;return float4(min(c,30.),sure);
   }
   ENDHLSL
  }
  Pass{ // 5: clouds, mixed with the last pictures
   HLSLPROGRAM
   #pragma vertex Vert
   #pragma fragment Frag
   Texture2D tCloudNew,tCloudLast;float4 _BfCloudSize;
   float4 Frag(V2F i):SV_Target{
    float2 uv=i.pos.xy*_BfCloudSize.zw;float4 c=tCloudNew.SampleLevel(sampler_LinearClamp,uv,0),lo=c,hi=c;float2 s;tCloudNew.GetDimensions(s.x,s.y);[loop]for(int a=-1;a<=1;a++)[loop]for(int b=-1;b<=1;b++){float4 t=tCloudNew.SampleLevel(sampler_LinearClamp,uv+float2(a,b)/s,0);lo=min(lo,t);hi=max(hi,t);}
    if(_BfReachN.z<.5)return c;float3 v=Ray(uv);float4 q=mul(_BfVPOld,float4(v,0.));if(q.w<=0.)return c;float2 o=q.xy/q.w;
    #if UNITY_UV_STARTS_AT_TOP
     o.y=-o.y;
    #endif
    o=o*.5+.5;if(any(o<0.)||any(o>1.))return c;float4 h=tCloudLast.SampleLevel(sampler_LinearClamp,o,0);float4 e=(hi-lo)*.25+.01;return lerp(clamp(h,lo-e,hi+e),c,.07);
   }
   ENDHLSL
  }
 }
}
