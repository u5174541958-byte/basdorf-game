// Ground of the town: streets, pavements, setts, yards, lawns, forest, paths. Made of photo textures with relief (tools/unity/photo/ground.py); where they meet the higher one wins.
#ifndef BASDORF_LAND
#define BASDORF_LAND
#include "Meadow.hlsl"
Texture2DArray tGroundA,tGroundB;SamplerState samplertGroundA;Texture2D tB,t1,t2,tRoad,tTrail,tDetail,tG,tPave;SamplerState samplertB,samplert1,samplert2,samplertRoad,samplertTrail,samplertDetail,samplertG;
float uFar,_BfLawn;                                  // 1 = coarse ground far away; how far blades of grass grow around the camera
static float3 vW,vN;static float vK;static float4 gA,gN,gM,gE;static float2 gW;
void G(float3 a,float3 n,float r,float f,float open,float2 wet){gA=float4(a,open);gN=float4(n,r);gM=float4(0.,f,4.,1.);gE=float4(0.,0.,0.,1.);gW=wet;}
float3 lin(float3 c){return c*c*(c*.305+.68)+c*.0125;}
static float2 DX,DY;                                  // how far apart neighbouring pixels are on the ground
/// noise, k = how fine
float4 nz(float2 p,float k){return tQ.SampleGrad(samplertQ,p/256.,DX*k/256.,DY*k/256.);}
float4 _BfSouthArea;
float2 detailCoord(float2 p){return clamp(float2((p.x+614.4)/2457.6,(1843.2-p.y)/2457.6),.001,.999);}
float3 worldDetail(float2 p,float band){float2 q=detailCoord(p);return tDetail.SampleLevel(samplertDetail,float2(q.x,(q.y+band)/3.),0.).rgb;}
float lineMask(float d,float halfWidth,float pixel){
 return 1.-smoothstep(max(.0,halfWidth-pixel),halfWidth+pixel,abs(d));
}
float3 roadFixtures(float3 col,float2 p,float pixel,float grit){
 float2 cell=float2(p.x+614.4,1843.2-p.y)/4.8;
 int2 tile=((int2)(floor(cell)));
 int id=tile.y*512+tile.x;
 float4 tag=floor(tRoad.Load(int3(int2(id%1024,1024+id/1024),0))*255.+.5);
 if(tag.w<.5)return col;
 float angle=tag.z*.01231997119;
 float2 v=(frac(cell)*4.8-(tag.xy-68.)*.04)*float2(1.,-1.);
 float2 q=mul(v,float2x2(cos(angle),-sin(angle),sin(angle),cos(angle)));
 float fw=clamp(pixel*.4,.002,.07);
 if(tag.w<1.5){
  
  float r=length(q);
  if(r>.55)return col;
  float ring=lineMask(r-.344,.025,fw);
  float tread=lineMask(frac((q.x+q.y)*23.)-.5,.09,fw*23.)+lineMask(frac((q.x-q.y)*23.)-.5,.09,fw*23.);
  float3 iron=float3(.064,.056,.049)*(.87+grit*.28+.38*tread*(1.-smoothstep(.012,.036,pixel)));
  iron*=1.-.72*lineMask(r-.292,.011,fw);
  iron*=1.-.91*lineMask(length(abs(q)-float2(.238,.0)),.019,fw);
  col*=1.-.26*lineMask(r-.366,.071,fw);
  return lerp(col,lerp(iron,float3(.118,.107,.094)*(.7+grit*.62),ring),lineMask(r,.368,fw));
 }
 if(tag.w<2.5){
  float2 size=float2(1.05+.6*frac(tag.z*.317),.44+.29*frac(tag.z*.153));
  float2 d=abs(q)-size;
  float rim=max(d.x,d.y)+.034*(grit-.5);
  float3 cold=col*float3(.69,.71,.74)*(.92+.17*grit);
  return lerp(col,cold,1.-smoothstep(-fw,fw,rim))*(1.-.41*lineMask(rim,.018,fw));
 }
 float2 d=abs(q)-float2(.32,.204);
 float edge=max(d.x,d.y);
 float3 steel=float3(.078,.073,.064)*(.76+.41*grit);
 float slots=lineMask(frac(q.x*14.+.5)-.5,.30,fw*14.)*lineMask(q.y,.157,fw)*lineMask(q.x,.274,fw);
 steel*=1.-.9*slots*(1.-lineMask(q.y,.012,fw));
 return lerp(col,steel,lineMask(max(abs(q.x),abs(q.y)+.116),.32,fw))*(1.-.48*lineMask(edge,.011,fw));
}

static const float SIZE[17]={2.3,3.4,1.85,.95,1.92,.82,2.,1.15,2.,1.9,1.6,1.4,2.,2.2,2.2,1.5,3.};
// height of the relief in metres
static const float DEEP[17]={.006,.005,.012,.012,.016,.010,.014,.030,.010,.022,.016,.030,.030,.030,.040,.040,.004};
struct Layer{float3 a;float h;float3 n;float r,ao;};
struct Mix{float3 a;float h,r,ao;float3 n;float w;};
float2 Spin(float2 v,float2 k){return float2(v.x*k.x+v.y*k.y,v.y*k.x-v.x*k.y);}
float2 Back(float2 v,float2 k){return float2(v.x*k.x-v.y*k.y,v.y*k.x+v.x*k.y);}
/// p in metres, k = cosine and sine of the way the stones lie
Layer Take(int i,float2 p,float2 dx,float2 dy,float2 k,float size){
 float s=1./(SIZE[i]*size);float3 q=float3(Spin(p,k)*s,i);float2 x=Spin(dx,k)*s,y=Spin(dy,k)*s;float4 a=tGroundA.SampleGrad(samplertGroundA,q,x,y),b=tGroundB.SampleGrad(samplertGroundA,q,x,y);Layer l;l.a=a.rgb;l.h=a.a;float2 n=Back(b.xy*2.-1.,k);l.n=float3(n.x,0.,n.y);l.r=b.b;l.ao=b.a;return l;
}
Layer Blend(Layer a,Layer b,float f){f=saturate((f*1.5-.25)+(b.h-a.h)*.5*(1.-abs(f*2.-1.)));a.a=lerp(a.a,b.a,f);a.h=lerp(a.h,b.h,f);a.n=lerp(a.n,b.n,f);a.r=lerp(a.r,b.r,f);a.ao=lerp(a.ao,b.ao,f);return a;}
/// two turned copies, so that no pattern repeats on large surfaces
Layer Loose(int i,float2 p,float2 dx,float2 dy,float size){float f=smoothstep(.40,.60,tQ.SampleLevel(samplertQ,p*.9/256.,0.).b);Layer a=Take(i,p,dx,dy,float2(1.,0.),size);if(f<=.001)return a;Layer b=Take(i,p*1.07+17.3,dx,dy,float2(.5592,.8290),size);if(f>=.999)return b;return Blend(a,b,f);}
/// relief of stones: the view ray is followed down to the surface
float2 Deep(int i,float2 p,float2 dx,float2 dy,float2 k,float size,float3 V,float dist){
 float f=1.-smoothstep(7.,13.,dist);if(f<=0.||opt.x<.5||opt.y<.5)return 0.;float s=1./(SIZE[i]*size);float2 to=-V.xz/max(V.y,.22)*DEEP[i]*f;float2 x=Spin(dx,k)*s,y=Spin(dy,k)*s;const int N=8;float last=0.,h0=1.,d0=0.;
 [loop]for(int j=1;j<=N;j++){float d=(float)j/N;float h=tGroundA.SampleGrad(samplertGroundA,float3(Spin(p+to*d,k)*s,i),x,y).a;if(h>1.-d){float a=h-(1.-d),b=(1.-d0)-h0;return to*lerp(d0,d,saturate(b/max(a+b,1e-4)));}h0=h;d0=d;}return to;
}
/// direction in which the stones lie (cells of 1.2 m): the one that most cells around have, so that borders are clean lines
float Way(float2 uv){
 float2 s=uv*2048.-.5,i=floor(s),f=s-i,g=1.-f,f2=f*f,f3=f2*f;float4 X=float4(g.x*g.x*g.x,3.*f3.x-6.*f2.x+4.,3.*(f.x+f2.x-f3.x)+1.,f3.x)/6.,Y=float4(g.y*g.y*g.y,3.*f3.y-6.*f2.y+4.,3.*(f.y+f2.y-f3.y)+1.,f3.y)/6.;
 float4 A=floor(tPave.GatherRed(sampler_PointClamp,i/2048.)*63.75+.5),B=floor(tPave.GatherRed(sampler_PointClamp,(i+float2(2.,0.))/2048.)*63.75+.5),C=floor(tPave.GatherRed(sampler_PointClamp,(i+float2(0.,2.))/2048.)*63.75+.5),D=floor(tPave.GatherRed(sampler_PointClamp,(i+2.)/2048.)*63.75+.5);
 float4 a=float4(X.x*Y.y,X.y*Y.y,X.y*Y.x,X.x*Y.x),b=float4(X.z*Y.y,X.w*Y.y,X.w*Y.x,X.z*Y.x),c=float4(X.x*Y.w,X.y*Y.w,X.y*Y.z,X.x*Y.z),d=float4(X.z*Y.w,X.w*Y.w,X.w*Y.z,X.z*Y.z),q=float4(A.y,B.x,C.z,D.w);
 float best=-1.,o=0.;[unroll]for(int k=0;k<4;k++){float t=dot(a,A==q[k])+dot(b,B==q[k])+dot(c,C==q[k])+dot(d,D==q[k]);if(t>best){best=t;o=q[k];}}return o;
}
void Main(){
 float3 wx=ddx(vW),wy=ddy(vW);float2 dx=wx.xz,dy=wy.xz;DX=dx;DY=dy;
 if(vW.x>255.&&vW.x<315.&&vW.z>-413.&&vW.z<-375.&&cam.y<42.){float2 r=vW.xz-float2(263.27209,-399.96909),f=float2(dot(r,float2(.22225,-.97499)),dot(r,float2(.97499,.22225)));if(abs(f.x)<9.59&&f.y>.11&&f.y<45.15){float2 c=cam.xz-float2(263.27209,-399.96909);if(abs(dot(c,float2(.22225,-.97499))+19.5)<=68.5&&abs(dot(c,float2(.97499,.22225))-8.)<=78.)discard;}}
 float2 p=vW.xz;float3 N=normalize(vN),V=cam.xyz-vW;float dist=length(V);V/=dist;float far=smoothstep(40.,110.,dist);
 if(uFar>0.){ // light version: colours of the map only
  float3 b=lin(worldDetail(p,0.));float g=saturate((b.g-max(b.r,b.b)*.98)*16.);float3 eco=worldDetail(p,1.);float3 m=lerp(MeadowTint(p),float3(.060,.055,.028),smoothstep(.2,.6,eco.g));b=lerp(b*.62,m,g*.85);G(b,N,.95,.02,lerp(1.,.75,g),0.);return;}
 float2 uv=float2(p.x+614.4,1843.2-p.y)/2457.6,ux=float2(dx.x,-dx.y)/2457.6,uy=float2(dy.x,-dy.y)/2457.6;
 float3 base=lin(tB.SampleGrad(samplertB,uv,ux,uy).rgb);float4 q1=t1.SampleGrad(samplert1,uv,ux,uy);float3 d1=(q1.rgb-.5)*5.;float ds=(q1.a-.5)*5.;float2 d2=t2.SampleGrad(samplert2,uv,ux,uy).rg;float3 eco=worldDetail(p,1.);float4 trail=tTrail.SampleLevel(samplertTrail,detailCoord(p),0.);
 float4 n1=nz(p*3.1,3.1),n2=nz(p.yx*.62+31.,.62),n3=nz(p*17.,17.);float e=max(.03,(abs(dx.x)+abs(dy.x)+abs(dx.y)+abs(dy.y))*.5);float r=(n1.r-.5)*.34+(n3.g-.5)*.16;
 // shares: street, setts, paving, loose, grown over
 float a=smoothstep(-e,e,d1.r+(n3.r-.5)*.03),c=smoothstep(-e,e,ds)*(1.-a),v=smoothstep(-e*1.5,e*1.5,d1.g+r*.30)*(1.-a)*(1.-c),l=smoothstep(-.10-e*2.,.10+e*2.,d1.b+r*1.3)*(1.-a)*(1.-c)*(1.-v);
 float outer=max(abs(p.x-500.)-1000.,max(-500.-p.y,p.y-(_BfSouthArea.z>_BfSouthArea.x?1525.:1500.)));
 if(_BfSouthArea.z>_BfSouthArea.x){
  float south=max(max(_BfSouthArea.x-p.x,p.x-_BfSouthArea.z),max(_BfSouthArea.y-p.y,p.y-_BfSouthArea.w));
  outer=min(outer,south);
 }
 float skirt=smoothstep(0.,24.,outer);a*=1.-skirt;c*=1.-skirt;v*=1.-skirt;l*=1.-skirt;float w=max(0.,1.-a-c-v-l);
 float shelter=opt.y>.5?tG.SampleLevel(samplertG,detailCoord(p),0.).g:0.,ao=lerp(1.,d2.g,.85)*(1.-.35*shelter);
 float2 none=float2(1.,0.),rim=(tPave.SampleLevel(sampler_LinearClamp,uv,0.).gb-.50196)*6.;int turn=(int)Way(uv),rust=rim.y>0.?2:rim.x>0.?1:0;float kerb=min(abs(rim.x)+(rust==2?9.:0.),abs(rim.y));      // direction of the stones; 1 red clinker, 2 running track; metres to the border between two kinds of stones
 if(rust==2){a=saturate(a+v+c);v=0.;c=0.;w=max(0.,1.-a-l);}
 float2 lay;sincos(turn*.0872665,lay.y,lay.x);
 if(vK>1.5){ // sides of kerbs and ramps
  float2 q=float2(abs(N.x)>abs(N.z)?p.y:p.x,vW.y),qx=float2(abs(N.x)>abs(N.z)?dx.y:dx.x,wx.y),qy=float2(abs(N.x)>abs(N.z)?dy.y:dy.x,wy.y);Layer s=Take(16,q,qx,qy,none,.6);float3 t=s.a*(.66+.30*n1.g)*float3(.92,.94,.95);G(t,normalize(N+float3(s.n.x,0.,s.n.z)*.5),.88,.04,ao*s.ao,0.);return;}
 Layer L[5];float W[5]={a,c,v,l,w};float2 P=p;
 // ---- streets
 [unroll]for(int z=0;z<5;z++){L[z].a=0.;L[z].h=0.;L[z].n=0.;L[z].r=.9;L[z].ao=1.;}
 float4 axis=tRoad.SampleLevel(samplertRoad,detailCoord(p)*float2(1.,.8),0.);float wear=0.,half_=axis.b*5.93023,side=length((axis.rg*255.-128.)*.05),fit=smoothstep(.15,.88,axis.a);
 if(a>.004){
  Layer s=Loose(0,p,dx,dy,1.);float old=smoothstep(.44,.60,nz(p*.071+9.,.071).r*.6+n2.g*.4);if(old>.002)s=Blend(s,Take(1,p,dx,dy,float2(.8,.6),1.),old*.75);
  if(rust==2){s=Take(0,p*1.9,dx*1.9,dy*1.9,none,1.);float g=dot(s.a,(float3).333)/.100;s.a=float3(.235,.060,.042)*(.55+.45*g)*(.88+.24*nz(p*.11,.11).r);s.r=.92;L[0]=s;}else{
  float crack=smoothstep(.56,.68,nz(p*.13+55.,.13).g*.65+nz(p*.021,.021).b*.35)*(1.-far)*(1.-.7*smoothstep(3.43,3.94,half_));if(crack>.01)s=Blend(s,Take(2,p,dx,dy,float2(.6,-.8),1.),crack);
  float lane=clamp(half_*.5,1.22,1.68);wear=(1.-smoothstep(.10,.46,abs(abs(side-lane)-.76+.06*(n2.r-.5))))*fit;s.a*=1.-.10*wear;s.r-=.10*wear;float middle=(1.-smoothstep(.0,.55,abs(side-lane)))*fit;s.a*=1.-.10*middle;       // wheels polish, oil drips between them
  float dust=1.-smoothstep(0.,.55,d1.r+(n1.b-.5)*.35);s.a=lerp(s.a,float3(.155,.135,.100)*(.6+.8*n3.g),dust*.45);s.a*=.90+.20*nz(p*.031,.031).r;
  s.a=roadFixtures(s.a,p,e*.7,n3.g);L[0]=s;}
 }
 // ---- setts
 if(c>.004){float2 q=p+Deep(7,p,dx,dy,lay,1.,V,dist);L[1]=Take(7,q,dx,dy,lay,1.);L[1].r=lerp(L[1].r,.62,.4);}
 // ---- pavements and yards
 if(v>.004){
  float ty=d2.r;int i=rust==1?8:ty<.2?3:ty>.55?5:4;if(i==3&&tQ.SampleLevel(samplertQ,floor(p/46.)*7.3/256.,0.).r>.5)i=6;float2 q=p+Deep(i,p,dx,dy,lay,1.,V,dist);L[2]=Take(i,q,dx,dy,lay,1.);
  float3 t=base/max(dot(base,float3(.2126,.7152,.0722)),.02);if(i!=8)L[2].a*=lerp((float3)1.,clamp(t,.7,1.4),.35);L[2].a*=.84+.32*nz(p*.053+3.,.053).g;
  float joint=saturate((.42-L[2].h)*3.2),green=joint*smoothstep(.35,.75,eco.g*.5+n2.r*.35+(1.-smoothstep(0.,.8,d1.g))*.5);L[2].a=lerp(L[2].a,float3(.038,.055,.018),green*.75*(1.-far*.6));L[2].a*=1.-.16*(1.-smoothstep(.02,.30,d1.g));
 }
 float row=(1.-smoothstep(.055-e,.055+e,kerb))*saturate(1.6-e*12.);
 if(row>.01){int y=rust==2?0:2;Layer k=Take(16,p,dx,dy,none,.6);k.a*=(.60+.26*n1.g)*(1.-.45*smoothstep(.040,.055,kerb));L[y].a=lerp(L[y].a,k.a,row);L[y].h=lerp(L[y].h,.75,row);L[y].n=lerp(L[y].n,k.n*.5,row);L[y].r=lerp(L[y].r,.86,row);L[y].ao=lerp(L[y].ao,k.ao,row);}
 // ---- gravel, sand
 if(l>.004){bool sand=base.r>.19;L[3]=Loose(sand?10:9,p,dx,dy,1.);L[3].a*=.82+.34*n2.g;L[3].a=lerp(L[3].a,L[3].a*clamp(base/max(dot(base,(float3).333),.02),.6,1.5),.35);}
 // ---- lawns, forest floor
 if(w>.004){
  float wood=smoothstep(.35,.72,max(d2.r,eco.g*.77)*smoothstep(.15,.8,-d1.g)+(n1.b-.5)*.5);Layer s;s.a=0.;s.h=0.;s.n=0.;s.r=.9;s.ao=1.;float3 green=MeadowTint(p);
  if(wood<.99){s=Loose(11,p,dx,dy,1.);s.a=s.a/float3(.058,.082,.024);s.a=green*lerp((float3)dot(s.a,(float3).333),s.a,.5);float edge=max(max(d1.g,d1.r),d1.b);float bare=saturate(smoothstep(-.50,-.02,edge+(n3.r-.5)*.35)*.55+smoothstep(.60,.80,nz(p*.17+77.,.17).r*.7+n1.g*.3)*.6);if(bare>.01)s=Blend(s,Loose(12,p,dx,dy,1.),bare);
   float near=1.-smoothstep(_BfLawn*.55,_BfLawn*.98,dist);s.a*=lerp(1.12,.95,near*(1.-bare*.7));s.ao*=lerp(1.,.90,near);s.r=.95;}
  if(wood>.01){Layer f=Loose(13,p,dx,dy,1.);f=Blend(f,Take(14,p,dx,dy,float2(.8,-.6),1.),smoothstep(.45,.70,n2.b*.5+nz(p*.09,.09).g*.5)*.9);f.a*=.85+.35*n1.g;if(wood>.99)s=f;else s=Blend(s,f,wood);}
  L[4]=s;
 }
 // ---- the higher one wins where two of them meet
 float top=0.;[unroll]for(int i0=0;i0<5;i0++)top=max(top,W[i0]>.004?W[i0]*(.45+L[i0].h):0.);top-=.10;float sum=0.;float3 alb=0.,nn=0.;float ro=0.,tao=0.;[unroll]for(int i1=0;i1<5;i1++){float k=W[i1]>.004?max(W[i1]*(.45+L[i1].h)-top,0.):0.;k=lerp(k,W[i1],saturate(e*3.-.2));sum+=k;alb+=L[i1].a*k;nn+=L[i1].n*k;ro+=L[i1].r*k;tao+=L[i1].ao*k;}
 alb/=sum;nn/=sum;ro/=sum;tao/=sum;
 // ---- paths through the woods
 float tf=trail.r*(1.-smoothstep(-.4,.02,max(max(d1.r,d1.g),ds)))*(1.-skirt);
 if(tf>.004&&d1.b>-.96){
  float wid=max(.36,trail.g*2.5),wav=(n2.g-.5)*.19+(n1.r-.5)*.14+(n3.b-.5)*.07,m=d1.b+wav,amount=tf*smoothstep(-.69-e,-.18+e,m),foot=smoothstep(-.065-e,.53*wid+e,m),track=smoothstep(1.02,1.43,wid)*(1.-smoothstep(1.94,2.4,wid)),off=max(0.,wid-d1.b),rut=1.-smoothstep(.084-e,.265+e,abs(off-min(wid*.53,.76)-(n2.b-.5)*.077+wav*.26)),tread=lerp(foot,foot*(.20+.80*rut),track),wet=smoothstep(.42,.79,.45*n2.b+.3*n1.r+.25*trail.a);
  Layer s=Loose(10,p,dx,dy,1.);s.a*=lerp(float3(.50,.46,.40),float3(.92,.90,.84),tread)*(1.-wet*.35);s=Blend(s,Loose(13,p,dx,dy,1.),saturate((1.-tread)*.85));float grass=track*(1.-smoothstep(.02,.36+e,off))*smoothstep(.3,.72,n1.b*.4+n2.r*.6);s.a=lerp(s.a,MeadowTint(p)*.8,grass*.8);
  alb=lerp(alb,s.a*(1.-.15*track*rut),amount);nn=lerp(nn,s.n,amount);ro=lerp(ro,.9-.35*wet,amount);tao=lerp(tao,s.ao,amount);
 }
 // ---- in front of REWE: posts stand in shade, wheels of trolleys polish
 if(vW.x>171.&&vW.x<273.&&vW.z>-363.&&vW.z<-308.){float2 d=vW.xz-float2(231.9,-323.94),q=float2(dot(d,float2(.97499,.22225)),dot(d,float2(-.22225,.97499)));if(q.y>-6.&&q.y<0.&&abs(q.x)<7.){float2 g=abs(q-(q.x<-1.5?float2(-5.45,-4.555):float2(2.38,-4.52)));float foot=length(max(0.,g-float2(.32,.24))),bin=min(length(q-float2(-3.76,-1.54)),length(q-float2(1.57,-1.82)));ao*=.55+.45*smoothstep(0.,.38,min(foot,bin-.14));}}
 float k=lerp(1.,.25,far);float3 n=normalize(N+float3(nn.x,0.,nn.z)*1.05*k);float hard=saturate(a+c*.8+v*.55),pool=hard>.05?smoothstep(.535,.60,nz(p*.31+float2(17.,4.),.31).r*.55+nz(p*.93+float2(3.,51.),.93).g*.45)*smoothstep(0.,.35,hard)*(1.-shelter*.8):0.;
 G(alb,n,clamp(ro,.25,1.),.036,ao*tao,float2(hard,pool));
}
#endif
