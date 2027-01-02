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
 public const double TAU=Math.PI*2;
 /// <summary>The cars of the player. c and mech belong to the one he drives or stands next to.</summary>
 public sealed class Own {public Car c;public Machine mech;public Rig rig;}
 public readonly List<Own> own=new List<Own>();public int now;public Machine mech;public Rig rig;Make M=>mech.make;double L=>mech.make.L;double Front=>mech.make.Front;double Rear=>mech.make.Rear;
 public sealed class Walker {public double x,y,z,vx,vy,vz,yaw,ph,sp,air,soon,late;public bool gr=true;}
 public sealed class Car {public double x,y,z,yaw,vx,vz,r,st,spin,pit,rol,ax,ay,v,thr,brk,up,dl,dr;public bool open;public double[] w=new double[4];}
 /// <summary>One moving piece: model, place, turn. key: the same piece in the next picture; dyed: paint r g b (linear).</summary>
 public struct Actor {public string m;public V3 p;public Turn q;public double len,f;public bool glass,dyed;public int key,lod;public float r,g,b;}
 public struct Shot {public V3 p,f,focus;public double fov;}
 /// <summary>What the player wants this moment.</summary>
 public sealed class Wish {public double x,y,gas,brake;public bool run,hand;}
 public readonly Solid S;public readonly Wish wish=new Wish();public Walker p=new Walker();public Car c=new Car();
 public bool driving;public int view;public double yaw,pit,idle=9,d=5,zoom=1,rim,outT,time,bump;public bool follow=true;
 public double rpm=>mech.rpm;public double trip=>mech.trip;public string gear=>mech.GearText;public bool lights{get=>mech.LowOn;set{mech.lamps=value?Machine.Lamps.Low:Machine.Lamps.Off;if(!value)mech.high=false;}}
 public Func<double,double,double,bool> Inside;public double[][] limits;public double[] start,carStart;
 bool cpSet;V3 cp;double back;public double steerKey,turn0,held;
 static double Hyp(double a,double b)=>Math.Sqrt(a*a+b*b);static double Clamp(double v,double a,double b)=>v<a?a:v>b?b:v;static double Lerp(double a,double b,double t)=>a+(b-a)*t;static double Rad(double d)=>d*Math.PI/180;
 public static double Mv(double a,double b,double d)=>a<b?Math.Min(a+d,b):Math.Max(a-d,b);
 public static double Wrap(double a){a%=TAU;return a>Math.PI?a-TAU:a< -Math.PI?a+TAU:a;}
 static double E(double k)=>1-Math.Exp(-k);
 public Game(Solid s,double[][] limits,double[] start,double[] car){mech=new Machine(Make.Mercedes){power=Machine.Power.Run,rpm=700};rig=Rig.Mercedes;own.Add(new Own{c=c,mech=mech,rig=rig});S=s;this.limits=limits;this.start=start;carStart=car;Inside=(x,z,m)=>{foreach(var r in limits)if(x>=r[0]-m&&x<=r[2]+m&&z>=r[1]-m&&z<=r[3]+m)return true;return false;};}
 public void Reset(){
  driving=false;p=new Walker{x=start[0],z=start[1],yaw=Rad(start[2])};p.y=S.Floor(p.x,p.z,99);c=new Car{x=carStart[0],z=carStart[1],yaw=Rad(carStart[2])};c.y=S.Ground(c.x,c.z);yaw=p.yaw;pit=Rad(9);d=5;idle=9;cpSet=false;way.Clear();
 }
 // ---- the place is kept between two games
 public double[] Note()=>new[]{driving?1:0,p.x,p.y,p.z,p.yaw,c.x,c.z,c.yaw,yaw,pit,view,lights?1:0};
 /// <summary>Takes another car of the player as the one that counts.</summary>
 public void Take(int i){if(i<0||i>=own.Count||driving&&i!=now)return;own[now].c=c;now=i;c=own[i].c;mech=own[i].mech;rig=own[i].rig;}
 public Car CarOf(int i)=>i==now?c:own[i].c;public double DistTo(int i){var o=CarOf(i);return Hyp(p.x-o.x,p.z-o.z);}
 /// <summary>A car that is put somewhere stands on its wheels at once.</summary>
 public void Settle(Car o,Make m){
  double s=Math.Sin(o.yaw),k=Math.Cos(o.yaw);double R(double u,double v){double a=o.x+k*u+s*v,b=o.z-s*u+k*v;return S.Ground(a,b)+S.Lift(a,b);}double h=m.simple?.8:m.trackF;o.w[0]=R(-h,m.Front);o.w[1]=R(h,m.Front);o.w[2]=R(-h,m.Rear);o.w[3]=R(h,m.Rear);
  double f=(o.w[0]+o.w[1])/2,e=(o.w[2]+o.w[3])/2;o.y=(f+e)/2;o.pit=Math.Atan2(e-f,m.L);o.rol=m.two?.11:Math.Atan2((o.w[1]+o.w[3]-o.w[0]-o.w[2])/2,1.6);
 }
 /// <summary>The driver gets another car of his: the two change their places. false: the other one has no room here.</summary>
 public bool Swap(int b){
  if(!driving||b==now||Math.Abs(c.v)>=1)return false;own[now].c=c;var A=own[now];var B=own[b];double s=Math.Sin(c.yaw),k=Math.Cos(c.yaw);var R=B.mech.make.round;double go=-1,most=-9;foreach(double u in R)most=Math.Max(most,u);for(double o=0;o<3.7&&go<0;o+=.6){bool ok=true;foreach(double u in R){double x=c.x+s*(u+o),z=c.z+k*(u+o),y=S.Ground(x,z);if(S.Free(x,z,B.mech.make.roundR-.06,y+.25,y+1.4))continue;ok=false;if(u==most)return false;}if(ok)go=o;}if(go<0)return false;       // somebody stands close behind: a bit further ahead
  var at=new Car{x=c.x+s*go,z=c.z+k*go,yaw=c.yaw};var to=new Car{x=B.c.x,z=B.c.z,yaw=B.c.yaw};A.mech.Stop();A.mech.blink=0;A.c=to;B.c=at;Settle(to,A.mech.make);Settle(at,B.mech.make);now=b;c=at;mech=B.mech;rig=B.rig;steerKey=0;cpSet=false;yaw=c.yaw;if(view==3)pit=Rad(rig.down);return true;
 }
 /// <summary>On foot the nearest car counts.</summary>
 void Nearest(){if(driving||own.Count<2)return;own[now].c=c;int b=now;double n=Dist-.6;for(int i=0;i<own.Count;i++){if(i==now)continue;double e=Hyp(p.x-own[i].c.x,p.z-own[i].c.z);if(e<n){n=e;b=i;}}if(b!=now)Take(b);}
 public bool Recall(double[] a){
  if(a==null||a.Length!=12)return false;foreach(var v in a)if(double.IsNaN(v)||double.IsInfinity(v))return false;if(!Inside(a[1],a[3],1)||!Inside(a[5],a[6],1))return false;double gy=S.Ground(a[1],a[3]);bool car=a[0]>.5;
  if(!car&&!S.Free(a[1],a[3],.2,Math.Max(a[2],gy)+.36,Math.Max(a[2],gy)+1.7))return false;
  p=new Walker{x=a[1],z=a[3],y=Math.Max(gy,a[2]),yaw=a[4]};c=new Car{x=a[5],z=a[6],yaw=a[7]};c.y=S.Ground(c.x,c.z);driving=car;if(!car)p.y=Math.Max(p.y,S.Floor(p.x,p.z,p.y+.37));yaw=a[8];pit=Clamp(a[9],Rad(-25),Rad(65));int v0=(int)a[10];view=driving&&v0==4?4:(v0%4+4)%4;cpSet=false;return true;
 }
 void KeepIn(ref double qx,ref double qz,double x,double z,double m){
  if(Inside(qx,qz,m))return;rim=1.6;if(Inside(qx,z,m))qz=z;else if(Inside(x,qz,m))qx=x;else{qx=x;qz=z;}
  if(Inside(qx,qz,m))return;double n=1e18,u=qx,v=qz;foreach(var r in limits){double a=Clamp(qx,r[0]-m,r[2]+m),b=Clamp(qz,r[1]-m,r[3]+m),e=(a-qx)*(a-qx)+(b-qz)*(b-qz);if(e<n){n=e;u=a;v=b;}}qx=u;qz=v;
 }
 public double Dist=>Hyp(p.x-c.x,p.z-c.z);
 /// <summary>In and out of the car.</summary>
 public void Enter(){
  if(!driving){if(Dist>3.6)return;driving=true;view=3;yaw=c.yaw;pit=Rad(rig.down);cpSet=false;steerKey=0;return;}
  if(Math.Abs(c.v)>=1)return;double fx=Math.Sin(c.yaw),fz=Math.Cos(c.yaw);double near=M.two?.48:1;
  foreach(var q in new[]{new[]{-1.45,.1},new[]{1.45,.1},new[]{-1.5,-1.6},new[]{1.5,-1.6},new[]{0,-3.1},new[]{0,3.1}}){double x=c.x+(fz*q[0]+fx*q[1])*near,z=c.z+(-fx*q[0]+fz*q[1])*near,y=S.Ground(x,z);if(S.Free(x,z,.3,y+.36,y+1.75)){p=new Walker{x=x,z=z,y=y,yaw=c.yaw};c.vx=c.vz=0;driving=false;mech.Stop();if(view==4)view=0;cpSet=false;return;}}
 }
 // ---- doors: getting in and out like in life
 /// <summary>1 walks to the door, 2 opens it, 3 steps into the gap, 4 sits down; 5 opens from inside, 6 gets up, 7 steps back. quick: at once, for the checks. slam, latch, seated: what the sound and the menu have to know.</summary>
 public int step;public bool quick,slam,latch,seated;double part;readonly List<V3> route=new List<V3>();V3 stand,gap;
 V3 Spot(double x,double z){double s=Math.Sin(c.yaw),k=Math.Cos(c.yaw),X=c.x+k*x+s*z,Z=c.z-s*x+k*z;return new V3(X,S.Floor(X,Z,c.y+.7),Z);}
 bool Space(V3 a)=>S.Free(a.x,a.z,.2,a.y+.36,a.y+1.6);
 /// <summary>Begins to get in or out. false: no room at the door, then it goes at once as before.</summary>
 public bool Board(){
  if(quick||step>0||M.hinge==null||Math.Abs(c.v)>=1||!driving&&Dist>4.4)return false;double w=M.Wide/2;stand=Spot(-w-.48,M.simple?-.60:-.84);gap=Spot(-w-.24,.04);if(!Space(stand)||!Space(gap))return false;c.open=false;part=0;if(driving){step=5;return true;}
  double s=Math.Sin(c.yaw),k=Math.Cos(c.yaw),dx=p.x-c.x,dz=p.z-c.z,X=dx*k-dz*s,Z=dx*s+dz*k;route.Clear();
  if(X>-w-.05){bool front=Z>.3;for(int t=0;t<2;t++,front=!front){double e=front?M.nose+.5:M.tail-.5;var b=Spot(-w-.5,e);var a=Spot(w+.5,e);if(!Space(b)||X>w&&!Space(a))continue;if(X>w)route.Add(a);route.Add(b);break;}if(route.Count==0)return false;}
  route.Add(stand);step=1;return true;
 }
 void Boarding(double dt){
  part+=dt;p.gr=true;p.vx=p.vz=p.vy=0;double slow=E(dt*9);bool Go(V3 t,double v){double dx=t.x-p.x,dz=t.z-p.z,d=Hyp(dx,dz),m=Math.Min(d,v*dt);if(d<.05){p.sp+=(0-p.sp)*slow;return true;}p.x+=dx/d*m;p.z+=dz/d*m;if(d>.15)p.yaw=Wrap(p.yaw+Wrap(Math.Atan2(dx,dz)-p.yaw)*E(dt*11));p.y+=(S.Floor(p.x,p.z,p.y+.5)-p.y)*E(dt*18);p.sp+=(v-p.sp)*slow;p.ph=(p.ph+m/Lerp(1.36,2.65,Clamp((p.sp-2.2)/3,0,1))*TAU)%TAU;return false;}
  void Face(double y){p.yaw=Wrap(p.yaw+Wrap(y-p.yaw)*E(dt*10));p.sp+=(0-p.sp)*slow;}
  switch(step){
   case 1:if(Go(route[0],route.Count>2?3.6:2.5)){route.RemoveAt(0);if(route.Count==0){step=2;part=0;}}else if(part>8)step=0;break;
   case 2:Face(c.yaw+1.15);if(c.dl>.84){step=3;part=0;}break;
   case 3:if(Go(gap,2.0)){step=4;part=0;}break;
   case 4:Face(c.yaw+.25);if(part>=.80){driving=true;view=3;yaw=c.yaw;pit=Rad(rig.down);cpSet=false;steerKey=0;seated=true;step=0;}break;
   case 5:if(c.dl>.84){step=6;part=0;p=new Walker{x=gap.x,z=gap.z,y=gap.y,yaw=c.yaw+.25};p.gr=true;}break;
   case 6:if(part>=.75){driving=false;mech.Stop();c.vx=c.vz=0;if(view==4)view=0;if(view==3)yaw=p.yaw;step=7;part=0;}break;
   case 7:if(Go(stand,1.9)||part>1.3){step=0;p.sp=0;}break;
  }
 }
 public double Seated=>Sat;double Sat=>step==4?Math.Min(1,part/.80):1-Math.Min(1,part/.75);static double Soft(double e)=>e*e*(3-2*e);
 void Swing(double dt){
  for(int i=0;i<own.Count;i++){
   var o=CarOf(i);if(own[i].mech.make.hinge==null)continue;if(o.open&&Math.Abs(o.v)>2.5)o.open=false;bool mine=i==now&&step>=2&&step<=7;double a=o.dl,b=o.dr,L=o.open||mine?1:0,R=o.open?1:0;if(a==0&&L>0||b==0&&R>0)latch=true;o.dl=Mv(a,L,dt*(L>a?2.1:2.6));o.dr=Mv(b,R,dt*(R>b?2.1:2.6));if(o.dl==0&&a>0||o.dr==0&&b>0)slam=true;}
 }
 public void Doors(){if(Math.Abs(c.v)<1)c.open=!c.open;}
 public void NextView(){view=(view+1)%(driving?5:4);cpSet=false;pit=Rad(view==3&&driving?rig.down:8);if(view==3)yaw=driving?c.yaw:p.yaw;}
 public void Jump(){if(driving)return;if(p.gr){p.vy=5.1;p.gr=false;p.late=9;}else p.soon=.16;}
 public void TurnBy(double x,double y){yaw=Wrap(yaw+x);pit=Clamp(pit+y,Rad(view==3?driving?-25:-62:-26),Rad(view==3&&!driving?74:65));}
 public void Step(double dt){
  Swing(dt);if(step>0){for(int i=0;i<own.Count;i++)if(i!=now)own[i].mech.Step(dt,0,0,0,false,false);Boarding(dt);c.thr=c.brk=0;c.st*=1-Math.Min(1,dt*3);CarStep(dt,0,1,0,1);mech.Step(dt,c.v,c.r,c.st,driving,false);return;}
  Nearest();for(int i=0;i<own.Count;i++)if(i!=now)own[i].mech.Step(dt,0,0,0,false,false);if(!driving){Walk(dt);c.thr=c.brk=0;if(M.two)Ride(dt,0,1,0,1);else{c.st*=.9;CarStep(dt,0,1,0,1);}}else Drive(dt);
  mech.Step(dt,c.v,c.r,c.st,driving,c.brk>0&&driving);double s=p.x+p.y+p.z+p.vx+p.vz+c.x+c.y+c.z+c.vx+c.vz+c.yaw+yaw;if(double.IsNaN(s)||double.IsInfinity(s))Reset();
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
 void NotCar(ref double X,ref double Z,double r,double y,int skip=-1){
  for(int i=0;i<own.Count;i++){
   if(i==skip)continue;   var c=i==now?this.c:own[i].c;var m=own[i].mech.make;if(y>c.y+m.high-.09)continue;double fx=Math.Sin(c.yaw),fz=Math.Cos(c.yaw),dx=X-c.x,dz=Z-c.z,u=dx*fz-dz*fx,v=dx*fx+dz*fz,a=m.Wide/2+r,b=Math.Max(m.nose,-m.tail)+(m.simple?.33:.06)+r;
   if(Math.Abs(u)<a&&Math.Abs(v)<b){if(a-Math.Abs(u)<b-Math.Abs(v))u=u<0?-a:a;else v=v<0?-b:b;X=c.x+u*fz+v*fx;Z=c.z-u*fx+v*fz;}
  }
 }
 // ---- driving
 double pedal;       // a key knows only all or nothing: held, it goes down gently, with Shift at once
 void Drive(double dt){
  double sx=Clamp(wish.x,-1,1),sy=Clamp(wish.y+wish.gas-wish.brake,-1,1),hb=wish.hand?1:0,th=0,br=0;if(sy>0){if(c.v< -.6)br=sy;else th=sy;}else if(sy<0){if(c.v>.6)br=-sy;else th=sy;}if(M.two){if(!mech.On){if(th!=0&&mech.power==Machine.Power.Off)mech.Start();th=0;}Ride(dt,th,br,sx,hb);p.x=c.x;p.z=c.z;p.y=c.y;return;}if(!M.simple){double full=Math.Abs(th);if(full<1||wish.gas>0||wish.run)pedal=full;else pedal=Mv(pedal,1,dt*(pedal<.45?3.6:.62));th=Math.Sign(th)*pedal;}if(!mech.On){if(th!=0&&mech.power==Machine.Power.Off)mech.Start();th=0;}       // whoever steps on the gas starts the engine
  if(mech.cruise>0){if(br>0||hb>0||c.v<3||!mech.On)mech.cruise=0;else th=Math.Max(th,Clamp((mech.cruise-c.v)*.45+.10,0,1));}if(mech.limit>0&&th>0&&c.v>0)th*=Clamp((mech.limit-c.v)*.9,0,1);       // cruise control, limiter
  CarStep(dt,th,br,sx,hb);p.x=c.x;p.z=c.z;p.y=c.y;
  if(!M.simple||!mech.On)return;
  // Mercedes: gearbox and engine speed only for the instruments and the sound
  double kmh=Math.Abs(c.v)*3.6;int g=kmh<19?1:kmh<37?2:kmh<57?3:kmh<84?4:kmh<114?5:6;mech.gear=kmh<.5?c.thr<0?-1:c.thr>0?1:0:c.v< -.2?-1:g;if(mech.gear<1)g=1;double low=new[]{0d,0,19,37,57,84,114}[g],to=kmh<.5?800+Math.Abs(c.thr)*1200:Math.Min(6500,1100+(kmh-low)*Math.Max(58,145-g*15)+Math.Abs(c.thr)*950);mech.rpm+=(to-mech.rpm)*E(dt*5);mech.load=Math.Abs(c.thr);
 }
 /// <summary>Two wheels: the motor pulls up to the speed of the mode, into a bend it leans, a kerb is only a jolt.</summary>
 void Ride(double dt,double th,double br,double sx,double hb){
  double v=c.v,top=mech.TopSpeed/3.6,a=(v==0?0:-Math.Sign(v)*(.09+.004*v*v))+(Math.Abs(v)>.05?9.81*Math.Sin(c.pit)*.7:0);int m=mech.mode;
  if(th>0&&v<top)a+=th*Math.Min(m==0?1.2:m==1?1.9:2.6,(m==0?330:m==1?560:800)/M.mass/Math.Max(.6,v))*Clamp((top-v)*12,0,1);if(th<0&&v<.5&&v>-.9)a+=th*1.1;if(v>top)a-=Math.Min(1.8,(v-top)*3);
  double stop=(br*4.4+hb*3.2)*dt;v+=a*dt;v=v>0?Math.Max(0,v-stop):Math.Min(0,v+stop);if(Math.Abs(v)<.03&&th==0)v=0;c.thr=th;c.brk=Math.Max(br,hb);
  double most=Math.Min(Math.Tan(.60)/L,3.4/Math.Max(.01,v*v));c.st+=(Math.Atan(L*most*sx)-c.st)*E(dt*7);double r=v*Math.Tan(c.st)/L;c.r=r;c.yaw=Wrap(c.yaw+r*dt);double s=Math.Sin(c.yaw),k=Math.Cos(c.yaw),ox=c.x,oz=c.z,X=ox+s*v*dt,Z=oz+k*v*dt;
  c.up=Mv(c.up,driving?1:0,dt*3.2);foreach(double u in M.round){double px=X+s*u,pz=Z+k*u,x0=px,z0=pz;if(!S.Push(ref px,ref pz,M.roundR,c.y+.24,c.y+1.5,out var nx,out var nz,out _))continue;X+=px-x0;Z+=pz-z0;double n=(s*nx+k*nz)*Math.Sign(v);if(n<0){double hit=-n*Math.Abs(v);if(hit>.8)bump=Math.Max(bump,Math.Min(1,hit/6));v*=Math.Max(0,1+n);}}
  NotCar(ref X,ref Z,.25,c.y,now);KeepIn(ref X,ref Z,ox,oz,1);double F(double u)=>S.Floor(X+s*u,Z+k*u,c.y+.40);double f=F(M.Front),e=F(M.Rear);
  if(f-c.w[0]>.20&&v>0||e-c.w[2]>.20&&v<0){if(Math.Abs(v)>.8)bump=Math.Max(bump,Math.Min(1,Math.Abs(v)/6));v*=-.15;X=ox;Z=oz;f=c.w[0];e=c.w[2];}
  double q=E(dt*24);c.w[0]+=(f-c.w[0])*q;c.w[2]+=(e-c.w[2])*q;c.w[1]=c.w[0];c.w[3]=c.w[2];c.x=X;c.z=Z;c.y=(c.w[0]+c.w[2])/2;c.pit=Math.Atan2(c.w[2]-c.w[0],L);c.rol+=((driving?-Math.Atan(v*r/9.81):.11)-c.rol)*E(dt*9);c.spin=(c.spin+v*dt/M.WheelF)%TAU;c.v=v;c.vx=s*v;c.vz=k*v;c.ax=c.ay=0;
 }
 /// <summary>The scooter is put down next to the player.</summary>
 double Beside(int i){
  double Y=driving?c.yaw:p.yaw;for(double r=driving?2.6:1.3;r<7;r+=.5)for(int k=0;k<12;k++){
   double w=Y+(k%2==0?1:-1)*(k/2*.5+.9),x=p.x+Math.Sin(w)*r,z=p.z+Math.Cos(w)*r,y=S.Ground(x,z);if(double.IsNaN(y)||Math.Abs(y-p.y)>.5||!Inside(x,z,1)||!S.Free(x,z,.62,y+.25,y+1.4))continue;bool ok=true;for(int o=0;o<own.Count&&ok;o++)if(o!=i){var q=CarOf(o);ok=Hyp(q.x-x,q.z-z)>=2.9;}if(!ok)continue;
   var n=new Car{x=x,z=z,yaw=Wrap(Y)};Settle(n,own[i].mech.make);own[i].c=n;if(i==now)c=n;return r;
  }
  return -1;
 }
 double Road(double u,double v){double fx=Math.Sin(c.yaw),fz=Math.Cos(c.yaw),a=c.x+fz*u+fx*v,b=c.z-fx*u+fz*v;return S.Ground(a,b)+S.Lift(a,b);}
 void CarStep(double dt,double th,double br,double sx,double hb){
  bool fine=Math.Abs(sx)>.001&&Math.Abs(sx)<.999;double mx=Math.Min(Rad(M.steer),Math.Atan((M.simple?9.03:M.grip*9.81)*L*(fine?1.12:.92)/Math.Max(c.v*c.v,1))),to=sx*mx;bool home=Math.Abs(to)<Math.Abs(c.st)||to*c.st<0;c.st=Mv(c.st,to,Math.Max(Rad(10),mx*(home?3.6:fine?5:2.4))*dt);c.brk=br>0||hb>0&&driving?1:0;c.thr=th;
  double fx=Math.Sin(c.yaw),fz=Math.Cos(c.yaw),vf=c.vx*fx+c.vz*fz,vs=c.vx*fz-c.vz*fx;
  double half=M.simple?.8:M.trackF,g0=(Road(-half,Front)+Road(half,Front))/2,g1=(Road(-half,Rear)+Road(half,Rear))/2,sl=(g0-g1)/L,a=0;
  int kd=S.Surface(c.x,c.z);double soft=kd==0||kd==5?1.1:kd==4?.45:0,mu=(soft>0?M.soft:M.grip)*9.81,rs,b;
  if(M.simple){if(th>0)a=vf<30?Math.Min(4.7,62/Math.Max(vf,1))*th:0;else if(th<0)a=vf> -8?3.2*th:0;rs=.13+soft*.9+(th==0&&vf!=0?.55:0)+.00042*vf*vf;}
  else{double most=mu*.615/(1-mu/9.81*.188);a=driving?Clamp(mech.Drive(th<0&&vf< -9?0:th,vf,dt)/M.mass,th<0?-mu*.45:-3.5,most):0;rs=.12+soft*.9+M.drag/M.mass*vf*vf+(mech.On||vf==0?0:.25);}
  a-=9.81*sl/Hyp(1,sl);b=br*M.brake*(soft>0&&!M.simple?.62:1)+hb*M.hand+rs;double nv=vf+a*dt;nv=nv>0?Math.Max(0,nv-b*dt):Math.Min(0,nv+b*dt);if((br>0||hb>0)&&Math.Abs(nv)<.03||th==0&&Math.Abs(nv)<.05&&Math.Abs(sl)<.03)nv=0;double acc=(nv-vf)/dt;vf=nv;
  double gl=hb>0&&Math.Abs(vf)>3?.34:1,r=vf*Math.Tan(c.st)/L,lim=mu/Math.Max(Math.Abs(vf),2);r=Clamp(r,-lim,lim)*(gl<1?1.55:1);c.r+=(r-c.r)*E(dt*M.quick);c.yaw=Wrap(c.yaw+c.r*dt);
  double sx2=Math.Sin(c.yaw),cz2=Math.Cos(c.yaw),wx=fx*vf+fz*vs,wz=fz*vf-fx*vs,lf=wx*sx2+wz*cz2,ls=wx*cz2-wz*sx2,keep=Math.Sign(vf)*Math.Sqrt(Math.Max(0,vf*vf));lf=gl<1?lf:Lerp(lf,keep,.9);ls=Mv(ls,0,mu*gl*1.15*dt);c.vx=sx2*lf+cz2*ls;c.vz=cz2*lf-sx2*ls;c.v=lf;
  double x0=c.x,z0=c.z,D=Hyp(c.vx,c.vz)*dt;int n=(int)Math.Max(1,Math.Ceiling(D/.22));
  for(int i=0;i<n;i++){
   c.x+=c.vx*dt/n;c.z+=c.vz*dt/n;double s=Math.Sin(c.yaw),o=Math.Cos(c.yaw),y=c.y;
   for(int k=0;k<4;k++){double u=M.round[k],X=c.x+s*u,Z=c.z+o*u;if(!S.Push(ref X,ref Z,M.roundR,y+.18,y+M.high+.04,out var qx,out var qz,out _))continue;c.x=X-s*u;c.z=Z-o*u;double vn=c.vx*qx+c.vz*qz;if(vn<0){c.vx-=vn*qx*1.12;c.vz-=vn*qz*1.12;c.vx*=.985;c.vz*=.985;c.r+=-Clamp((u*s*qz-u*o*qx)*-vn*.10,-.6,.6);bump=Math.Min(1,-vn*.2);if(-vn>1.5&&driving)mech.Hit(new V3(Clamp(-(qx*o-qz*s)*M.roundR*1.15,-M.Wide/2+.03,M.Wide/2-.03),.60+.10*Math.Sin(time*7),Clamp(u-(qx*s+qz*o)*M.roundR*1.15,M.tail+.05,M.nose-.05)),new V3(qx*o-qz*s,.12,qx*s+qz*o),-vn);}}
  }
  if(!Inside(c.x,c.z,-2.8)){KeepIn(ref c.x,ref c.z,x0,z0,-2.8);c.vx*=.5;c.vz*=.5;}fx=Math.Sin(c.yaw);fz=Math.Cos(c.yaw);c.v=c.vx*fx+c.vz*fz;c.spin=(c.spin+c.v*dt/M.WheelR)%TAU;
  c.w[0]=Road(-half,Front);c.w[1]=Road(half,Front);c.w[2]=Road(-half,Rear);c.w[3]=Road(half,Rear);double ff=(c.w[0]+c.w[1])/2,kk=(c.w[2]+c.w[3])/2,ty=(ff+kk)/2,tp=Math.Atan2(kk-ff,L),tr=Math.Atan2((c.w[1]+c.w[3]-c.w[0]-c.w[2])/2,1.6),e=E(dt*13);
  c.y+=(ty-c.y)*E(dt*24);c.pit+=(tp-c.pit)*e;c.rol+=(tr-c.rol)*e;c.ax+=((double.IsNaN(acc)||double.IsInfinity(acc)?0:Clamp(acc,-9,6))-c.ax)*E(dt*7);c.ay+=(c.r*c.v-c.ay)*E(dt*7);
 }
 /// <summary>Arrow keys on a touch screen: a tap is a small correction, a held key runs up to what the tyres hold.</summary>
 public double Ramp(int dir,double dt){
  double v=Math.Abs(c.v);if(dir!=turn0){turn0=dir;held=0;}held+=dt;double k=Math.Min(1,Math.Max(0,(v-4)/20));if(dir==0)steerKey=Mv(steerKey,0,dt*(4.4-1.2*k));else if(steerKey*dir<0)steerKey=Mv(steerKey,0,dt*6.5);else steerKey=Mv(steerKey,dir,dt*(3.5-1.7*k)*(.5+.5*Math.Min(1,held/.16)));
  double At(double f)=>Math.Min(33*Math.PI/180,Math.Atan((M.simple?9.03:M.grip*9.81)*L*f/Math.Max(v*v,1)));return steerKey*Math.Min(.998,At(.92)/At(1.12));
 }
 // ---- the car comes to the next free place of a street. lanes: place, direction, half width of the carriageway
 public double Bring(byte[] lanes,Func<double,double,double,bool> ready,int i=-1){
  if(i<0)i=now;own[now].c=c;if(driving&&i==now)return -1;if(own[i].mech.make.two)return Beside(i);
  var l=new List<double[]>();
  for(int o=0;o+6<=lanes.Length;o+=6){double x=BitConverter.ToInt16(lanes,o)/16.0,z=BitConverter.ToInt16(lanes,o+2)/16.0;if(Hyp(x-p.x,z-p.z)>95)continue;double a=lanes[o+4]/256.0*TAU,h=lanes[o+5]/20.0;for(int k=0;k<2;k++){double t=a+k*Math.PI,s=Math.Sin(t),q=Math.Cos(t),w=h>2.2?h*.5:0,X=x+q*w,Z=z-s*w;l.Add(new[]{Hyp(X-p.x,Z-p.z)+(h>2.2?0:3),X,Z,t});}}
  l.Sort((a,b)=>a[0].CompareTo(b[0]));
  foreach(var q in l){if(q[0]<3.2||!Inside(q[1],q[2],-4)||!ready(q[1],q[2],8))continue;double s=Math.Sin(q[3]),k=Math.Cos(q[3]);bool ok=true;foreach(double u in new[]{-2.2,-.75,.75,2.2,3.7,5.2}){double X=q[1]+s*u,Z=q[2]+k*u,y=S.Ground(X,Z);if(!S.Free(X,Z,1.02,y+.3,y+1.5)){ok=false;break;}}for(int o=0;o<own.Count&&ok;o++)if(o!=i&&Hyp(own[o].c.x-q[1],own[o].c.z-q[2])<6.5)ok=false;if(!ok)continue;var n=new Car{x=q[1],z=q[2],yaw=Wrap(q[3])};Settle(n,own[i].mech.make);own[i].c=n;if(i==now)c=n;return Hyp(p.x-n.x,p.z-n.z);}
  return -1;
 }
 // ---- pictures of the car and the figure
 Turn SteerAxis(double t)=>Turn.Axis(rig.steerAxis.x,rig.steerAxis.y,rig.steerAxis.z,t);
 public Turn CarTurn=>Turn.Y(c.yaw)*Turn.X(c.pit-c.ax*.0042*M.lean)*Turn.Z(c.rol+c.ay*.0050*M.lean);
 public V3 Cabin(Turn q,V3 o){var r=q.Of(o);return new V3(c.x+r.x,c.y+.012+r.y,c.z+r.z);}
 static void ArmTo(V3 a,V3 b,out Turn q,out double l){var d=b-a;l=d.Length;double qx=-d.z,qz=d.x,qw=l-d.y,n=Math.Sqrt(qx*qx+qz*qz+qw*qw);q=n<1e-6?Turn.X(Math.PI):new Turn(qx/n,0,qz/n,qw/n);}
 public readonly List<Actor> actors=new List<Actor>();public V3 lampP,lampF;public double brakeLight;
 void Show(string m,V3 p,Turn q,double f=0,double len=1,bool glass=false)=>actors.Add(new Actor{m=m,p=p,q=q,f=f,len=len,glass=glass});
 public void Pose(bool free=false){
  actors.Clear();int me=now;own[now].c=c;for(int i=0;i<own.Count;i++)if(i!=me){c=own[i].c;mech=own[i].mech;rig=own[i].rig;Body(false);}c=own[me].c;mech=own[me].mech;rig=own[me].rig;
  bool inside=driving&&view==3&&!free;Body(true);var q=CarTurn;if(step==4||step==6){if(view!=3||free)Blend(q,Soft(Sat));}else if(driving&&M.two)Rider(q,inside);else if(driving&&!(inside&&!M.simple))Driver(q,inside);if(!driving&&step!=4&&(view!=3||free))Figure();
  var l=q.Of((rig.Low(-1)+rig.Low(1))*.5+new V3(0,.02,.12));lampP=new V3(c.x+l.x,c.y+l.y,c.z+l.z);lampF=q.Of(new V3(0,0,1));brakeLight=mech.brake>0&&driving?1:mech.ParkOn?.4:0;
 }
 /// <summary>What a hand of the instruments shows.</summary>
 double Value(string what){var t=DateTime.Now.TimeOfDay;double h=clock>=0?clock:t.TotalHours;switch(what){case "speed":return Math.Abs(c.v)*3.6;case "rpm":return mech.rpm;case "oil":return mech.On?mech.oil:0;case "press":return mech.Oil;case "water":return mech.On?mech.water:0;case "fuel":return mech.On?mech.fuel/M.tank:0;case "volts":return mech.On?mech.volts:0;case "clockh":return h%12;case "clockm":return h*60%60;case "clocks":return h*3600%60;}return 0;}
 public double clock=-1;bool wing;double rise;
 /// <summary>Unit of the old car: places of the keys in metres on its plate, how far each is pushed in, how far the knobs are turned.</summary>
 public V3[] keys;public float[] push;public double knobL,knobR;
 /// <summary>Between standing in front of the seat and sitting on it: every piece on its way from one to the other.</summary>
 void Blend(Turn q,double e){
  int a=actors.Count;Figure();int b=actors.Count;Driver(q,false);int n=actors.Count;var used=new bool[n];string Same(string m)=>m=="hand_idle"?"hand_grip":m;
  for(int i=a;i<b;i++){var A=actors[i];for(int j=b;j<n;j++){var B=actors[j];if(used[j]||Same(B.m)!=Same(A.m))continue;used[j]=true;double x=A.q.x,y=A.q.y,z=A.q.z,w=A.q.w,s=x*B.q.x+y*B.q.y+z*B.q.z+w*B.q.w<0?-1:1;x+=(B.q.x*s-x)*e;y+=(B.q.y*s-y)*e;z+=(B.q.z*s-z)*e;w+=(B.q.w*s-w)*e;double l=Math.Sqrt(x*x+y*y+z*z+w*w);A.q=new Turn(x/l,y/l,z/l,w/l);A.p=A.p+(B.p-A.p)*e;A.len+=(B.len-A.len)*e;if(e>.5)A.m=B.m;actors[i]=A;break;}}
  actors.RemoveRange(b,n-b);
 }
 void Hang(Turn q,V3 at){
  var h=M.hinge;if(h==null)return;for(int d=-1;d<=1;d+=2){var r=Turn.Y(-d*Soft(d<0?c.dl:c.dr)*1.12);var H=new V3(d*h[0],0,h[1]);var o=at+q.Of(H-r.Of(H));string m=M.id+(d<0?"_doorl":"_doorr");Show(m,o,q*r,2);if(rig.glass!=null)Show(m+"_glass",o,q*r,0,1,true);}
 }
 void Body(bool mine){
  if(M.two){var q2=CarTurn;Show(rig.body,Cabin(q2,new V3(0,-.008,0)),q2,2);var s=Turn.Axis(rig.steerAxis.x,rig.steerAxis.y,rig.steerAxis.z,c.st);Show(rig.steering,Cabin(q2,rig.steerAt),q2*s);Show(rig.wheel[0],Cabin(q2,rig.steerAt+s.Of(rig.wheelAt[0]-rig.steerAt)),q2*s*Turn.X(c.spin));Show(rig.wheel[2],Cabin(q2,rig.wheelAt[2]),q2*Turn.X(c.spin));if(rig.stand!=null)Show(rig.stand,Cabin(q2,rig.standAt),q2*Turn.X(1.5*c.up));return;}
  var q=CarTurn;var at=new V3(c.x,c.y+.012,c.z);Show(rig.body,at,q,2);if(rig.glass!=null)Show(rig.glass,at,q,0,1,true);Hang(q,at);
  double t=-Clamp(c.st*rig.steerRatio,-rig.steerMost,rig.steerMost);if(rig.steering!=null)Show(rig.steering,Cabin(q,rig.steerAt),q*SteerAxis(t));
  foreach(var h in rig.hands)Show(h.m,Cabin(q,h.at),q*Turn.Axis(h.axis.x,h.axis.y,h.axis.z,h.At(Value(h.what))));
  if(M.simple&&mine&&driving){Show("merc_turns",at,q);if(mech.Left)Show("merc_turnl",at,q);if(mech.Right)Show("merc_turnr",at,q);}
  if(rig.screen!=null){var st=q*rig.screenTurn;var sa=Cabin(q,rig.screenAt);Show(rig.screen,sa,st);if(M.simple&&keys!=null&&(mine&&driving||Hyp(c.x-p.x,c.z-p.z)<9)){for(int i=0;i<keys.Length;i++)Show("merc_k"+i,sa+st.Of(new V3(keys[i].x,keys[i].y,push==null?0:push[i]*.0034)),st);for(int s=0;s<2;s++)Show("merc_knob",sa+st.Of(new V3(s==0?-.121:.121,-.066,0)),st*Turn.Z(-(s==0?knobL:knobR)));}}
  var b=Turn.Y(c.yaw)*Turn.X(c.pit)*Turn.Z(c.rol);for(int i=0;i<4;i++){var o=b.Of(rig.wheelAt[i]);double g=c.w[i],y=Clamp(g+(i<2?M.WheelF:M.WheelR),c.y+o.y-.09,c.y+o.y+.09);Show(rig.wheel[i],new V3(c.x+o.x,y,c.z+o.z),b*Turn.Y(i<2?c.st:0)*Turn.X(c.spin));if(rig.hub[i]!=null)Show(rig.hub[i],new V3(c.x+o.x,y,c.z+o.z),b*Turn.Y(i<2?c.st:0));}
  if(rig.spoiler!=null){double v=Math.Abs(c.v);if(v>33||mech.sport&&v>20||mech.wing)wing=true;else if(v<(mech.sport?12:22))wing=false;rise=Mv(rise,wing?1:0,.008);double k=1-rise;var o=new V3(0,.90,-1.893);var r=Turn.X(-.38*k);var a=o+new V3(0,-.035*k,.05*k)-r.Of(o);Show(rig.spoiler,Cabin(q,a),q*r);if(rise>.25)Show(rig.lift,at,q);}
 }
 void Driver(Turn q,bool inside){
  double t=time,breathe=.003*Math.Sin(t*1.95),lean=Clamp(-c.ax*.005,-.05,.05);void Add(string m,V3 a,Turn r,double len=1)=>Show(m,Cabin(q,a),q*r,0,len);
  var hip=rig.hip+new V3(0,breathe,0);var spine=Turn.X(rig.lean+lean)*Turn.Z(Clamp(c.ay*.005,-.05,.05));V3 Joint(V3 a)=>hip+spine.Of(a);Add("p_body",hip,spine);
  if(!inside)Add("p_head",Joint(new V3(0,.686,.021)),Turn.Y(Clamp(c.st*.78,-.44,.44))*Turn.X(.018*Math.Sin(t*1.7)+lean));
  var rim=SteerAxis(Clamp(-c.st*rig.steerRatio,-1.05,1.05))*Turn.X(rig.tilt);
  for(int s=-1;s<=1;s+=2){
   var thigh=new V3(hip.x+s*.095,rig.hip.y-.032,hip.z+.006);var r=Turn.X(rig.thigh);Add("p_thigh",thigh,r);Add("p_shin",thigh+r.Of(new V3(0,-.42,0)),Turn.X(rig.shin+(s>0?c.thr:0)*.05));
   var sh=Joint(new V3(s*.20,.432,0));var hand=rig.steerAt+rim.Of(new V3(s*rig.rimR,.016,-.009));var wrist=hand+rim.Of(new V3(s*.012,0,-.074));var d=wrist-sh;double D=d.Length,dot=new V3(s*.32,-1,-.12).Dot(d)/(D*D);var o=new V3(s*.32,-1,-.12)-d*dot;double bend=Math.Sqrt(Math.Max(.00025,.284*.284-(D/2)*(D/2)))/o.Length;var el=sh+d*.52+o*bend;
   ArmTo(sh,el,out var upper,out var l);ArmTo(el,wrist,out var lower,out var h);Add("p_uarm",sh,upper,l/.285);Add("forearm",el,lower,h/.26);Add("hand_grip",wrist,rim*(Turn.X(-Math.PI/2)*Turn.Y(s>0?Math.PI:0)));
  }
 }
 /// <summary>Stands on the board of the scooter, one foot behind the other, hands on the bar.</summary>
 void Rider(Turn q,bool inside){
  double fast=Clamp(Math.Abs(c.v)/7,0,1);void Add(string m,V3 a,Turn r,double len=1)=>Show(m,Cabin(q,a),q*r,0,len);var hip=rig.hip+new V3(0,.003*Math.Sin(time*1.95)-.02*fast,-.03*fast-.05*c.brk);var spine=Turn.X(rig.lean+.10*fast)*Turn.Y(.14);V3 J(V3 a)=>hip+spine.Of(a);
  if(!inside){Add("p_body",hip,spine);Add("p_head",J(new V3(0,.686,.021)),Turn.Y(Clamp(c.st*.9,-.5,.5))*Turn.X(.03+.018*Math.Sin(time*1.7)));}var bar=Turn.Axis(rig.steerAxis.x,rig.steerAxis.y,rig.steerAxis.z,c.st);
  for(int s=-1;s<=1;s+=2){
   var j=hip+new V3(s*.095,-.025,0);var d=new V3(s*.038,.163,s<0?.13:-.19)-j;double l=Hyp(d.y,d.z),D=Math.Min(.884,l),A=Math.Atan2(d.z,-d.y),h=A+Math.Acos(Clamp((.1764+D*D-.2209)/(.84*D),-1,1)),k=Math.PI-Math.Acos(Clamp((.3973-D*D)/.3948,-1,1));var q1=Turn.Z(Math.Atan2(d.x,-d.y))*Turn.X(-h);Add("p_thigh",j,q1);Add("p_shin",j+q1.Of(new V3(0,-.42,0)),q1*Turn.X(k));
   var hold=bar*Turn.Z(s*Math.PI/2);var sh=J(new V3(s*.195,.425,0));var wrist=rig.steerAt+bar.Of(new V3(s*rig.rimR,1.183,.2675)-rig.steerAt)+hold.Of(new V3(s*.012,0,-.074));var w=wrist-sh;double W=w.Length,dot=new V3(s*.30,-1,-.30).Dot(w)/(W*W);var o=new V3(s*.30,-1,-.30)-w*dot;double bend=Math.Sqrt(Math.Max(.00025,.284*.284-(W/2)*(W/2)))/o.Length;var el=sh+w*.52+o*bend;
   ArmTo(sh,el,out var upper,out var a1);ArmTo(el,wrist,out var lower,out var a2);if(inside){el=wrist+(el-wrist)*1.35;a2*=1.35;}else Add("p_uarm",sh,upper,a1/.285);Add("forearm",el,lower,a2/.26);Add("hand_grip",wrist,hold*(Turn.X(-Math.PI/2)*Turn.Y(s>0?Math.PI:0)));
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
 Shot Seat(){double e=Soft(Sat),k=Math.Cos(pit);var a=new V3(p.x,p.y+1.65,p.z);var b=Cabin(CarTurn,rig.eye);return new Shot{p=a+(b-a)*e,f=new V3(Math.Sin(yaw)*k,-Math.Sin(pit),Math.Cos(yaw)*k),fov=Rad(69+e),focus=new V3(c.x,c.y+1,c.z)};}
 public Shot Camera(double dt){
  idle+=dt;
  if(view==4&&driving){var q=CarTurn;var f0=q.Of(new V3(-.538,-.145,-.830));return new Shot{p=Cabin(q,rig.look),f=f0*(1/f0.Length),fov=Rad(60),focus=Cabin(q,rig.eye+new V3(0,-.12,.05))};}
  if(view==3){
   if(step==6)return Seat();if(driving){
    if(idle>2.7&&Math.Abs(c.v)>1.2){yaw=Wrap(yaw+Wrap(c.yaw-yaw)*E(dt*1.6));pit+=(Rad(rig.down)-pit)*E(dt*1.2);}var q=CarTurn;double y=Clamp(Wrap(yaw-c.yaw),-1.6,1.6);yaw=Wrap(c.yaw+y);double a=Clamp(pit,Rad(-25),Rad(63));
    return new Shot{p=Cabin(q,rig.eye),f=q.Of(new V3(Math.Sin(y)*Math.Cos(a),-Math.Sin(a),Math.Cos(y)*Math.Cos(a))),fov=Rad(70),focus=new V3(c.x,c.y+1,c.z)};
   }
   if(step==4)return Seat();double bob=p.gr?Math.Sin(p.ph*2)*.018*Clamp(p.sp/2,0,1):0,k=Math.Cos(pit);return new Shot{p=new V3(p.x,p.y+1.65+bob,p.z),f=new V3(Math.Sin(yaw)*k,-Math.Sin(pit),Math.Cos(yaw)*k),fov=Rad(69),focus=new V3(p.x,p.y+1.5,p.z)};
  }
  double Dd=(driving?CarView:FootView)[view]*zoom*(driving&&M.two?.50:1),H=driving?M.two?1.32:1.14:1.46;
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
 /// <summary>Where a look from p along d meets the touch screen: 0..1 from its upper left corner.</summary>
 public bool OnScreen(V3 p,V3 d,out double u,out double v){
  u=v=-1;if(rig.screen==null)return false;var q=CarTurn*rig.screenTurn;var o=Cabin(CarTurn,rig.screenAt);var back=new Turn(-q.x,-q.y,-q.z,q.w);var a=back.Of(p-o);var b=back.Of(d);if(Math.Abs(b.z)<1e-6)return false;double t=-a.z/b.z;if(t<=0||a.z>0)return false;u=(a.x+b.x*t)/rig.screenW+.5;v=.5-(a.y+b.y*t)/rig.screenH;return u>=0&&v>=0&&u<1&&v<(M.simple||M.two?1:1.6);
 }
 /// <summary>The driver leans over to the touch screen.</summary>
 public Shot Lean(){var q=CarTurn;var n=(q*rig.screenTurn).Of(new V3(0,0,-1));var at=Cabin(q,rig.screenAt);var e=Cabin(q,rig.eye)-at;e=e*(1/e.Length);var w=n*.72+e*.28;w=w*(1/w.Length);double far=Math.Max(rig.screenH*1.02/Math.Tan(Rad(21)),rig.screenW*.60/Math.Tan(Rad(21))/1.5);return new Shot{p=at+w*far,f=w*-1,fov=Rad(42),focus=new V3(c.x,c.y+1,c.z)};}
 /// <summary>Where the cameras of the car sit and look, in the car: 0 above, 1 behind, 2 in front, 3 left, 4 right.</summary>
 public void Lens(int k,out V3 o,out V3 d,out double fov){
  fov=Rad(74);if(k==0){o=new V3(0,5.3,-.25);d=new V3(0,-1,.05);}else if(k==1){o=new V3(0,.98,M.tail-.05);d=new V3(0,-.52,-1);}else if(k==2){o=new V3(0,.66,M.nose+.05);d=new V3(0,-.34,1);}else{double s=k==3?-1:1;o=new V3(s*(M.Wide/2+.14),1.0,.55);d=new V3(s*.75,-1,.12);fov=Rad(96);}d=d*(1/d.Length);
 }
 public Shot Eye(int k){Lens(k,out var o,out var d,out double fov);var q=k==0?Turn.Y(c.yaw):CarTurn;return new Shot{p=Cabin(q,o),f=q.Of(d),fov=fov,focus=new V3(c.x,c.y+.5,c.z)};}
 /// <summary>Middle of the left, inner and right mirror.</summary>
 public V3 Mirror(int i)=>Cabin(CarTurn,M.simple?i==1?new V3(0,1.316,.392):new V3(i==0?-.927:.926,1.047,.481):i==1?new V3(0,1.143,.24):new V3(i==0?-.891:.891,.896,.269));
 public void NewPlace(){cpSet=false;idle=9;way.Clear();tryT=0;}
}
