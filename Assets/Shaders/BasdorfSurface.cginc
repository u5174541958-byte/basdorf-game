// Light and materials of Basdorf, shared by every shader of the project.
// Written in the common subset of HLSL and GLSL, so Tests/shader_check.py can compile and draw exactly this file in a browser.
// The including file supplies EYE, SUN_DIR, LAMP, LAMP_DIR, SECONDS, PLAIN and the texture macros
// TILE, BUMPS, ATLAS, ROOF_MAP, NOISEG (with explicit derivatives), NOISE, SKY, GROUND_MAP, CLASSES1, CLASSES2.
#ifndef BASDORF_SURFACE_INCLUDED
#define BASDORF_SURFACE_INCLUDED

CONST float3 SUN_LIGHT=float3(2.75,2.48,2.08);
CONST float3 ZENITH=float3(.30,.38,.52);
CONST float3 HORIZON=float3(.64,.68,.72);
CONST float3 GROUND_LIGHT=float3(.19,.175,.14);
CONST float HAZE=1./1500.;
CONST float EXPOSURE=.70;

float3 FromSRGB(float3 c){return c*c*(c*.305+.68)+c*.0125;}
float3 Grey(float v){return float3(v,v,v);}
float4 Noise(float2 p){return NOISE(p/256.);}
float4 NoiseAt(float2 p,float2 dx,float2 dy){return NOISEG(p/256.,dx/256.,dy/256.);}

float3 Ambient(float3 n){
 float3 s=lerp(HORIZON,ZENITH,saturate(n.y*.75+.15))*.92;
 return lerp(GROUND_LIGHT+HORIZON*.16,s,smoothstep(-.7,.75,n.y));
}
float3 Haze(float3 v){float s=max(dot(v,SUN_DIR),0.);return lerp(float3(.60,.70,.80),float3(.98,.90,.76),.32*s*s*s);}
// film curve; the result is linear and gets its gamma from the frame buffer
float3 Film(float3 c){
 c*=EXPOSURE;c=(c*(2.51*c+.03))/(c*(2.43*c+.59)+.14);
 float l=dot(c,float3(.3,.59,.11));return saturate(lerp(Grey(l),c,1.07));
}
float3 Tone(float3 c,float3 wp){
 float3 v=wp-EYE;float d=length(v);v/=max(d,1e-3);
 return Film(lerp(c,Haze(v),(1.-exp(-pow(d*HAZE,1.35)))*.97));
}
float3 Headlamps(float3 wp,float3 n){
 if(LAMP.w<.5)return Grey(0.);
 float3 l=LAMP.xyz-wp;float d=length(l);l/=max(d,1e-3);float c=dot(-l,LAMP_DIR.xyz);
 return float3(1.,.93,.80)*smoothstep(.86,.97,c)*max(dot(n,l),0.)*26./(1.+d*d*.16)*smoothstep(42.,14.,d);
}
float3 LightSurface(float3 alb,float3 n,float3 wp,float ro,float f0,float ao,float metal,float sh){
 float3 V=normalize(EYE-wp);float nl=max(dot(n,SUN_DIR),0.),nv=max(dot(n,V),.001);
 float3 H=normalize(V+SUN_DIR);float nh=max(dot(n,H),0.),vh=max(dot(V,H),0.);
 float a=max(ro*ro,.03),a2=a*a,q=nh*nh*(a2-1.)+1.,D=a2/(q*q),k=a*.5+.03,G=.25/((nl*(1.-k)+k)*(nv*(1.-k)+k));
 float3 F0=lerp(Grey(f0),alb,metal);float3 F=F0+(Grey(1.)-F0)*pow(1.-vh,5.);float3 dif=alb*(1.-metal);
 float3 c=(dif*(Grey(1.)-F)+min(D*G,60.)*F)*SUN_LIGHT*nl*sh;
 c+=dif*Ambient(n)*ao*lerp(Grey(1.),Grey(1.)+alb*.6,1.-ao);
 float3 R=reflect(-V,n);float3 Fr=F0+(max(Grey(1.-ro),F0)-F0)*pow(1.-nv,5.);
 c+=SKY(R,ro*6.5)*Fr*ao*lerp(1.,sh*.35+.65,ro);
 return c+dif*Headlamps(wp,n);
}
// relief from screen space derivatives a,b (position) and s,t (texture coordinate); works for both screen orientations
float3 Relief(float3 N,float3 a,float3 b,float2 s,float2 t,float2 m,float k){
 float3 A=cross(b,N),B=cross(N,a);float3 T=A*s.x+B*t.x,U=A*s.y+B*t.y;
 float i=max(dot(T,T),dot(U,U));if(i<1e-12)return N;
 return normalize(N+(T*m.x+U*m.y)*(sign(dot(a,A))*rsqrt(i)*k));
}
// strength of the relief, roughness, metal
float3 Layer(int m){
 if(m==0)return float3(.55,.90,0.);if(m==1)return float3(1.,.85,0.);if(m==2)return float3(1.,.62,0.);if(m==3)return float3(1.1,.80,0.);
 if(m==4)return float3(.5,.95,0.);if(m==5)return float3(1.,.42,.35);if(m==6)return float3(.5,.85,0.);if(m==8)return float3(1.,.75,0.);
 if(m==9)return float3(1.,.60,.10);if(m==10||m==11)return float3(1.,.85,0.);if(m>=13&&m<=15||m==17)return float3(.6,.80,0.);
 if(m==16)return float3(.9,.80,0.);if(m==18)return float3(1.2,.90,0.);return float3(1.,.80,0.);
}

// ---- buildings, signs, furniture, vehicles.
// Material numbers: 0-19 tiled surfaces, 20-24 roofs coloured by the aerial photo, 32 windows and doors, 33-37 sign atlases,
// 64 matt, 65 semi gloss, 66 metal, 67 car paint, 68/69 glass, 70 headlamp, 71 tail lamp, 72 rubber, 73 water, 74 fence, 75 road paint, 76 clear sheet
float4 TownColour(float3 wp,float3 N0,float2 uv,float4 vc,int m,float4 tint4,float shade,int cut){
 float3 pa=ddx(wp),pb=ddy(wp);float2 ua=ddx(uv),ub=ddy(uv);float2 ew=abs(ua)+abs(ub);
 float4 n1=Noise(float2(wp.x+wp.z,wp.y*.7+wp.x*.3)*1.7),n2=Noise(float2((wp.x-wp.z)*2.6+wp.x*.7,wp.y*.35)*3.);
 float3 N=N0;float3 n=N;float3 V=normalize(EYE-wp);float dist=distance(wp,EYE);
 float3 tint=FromSRGB(vc.rgb);if(m==67)tint*=tint4.rgb;
 float ao=vc.a,ro=.7,f0=.04,me=0.,al=1.,sh=shade;float3 alb=tint;float3 em=Grey(0.);float3 c=Grey(0.);bool done=false;
 if(m<32){
  float2 q=uv*32.;float2 qa=ua*32.,qb=ub*32.;int k=m;
  if(m>=20){
   k=m==20?3:m==21?4:m==22?5:m==23?9:19;tint=ROOF_MAP(wp.xz,pa.xz,pb.xz)*vc.r*1.99;
  }
  float3 L=Layer(k);float3 t=TILE(q,k,qa,qb)*4.;
  if(k==3||k==19)alb=tint*lerp(Grey(dot(t,Grey(.333))),t,.45);else alb=tint*t;
  ro=L.y;me=L.z;
  if(PLAIN<.5&&dist<90.){float3 r=BUMPS(q,k,qa,qb);n=Relief(N,pa,pb,qa,qb,r.xy*2.-1.,L.x*(1.-smoothstep(45.,90.,dist)));ro=lerp(ro,r.z,.5);}
  alb*=.93+.14*n1.r;                                                              // weather: large patches, splash zone
  if(k<3)alb*=lerp(Grey(1.),float3(.78,.76,.70),(1.-vc.a)*.45+.10*smoothstep(.55,.9,n2.g));
 }else if(m==32){                                                                // window or door set back in its opening: width/6, height/6, cell
  float2 sz=vc.rg*6.;float id=floor(vc.b*255.+.5),row=floor(id/8.);float2 cell=float2(id-row*8.,row);
  float3 T=normalize(cross(N,float3(0.,1.,0.))+float3(1e-6,0.,0.));float3 B=normalize(cross(T,N));if(B.y<0.)B=-B;
  float3 rd=-V;float3 d=float3(dot(rd,T),dot(rd,B),-dot(rd,N));float2 p=uv*sz;float D=id<40.?.11:.05;
  float2 h=p+d.xy*(D/max(d.z,.04));float3 s3=float3(dot(SUN_DIR,T),dot(SUN_DIR,B),dot(SUN_DIR,N));
  bool near_=dist<70.;
  if(near_&&(h.x<0.||h.y<0.||h.x>sz.x||h.y>sz.y)){                                 // the reveal
   float tx=d.x>0.?(sz.x-p.x)/d.x:d.x<0.?-p.x/d.x:1e9,ty=d.y>0.?(sz.y-p.y)/d.y:d.y<0.?-p.y/d.y:1e9;
   alb=float3(.60,.59,.56);if(tx<ty)n=T*(-sign(d.x));else n=B*(-sign(d.y));
   if(ty<tx&&d.y<0.)alb=float3(.42,.41,.39);
   c=LightSurface(alb,n,wp,.85,f0,ao*.62,0.,sh*(ty<tx&&d.y>0.?0.:.7));
  }else{
   float2 q=uv;if(near_)q=clamp(h/sz,.002,.998);
   float4 t=ATLAS(float2(cell.x+.012+q.x*.976,cell.y+.012+(1.-q.y)*.976)/8.,0,ua/8.,ub/8.);
   if(near_&&s3.z>0.){float2 z=q*sz+s3.xy/s3.z*D;if(z.y>sz.y||z.x<0.||z.x>sz.x)sh=0.;}
   float gl=1.-t.a;c=LightSurface(t.rgb,N,wp,lerp(.45,.06,gl),lerp(.04,.09,gl),ao*lerp(.80,1.,gl),0.,sh);
  }
  done=true;
 }else if(m<40){float4 t=ATLAS(uv,m-32,ua,ub);alb=t.rgb*tint;ro=.62;if(cut==1)al=t.a;}
 else if(m==64){ro=.72;alb*=.94+.12*n1.b;}
 else if(m==65)ro=.38;
 else if(m==66){ro=.45;me=.75;alb*=.9+.2*n2.g;}
 else if(m==67){
  float f=.04+.96*pow(1.-max(dot(N,V),0.),5.);float3 H=normalize(V+SUN_DIR);
  c=LightSurface(alb,N,wp,.5,.04,ao,0.,sh)+SKY(reflect(-V,N),.6)*f*ao*1.05+SUN_LIGHT*sh*pow(max(dot(N,H),0.),900.)*9.;done=true;
 }
 else if(m==68){alb=float3(.012,.015,.017);ro=.05;f0=.07;}
 else if(m==69){alb=tint*.12;ro=.05;f0=.07;}
 else if(m==70){alb=Grey(.75);ro=.12;f0=.08;em=float3(1.,.95,.85)*(LAMP.w>.5&&tint4.w>1.5?4.:.05);}
 else if(m==71){ro=.18;f0=.06;em=tint*(tint4.w>1.5&&LAMP_DIR.w>.2?LAMP_DIR.w*3.5:.10);}
 else if(m==72)ro=.86;
 else if(m==73){ro=.04;f0=.03;n=normalize(N+float3(NoiseAt(wp.xz*9.+SECONDS*.6,pa.xz*9.,pb.xz*9.).r-.5,0.,NoiseAt(wp.zx*9.-SECONDS*.5,pa.zx*9.,pb.zx*9.).g-.5)*.10);}
 else if(m==74){float4 t=ATLAS(uv,6,ua,ub);alb=t.rgb*tint;al=t.a;ro=.5;}
 else if(m==75){
  float w=NoiseAt(wp.xz*7.,pa.xz*7.,pb.xz*7.).r*.6+NoiseAt(wp.zx*31.,pa.zx*31.,pb.zx*31.).g*.4;alb=lerp(Grey(.16),float3(.62,.62,.59),smoothstep(.20,.42,w));
  al=smoothstep(.16,.30,w);ro=.65;
 }
 else if(m==76){al=vc.a;ao=1.;ro=.12;f0=.06;}
 if(!done)c=LightSurface(alb,n,wp,ro,f0,ao,me,sh)+em;
 float fa=fwidth(al);if(cut==1&&m!=76)al=saturate((al-.42)/max(fa,.02)+.5);
 return float4(Tone(c,wp),al);
}

// ---- terrain and paving. Classes are signed distances in metres, so borders stay sharp close up.
float3 PavingLayer(int i,float2 uv,float2 a,float2 b,float2 p,float k,float w,bool twice,float far_,inout float3 N2,inout float RO){
 float3 c=TILE(uv,i,a,b);float3 q=float3(.5,.5,.8);if(far_<1.&&PLAIN<.5)q=BUMPS(uv,i,a,b);
 if(twice&&PLAIN<.5){
  float2 u2=float2(uv.y*.83+uv.x*.56,uv.x*.83-uv.y*.56)*.71+.37;
  c=lerp(c,TILE(u2,i,a*.71,b*.71),smoothstep(.38,.62,NoiseAt(p*1.1,a*2.,b*2.).b));
 }
 N2+=w*float3((q.x*2.-1.)*k*(1.-far_),0.,(q.y*2.-1.)*k*(1.-far_));RO+=w*q.z;return c*4.;
}
float3 GroundColour(float3 wp,float3 N0,float kerb,float shade){
 float2 p=wp.xz;float2 pa=ddx(p),pb=ddy(p);float2 K=float2(p.x+p.y,wp.y*3.+p.x-p.y)*.7;float2 ka=ddx(K),kb=ddy(K);
 float dist=distance(wp,EYE),far_=smoothstep(28.,85.,dist);float3 N=normalize(N0);float3 N2=Grey(0.);float RO=0.;
 float3 base=GROUND_MAP(p);float3 d1=(CLASSES1(p)-.5)*5.;float3 d2=CLASSES2(p);float ds=(d2.r-.5)*5.,ao=d2.b;
 float4 n1=Noise(p*3.1),n2=Noise(p.yx*.62+31.),n3=Noise(p*17.);
 if(kerb>1.5){
  float3 q=PavingLayer(6,K/1.6,ka/1.6,kb/1.6,p,.5,1.,false,far_,N2,RO);float3 al=float3(.30,.295,.285)*q*(.82+.36*n1.g);
  return Tone(LightSurface(al,normalize(N+N2),wp,.8,.04,ao*.95+.05,0.,shade),wp);
 }
 float2 fw=abs(pa)+abs(pb);float e=max(.05,fw.x*.8),r=(n1.r-.5)*.34+(n3.g-.5)*.16;
 float2 g=float2(p.x*.9703+p.y*.2419,p.y*.9703-p.x*.2419);float2 ga=float2(pa.x*.9703+pa.y*.2419,pa.y*.9703-pa.x*.2419);float2 gb=float2(pb.x*.9703+pb.y*.2419,pb.y*.9703-pb.x*.2419); // paving follows the street grid
 float a=smoothstep(-e,e,d1.r),c=smoothstep(-e,e,ds)*(1.-a),v=smoothstep(-e,e,d1.g+r*.45)*(1.-a)*(1.-c),l=smoothstep(-e*3.,e*3.,d1.b+r*1.2)*(1.-a)*(1.-c)*(1.-v);
 // Match northern diffuse brightness to the existing southern palette, without changing topology.
 float w=1.-a-c-v-l;base*=lerp(1.,a*.66+c*.66+v*.54+l*.57+w*.66,smoothstep(614.4,642.4,p.y));float3 commonBase=a*float3(.227,.231,.239)+c*float3(.254,.258,.254)+v*float3(.220,.216,.202)+l*float3(.175,.172,.163)+w*float3(.11,.156,.056);
 base=lerp(base,commonBase,a*.80+c*.65+v*.65+l*.60+w*.32);float3 LUM=float3(.3,.5,.2);float y=dot(base,LUM),red=base.r/max(base.b,.01);
 float3 alb=Grey(0.);float3 bg=lerp(base,Grey(y),.72);float3 bp=lerp(base,y*float3(1.02,1.,.97),.45*(1.-smoothstep(1.12,1.32,red)));
 if(a>.004){                                                                      // asphalt with repairs and fine cracks
  float3 q=PavingLayer(13,p/2.3,pa/2.3,pb/2.3,p,.55,a,true,far_,N2,RO);q*=.90+.20*n2.g;q=lerp(q,q*.80,smoothstep(.52,.60,n2.r)*.55);
  float ck=abs(NoiseAt(p*2.2,pa*2.2,pb*2.2).r-.5)+abs(NoiseAt(p*.35,pa*.35,pb*.35).b-.5)*.8;q*=lerp(.50,1.,smoothstep(.0,.028,ck));alb+=a*bg*q*.74;
 }
 if(c>.004){float3 q=PavingLayer(12,g/1.7,ga/1.7,gb/1.7,p,1.1,c,false,far_,N2,RO);alb+=c*lerp(base,Grey(y),.6)*q*.78;}   // setts
 if(v>.004){                                                                      // concrete pavers, red ones with another shape
  float3 q;float ty=d2.g;bool slab=ty<.2?smoothstep(1.12,1.32,red)>.5:ty>.55;      // on pavers the forest channel holds their shape
  if(slab)q=PavingLayer(11,g.yx/1.55,ga.yx/1.55,gb.yx/1.55,p,.9,v,false,far_,N2,RO);else q=PavingLayer(10,g/1.95,ga/1.95,gb/1.95,p,.9,v,false,far_,N2,RO);
  if(ty>.85)q*=lerp(Grey(1.),PavingLayer(16,p/.62,pa/.62,pb/.62,p,.8,v*.5,true,far_,N2,RO),.8*(1.-far_*.7));
  q*=lerp(1.,.70+.4*n3.r,smoothstep(.30,.02,d1.g)*.55);alb+=v*bp*q*(.74+.18*n2.g);
 }
 if(l>.004){                                                                      // gravel and sand
  float3 q;if(base.r>.19)q=PavingLayer(17,p/2.9,pa/2.9,pb/2.9,p,1.1,l,true,far_,N2,RO);else q=PavingLayer(16,p/1.7,pa/1.7,pb/1.7,p,1.1,l,true,far_,N2,RO);
  alb+=l*base*q*(.76+.22*n1.b);
 }
 if(w>.004){                                                                      // grass and forest floor
  float f=smoothstep(.35,.72,d2.g*smoothstep(.15,.8,-d1.g)+(n1.b-.5)*.5);float3 q=Grey(1.);float3 s=Grey(1.);
  if(f<.99)q=PavingLayer(14,p/2.7,pa/2.7,pb/2.7,p,.7,w*(1.-f),true,far_,N2,RO);
  if(f>.01)s=PavingLayer(15,p/2.6,pa/2.6,pb/2.6,p,.8,w*f,true,far_,N2,RO);
  float dry=smoothstep(.45,.78,n2.b*.6+n1.g*.4);float3 gr=base*lerp(Grey(1.),q,.85)*(.66+.34*n2.r);gr=lerp(gr,gr*float3(1.30,1.10,.86),dry*.5);
  float edge=max(max(d1.g,d1.r),d1.b);gr=lerp(gr,float3(.17,.135,.085)*(.6+.5*q.r),smoothstep(-.42,-.02,edge+(n3.r-.5)*.35)*.62);
  alb+=w*lerp(gr,lerp(float3(.105,.078,.045),base*.8,.30)*s,f);
 }
 return Tone(LightSurface(alb,normalize(N+N2),wp,lerp(.62,1.,RO),.035,ao,0.,shade),wp);
}

// ---- leaves and bark. grass: 0 for trees and shrubs, else 1 + height share of the blade
float3 LeafColour(float3 wp,float3 N0,float3 texel,float2 bend,float4 vc,float3 tint,float grass,float shade){
 bool leaf=vc.b>.5;float3 alb=texel*lerp(Grey(1.),tint,leaf?1.:.4);
 if(grass>.5){float g=dot(texel,float3(.33,.55,.12))/.085,h=grass-1.;alb=tint*lerp(Grey(1.),float3(1.03,1.04,.86),h)*lerp(.50,.86,h)*lerp(1.,clamp(g,.4,1.9),.6);}
 else if(leaf)alb=lerp(Grey(dot(alb,float3(.33,.55,.12))),alb,.78)*float3(.80,.74,.80);
 float3 V=normalize(EYE-wp);float3 n=normalize(N0);if(dot(n,V)<0.&&!leaf)n=-n;float ao=vc.r;
 if(leaf&&PLAIN<.5)n=normalize(n+(bend.x*normalize(cross(float3(0.,1.,0.),V))+float3(0.,bend.y,0.))*.45);
 float nl=dot(n,SUN_DIR),d=leaf?saturate(nl*.72+.28):max(nl,0.);
 float3 c=alb*SUN_LIGHT*d*shade*lerp(.55,1.,ao);
 if(leaf){float b=pow(max(dot(-V,SUN_DIR),0.),3.)*.9+max(-nl,0.)*.35;c+=alb*float3(1.05,1.10,.50)*SUN_LIGHT*b*shade*(grass>.5?.12:.42)*ao;}
 c+=alb*Ambient(n)*ao*(leaf?1.12:1.);
 if(leaf&&grass<.5)c+=SUN_LIGHT*shade*pow(max(dot(n,normalize(V+SUN_DIR)),0.),22.)*.030*ao;
 return Tone(c+alb*Headlamps(wp,n)*.8,wp);
}
// ---- far trees on upright cards; right = card direction, bend = normal of the picture
float3 CardColour(float3 wp,float3 texel,float3 bend,float3 right,float3 tint,float height,float shade){
 float3 n=normalize(right*bend.x+float3(0.,bend.y,0.)+float3(right.z,0.,-right.x)*max(bend.z,.05));
 float3 alb=texel*tint;alb=lerp(Grey(dot(alb,float3(.33,.55,.12))),alb,.80)*float3(.80,.74,.80);
 float ao=lerp(.55,1.,height),nl=saturate(dot(n,SUN_DIR)*.72+.28);float3 V=normalize(EYE-wp);
 return Tone(alb*(SUN_LIGHT*nl*shade*lerp(.6,1.,ao)+Ambient(n)*ao*1.12)+alb*float3(1.05,1.10,.50)*SUN_LIGHT*pow(max(dot(-V,SUN_DIR),0.),3.)*.34*shade,wp);
}
#endif
