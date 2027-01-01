using System;
using System.Collections.Generic;

/// <summary>Sales floors of REWE and dm in town coordinates.</summary>
public static class ShopPlan {
 public static readonly double[][] ReweDoors={new[]{-31.5,33.35},new[]{-2.43,39.13},new[]{29.87,15.25}},DmDoors={new[]{-9.92,13.5},new[]{9.92,25.2},new[]{-9.92,39.1}};
 public static void ReweLocal(double x,double z,out double u,out double v){u=(x-231.9)*.97499+(z+323.94)*.22225;v=(z+323.94)*.97499-(x-231.9)*.22225;}
 public static void ReweWorld(double u,double v,out double x,out double z){x=231.9+.97499*u-.22225*v;z=-323.94+.22225*u+.97499*v;}
 public static void DmLocal(double x,double z,out double u,out double v){u=(x-263.27209)*.22225+(z+399.96909)*-.97499;v=(z+399.96909)*.22225-(x-263.27209)*-.97499;}
 public static void DmWorld(double u,double v,out double x,out double z){x=263.27209+.22225*u+.97499*v;z=-399.96909-.97499*u+.22225*v;}
 static double Rewe(double x,double z){
  if(x<180||x>266||z< -332||z> -275)return double.NaN;const double Y=1.04,D=-1.32;ReweLocal(x,z,out var u,out var v);
  if(Math.Abs(u+31.15)<.926&&v>-.72&&v<4.41)return Y-.032+.076*Math.Min(0,v-.4);
  if(u> -33.21&&u< -29.127&&v>.66&&v<4.463)return Y-.032;
  if(Math.Abs(v-15.25)<1.11&&u>29.4&&u<31.96)return Y-.152*Math.Max(0,u-30.53);
  if(u>=-41.2&&u< -26.02&&v>=5.22&&v<33.26||Math.Abs(u+31.5)<1.11&&v>=33&&v<34.07||Math.Abs(u+2.43)<1.11&&v>=38.9&&v<39.85)return Y;
  bool room=v>=5.24&&v<39.05&&u>-26.25&&u<29.55,lobby=Math.Abs(u-D)<1.94&&v>-.15&&v<5.55;return room||lobby||u>.45&&u<9.37&&v>.34&&v<5.45?Y:double.NaN;
 }
 static double Dm(double x,double z){
  if(x<255||x>315||z< -413||z> -375)return double.NaN;const double Y=-.56,D=-6.55;DmLocal(x,z,out var u,out var v);
  if(u> -10.37&&u< -9.48&&v>.08&&v<32.56)return Y;
  if(Math.Abs(u-D)<1.95&&v>=-1.42&&v<.09)return Y+.045*Math.Min(0,v+.08);
  if(Math.Abs(u)<9.61&&v>=.06&&v<45.21)return Y;
  if(Math.Abs(u)>9.41&&Math.Abs(u)<10.656)foreach(var d in DmDoors)if(Math.Abs(u-d[0])<1.15&&Math.Abs(v-d[1])<1.11)return Y;
  return double.NaN;
 }
 public static double Floor(double x,double z){double a=Rewe(x,z);return double.IsNaN(a)?Dm(x,z):a;}
}

/// <summary>Turns as quaternions x,y,z,w; the same order of operations as in the browser edition.</summary>
public struct Turn {
 public double x,y,z,w;public Turn(double x,double y,double z,double w){this.x=x;this.y=y;this.z=z;this.w=w;}
 public static Turn X(double a)=>new Turn(Math.Sin(a/2),0,0,Math.Cos(a/2));
 public static Turn Y(double a)=>new Turn(0,Math.Sin(a/2),0,Math.Cos(a/2));
 public static Turn Z(double a)=>new Turn(0,0,Math.Sin(a/2),Math.Cos(a/2));
 public static Turn Axis(double x,double y,double z,double t){double o=Math.Sin(t*.5);return new Turn(x*o,y*o,z*o,Math.Cos(t*.5));}
 public static Turn operator*(Turn a,Turn b)=>new Turn(a.w*b.x+a.x*b.w+a.y*b.z-a.z*b.y,a.w*b.y-a.x*b.z+a.y*b.w+a.z*b.x,a.w*b.z+a.x*b.y-a.y*b.x+a.z*b.w,a.w*b.w-a.x*b.x-a.y*b.y-a.z*b.z);
 public V3 Of(V3 v){double a=y*v.z-z*v.y+w*v.x,b=z*v.x-x*v.z+w*v.y,c=x*v.y-y*v.x+w*v.z;return new V3(v.x+2*(y*c-z*b),v.y+2*(z*a-x*c),v.z+2*(x*b-y*a));}
}
public struct V3 {
 public double x,y,z;public V3(double x,double y,double z){this.x=x;this.y=y;this.z=z;}
 public static V3 operator+(V3 a,V3 b)=>new V3(a.x+b.x,a.y+b.y,a.z+b.z);public static V3 operator-(V3 a,V3 b)=>new V3(a.x-b.x,a.y-b.y,a.z-b.z);public static V3 operator*(V3 a,double k)=>new V3(a.x*k,a.y*k,a.z*k);
 public double Dot(V3 b)=>x*b.x+y*b.y+z*b.z;public double Length=>Math.Sqrt(x*x+y*y+z*z);
}

/// <summary>Walking, driving, cameras, the figure and the car. A port of the browser edition without Unity types: same numbers, same feel.</summary>
public sealed class Game {
 public const double TAU=Math.PI*2,L=3.175,Rear=-1.587,Front=1.588,WheelR=.344,Wide=1.94;
 public sealed class Walker {public double x,y,z,vx,vy,vz,yaw,ph,sp,air,soon,late;public bool gr=true;}
 public sealed class Car {public double x,y,z,yaw,vx,vz,r,st,spin,pit,rol,ax,ay,v,thr,brk;public double[] w=new double[4];}
 /// <summary>One moving piece: model, place, turn. key: the same piece in the next picture; dyed: paint r g b (linear).</summary>
 public struct Actor {public string m;public V3 p;public Turn q;public double len,f;public bool glass,dyed;public int key,lod;public float r,g,b;}
 public struct Shot {public V3 p,f,focus;public double fov;}
 /// <summary>What the player wants this moment.</summary>
 public sealed class Wish {public double x,y,gas,brake;public bool run,hand;}
 public readonly Solid S;public readonly Wish wish=new Wish();public Walker p=new Walker();public Car c=new Car();
 public bool driving;public int view;public double yaw,pit,idle=9,d=5,zoom=1,rim,outT,time,bump,rpm=800,trip;public bool lights,follow=true;public string gear="P";
 public Func<double,double,double,bool> Inside;public double[][] limits;public double[] start,carStart;
 bool cpSet;V3 cp;double back;public double steerKey,turn0,held;
 static double Hyp(double a,double b)=>Math.Sqrt(a*a+b*b);static double Clamp(double v,double a,double b)=>v<a?a:v>b?b:v;static double Lerp(double a,double b,double t)=>a+(b-a)*t;static double Rad(double d)=>d*Math.PI/180;
 public static double Mv(double a,double b,double d)=>a<b?Math.Min(a+d,b):Math.Max(a-d,b);
 public static double Wrap(double a){a%=TAU;return a>Math.PI?a-TAU:a< -Math.PI?a+TAU:a;}
 static double E(double k)=>1-Math.Exp(-k);
 public Game(Solid s,double[][] limits,double[] start,double[] car){S=s;this.limits=limits;this.start=start;carStart=car;Inside=(x,z,m)=>{foreach(var r in limits)if(x>=r[0]-m&&x<=r[2]+m&&z>=r[1]-m&&z<=r[3]+m)return true;return false;};}
 public void Reset(){
  driving=false;p=new Walker{x=start[0],z=start[1],yaw=Rad(start[2])};p.y=S.Floor(p.x,p.z,99);c=new Car{x=carStart[0],z=carStart[1],yaw=Rad(carStart[2])};c.y=S.Ground(c.x,c.z);yaw=p.yaw;pit=Rad(9);d=5;idle=9;cpSet=false;way.Clear();
 }
 // ---- the place is kept between two games
 public double[] Note()=>new[]{driving?1:0,p.x,p.y,p.z,p.yaw,c.x,c.z,c.yaw,yaw,pit,view,lights?1:0};
 public bool Recall(double[] a){
  if(a==null||a.Length!=12)return false;foreach(var v in a)if(double.IsNaN(v)||double.IsInfinity(v))return false;if(!Inside(a[1],a[3],1)||!Inside(a[5],a[6],1))return false;double gy=S.Ground(a[1],a[3]);bool car=a[0]>.5;
  if(!car&&!S.Free(a[1],a[3],.2,Math.Max(a[2],gy)+.36,Math.Max(a[2],gy)+1.7))return false;
  p=new Walker{x=a[1],z=a[3],y=Math.Max(gy,a[2]),yaw=a[4]};c=new Car{x=a[5],z=a[6],yaw=a[7]};c.y=S.Ground(c.x,c.z);driving=car;if(!car)p.y=Math.Max(p.y,S.Floor(p.x,p.z,p.y+.37));yaw=a[8];pit=Clamp(a[9],Rad(-25),Rad(65));int v0=(int)a[10];view=driving&&v0==4?4:(v0%4+4)%4;lights=a[11]>.5;cpSet=false;return true;
 }
 void KeepIn(ref double qx,ref double qz,double x,double z,double m){
  if(Inside(qx,qz,m))return;rim=1.6;if(Inside(qx,z,m))qz=z;else if(Inside(x,qz,m))qx=x;else{qx=x;qz=z;}
  if(Inside(qx,qz,m))return;double n=1e18,u=qx,v=qz;foreach(var r in limits){double a=Clamp(qx,r[0]-m,r[2]+m),b=Clamp(qz,r[1]-m,r[3]+m),e=(a-qx)*(a-qx)+(b-qz)*(b-qz);if(e<n){n=e;u=a;v=b;}}qx=u;qz=v;
 }
 public double Dist=>Hyp(p.x-c.x,p.z-c.z);
 /// <summary>In and out of the car.</summary>
 public void Enter(){
  if(!driving){if(Dist>3.6)return;driving=true;view=3;yaw=c.yaw;pit=Rad(12);cpSet=false;steerKey=0;return;}
  if(Math.Abs(c.v)>=1)return;double fx=Math.Sin(c.yaw),fz=Math.Cos(c.yaw);
  foreach(var q in new[]{new[]{-1.45,.1},new[]{1.45,.1},new[]{-1.5,-1.6},new[]{1.5,-1.6},new[]{0,-3.1},new[]{0,3.1}}){double x=c.x+fz*q[0]+fx*q[1],z=c.z-fx*q[0]+fz*q[1],y=S.Ground(x,z);if(S.Free(x,z,.3,y+.36,y+1.75)){p=new Walker{x=x,z=z,y=y,yaw=c.yaw};c.vx=c.vz=0;driving=false;if(view==4)view=0;cpSet=false;return;}}
 }
 public void NextView(){view=(view+1)%(driving?5:4);cpSet=false;pit=Rad(view==3&&driving?12:8);if(view==3)yaw=driving?c.yaw:p.yaw;}
 public void Jump(){if(driving)return;if(p.gr){p.vy=5.1;p.gr=false;p.late=9;}else p.soon=.16;}
 public void TurnBy(double x,double y){yaw=Wrap(yaw+x);pit=Clamp(pit+y,Rad(view==3?driving?-25:-62:-26),Rad(view==3&&!driving?74:65));}
 public void Step(double dt){
  if(!driving){Walk(dt);c.thr=c.brk=0;c.st*=.9;CarStep(dt,0,1,0,1);}else Drive(dt);
  double s=p.x+p.y+p.z+p.vx+p.vz+c.x+c.y+c.z+c.vx+c.vz+c.yaw+yaw;if(double.IsNaN(s)||double.IsInfinity(s))Reset();
 }
 void Walk(double dt){
  double mx=wish.x,my=wish.y,m=Math.Min(1,Hyp(mx,my)),V=m*(wish.run?5.6:2.15);if(m>.02){double l=Hyp(mx,my);mx/=l;my/=l;}else V=0;
  double s=Math.Sin(yaw),k=Math.Cos(yaw),wx=(my*s+mx*k)*V,wz=(my*k-mx*s)*V,q=E(dt*(p.gr?11:2.2));p.vx+=(wx-p.vx)*q;p.vz+=(wz-p.vz)*q;
  double ox=p.x,oz=p.z,X=p.x+p.vx*dt,Z=p.z+p.vz*dt;if(S.Push(ref X,ref Z,.28,p.y+.36,p.y+1.74,out var hx,out var hz,out _)){double n=p.vx*hx+p.vz*hz;if(n<0){p.vx-=n*hx;p.vz-=n*hz;}}
  NotCar(ref X,ref Z,.28,p.y);double y0=p.y+.37,y1=p.y+1.74;
  if(S.Under(X,Z,y0,y1)&&!S.Under(ox,oz,y0,y1)){if(!S.Under(X,oz,y0,y1))Z=oz;else if(!S.Under(ox,Z,y0,y1))X=ox;else{X=ox;Z=oz;}}
  p.x=X;p.z=Z;KeepIn(ref p.x,ref p.z,ox,oz,0);
  double f=S.Floor(p.x,p.z,p.y+.37);
  if(p.gr){if(p.y-f<.40){double up=f-p.y;p.y=up>0?Math.Min(f,p.y+Math.Max(up*14*dt,1.6*dt)):Math.Max(f,p.y-Math.Max(-up*18*dt,1.6*dt));if(Math.Abs(up)<.004)p.y=f;p.y=Math.Max(p.y,S.Ground(p.x,p.z)-.05);}else{p.gr=false;p.vy=0;}}
  if(!p.gr){p.vy-=12*dt;p.y+=p.vy*dt;p.air+=dt;double c2=S.Floor(p.x,p.z,Math.Max(p.y,p.y-p.vy*dt)+(p.vy<=0?.36:.05));if(p.vy<=0&&p.y<=c2){p.y=c2;p.vy=0;p.gr=true;}}else{p.air=0;p.late=0;}
  p.soon=Math.Max(0,p.soon-dt);if(p.soon>0&&(p.gr||p.air<.11&&p.vy<=0&&!(p.late>1))){p.vy=5.1;p.gr=false;p.soon=0;p.late=9;}
  double mv=Hyp(p.x-ox,p.z-oz),sp=mv/dt;p.sp+=(sp-p.sp)*E(dt*12);if(m>.02&&Hyp(wx,wz)>.1){double t=Math.Atan2(wx,wz);p.yaw=Wrap(p.yaw+Wrap(t-p.yaw)*E(dt*12));}
  double R=Clamp((p.sp-2.2)/3,0,1);if(p.gr)p.ph=(p.ph+mv/Lerp(1.36,2.65,R)*TAU)%TAU;Stuck(dt,m>.02);
 }
 // ---- whoever walks for four seconds without getting on and has no way out goes back to the last open place
 readonly List<V3> way=new List<V3>();double wt,tryT,tryX,tryZ;
 bool Closed(double x,double z){
  const double s=.35;const int n=13,w=2*n+1;var seen=new bool[w*w];var Q=new List<int>{n*w+n};seen[Q[0]]=true;
  for(int h=0;h<Q.Count;h++){int i=Q[h]/w,j=Q[h]%w;if(i==0||j==0||i==w-1||j==w-1)return false;for(int a=0;a<4;a++){int di=a==0?1:a==1?-1:0,dj=a==2?1:a==3?-1:0,k=(i+di)*w+j+dj;if(seen[k])continue;seen[k]=true;double u=x+(i+di-n)*s,v=z+(j+dj-n)*s,y=S.Floor(u,v,p.y+.4);if(S.Free(u,v,.26,y+1.36,y+2.6)&&!S.Under(u,v,y+1.36,y+2.6))Q.Add(k);}}
  return true;
 }
 void Stuck(double dt,bool want){
  wt+=dt;if(wt>1){wt=0;if(p.gr){way.Add(new V3(p.x,p.y,p.z));if(way.Count>40)way.RemoveAt(0);}}if(!want){tryT=0;return;}if(tryT==0){tryX=p.x;tryZ=p.z;}tryT+=dt;if(tryT<4)return;tryT=0;if(Hyp(p.x-tryX,p.z-tryZ)>3||!Closed(p.x,p.z))return;
  while(way.Count>0){var a=way[way.Count-1];way.RemoveAt(way.Count-1);if(Hyp(a.x-p.x,a.z-p.z)>2&&!Closed(a.x,a.z)){p.x=a.x;p.y=a.y;p.z=a.z;p.vx=p.vy=p.vz=0;p.gr=true;cpSet=false;outT=2.5;return;}}
 }
 void NotCar(ref double X,ref double Z,double r,double y){
  if(y>c.y+1.35)return;double fx=Math.Sin(c.yaw),fz=Math.Cos(c.yaw),dx=X-c.x,dz=Z-c.z,u=dx*fz-dz*fx,v=dx*fx+dz*fz,a=Wide/2+r,b=2.88+r;
  if(Math.Abs(u)<a&&Math.Abs(v)<b){if(a-Math.Abs(u)<b-Math.Abs(v))u=u<0?-a:a;else v=v<0?-b:b;X=c.x+u*fz+v*fx;Z=c.z-u*fx+v*fz;}
 }
 // ---- driving
 void Drive(double dt){
  double sx=Clamp(wish.x,-1,1),sy=Clamp(wish.y+wish.gas-wish.brake,-1,1),hb=wish.hand?1:0,th=0,br=0;if(sy>0){if(c.v< -.6)br=sy;else th=sy;}else if(sy<0){if(c.v>.6)br=-sy;else th=sy;}
  CarStep(dt,th,br,sx,hb);p.x=c.x;p.z=c.z;p.y=c.y;
  // gearbox and engine speed, only for the instruments and the sound
  double kmh=Math.Abs(c.v)*3.6;trip+=Math.Abs(c.v)*dt/1000;int g=kmh<19?1:kmh<37?2:kmh<57?3:kmh<84?4:kmh<114?5:6;gear=kmh<.5?c.thr<0?"R":c.thr>0?"D1":"P":c.v< -.2?"R":"D"+g;if(gear=="R"||gear=="P")g=1;double low=new[]{0d,0,19,37,57,84,114}[g],to=kmh<.5?800+Math.Abs(c.thr)*1200:Math.Min(6500,1100+(kmh-low)*Math.Max(58,145-g*15)+Math.Abs(c.thr)*950);rpm+=(to-rpm)*E(dt*5);
 }
 double Road(double u,double v){double fx=Math.Sin(c.yaw),fz=Math.Cos(c.yaw),a=c.x+fz*u+fx*v,b=c.z-fx*u+fz*v;return S.Ground(a,b)+S.Lift(a,b);}
 void CarStep(double dt,double th,double br,double sx,double hb){
  bool fine=Math.Abs(sx)>.001&&Math.Abs(sx)<.999;double mx=Math.Min(Rad(33),Math.Atan(9.03*L*(fine?1.12:.92)/Math.Max(c.v*c.v,1))),to=sx*mx;bool home=Math.Abs(to)<Math.Abs(c.st)||to*c.st<0;c.st=Mv(c.st,to,Math.Max(Rad(10),mx*(home?3.6:fine?5:2.4))*dt);c.brk=br>0||hb>0&&driving?1:0;c.thr=th;
  double fx=Math.Sin(c.yaw),fz=Math.Cos(c.yaw),vf=c.vx*fx+c.vz*fz,vs=c.vx*fz-c.vz*fx;
  double g0=(Road(-.8,Front)+Road(.8,Front))/2,g1=(Road(-.8,Rear)+Road(.8,Rear))/2,sl=(g0-g1)/L,a=0;if(th>0)a=vf<30?Math.Min(4.7,62/Math.Max(vf,1))*th:0;else if(th<0)a=vf> -8?3.2*th:0;a-=9.81*sl/Hyp(1,sl);
  int kd=S.Surface(c.x,c.z);double soft=kd==0||kd==5?1.1:kd==4?.45:0,rs=.13+soft*.9+(th==0&&vf!=0?.55:0)+.00042*vf*vf,b=br*8.6+hb*4.6+rs,nv=vf+a*dt;nv=nv>0?Math.Max(0,nv-b*dt):Math.Min(0,nv+b*dt);if((br>0||hb>0)&&Math.Abs(nv)<.03||th==0&&Math.Abs(nv)<.05&&Math.Abs(sl)<.03)nv=0;double acc=(nv-vf)/dt;vf=nv;
  double mu=(soft>0?.62:.92)*9.81,gl=hb>0&&Math.Abs(vf)>3?.34:1,r=vf*Math.Tan(c.st)/L,lim=mu/Math.Max(Math.Abs(vf),2);r=Clamp(r,-lim,lim)*(gl<1?1.55:1);c.r+=(r-c.r)*E(dt*9);c.yaw=Wrap(c.yaw+c.r*dt);
  double sx2=Math.Sin(c.yaw),cz2=Math.Cos(c.yaw),wx=fx*vf+fz*vs,wz=fz*vf-fx*vs,lf=wx*sx2+wz*cz2,ls=wx*cz2-wz*sx2,keep=Math.Sign(vf)*Math.Sqrt(Math.Max(0,vf*vf));lf=gl<1?lf:Lerp(lf,keep,.9);ls=Mv(ls,0,mu*gl*1.15*dt);c.vx=sx2*lf+cz2*ls;c.vz=cz2*lf-sx2*ls;c.v=lf;
  double x0=c.x,z0=c.z,D=Hyp(c.vx,c.vz)*dt;int n=(int)Math.Max(1,Math.Ceiling(D/.22));
  for(int i=0;i<n;i++){
   c.x+=c.vx*dt/n;c.z+=c.vz*dt/n;double s=Math.Sin(c.yaw),o=Math.Cos(c.yaw),y=c.y;
   for(int k=0;k<4;k++){double u=k==0?1.65:k==1?.55:k==2?-.65:-1.95,X=c.x+s*u,Z=c.z+o*u;if(!S.Push(ref X,ref Z,.93,y+.18,y+1.48,out var qx,out var qz,out _))continue;c.x=X-s*u;c.z=Z-o*u;double vn=c.vx*qx+c.vz*qz;if(vn<0){c.vx-=vn*qx*1.12;c.vz-=vn*qz*1.12;c.vx*=.985;c.vz*=.985;c.r+=-Clamp((u*s*qz-u*o*qx)*-vn*.10,-.6,.6);bump=Math.Min(1,-vn*.2);}}
  }
  if(!Inside(c.x,c.z,-2.8)){KeepIn(ref c.x,ref c.z,x0,z0,-2.8);c.vx*=.5;c.vz*=.5;}fx=Math.Sin(c.yaw);fz=Math.Cos(c.yaw);c.v=c.vx*fx+c.vz*fz;c.spin=(c.spin+c.v*dt/WheelR)%TAU;
  c.w[0]=Road(-.8,Front);c.w[1]=Road(.8,Front);c.w[2]=Road(-.8,Rear);c.w[3]=Road(.8,Rear);double ff=(c.w[0]+c.w[1])/2,kk=(c.w[2]+c.w[3])/2,ty=(ff+kk)/2,tp=Math.Atan2(kk-ff,L),tr=Math.Atan2((c.w[1]+c.w[3]-c.w[0]-c.w[2])/2,1.6),e=E(dt*13);
  c.y+=(ty-c.y)*E(dt*24);c.pit+=(tp-c.pit)*e;c.rol+=(tr-c.rol)*e;c.ax+=((double.IsNaN(acc)||double.IsInfinity(acc)?0:Clamp(acc,-9,6))-c.ax)*E(dt*7);c.ay+=(c.r*c.v-c.ay)*E(dt*7);
 }
 /// <summary>Arrow keys on a touch screen: a tap is a small correction, a held key runs up to what the tyres hold.</summary>
 public double Ramp(int dir,double dt){
  double v=Math.Abs(c.v);if(dir!=turn0){turn0=dir;held=0;}held+=dt;double k=Math.Min(1,Math.Max(0,(v-4)/20));if(dir==0)steerKey=Mv(steerKey,0,dt*(4.4-1.2*k));else if(steerKey*dir<0)steerKey=Mv(steerKey,0,dt*6.5);else steerKey=Mv(steerKey,dir,dt*(3.5-1.7*k)*(.5+.5*Math.Min(1,held/.16)));
  double At(double f)=>Math.Min(33*Math.PI/180,Math.Atan(9.03*L*f/Math.Max(v*v,1)));return steerKey*Math.Min(.998,At(.92)/At(1.12));
 }
 // ---- the car comes to the next free place of a street. lanes: place, direction, half width of the carriageway
 public double Bring(byte[] lanes,Func<double,double,double,bool> ready){
  var l=new List<double[]>();
  for(int o=0;o+6<=lanes.Length;o+=6){double x=BitConverter.ToInt16(lanes,o)/16.0,z=BitConverter.ToInt16(lanes,o+2)/16.0;if(Hyp(x-p.x,z-p.z)>95)continue;double a=lanes[o+4]/256.0*TAU,h=lanes[o+5]/20.0;for(int k=0;k<2;k++){double t=a+k*Math.PI,s=Math.Sin(t),q=Math.Cos(t),w=h>2.2?h*.5:0,X=x+q*w,Z=z-s*w;l.Add(new[]{Hyp(X-p.x,Z-p.z)+(h>2.2?0:3),X,Z,t});}}
  l.Sort((a,b)=>a[0].CompareTo(b[0]));
  foreach(var q in l){if(q[0]<3.2||!Inside(q[1],q[2],-4)||!ready(q[1],q[2],8))continue;double s=Math.Sin(q[3]),k=Math.Cos(q[3]);bool ok=true;foreach(double u in new[]{-2.2,-.75,.75,2.2,3.7,5.2}){double X=q[1]+s*u,Z=q[2]+k*u,y=S.Ground(X,Z);if(!S.Free(X,Z,1.02,y+.3,y+1.5)){ok=false;break;}}if(!ok)continue;c=new Car{x=q[1],z=q[2],y=S.Ground(q[1],q[2]),yaw=Wrap(q[3])};return Dist;}
  return -1;
 }
 // ---- pictures of the car and the figure
 static readonly V3[] Wheels={new V3(-.7994144,.34215643,1.58708995),new V3(.79941469,.34215643,1.58823835),new V3(-.80816949,.34162649,-1.58776381),new V3(.80816902,.34162652,-1.58571646)};static readonly string[] WheelName={"mercedes_fl","mercedes_fr","mercedes_bl","mercedes_br"};
 static readonly V3 Steering=new V3(-.38559295,.91620387,.36484775),SpeedPivot=new V3(-.383796375,.97584725,.6847775),RpmPivot=new V3(-.289400125,.9832195,.6849625);static Turn SteerAxis(double t)=>Turn.Axis(-.00045975,-.27486761,.96148197,t);
 public Turn CarTurn=>Turn.Y(c.yaw)*Turn.X(c.pit-c.ax*.0042)*Turn.Z(c.rol+c.ay*.0050);
 public V3 Cabin(Turn q,V3 o){var r=q.Of(o);return new V3(c.x+r.x,c.y+.012+r.y,c.z+r.z);}
 static void ArmTo(V3 a,V3 b,out Turn q,out double l){var d=b-a;l=d.Length;double qx=-d.z,qz=d.x,qw=l-d.y,n=Math.Sqrt(qx*qx+qz*qz+qw*qw);q=n<1e-6?Turn.X(Math.PI):new Turn(qx/n,0,qz/n,qw/n);}
 public readonly List<Actor> actors=new List<Actor>();public V3 lampP,lampF;public double brakeLight;
 void Show(string m,V3 p,Turn q,double f=0,double len=1,bool glass=false)=>actors.Add(new Actor{m=m,p=p,q=q,f=f,len=len,glass=glass});
 public void Pose(bool free=false){
  actors.Clear();var q=CarTurn;bool inside=driving&&view==3&&!free;var at=new V3(c.x,c.y+.012,c.z);Show("mercedes_body",at,q,2);Show("mercedes_glass",at,q,0,1,true);
  double t=-Clamp(c.st*14,-7.8,7.8);Show("mercedes_steering",Cabin(q,Steering),q*SteerAxis(t));Show("mercedes_speedneedle",Cabin(q,SpeedPivot),q*Turn.Z(-Rad(265)*Clamp(Math.Abs(c.v)*3.6/257,0,1)));Show("mercedes_rpmneedle",Cabin(q,RpmPivot),q*Turn.Z(-Rad(265)*Clamp(rpm/7000,0,1)));
  Show("car_display",Cabin(q,new V3(.048,.883,.596)),q*(Turn.Y(.105)*Turn.X(.19)));if(driving)Driver(q,inside);
  var b=Turn.Y(c.yaw)*Turn.X(c.pit)*Turn.Z(c.rol);for(int i=0;i<4;i++){var o=b.Of(Wheels[i]);double g=c.w[i],y=Clamp(g+WheelR,c.y+o.y-.09,c.y+o.y+.09);Show(WheelName[i],new V3(c.x+o.x,y,c.z+o.z),b*Turn.Y(i<2?c.st:0)*Turn.X(c.spin));}
  if(!driving&&(view!=3||free))Figure();var l=q.Of(new V3(0,.72,2.45));lampP=new V3(c.x+l.x,c.y+l.y,c.z+l.z);lampF=q.Of(new V3(0,-.10,.995));brakeLight=c.brk>0&&driving?1:lights?.4:0;
 }
 void Driver(Turn q,bool inside){
  double t=time,breathe=.003*Math.Sin(t*1.95),lean=Clamp(-c.ax*.005,-.05,.05);void Add(string m,V3 a,Turn r,double len=1)=>Show(m,Cabin(q,a),q*r,0,len);
  var hip=new V3(-.386,.562+breathe,-.111);var spine=Turn.X(-.111+lean)*Turn.Z(Clamp(c.ay*.005,-.05,.05));V3 Joint(V3 a)=>hip+spine.Of(a);Add("p_body",hip,spine);
  if(!inside)Add("p_head",Joint(new V3(0,.686,.021)),Turn.Y(Clamp(c.st*.78,-.44,.44))*Turn.X(.018*Math.Sin(t*1.7)+lean));
  var rim=SteerAxis(Clamp(-c.st*14,-1.05,1.05))*Turn.X(.278);
  for(int s=-1;s<=1;s+=2){
   var thigh=new V3(hip.x+s*.095,.53,-.105);var r=Turn.X(-1.59);Add("p_thigh",thigh,r);Add("p_shin",thigh+r.Of(new V3(0,-.42,0)),Turn.X(-.59+(s>0?c.thr:0)*.05));
   var sh=Joint(new V3(s*.20,.432,0));var hand=Steering+rim.Of(new V3(s*.182,.016,-.009));var wrist=hand+rim.Of(new V3(s*.012,0,-.074));var d=wrist-sh;double D=d.Length,dot=new V3(s*.32,-1,-.12).Dot(d)/(D*D);var o=new V3(s*.32,-1,-.12)-d*dot;double bend=Math.Sqrt(Math.Max(.00025,.284*.284-(D/2)*(D/2)))/o.Length;var el=sh+d*.52+o*bend;
   ArmTo(sh,el,out var upper,out var l);ArmTo(el,wrist,out var lower,out var h);Add("p_uarm",sh,upper,l/.285);Add("forearm",el,lower,h/.26);Add("hand_grip",wrist,rim*(Turn.X(-Math.PI/2)*Turn.Y(s>0?Math.PI:0)));
  }
 }
 void Figure(){
  double R=Clamp((p.sp-2.3)/2.6,0,1),W=Clamp(p.sp/1.2,0,1),A=Lerp(.43,.80,R)*W,t=time;
  void Leg(int s,out double h,out double k){double f=p.ph+(s<0?0:Math.PI);h=A*Math.Sin(f)+R*.10*W;k=.06+W*Lerp(.95,1.65,R)*Math.Pow(Math.Max(0,Math.Cos(f-.25)),1.6)+R*.22*W;if(!p.gr&&p.air>.06){h=s<0?.55:.12;k=s<0?1.05:.75;}}
  Leg(-1,out var h0,out var k0);Leg(1,out var h1,out var k1);double Ft(double h,double k)=>-.025-.42*Math.Cos(h)-.47*Math.Cos(h-k);double drop=Math.Min(Ft(h0,k0),Ft(h1,k1));var Y=Turn.Y(p.yaw);var lean=Y*Turn.X(R*.20*W+(p.gr?0:.08));var hip=new V3(p.x,p.y-drop+.002+.003*(1-W)*Math.Sin(t*2),p.z);V3 At(V3 o,Turn q)=>hip+q.Of(o);
  var tw=lean*Turn.Y(Math.Sin(p.ph)*.10*W);Show("p_body",hip,tw);Show("p_head",At(new V3(0,.691,.015),tw),Y*(Turn.Y(.14*(1-W)*Math.Sin(t*.94)+.04*W*Math.Sin(p.ph))*Turn.X(.022*Math.Sin(t*2)+.04*R+(p.gr?0:.11))));
  for(int s=-1;s<=1;s+=2){
   double h=s<0?h0:h1,k=s<0?k0:k1;var j=At(new V3(s*.095,-.025,0),Y);var q1=Y*Turn.X(-h);var kn=q1.Of(new V3(0,-.42,0));var q2=q1*Turn.X(k);Show("p_thigh",j,q1);Show("p_shin",j+kn,q2);
   double sw=-Math.Sin(p.ph+(s<0?0:Math.PI))*Lerp(.42,.75,R)*W+(p.gr?0:.35),el=Lerp(.18+.12*W,1.45,R*W)+Math.Max(0,sw)*.35;var sh=At(new V3(s*.2,.432,0),tw);var q3=tw*Turn.Z(s*(.10+.02*Math.Sin(t*1.7)))*Turn.X(-sw);var e=q3.Of(new V3(0,-.285,0));Show("p_uarm",sh,q3);
   var fore=q3*Turn.X(-el-.025*Math.Sin(t*1.7));var j2=sh+e;Show("forearm",j2,fore);Show("hand_idle",j2+fore.Of(new V3(0,-.256,0)),fore*Turn.Y(s>0?Math.PI:0));
  }
 }
 // ---- cameras: 0-2 behind, 3 eyes of the walker or driver, 4 looks at the driver
 static readonly double[] CarView={7.25,10,4.6},FootView={4.2,6.65,2.6};
 public Shot Camera(double dt){
  idle+=dt;
  if(view==4&&driving){var q=CarTurn;var f0=q.Of(new V3(-.538,-.145,-.830));return new Shot{p=Cabin(q,new V3(.065,1.197,.489)),f=f0*(1/f0.Length),fov=Rad(60),focus=Cabin(q,new V3(-.386,1.13,-.12))};}
  if(view==3){
   if(driving){
    if(idle>2.7&&Math.Abs(c.v)>1.2){yaw=Wrap(yaw+Wrap(c.yaw-yaw)*E(dt*1.6));pit+=(Rad(12)-pit)*E(dt*1.2);}var q=CarTurn;double y=Clamp(Wrap(yaw-c.yaw),-1.6,1.6);yaw=Wrap(c.yaw+y);double a=Clamp(pit,Rad(-25),Rad(63));
    return new Shot{p=Cabin(q,new V3(-.386,1.249,-.1665)),f=q.Of(new V3(Math.Sin(y)*Math.Cos(a),-Math.Sin(a),Math.Cos(y)*Math.Cos(a))),fov=Rad(70),focus=new V3(c.x,c.y+1,c.z)};
   }
   double bob=p.gr?Math.Sin(p.ph*2)*.018*Clamp(p.sp/2,0,1):0,k=Math.Cos(pit);return new Shot{p=new V3(p.x,p.y+1.65+bob,p.z),f=new V3(Math.Sin(yaw)*k,-Math.Sin(pit),Math.Cos(yaw)*k),fov=Rad(69),focus=new V3(p.x,p.y+1.5,p.z)};
  }
  double Dd=(driving?CarView:FootView)[view]*zoom,H=driving?1.14:1.46;
  if(driving){
   double v=c.v,s=Math.Abs(v);back=v< -.9?back+dt:v>.5?0:back;
   if(!(idle<(follow?1.1:1.75)||s<1.2)){bool r=follow&&back>.8;double way=follow?Wrap(c.yaw+(r?Math.PI:c.st*.5*Math.Min(1,s/7))):c.yaw,fast=follow?r?3.2:2.5+Math.Min(2,s*.12):2.6;yaw=Wrap(yaw+Wrap(way-yaw)*E(dt*fast));pit+=(Rad(9)-pit)*E(dt*1.6);}
  }
  var T=driving?new V3(c.x,c.y+H,c.z):new V3(p.x,p.y+H,p.z);if(!cpSet||Hyp(cp.x-T.x,cp.z-T.z)>6){cp=T;cpSet=true;}double w=E(dt*(driving?26:20));cp.x+=(T.x-cp.x)*w;cp.y+=(T.y-cp.y)*E(dt*11);cp.z+=(T.z-cp.z)*w;
  var F=cp;double cs=Math.Cos(pit);var dir=new V3(Math.Sin(yaw)*cs,-Math.Sin(pit),Math.Cos(yaw)*cs);V3 To(double k)=>F-dir*k;var far=To(Dd+.35);double t=S.Ray(F.x,F.y,F.z,far.x,far.y,far.z),len=Math.Max(.75,t*(Dd+.35)-.35);
  for(int k=1;k<=6;k++){var q=To(len*k/6);double g=S.Ground(q.x,q.z)+.28;if(q.y<g&&k>1){len=Math.Max(.9,len*(k-1)/6);break;}}
  bool market=!driving&&!double.IsNaN(S.Shop(F.x,F.z));double near=Math.Max(.15,t*(Dd+.35)-.24);if(market)d=Math.Min(d,near);d+=(len-d)*E(dt*(len<d?22:3.2));var eye=To(market?Math.Min(d,near):d);eye.y=Math.Max(eye.y,S.Ground(eye.x,eye.z)+.26);
  return new Shot{p=eye,f=dir,fov=Rad(driving?62+Clamp(Math.Abs(c.v)*.35,0,9):60),focus=F};
 }
 public void NewPlace(){cpSet=false;idle=9;way.Clear();tryT=0;}
}
