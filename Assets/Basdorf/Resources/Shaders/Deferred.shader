// Lights the finished buffer of surfaces: sun with soft shadows, sky, lamps, reflections, light from wall to wall, then sky and air.
Shader "Basdorf/Deferred"{
 SubShader{
  Pass{
   Cull Off
   ZWrite Off
   ZTest Always
   HLSLPROGRAM
   #pragma target 5.0
   #pragma vertex Vert
   #pragma fragment Frag
   #include "Heaven.hlsl"
   Texture2D<float4> _BfG0,_BfG1,_BfG2,_BfG3;Texture2D<float> _BfDepth;
   Texture2D tNear;                                  // light from wall to wall, openness (half size)
   Texture2D tMirror;                                // what polished and wet surfaces show of the picture, alpha = how sure
   Texture2D tClouds;Texture2D<float> tHalfZ;
   float4 _BfNearSize;
   struct V2F{float4 pos:SV_Position;};
   V2F Vert(uint id:SV_VertexID){V2F o;o.pos=float4(id==1?3.:-1.,id==2?3.:-1.,.5,1.);return o;}
   /// half size buffer without bleeding over edges
   float4 Near(float2 uv,float z){
    float2 p=uv*_BfNearSize.xy-.5,f=frac(p);int2 b=int2(floor(p));float4 s=0.;float W=1e-5;
    [unroll]for(int i=0;i<4;i++){int2 o=int2(i&1,i>>1);int2 q=clamp(b+o,0,int2(_BfNearSize.xy)-1);float t=tHalfZ.Load(int3(q,0));float w=(o.x?f.x:1.-f.x)*(o.y?f.y:1.-f.y)*rcp(.02+abs(t-z)/max(z,.1)*12.);s+=tNear.Load(int3(q,0))*w;W+=w;}
    return s/W;
   }
   float Contact(float3 w,float3 n,float2 p,float z,float noise){ // short shadows that the shadow map is too coarse for
    float L=lerp(.18,1.1,saturate(z/45.)),s=1.;float4 a=mul(_BfVP,float4(w+n*.012*(1.+z*.12),1.)),b=mul(_BfVP,float4(w+n*.012*(1.+z*.12)+sun.xyz*L,1.));
    const int N=10;[loop]for(int i=0;i<N;i++){float t=(i+.3+.7*noise)/N;float4 c=lerp(a,b,t*t);float2 u=c.xy/c.w;
    #if UNITY_UV_STARTS_AT_TOP
     u.y=-u.y;
    #endif
     u=u*.5+.5;if(any(u<0.)||any(u>1.))break;float d=_BfDepth.Load(int3(u*_BfSize.xy,0));if(d<=0.)continue;float g=c.w-_BfZ.y/(d+_BfZ.x);if(g>.006+z*.0008&&g<.05+L*.35+z*.004){s=0.;break;}}
    return lerp(s,1.,smoothstep(50.,75.,z));
   }
   float3 Surroundings(float3 w,float3 R,float ro){
    float3 e=tE.SampleLevel(sampler_TrilinearClamp,R,ro*6.).rgb;if(_BfFx.z<.5)return e;
    float4 h=tTownCube.SampleLevel(sampler_TrilinearClamp,R,ro*5.);return lerp(e,h.rgb/max(h.a,1e-3),saturate(h.a*1.15));
   }
   /// woods around the village: the map ends after two kilometres, the forests of the Barnim do not
   float Wave(float a,float n){float x=a*n,i=floor(x),f=x-i;f=f*f*(3.-2.*f);float2 h=frac(sin(fmod(float2(i,i+1.)+n,n)*127.1+n)*43758.5453);return lerp(h.x,h.y,f);}
   float Woods(float3 v){if(v.y>.03)return 0.;float a=atan2(v.x,v.z)/6.2831853+.5,h=.0045+.0105*Wave(a,31.)*Wave(a,9.)+.0038*Wave(a,173.)+.0026*Wave(a,811.)+.0016*Wave(a,2903.);return 1.-smoothstep(h-.0006,h+.0006,v.y);}
   float4 Frag(V2F i):SV_Target{
    int3 p=int3(i.pos.xy,0);float2 uv=i.pos.xy*_BfSize.zw,q=uv*2.-1.;float3 ray=_BfRayF.xyz+_BfRayR.xyz*q.x+_BfRayU.xyz*q.y;float d=_BfDepth.Load(p);
    if(d<=0.){float3 v=normalize(ray);float3 c=Sky(v);if(_BfSky.w>.5){float4 k=tClouds.SampleLevel(sampler_LinearClamp,uv,0);c=c*k.a+k.rgb;}
     float far=_BfSplit.w,wood=Woods(v);if(wood>0.){float3 g=Ambient(float3(0.,1.,0.))*float3(.022,.036,.015)+_BfKey.rgb*saturate(sun.y)*float3(.014,.021,.008);c=lerp(c,g*lerp(1.,.75+.5*frac(sin(floor(atan2(v.x,v.z)*900.)*12.9898)*43758.5453),smoothstep(-.001,.002,v.y)),wood);far=lerp(far,v.y<-.002?min(1500.,(max(cam.y,0.)+12.)/-v.y):1500.,wood);}
     return float4(Through(c,cam.xyz+v*far,uv),1.);}
    float4 g0=_BfG0.Load(p),g1=_BfG1.Load(p),g2=_BfG2.Load(p),g3=_BfG3.Load(p);float z=_BfZ.y/(d+_BfZ.x);float3 w=cam.xyz+ray*z;int kind=(int)(g3.a*8.);
    float3 alb=g1.rgb,n=Unoct(g2.xy);float ao=g1.a,ro=max(g2.z,.03),metal=g3.x,f0=g3.y*.2,thr=g3.z;float3 V=-normalize(ray);float noise=Dither(i.pos.xy);bool grass=kind==1&&metal>.5;if(kind==1)metal=0.;
    float3 L0=g0.rgb;if(kind==6)return float4(Through(L0,w,uv),1.);
    if(kind!=1&&dot(n,V)<0.)n=normalize(n-V*(dot(n,V)-.02));
    float3 F0=lerp((float3)f0,alb,metal),dif=alb*(1.-metal),D=0.,S=0.;float nv=saturate(abs(dot(n,V))+1e-4);
    // sun or moon
    float nl=dot(n,sun.xyz);float lit=g2.a*CloudShade(w);if(lit>.01&&(nl>0.||kind==1)){lit*=Sun(w,kind==1?sun.xyz:n,noise);if(lit>.01&&_BfOpt.x>.5&&z<75.&&!grass)lit*=Contact(w,kind==1?sun.xyz:n,i.pos.xy,z,noise);}
    float3 key=_BfKey.rgb*lit;
    if(kind==1){ // leaves: light from behind shines through
     float wrap=saturate(nl*.6+.4),back=saturate(-nl*.6+.4),fwd=pow(saturate(dot(-V,sun.xyz)),6.);D+=key*alb*wrap*.9;D+=key*alb*alb*float3(2.6,3.,1.1)*thr*(back*.75+fwd*.9);
     float3 H=normalize(V+sun.xyz);S+=key*pow(saturate(dot(n,H)),24.)*.10*saturate(nl*4.);
    }else Shine(n,V,sun.xyz,dif,F0,ro,.004,D,S,key);
    // headlamps and lamps of the town
    float3 L;float3 b=Beam(w,n,L);if(lamp.w>.02)Shine(n,V,L,dif,F0,ro,.02,D,S,b);if(_BfBeamN>.5)Beams(w,n,V,dif,F0,ro,D,S);if(_BfSmallN>.5)Small(w,n,V,dif,F0,ro,D,S);if(_BfSky.x>.001)Lamps(w,n,V,dif,F0,ro,ao,D,S);
    // sky and light from wall to wall
    float4 nearby=float4(0.,0.,0.,1.);if(_BfFx.y>.5)nearby=Near(uv,z);float open=min(ao,1.)*nearby.a;
    float3 multi=max(open,((open*(2.0404*alb-.3324)+(-4.7951*alb+.6417))*open+(2.7552*alb+.6903))*open);
    float3 amb=Ambient(kind==1?normalize(n+float3(0.,.4,0.)):n);D+=dif*amb*multi;D+=dif*nearby.rgb*ao;if(kind==1)D+=alb*alb*float3(1.6,1.9,.8)*thr*Ambient(-n)*open*.5;
    // reflections
    float3 R=reflect(-V,n);R=normalize(lerp(R,n,ro*ro*.6));float occ=saturate(pow(nv+open,exp2(-16.*ro-1.))-1.+open);float horizon=saturate(1.+dot(R,n));
    float3 e=Surroundings(w,R,ro);if(_BfFx.x>.5){float4 m=tMirror.SampleLevel(sampler_LinearClamp,uv,0);e=lerp(e*occ,m.rgb,m.a);}else e*=occ;
    S+=e*EnvBrdf(F0,ro,nv)*horizon*horizon*(kind==1?.35:1.);
    float3 c=D+S+L0;return float4(Through(c,w,uv),1.);
   }
   ENDHLSL
  }
 }
}
