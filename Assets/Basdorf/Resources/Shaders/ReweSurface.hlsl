// Generated from the shaders of the browser edition by tools/unity/shaders. Change them there and run mkunity.py again.
#include "Basdorf.hlsl"
Texture2D forecourt;SamplerState samplerforecourt;
Texture2D products;SamplerState samplerproducts;
Texture2D food;SamplerState samplerfood;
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
bool outdoorLeaf=leaf!=0&&kind!=8&&(leaf==3?P.x+V.x>29.87:P.z+V.z>(leaf==1?33.35:39.13));
if(kind>=14||outdoorLeaf){float3 wp=float3(231.9+.97499*P.x-.22225*P.z,1.04+P.y,-323.94+.22225*P.x+.97499*P.z);float3 wn=normalize(float3(.97499*n.x-.22225*n.z,n.y,.22225*n.x+.97499*n.z));if(dot(n,v)<0.){wn=-wn;}float3 albedo=A;if(kind==16||kind==17){float2 _g0x,_g0y;{float3 _sP=P;float2 _stex=tex;P=_sP+_dxP;tex=_stex+_dxtex;{_g0x=tex;}P=_sP+_dyP;tex=_stex+_dytex;{_g0y=tex;}P=_sP;tex=_stex;}albedo*=forecourt.SampleGrad(samplerforecourt,tex,(_g0x-(tex)),(_g0y-(tex))).rgb;}float3 _gc13albedo=albedo;if(kind==19){float3 _gc14albedo=albedo;albedo*=.65+.49*grain(P.xz*36.+P.y*11.);}float metal=kind==15?.59:0.;float3 res=((float3)(0.));float3 _gc17res=res;if(outdoorLeaf){float3 _gc18res=res;res+=albedo*float3(.143,.126,.094)*smoothstep(0.,2.34,P.y);}if(kind==17){res+=albedo*darkness()*1.32;}if(kind==18){if(P.x< -41.9&&P.x> -42.22&&P.z>17.&&P.z<31.){res+=float3(6.7,3.54,.73)*(.04+darkness());} else {res+=albedo*(.19+darkness()*4.8);}}G(albedo,wn,kind==15?.34:.72,.04,metal,1.,res,0.,1.,1.);return;}
float nv=abs(dot(n,v));
float f=pow(1.-min(nv,1.),4.);
float3 col=A;
float3 emit=((float3)(0.));
float alpha=1.;
float spec=0.;
float wall=max(abs((P.x-1.6)/27.7),abs((P.z-22.1)/16.85));
if(P.x< -26.01){wall=max(abs((P.x+33.58)/7.57),abs((P.z-19.25)/13.98));}
float pool=.5+.5*cos(P.x*1.7952)*cos(P.z*1.12199);
float illumination=.57+.31*pool+.19*max(n.y,0.)-.24*max(-n.y,0.);
illumination*=.91+.135*max(dot(n,normalize(float3(.4,.83,-.31))),0.);
illumination*=1.-.26*smoothstep(.72,1.0,wall)*step(5.5,P.z);
illumination+=.07*max(0.,sin(P.z*1.12));
illumination*=lerp(.68,1.,smoothstep(.0,.63,P.y)+step(.96,n.y)*(1.-smoothstep(0.,.63,P.y)));
illumination*=1.-.36*smoothstep(4.4,6.6,P.y);
float3 lighting=float3(1.,.966,.914)*illumination;
if(P.z<5.3){lighting*=.78+.22*smoothstep(.15,4.,P.z);}
float _gc46alpha=alpha;
if(kind==1){float2 st=P.xz/float2(.326,.646);st.y+=.5*GMod(floor(st.x),2.);float2 g=abs(frac(st)-.5);float2 _g1x,_g1y;{float3 _sP=P;float2 _stex=tex;P=_sP+_dxP;tex=_stex+_dxtex;{_g1x=P.xz;}P=_sP+_dyP;tex=_stex+_dytex;{_g1y=P.xz;}P=_sP;tex=_stex;}float2 w=max((abs((_g1x-(P.xz)))+abs((_g1y-(P.xz))))/float2(.326,.646),((float2)(.001)));float2 seam=1.-smoothstep(((float2)(.0)),w*.67+float2(.006,.003),.5-g);float gr=max(seam.x,seam.y)*(1.-smoothstep(.1,.6,max(w.x,w.y)));float2 _g2x,_g2y;{float3 _sP=P;float2 _stex=tex;P=_sP+_dxP;tex=_stex+_dxtex;{_g2x=float2((P.x+42.)/74.,(P.z+1.)/42.);}P=_sP+_dyP;tex=_stex+_dytex;{_g2y=float2((P.x+42.)/74.,(P.z+1.)/42.);}P=_sP;tex=_stex;}float ao=shade.SampleGrad(samplershade,float2((P.x+42.)/74.,(P.z+1.)/42.),(_g2x-(float2((P.x+42.)/74.,(P.z+1.)/42.))),(_g2y-(float2((P.x+42.)/74.,(P.z+1.)/42.)))).r;float t=.89+.10*rand(floor(st))+.044*grain(P.xz*32.)+.027*grain(P.xz*110.);float3 _gc55col=col;col*=t*(1.-gr*.34)*ao;float2 q=P.xz+r.xz*(4.68/max(r.y,.06));float2 p=abs(frac((q+float2(0.,.5))/float2(3.5,5.6)+.5)-.5);float line_=exp(-p.x*p.x*300.)*(1.-smoothstep(.29,.49,p.y));float _gc59spec=spec;spec=(.03+.16*line_+.06*pow(1.-nv,3.))*ao*(1.-gr*.5)*(1.-smoothstep(6.,19.,length(V)));lighting*=1.-.22*smoothstep(.90,1.,wall)*step(5.3,P.z);} else {float _gc61alpha=alpha;float _gc61spec=spec;if(kind==2){float2 xy=abs(n.y)>.6?P.xz:float2(P.x+P.z,P.y);float3 _gc63col=col;col*=.79+.24*grain(xy*float2(2.6,64.))+.11*sin(41.*xy.y+3.*grain(xy*float2(1.7,22.)))+.09*grain(xy*float2(1.6,210.));} else {float _gc64alpha=alpha;float _gc64spec=spec;if(kind==3||kind==4){float2 _g3x,_g3y;{float3 _sP=P;float2 _stex=tex;P=_sP+_dxP;tex=_stex+_dxtex;{_g3x=tex;}P=_sP+_dyP;tex=_stex+_dytex;{_g3y=tex;}P=_sP;tex=_stex;}float2 _g4x,_g4y;{float3 _sP=P;float2 _stex=tex;P=_sP+_dxP;tex=_stex+_dxtex;{_g4x=tex;}P=_sP+_dyP;tex=_stex+_dytex;{_g4y=tex;}P=_sP;tex=_stex;}float3 t=kind==3?products.SampleGrad(samplerproducts,tex,(_g4x-(tex)),(_g4y-(tex))).rgb:food.SampleGrad(samplerfood,tex,(_g3x-(tex)),(_g3y-(tex))).rgb;col*=t;lighting=float3(.99,.977,.95)*(.74+.17*pool);spec=.022*f;} else {float _gc69alpha=alpha;float _gc69spec=spec;if(kind==5){float2 _g5x,_g5y;{float3 _sP=P;float2 _stex=tex;P=_sP+_dxP;tex=_stex+_dxtex;{_g5x=tex;}P=_sP+_dyP;tex=_stex+_dytex;{_g5y=tex;}P=_sP;tex=_stex;}col*=labels.SampleGrad(samplerlabels,tex,(_g5x-(tex)),(_g5y-(tex))).rgb;lighting=((float3)(1.03));} else {float _gc72alpha=alpha;float _gc72spec=spec;if(kind==6){emit=col;col*=.13;} else {float _gc75alpha=alpha;float _gc75spec=spec;if(kind==7){float h=pow(max(0.,dot(r,normalize(float3(.25,1.,-.14)))),16.);float _gc77spec=spec;spec=.045+.22*f+.18*h+.014*grain(P.xy*36.);} else {float _gc78alpha=alpha;if(kind==8){float2 q=P.xz+r.xz*(4.78-P.y)/max(abs(r.y),.16);float strip=pow(max(0.,cos(q.x*1.795)),45.);float _gc81alpha=alpha;alpha=.065+.31*f+.14*strip;float3 _gc82col=col;col=lerp(float3(.52,.72,.81),((float3)(1.)),strip);lighting=((float3)(1.));if(P.y>3.7&&(abs(P.z-4.935)<.03||P.x< -41.8)){float outside=step(0.,dot(n,v));float night=darkness();float sky=smoothstep(-.26,.66,r.y);float3 pane=lerp(float3(.274,.402,.506),float3(.72,.824,.894),sky);pane=lerp(pane,float3(.045,.083,.162),night);col=lerp(pane,float3(.91,.649,.365),outside*night*.31);alpha=.225+.18*outside+.25*f;}} else {if(kind==9){float3 _gc93col=col;col*=.79+.18*cos(P.x*44.);lighting*=1.36;} else {if(kind==10){float3 _gc96col=col;col*=.9+.08*grain(P.xz*150.)+.06*sin(P.z*620.);} else {if(kind==11){float3 _gc98col=col;col*=.88+.08*cos(94.*P.z);spec=.044+.119*f;} else {if(kind==12){float2 _g6x,_g6y;{float3 _sP=P;float2 _stex=tex;P=_sP+_dxP;tex=_stex+_dxtex;{_g6x=tex;}P=_sP+_dyP;tex=_stex+_dytex;{_g6y=tex;}P=_sP;tex=_stex;}col*=labels.SampleGrad(samplerlabels,tex,(_g6x-(tex)),(_g6y-(tex))).rgb;emit=col*.32;}}}}}}}}}}}
float3 _gc103col=col;
if(kind==13){float curve=1.-abs(n.y);float3 _gc105col=col;col*=.94+.08*grain(P.xz*82.);lighting=float3(1.,.96,.89)*(.31+.72*max(0.,dot(n,normalize(float3(-.25,.84,-.35)))));spec=.22*pow(max(0.,dot(n,normalize(v+float3(.29,.83,-.32)))),26.);}
float3 lit_=col*lighting+emit+((float3)(spec));
lit_=lerp(lit_,float3(.34,.32,.28),min(.11,length(V)*.0019));
G(((float3)(0.)),float3(0.,1.,0.),1.,0.,0.,1.,indoor(lit_),6.,1.,alpha);
}
