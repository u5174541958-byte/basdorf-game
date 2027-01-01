// Street lamps, doors, signs, strings of lights. The town is divided into squares of 10 m, each with the list of the lamps that reach it.
// Every street lamp knows how far its light gets in 64 directions, so that houses throw shadows.
Texture2D<float4> tCity;
float4 City(int i){return tCity.Load(int3(i&255,i>>8,0));}
float Blocked(int o,int b){b&=63;return City(o+(b>>2))[b&3];}
int2 LampList(float3 p){int2 t=int2(floor((p.xz+640.)*.1));if(any(t<0)||any(t>255))return 0;return int2(tCity.Load(int3(t,0)).xy);}
/// direction to lamp and its light at the place p (divided by pi); false = does not reach
bool LampAt(float3 p,int slot,out float3 L,out float3 c){
 L=float3(0.,1.,0.);c=0.;float4 src=City(slot);int kind=(int)src.w;L=src.xyz-p;float r2=dot(L,L);
 if(kind==32){
  float4 e=City(slot+1);if(r2>=e.x*e.x)return false;L/=sqrt(r2+.002);float f=1.-r2/(e.x*e.x);f*=f;if(e.w>=0.)f*=smoothstep(-.16,.03,dot(p.xz-src.xz,float2(cos(e.w),sin(e.w))));
  float3 t=float3(GMod(floor(e.y/65536.),256.),GMod(floor(e.y/256.),256.),GMod(e.y,256.))/255.;c=t*t*e.z*f*.5/(r2+1.1);return true;
 }
 float reach=kind==5||kind==7?24.:kind<7||kind==18?17.:kind<=9||kind==19?6.:kind==12||kind==14?15.:10.;if(r2>=reach*reach)return false;
 float r=sqrt(r2+.004);L/=r;float fall=1.-r2/(reach*reach);fall*=fall;
 if(kind<8){
  if(L.y<-.28)return false;if(kind!=6)fall*=smoothstep(-.05,.28,L.y);
  if(r>1.){float a=atan2(-L.z,-L.x+.00001)*10.185916;int o=(int)City(slot+1).x,k=(int)floor(a);float d=length(src.xz-p.xz),u=Blocked(o,k),v=Blocked(o,k+1);fall*=1.-.98*lerp(smoothstep(u+.07,u+.73,d),smoothstep(v+.07,v+.73,d),frac(a));}
 }
 if(kind>=12)fall*=smoothstep(-.05,.48,L.y);if(kind==15)fall*=smoothstep(-.71,-.32,dot(src.xz-p.xz,float2(.97499,.22225)));
 float power=kind==15?21.:kind==12?57.:kind==13?26.:kind==14?108.:kind==5?208.:kind==7?173.:kind==1?28.:kind==6?35.:kind<7?89.:kind==8?3.7:kind==9?4.6:kind==10?16.:8.;
 float3 col=kind==9?float3(1.,.049,.021):kind==11?float3(1.,.62,.12):kind==5||kind==6||kind==1?float3(1.,.59,.248):kind==7||kind==13?float3(.86,.917,1.):kind==10?float3(1.,.83,.56):kind==15?float3(1.,.59,.208):float3(1.,.775,.489);
 if(kind==7&&src.x>165.&&src.x<300.&&src.z<-327.&&src.z>-401.)col=lerp(float3(.96,.94,.86),float3(1.,.72,.35),step(-370.,src.z));
 if(kind==10&&src.z>650.&&src.z<660.&&src.x<-140.)power=1.15;
 if(kind==16||kind==17||kind==19){
  float2 axis=kind==16?float2(.32178,.94681):float2(.94766,-.31934);fall*=smoothstep(-.765,-.49,dot(p.xz-src.xz,axis))*smoothstep(.15,.83,L.y);
  power=kind==16?19.:kind==17?19.5:5.2;col=kind==16?float3(1.,.82,.52):kind==17?float3(1.,.727,.352):float3(1.,.457,.114);
 }
 if(kind==18){power=136.;col=src.x>-145.?float3(1.,.562,.207):float3(1.,.835,.564);}
 power*=.5;c=col*fall*power/(r2+(kind<8?10.:4.));return true;          // about ten lux on the road below a street lamp
}
void Lamps(float3 w,float3 n,float3 V,float3 dif,float3 f0,float ro,float ao,inout float3 d,inout float3 s){
 int2 l=LampList(w);float k=_BfSky.x*lerp(.28,1.,ao);if(l.y<1)return;
 [loop]for(int j=0;j<min(l.y,40);j++){float3 L,c;if(!LampAt(w,l.x+j*2,L,c))continue;c*=k;d+=c*dif*.05;Shine(n,V,L,dif,f0,ro,.03,d,s,c);}
}
/// light of the lamps in the air at p, seen from direction v
float3 LampAir(float3 p,float3 v,float g){int2 l=LampList(p);float3 s=0.;[loop]for(int j=0;j<min(l.y,24);j++){float3 L,c;if(LampAt(p,l.x+j*2,L,c))s+=c*(.25+Glow(dot(v,L),g)*.5);}return s*_BfSky.x;}
