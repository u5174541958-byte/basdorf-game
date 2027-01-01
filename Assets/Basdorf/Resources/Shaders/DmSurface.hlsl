// Generated from the shaders of the browser edition by tools/unity/shaders. Change them there and run mkunity.py again.
#include "Basdorf.hlsl"
Texture2D products;SamplerState samplerproducts;
Texture2D labels;SamplerState samplerlabels;
Texture2D shade;SamplerState samplershade;
static float3 P;
static float3 N;
static float3 A;
static float3 V;
static int leaf;
static float2 tex;
static int kind;
static float4 o;
static float4 gA;
static float4 gN;
static float4 gM;
static float4 gE;
static float2 gW;
Texture2D tEye;
/// the sales floors were painted with their own light: this is what the film curve and its saturation (Lens.shader, last step) turn back into exactly that picture
float3 indoor(float3 l){l=min(saturate(l*1.06),.985);float3 y=lerp(.2*pow(max(l,1e-5)/.2,.769),l,smoothstep(0.,.2,l));y=lerp(y,.48-.52*log((1.-l)/.52),step(.48,l));float g=dot(y,float3(.2126,.7152,.0722));return max(g+(y-g)/1.15,0.)/clamp(tEye.Load(int3(0,0,0)).r,.1,8.);}
static const float3 ZEN=float3(.235,.325,.47),HOR=float3(.49,.555,.65),GND=float3(.195,.161,.116);
float darkness(){return bfDark();}
static float SHEEN=1.;
void G(float3 a,float3 nn,float r,float f,float metal,float open,float3 e,float kind,float mask,float alpha){gA=float4(a,open);gN=float4(nn,r);gM=float4(metal,f,kind,mask);gE=float4(e,alpha);}
float rand(float2 v){float3 a=frac(v.xyx*.1031);a+=dot(a,a.yzx+33.33);return frac((a.x+a.y)*a.z);}
float grain(float2 p){float2 f=frac(p);f=f*f*(3.-2.*f);float2 i=floor(p);return lerp(lerp(rand(i),rand(i+float2(1,0)),f.x),lerp(rand(i+float2(0,1)),rand(i+1.),f.x),f.y);}
float3 bumpG(float3 N,float3 a,float3 b,float2 s,float2 t,float2 m,float k){float3 A=cross(b,N),B=cross(N,a);float3 T=A*s.x+B*t.x,U=A*s.y+B*t.y;float i=max(dot(T,T),dot(U,U));if(i<1e-12)return N;i=rsqrt(i);return normalize(N-(T*m.x+U*m.y)*i*k);}
void Main(){
float3 _dxP=ddx(P),_dyP=ddy(P);float2 _dxtex=ddx(tex),_dytex=ddy(tex);
float3 n=normalize(N);
float3 v=normalize(V);
float3 r=reflect(-v,n);
bool outdoorLeaf=leaf!=0&&kind!=8&&(leaf==2?P.x+V.x>9.92:P.x+V.x< -9.92);
if(kind>=14||outdoorLeaf){float3 wp=float3(263.27209+.22225*P.x+.97499*P.z,-.56+P.y,-399.96909-.97499*P.x+.22225*P.z);float3 wn=normalize(float3(.22225*n.x+.97499*n.z,n.y,-.97499*n.x+.22225*n.z));if(dot(n,v)<0.){wn=-wn;}float3 albedo=A;if(kind==16||kind==17){float2 _g0x,_g0y;{float3 _sP=P;float2 _stex=tex;P=_sP+_dxP;tex=_stex+_dxtex;{_g0x=tex;}P=_sP+_dyP;tex=_stex+_dytex;{_g0y=tex;}P=_sP;tex=_stex;}albedo*=products.SampleGrad(samplerproducts,tex,(_g0x-(tex)),(_g0y-(tex))).rgb;}if(kind==20){float2 grid=float2((P.x+10.36)/2.96,(P.y-3.13)/.395);float2 edge=.5-abs(frac(grid)-.5);float2 _g1x,_g1y;{float3 _sP=P;float2 _stex=tex;P=_sP+_dxP;tex=_stex+_dxtex;{float2 grid=float2((P.x+10.36)/2.96,(P.y-3.13)/.395);_g1x=grid;}P=_sP+_dyP;tex=_stex+_dytex;{float2 grid=float2((P.x+10.36)/2.96,(P.y-3.13)/.395);_g1y=grid;}P=_sP;tex=_stex;}float2 aa=max(((float2)(.001)),(abs((_g1x-(grid)))+abs((_g1y-(grid)))));float2 seam=1.-smoothstep(((float2)(.0)),aa+float2(.004,.012),edge);float3 _gc18albedo=albedo;albedo*=float3(1.,.959,.924)*(.93+.076*rand(floor(grid))-.323*max(seam.x,seam.y));}float3 _gc19albedo=albedo;if(kind==19){float3 _gc20albedo=albedo;albedo*=.65+.49*grain(P.xz*36.+P.y*11.);}float metal=kind==15?.59:0.;float3 res=((float3)(0.));float3 _gc23res=res;if(outdoorLeaf){float3 _gc24res=res;res+=albedo*float3(.143,.126,.094)*smoothstep(0.,2.34,P.y);}if(kind==17){res+=albedo*(.043+darkness()*.52);}if(kind==18){res+=albedo*(.19+darkness()*4.8);}G(albedo,wn,kind==15?.34:.72,.04,metal,1.,res,0.,1.,1.);return;}
float nv=abs(dot(n,v));
float f=pow(1.-min(nv,1.),4.);
float3 col=A;
float3 emit=((float3)(0.));
float alpha=1.;
float spec=0.;
float2 grid=float2((P.x+8.67)/1.925,(P.z-1.01)/2.02);
float2 g=frac(grid+.5)-.5;
float pool=exp(-4.*dot(g,g));
float wall=max(abs(P.x/9.58),abs((P.z-22.5)/22.5));
float3 lighting=lerp(float3(1.,.943,.873),float3(.865,.925,1.),smoothstep(30.,36.,P.z));
lighting*=(.488+.235*pool+.078*n.y-.116*abs(n.x))*(1.-.174*smoothstep(.86,1.,wall))*(.64+.36*smoothstep(0.,.74,P.y)+.36*step(.95,n.y)*(1.-smoothstep(0.,.74,P.y)));
lighting+=float3(.053,.073,.095)*exp(-.31*abs(P.z-9.4));
lighting+=float3(.131,.148,.166)*(1.-darkness())*(1.-smoothstep(.0,7.2,P.x+10.3))*(1.-step(32.45,P.z));
if(n.y<-.93&&P.y>3.64){float2 tile=frac((P.xz+.3)/.606);lighting*=.99-.11*(1.-smoothstep(.002,.012,min(tile.x,tile.y)));}
float _gc48alpha=alpha;
if(kind==1){float2 _g2x,_g2y;{float3 _sP=P;float2 _stex=tex;P=_sP+_dxP;tex=_stex+_dxtex;{_g2x=float2((P.x+11.)/22.,(P.z+5.)/51.);}P=_sP+_dyP;tex=_stex+_dytex;{_g2y=float2((P.x+11.)/22.,(P.z+5.)/51.);}P=_sP;tex=_stex;}float ao=shade.SampleGrad(samplershade,float2((P.x+11.)/22.,(P.z+5.)/51.),(_g2x-(float2((P.x+11.)/22.,(P.z+5.)/51.))),(_g2y-(float2((P.x+11.)/22.,(P.z+5.)/51.)))).r;float noise=grain(P.xz*93.);float2 div=abs(frac(P.xz/1.206)-.5);float grout=smoothstep(.494,.5,max(div.x,div.y))*(1.-smoothstep(4.,12.,length(V)));float3 _gc53col=col;col*=ao*(.903+.105*noise+.067*grain(P.xz*24.)-.091*smoothstep(.75,.96,noise)-.134*grout);float2 q=P.xz+r.xz*3.57/max(.05,r.y);float2 a=frac((q+float2(8.67,-1.01))/float2(1.925,2.02)+.5)-.5;float _gc56spec=spec;spec=(.012+.046*f+.084*exp(-82.*dot(a,a)))*ao;} else {float _gc57alpha=alpha;if(kind==2){float2 xy=abs(n.y)>.6?P.xz:float2(P.x+P.z,P.y);float3 _gc59col=col;col*=.79+.24*grain(xy*float2(2.6,64.))+.11*sin(41.*xy.y+3.*grain(xy*float2(1.7,22.)));} else {float _gc60alpha=alpha;if(kind==3||kind==4){float2 _g3x,_g3y;{float3 _sP=P;float2 _stex=tex;P=_sP+_dxP;tex=_stex+_dxtex;{_g3x=tex;}P=_sP+_dyP;tex=_stex+_dytex;{_g3y=tex;}P=_sP;tex=_stex;}col*=products.SampleGrad(samplerproducts,tex,(_g3x-(tex)),(_g3y-(tex))).rgb;lighting=kind==4?float3(.964,.987,1.):float3(.93,.919,.89)*(.794+.157*pool);spec=.027*f;} else {float _gc64alpha=alpha;if(kind==5){float2 _g4x,_g4y;{float3 _sP=P;float2 _stex=tex;P=_sP+_dxP;tex=_stex+_dxtex;{_g4x=tex;}P=_sP+_dyP;tex=_stex+_dytex;{_g4y=tex;}P=_sP;tex=_stex;}col*=labels.SampleGrad(samplerlabels,tex,(_g4x-(tex)),(_g4y-(tex))).rgb;lighting=((float3)(1.08));} else {float _gc67alpha=alpha;float3 _gc67col=col;float3 _gc67emit=emit;if(kind==6){emit=col;col*=.13;} else {float _gc70alpha=alpha;float3 _gc70col=col;if(kind==7||kind==13){spec=.018+.109*f+.34*pow(max(0.,dot(r,normalize(float3(.25,1.,-.14)))),21.);lighting+=.109*n.y;if(kind==13){lighting*=.77+.31*max(0.,dot(n,normalize(float3(-.7,.56,-.38))));spec+=.126*pow(max(0.,cos(6.*r.x+2.1*r.z)),39.)*(1.-abs(n.y));}} else {float _gc76alpha=alpha;float3 _gc76col=col;if(kind==8){float strip=pow(max(0.,cos(4.*r.x+P.z)),35.);float _gc78alpha=alpha;alpha=.062+.32*f+.083*strip;float3 _gc79col=col;col=lerp(float3(.41,.671,.816),((float3)(1.)),strip);lighting=((float3)(1.));} else {float3 _gc81col=col;if(kind==10){float3 _gc82col=col;col*=.89+.13*grain(P.xz*140.);}}}}}}}}
if(kind==0&&n.y<-.92&&P.y>3.5){lighting+=float3(.14,.123,.1)*exp(-32.*dot(g,g));}
float3 _gc85col=col;
if(kind==10){float3 _gc86col=col;col*=.91+.083*cos(P.z*284.);}
float3 lit_=col*lighting+emit+((float3)(spec));
lit_=lerp(lit_,float3(.42,.41,.395),min(.09,length(V)*.0023));
G(((float3)(0.)),float3(0.,1.,0.),1.,0.,0.,1.,indoor(lit_),6.,1.,alpha);
}
