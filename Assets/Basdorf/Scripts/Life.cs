using System;
using System.Collections.Generic;

/// <summary>
/// What moves in the town by itself: trains on the line through Basdorf, the barriers and signals of its two level crossings, the cars of other people.
/// Tracks, booms and lanes come from life.bpk (tools/unity/life). No Unity types, so it can be tested without the editor.
/// </summary>
public sealed class Life {
 const double TAU=Math.PI*2,Go=.9,Halt=.75,Long=47.2,Half=23.6,Bogie=18.4,Dwell=26;
 static double Hyp(double a,double b)=>Math.Sqrt(a*a+b*b);static double Clamp(double v,double a,double b)=>v<a?a:v>b?b:v;static double Lin(double v)=>Math.Pow(v/255,2.2);
 uint seed=20270101;double Rnd(){seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;return seed/4294967296.0;}
 readonly Solid S;public bool dark;public int want=22;public double clock;
 /// <summary>Light cones of moving lamps and points of light for the night: place, direction, strength; place, colour, size.</summary>
 public readonly List<(V3 p,V3 f,double k)> beams=new List<(V3,V3,double)>();public readonly List<(V3 p,float r,float g,float b,float size)> glints=new List<(V3,float,float,float,float)>();
 /// <summary>For the ears: loudness and side (-1 left, 1 right).</summary>
 public double roll,rollSide,horn,hornSide,bell,bellSide,cars,carSide,honk,honkSide,hiss;

 // ================= tracks
 sealed class Track {public V3[] p;public double d,len,stop;public readonly double[] at={double.NaN,double.NaN};}
 readonly Track[] tracks;
 static V3 On(Track t,double s){
  double u=s/t.d;int n=t.p.Length,i=(int)Math.Floor(Clamp(u,0,n-1.001));double f=u-i;var b=t.p[i];var c=t.p[i+1];if(u<0||u>n-1)return b+(c-b)*f;var a=i>0?t.p[i-1]:b*2-c;var e=i+2<n?t.p[i+2]:c*2-b;double g=f*f,h=g*f;
  return (b*2+(c-a)*f+(a*2-b*5+c*4-e)*g+(b*3-a-c*3+e)*h)*.5;
 }
 /// <summary>state: 0 not in the map, 1 on its way, 2 at the platform. s: way of the nose along the track.</summary>
 public sealed class Train {public int track,state;public double s,v,wait=6,brake,spin,call;public bool stopped;}
 public readonly Train train=new Train{track=0};readonly Solid.Shape[] sides;
 static double Eta(double d,double v,double max){double t=0;while(d>0&&t<90){v=Math.Min(max,v+Go*.5);d-=v*.5;t+=.5;}return t;}
 /// <summary>Seconds until the nose reaches a place of the track, 0 while the train is on it, 999 when it is past.</summary>
 double Due(Train t,double c){
  var T=tracks[t.track];if(t.state==0||double.IsNaN(c)||c<t.s-Long-5)return 999;double d=c-t.s;if(d<=0)return 0;
  if(!t.stopped&&T.stop<c)return (t.state==2?t.wait:Math.Max(0,T.stop-t.s)/Math.Max(4,t.v*.7)+Dwell)+Eta(c-T.stop,0,16.7);return Eta(d,Math.Max(t.v,t.state==2?0:1),16.7);
 }
 /// <summary>Distance and side of a place seen from the nose of the train, along the next metres of the track.</summary>
 bool Ahead(Track T,double s,double x,double z,double reach,out double along,out double side){
  along=side=0;double best=1e9;for(double a=0;a<=reach;a+=2){var q=On(T,s+a);double w=Hyp(q.x-x,q.z-z);if(w<best){best=w;along=a;}}if(best>4.5)return false;
  var o=On(T,s+along);var e=On(T,s+along+1);double dx=e.x-o.x,dz=e.z-o.z,l=Hyp(dx,dz);dx/=l;dz/=l;side=(x-o.x)*dz-(z-o.z)*dx;along+=(x-o.x)*dx+(z-o.z)*dz;return true;
 }
 void Rails(double dt,Game g){
  var t=train;var T=tracks[t.track];t.call=Math.Max(0,t.call-dt);hiss=0;
  if(t.state==0){t.wait-=dt;if(t.wait<=0){t.state=1;t.s=0;t.v=15;t.stopped=false;}return;}
  double aim=16.7,a;
  if(t.state==2){t.wait-=dt;t.v=0;hiss=t.wait>Dwell-2.2?1:0;if(t.wait<=0){t.state=1;t.stopped=true;t.call=Math.Max(t.call,1.1);}}
  else{
   if(!t.stopped){double d=T.stop-t.s;aim=Math.Min(aim,Math.Sqrt(Math.Max(0,2*Halt*(d-.05))));if(d<.35&&t.v<.5){t.v=0;t.state=2;t.wait=Dwell;}}
   // somebody on the track: brake, sound the horn, never drive over him
   double reach=t.v*t.v/4+26;bool block=false;double free=1e9;double gx=g.driving?g.c.x:g.p.x,gz=g.driving?g.c.z:g.p.z;
   void Look(double x,double z,double wide){if(Hyp(x-On(T,t.s).x,z-On(T,t.s).z)>reach+12)return;if(Ahead(T,t.s,x,z,reach,out var al,out var si)&&Math.Abs(si)<wide&&al>-.5){block=true;free=Math.Min(free,al);}}
   if(!g.driving)Look(g.p.x,g.p.z,1.9);for(int i=0;i<g.own.Count;i++){var C=g.CarOf(i);foreach(double k in new[]{-1.6,0,1.6})Look(C.x+Math.Sin(C.yaw)*k,C.z+Math.Cos(C.yaw)*k,2.5);}
   if(block){aim=Math.Min(aim,Math.Sqrt(Math.Max(0,2*2.0*(free-5))));if(t.call<=0&&t.v>2)t.call=2.2;t.brake=1;}else t.brake=Math.Max(0,t.brake-dt*.5);
   a=Clamp((aim-t.v)/Math.Max(dt,1e-3),block?-3.2:-1.1,Go);t.v=Math.Max(0,t.v+a*dt);t.s+=t.v*dt;
   if(block&&free<3.2&&t.v>.3){       // too late to stop: out of the way
    if(Ahead(T,t.s,gx,gz,6,out var al,out var si)){var o=On(T,t.s+al);var e=On(T,t.s+al+1);double dx=e.x-o.x,dz=e.z-o.z,l=Hyp(dx,dz),k=(si>=0?1:-1)*8*dt/l;if(g.driving){g.c.x+=dz*k;g.c.z-=dx*k;}else{g.p.x+=dz*k;g.p.z-=dx*k;}g.bump=Math.Max(g.bump,.5);}
   }
   if(t.s>T.len+Long){t.state=0;t.track=(t.track+1)%tracks.Length;t.wait=28+Rnd()*30;foreach(var q in sides)S.Take(q);}
  }
  t.spin=(t.spin+t.v/.42*dt)%TAU;
 }

 // ================= level crossings
 public sealed class Gate {public double x,z,down,t;public bool need,red,yellow,ring;public bool Shut=>need||down>.04;}
 sealed class Boom {public double x,y,z,cx,cz,yaw,l;public int gate;public string m;public Solid.Shape wall;}
 public readonly Gate[] gates={new Gate(),new Gate()};readonly List<Boom> booms=new List<Boom>();
 void Gates(double dt,Game g,Signals s){
  for(int k=0;k<2;k++){
   var q=gates[k];q.need=Due(train,tracks[train.track].at[k])<25;
   if(q.need){if(q.down<=0&&q.t<=0||q.t<0)q.t=0;q.t+=dt;if(q.t>7)q.down=Math.Min(1,q.down+dt/6.5);}else{q.down=Math.Max(0,q.down-dt/5.5);q.t=0;}
   q.yellow=q.need&&q.t<=3&&q.down<.02;q.red=!q.yellow&&(q.need||q.down>.02);q.ring=q.need&&q.t>3&&(q.down<1||q.t<16);s.on[19+2*k]=q.red?1:0;s.on[20+2*k]=q.yellow?1:0;
  }
  foreach(var b in booms){
   var q=gates[b.gate];double c=q.down;if(c<.62){S.Take(b.wall);continue;}if(b.wall.placed)continue;double ex=b.x+b.cx*b.l,ez=b.z+b.cz*b.l;
   bool Near(double x,double z,double r){double u=Clamp((x-b.x)*b.cx+(z-b.z)*b.cz,0,b.l);return Hyp(x-b.x-b.cx*u,z-b.z-b.cz*u)<r;}
   if(!g.driving&&Near(g.p.x,g.p.z,.5)||Near(g.c.x+Math.Sin(g.c.yaw)*1.4,g.c.z+Math.Cos(g.c.yaw)*1.4,1.5)||Near(g.c.x-Math.Sin(g.c.yaw)*1.4,g.c.z-Math.Cos(g.c.yaw)*1.4,1.5))continue;S.Place(b.wall,b.x,b.z,ex,ez,b.y-.5,b.y+.3);
  }
 }

 // ================= streets
 readonly int[] first,count,kind,edge,node,nx,nn,turn,next;readonly bool[] single,tight;readonly double[] vmax,at,len;readonly float[] pl,nodes;readonly List<(double s,int k,int n)>[] stops;readonly List<int> lanes=new List<int>();readonly Dictionary<long,bool> meets=new Dictionary<long,bool>();
 static readonly (string n,double L,double W,double back,double front,double r,double h,double often)[] Kinds={("hatch",4.26,1.80,-1.28,1.32,.318,1.49,.30),("estate",4.66,1.82,-1.36,1.42,.322,1.50,.20),("sedan",4.72,1.83,-1.40,1.44,.325,1.46,.14),("suv",4.52,1.87,-1.32,1.36,.355,1.68,.17),("small",3.62,1.66,-1.16,1.18,.290,1.52,.10),("van",4.92,1.92,-1.52,1.48,.335,1.97,.09)};
 static readonly string[] Body=new string[6],Wheel=new string[6],Whole=new string[6];
 static readonly int[] Colours={0xC4C7CA,0x18191C,0x464A50,0xE2E4E4,0x223454,0x787E84,0x701616,0x969A9E,0x343A3C,0x1E2228,0xB0A896,0x143C60,0x62181A,0xCED0CE};
 public sealed class Auto {public int kind,path,prev=-1,next=-1,id;public double s,v,x,y,z,yaw,pit,rol,spin,st,stuck,idle,ghost,acc,turned;public float r,g,b;public bool brake,shown;public double held,legit;public Solid.Shape[] body;}
 public readonly List<Auto> autos=new List<Auto>();int ids=100;double plan;
 struct Thing {public double x,z,s,c,v,l,w;public int id;public bool main;public double legit;}readonly List<Thing> things=new List<Thing>();readonly double[] qx=new double[40],qz=new double[40];
 void Locate(int p,double s,out double x,out double z){
  int a=first[p],n=count[p],i;if(s<=0)i=0;else if(s>=len[p])i=n-2;else{i=Math.Min(n-2,(int)(s/len[p]*(n-1)));while(i>0&&at[a+i]>s)i--;while(i<n-2&&at[a+i+1]<s)i++;}
  double t=(s-at[a+i])/Math.Max(1e-6,at[a+i+1]-at[a+i]);int k=(a+i)*2;x=pl[k]+(pl[k+2]-pl[k])*t;z=pl[k+1]+(pl[k+3]-pl[k+1])*t;
 }
 void Spot(Auto c,double s,out double x,out double z){
  if(s<0&&c.prev>=0){Locate(c.prev,len[c.prev]+s,out x,out z);return;}double l=len[c.path];if(s<=l||c.next<0){Locate(c.path,s,out x,out z);return;}s-=l;double m=len[c.next];if(s<=m||kind[c.next]==0||nn[c.next]==0){Locate(c.next,s,out x,out z);return;}Locate(next[nx[c.next]],s-m,out x,out z);
 }
 int Choose(int p){
  int n=nn[p];if(n==0)return -1;if(kind[p]==1)return next[nx[p]];double sum=0;for(int pass=0;pass<2;pass++){double r=pass==0?0:Rnd()*sum;for(int i=0;i<n;i++){int c=next[nx[p]+i],t=next[nx[c]];double w=(turn[c]==0?2.6:turn[c]>0?1.4:1.1)*(vmax[t]>13?2.2:vmax[t]<6?.35:1)*(single[t]?.5:1);if(pass==0)sum+=w;else if((r-=w)<=0)return c;}}return next[nx[p]];
 }
 /// <summary>Two ways over a junction that come closer than two cars are wide.</summary>
 bool Meet(int a,int b){long k=(long)Math.Min(a,b)<<32|(uint)Math.Max(a,b);if(meets.TryGetValue(k,out var r))return r;for(int i=first[a];i<first[a]+count[a]&&!r;i++)for(int j=first[b];j<first[b]+count[b];j++)if(Hyp(pl[i*2]-pl[j*2],pl[i*2+1]-pl[j*2+1])<2.1){r=true;break;}return meets[k]=r;}
 bool Shut(int k,int n,Signals s,Auto c,double gap){
  if(k==1)return gates[n].Shut;double brake=c.v*c.v/7;if(k==2){int o=n*3;return s.on[o]>.5f&&s.on[o+1]<.5f||s.on[o+1]>.5f&&s.on[o]<.5f&&gap>brake;}if(k==3)return s.on[13]>.5f||s.on[14]>.5f&&gap>brake;
  if(c.next<0)return false;int m=node[c.next];double X=nodes[m*2],Z=nodes[m*2+1],R=c.idle>9?20:34;foreach(var o in things){if(o.id==c.id||!o.main||o.v<1.5)continue;double dx=X-o.x,dz=Z-o.z,d=Hyp(dx,dz);if(d<R&&(dx*o.s+dz*o.c>0||d<9))return true;}return false;
 }
 void Streets(double dt,Game g,Signals sg,V3 eye,V3 look,Func<double,double,bool> ready){
  double gx=g.driving?g.c.x:g.p.x,gz=g.driving?g.c.z:g.p.z;things.Clear();
  foreach(var c in autos)things.Add(new Thing{x=c.x,z=c.z,s=Math.Sin(c.yaw),c=Math.Cos(c.yaw),v=c.v,l=Kinds[c.kind].L/2,w=Kinds[c.kind].W/2,id=c.id,main=vmax[c.path]>13||kind[c.path]==1,legit=c.legit});
  for(int i=0;i<g.own.Count;i++){var C=g.CarOf(i);things.Add(new Thing{x=C.x,z=C.z,s=Math.Sin(C.yaw),c=Math.Cos(C.yaw),v=i==g.now?Math.Abs(C.v):0,l=g.own[i].mech.make.two?.7:2.6,w=g.own[i].mech.make.two?.35:.95,id=i==g.now?1:-3-i,main=i==g.now});}if(!g.driving)things.Add(new Thing{x=g.p.x,z=g.p.z,s=0,c=1,v=0,l=.35,w=.35,id=2});
  honk=Math.Max(0,honk-dt*3);
  for(int i=autos.Count-1;i>=0;i--){
   var c=autos[i];var K=Kinds[c.kind];double far=Hyp(c.x-gx,c.z-gz),away=(c.x-eye.x)*look.x+(c.z-eye.z)*look.z;bool seen=away>0&&far<210;
   if(far>310||c.next<0&&c.s>len[c.path]-2.5||(c.stuck>40||c.idle>60)&&!seen){Drop(c);autos.RemoveAt(i);continue;}
   // ---- how fast: street, bend that comes, stop lines, whoever is in front
   double top=vmax[c.path],nose=c.s+K.L/2,rest=len[c.path]-nose;if(c.next>=0){double e=vmax[c.next];if(e<top)top=Math.Min(top,Math.Sqrt(e*e+2*1.5*Math.Max(0,rest+.5)));}
   double a=1.5*(1-Math.Pow(c.v/Math.Max(.5,top),4));if(c.v>top+.3)a=Math.Max(-2.6,-(c.v-top)*1.6);
   double gap=1e9,other=0,fine=0;int by=0;                          // fine: a good reason to wait, handed on from car to car and a little weaker each time, so that a ring of cars notices that nobody has one
   void Line(double d,bool good){if(d<gap){gap=d;other=0;fine=good?3:0;}}
   foreach(var (s,k,n) in stops[c.path]){double d=s-nose;if(d>-1.2&&d<c.v*c.v/3+14&&Shut(k,n,sg,c,d))Line(Math.Max(.05,d+1.4),k<4);}
   if(c.next>=0){
    double d=rest;foreach(var (s,k,n) in stops[c.next])if(d+s<c.v*c.v/3+14&&Shut(k,n,sg,c,d+s))Line(Math.Max(.05,d+s+1.4),k<4);
    if(kind[c.path]==0&&d>-1.2&&d<c.v*c.v/3.4+5&&c.ghost<=0){
     bool busy=false;int t=next[nx[c.next]];if(c.held<16)foreach(var o in autos){if(o==c)continue;if(kind[o.path]==1&&node[o.path]==node[c.next]&&o.prev!=c.path&&Meet(o.path,c.next)||single[t]&&(edge[o.path]>=0&&edge[o.path]==(edge[t]^1)&&!(o.v<1&&len[o.path]-o.s<9&&!tight[t])||kind[o.path]==1&&o.next>=0&&edge[o.next]==(edge[t]^1))){busy=true;break;}}
     if(!busy&&turn[c.next]<0&&c.idle<9)foreach(var o in things){if(o.id==c.id||o.v<2)continue;double dx=o.x-c.x,dz=o.z-c.z,l=Hyp(dx,dz);if(l<36&&l>4&&o.s*Math.Sin(c.yaw)+o.c*Math.Cos(c.yaw)<-.7&&dx*Math.Sin(c.yaw)+dz*Math.Cos(c.yaw)>0){busy=true;break;}}
     if(busy){Line(Math.Max(.05,d+1.2),c.held<15);if(c.v<.3){c.held+=dt;if(c.held>7&&nn[c.path]>1&&Rnd()<dt*.5)c.next=Choose(c.path);}}
    }
   }
   int N=Math.Min(39,(int)((c.v*c.v/5+c.v*1.2+9)/1.5)+1);for(int k=0;k<N;k++)Spot(c,nose+.3+k*1.5,out qx[k],out qz[k]);
   foreach(var o in things){
    if(o.id==c.id||o.id>2&&c.ghost>0)continue;double dx=o.x-c.x,dz=o.z-c.z;if(dx*dx+dz*dz>(N*1.5+9)*(N*1.5+9))continue;
    for(int k=0;k<N&&k*1.5<gap;k++){double ux=qx[k]-o.x,uz=qz[k]-o.z,al=ux*o.s+uz*o.c,ac=ux*o.c-uz*o.s;if(Math.Abs(al)<o.l+.55&&Math.Abs(ac)<o.w+K.W/2+.22){gap=Math.Max(.05,k*1.5);other=Math.Max(0,o.v*(o.s*Math.Sin(c.yaw)+o.c*Math.Cos(c.yaw)));fine=o.id<=2?3:o.legit-.05;by=o.id;break;}}
   }
   if(gap<1e8){double w=1.6+c.v*1.15+Math.Max(0,c.v*(c.v-other)/(2*Math.Sqrt(1.5*2.4)));a-=1.5*(w/gap)*(w/gap);if(gap<.8)a=Math.Min(a,-4);}
   a=Clamp(a,-7,1.7);c.acc+=(a-c.acc)*Math.Min(1,dt*6);c.v=Math.Max(0,c.v+a*dt);if(c.v<.12&&a<.2)c.v=0;c.brake=a<-.7||c.v<.3&&gap<6;
   if(c.v<.25)c.idle+=dt;else if(c.v>2)c.idle=0;c.stuck=c.v<.25&&fine<=0&&gap<1e8?c.stuck+dt:0;c.legit=c.v<1?Math.Max(0,fine):0;c.ghost=Math.Max(0,c.ghost-dt);if(c.ghost>0&&c.ghost<.5)foreach(var o in things)if(o.id>2&&o.id!=c.id&&Hyp(o.x-c.x,o.z-c.z)<5.4){c.ghost=.5;break;}if(c.stuck>13&&by>2){c.ghost=3.2;c.stuck=0;}
   if(c.stuck>3.2&&by==1&&g.driving&&honk<=0&&Rnd()<dt*.35&&far<60){honk=1;honkSide=Side(c.x,c.z,eye,look);}
   // ---- on along the lane
   c.s+=c.v*dt;while(c.next>=0&&c.s>len[c.path]){c.s-=len[c.path];c.prev=c.path;c.path=c.next;c.next=Choose(c.path);c.held=0;}
   Put(c,K,dt,far);
   if(far<55&&c.shown){double q=K.L/2-K.W/2;for(int k=0;k<3;k++)S.Post(c.body[k],c.x+Math.Sin(c.yaw)*q*(k-1),c.z+Math.Cos(c.yaw)*q*(k-1),K.W/2,c.y-.2,c.y+K.h);}else foreach(var q in c.body)S.Take(q);
   c.shown=ready(c.x,c.z);
  }
  // ---- new ones: out of sight, more of them on the main road
  if((plan-=dt)<=0){
   plan=.12;int N=dark?Math.Max(4,want*6/10):want;for(int k=0;k<(autos.Count<N/2?24:3)&&autos.Count<N;k++){
    int p=lanes[(int)(Rnd()*lanes.Count)];if(Rnd()>(vmax[p]>13?1:vmax[p]>7?.34:.10)||len[p]<14)continue;double s=5+Rnd()*(len[p]-10);Locate(p,s,out var x,out var z);double d=Hyp(x-gx,z-gz),f=(x-eye.x)*look.x+(z-eye.z)*look.z;if(d<34||d>290||f>0&&d<(fresh>0?60:205)||!ready(x,z))continue;
    bool ok=true;foreach(var o in autos)if(Hyp(o.x-x,o.z-z)<16||single[p]&&edge[o.path]==(edge[p]^1)){ok=false;break;}if(!ok)continue;
    double r=Rnd();int kd=0;while(kd<5&&(r-=Kinds[kd].often)>0)kd++;int q=Colours[(int)(Rnd()*Colours.Length)];var c=new Auto{kind=kd,path=p,s=s,v=vmax[p]*.8,id=ids++,r=(float)Lin(q>>16),g=(float)Lin(q>>8&255),b=(float)Lin(q&255),body=new[]{new Solid.Shape(),new Solid.Shape(),new Solid.Shape()}};c.next=Choose(p);Put(c,Kinds[kd],0,d);c.shown=true;autos.Add(c);
   }
  }
  fresh=Math.Max(0,fresh-dt);
 }
 double fresh=2;
 void Drop(Auto c){foreach(var q in c.body)S.Take(q);}
 /// <summary>After a jump to another place: other cars.</summary>
 public void Fresh(){foreach(var c in autos)Drop(c);autos.Clear();fresh=2;plan=0;}
 double Floor(double x,double z)=>S.Ground(x,z)+S.Lift(x,z);
 void Put(Auto c,(string n,double L,double W,double back,double front,double r,double h,double often) K,double dt,double far){
  Spot(c,c.s+K.front,out var fx,out var fz);Spot(c,c.s+K.back,out var bx,out var bz);double yaw=Math.Atan2(fx-bx,fz-bz),t=dt>0?Game.Wrap(yaw-c.yaw)/dt:0;c.yaw=yaw;double m=-K.back/(K.front-K.back);c.x=bx+(fx-bx)*m;c.z=bz+(fz-bz)*m;
  Spot(c,c.s+K.front+.7,out var ax,out var az);c.st+=(Clamp(Game.Wrap(Math.Atan2(ax-fx,az-fz)-yaw)*1.15,-.55,.55)-c.st)*(dt>0?Math.Min(1,dt*9):1);c.spin=(c.spin+c.v/K.r*dt)%TAU;c.turned+=(t*c.v-c.turned)*Math.Min(1,dt*4);
  double s=Math.Sin(yaw),q=Math.Cos(yaw),w=K.W/2-.15;double f,b,l,r;if(far<90){double fl=Floor(fx-q*w,fz+s*w),fr=Floor(fx+q*w,fz-s*w),bl=Floor(bx-q*w,bz+s*w),br=Floor(bx+q*w,bz-s*w);f=(fl+fr)/2;b=(bl+br)/2;l=(fl+bl)/2;r=(fr+br)/2;}else{f=Floor(fx,fz);b=Floor(bx,bz);l=r=0;}
  c.y=b+(f-b)*m;c.pit=-Math.Atan2(f-b,K.front-K.back)-Clamp(c.acc,-5,3)*.0045;c.rol=Math.Atan2(r-l,2*w)+Clamp(c.turned,-5,5)*.006;
 }

 // ================= from the files
 public Life(Solid solid){
  S=solid;var f=Pak.RawFloats("life.track");var n=Pak.RawInts("life.trackn");tracks=new Track[n.Length];
  for(int i=0,o=0;i<n.Length;i++){
   var t=tracks[i]=new Track{p=new V3[n[i]]};for(int k=0;k<n[i];k++,o++)t.p[k]=new V3(f[o*3],f[o*3+1],f[o*3+2]);double l=0;for(int k=1;k<n[i];k++)l+=(t.p[k]-t.p[k-1]).Length;t.len=l;t.d=l/(n[i]-1);
   double best=1e9;for(int k=0;k<n[i];k++){double d=Math.Abs(t.p[k].z-247.6)+(Math.Abs(t.p[k].x+190)>12?1e3:0);if(d<best){best=d;t.stop=k*t.d+Half;}}
  }
  f=Pak.RawFloats("life.boom");for(int g=0;g<2;g++){int c=0;for(int i=0;i<f.Length;i+=7)if((int)f[i+5]==g){gates[g].x+=f[i];gates[g].z+=f[i+2];c++;}gates[g].x/=c;gates[g].z/=c;}
  for(int i=0;i<f.Length;i+=7){
   double yaw=f[i+3]*Math.PI/180,cx=Math.Sin(yaw),cz=Math.Cos(yaw),rx=-cz,rz=cx;var g=gates[(int)f[i+5]];if((f[i]-g.x)*rx+(f[i+2]-g.z)*rz<0){rx=-rx;rz=-rz;}double l=f[i+4],o=f[i+6]+.12;
   booms.Add(new Boom{x=f[i]+rx*o,y=f[i+1],z=f[i+2]+rz*o,cx=cx,cz=cz,yaw=yaw-Math.PI/2,l=l,gate=(int)f[i+5],m="boom"+(int)Math.Round(l*10),wall=new Solid.Shape()});
  }
  foreach(var t in tracks)for(int g=0;g<2;g++){double best=14;for(int k=0;k<t.p.Length;k++){double d=Hyp(t.p[k].x-gates[g].x,t.p[k].z-gates[g].z);if(d<best){best=d;t.at[g]=k*t.d;}}}
  sides=new Solid.Shape[8];for(int i=0;i<8;i++)sides[i]=new Solid.Shape();
  var w=Pak.RawFloats("life.way");int W=w.Length/10;first=new int[W];count=new int[W];kind=new int[W];edge=new int[W];node=new int[W];nx=new int[W];nn=new int[W];turn=new int[W];single=new bool[W];tight=new bool[W];vmax=new double[W];len=new double[W];next=Pak.RawInts("life.next");pl=Pak.RawFloats("life.place");nodes=Pak.RawFloats("life.node");at=new double[pl.Length/2];stops=new List<(double,int,int)>[W];
  for(int i=0;i<W;i++){
   int o=i*10;first[i]=(int)w[o];count[i]=(int)w[o+1];kind[i]=(int)w[o+2];vmax[i]=w[o+3];single[i]=w[o+4]>.5f;tight[i]=w[o+4]>1.5f;edge[i]=(int)w[o+5];node[i]=(int)w[o+6];nx[i]=(int)w[o+7];nn[i]=(int)w[o+8];turn[i]=(int)w[o+9];stops[i]=new List<(double,int,int)>();
   for(int k=first[i]+1;k<first[i]+count[i];k++)at[k]=at[k-1]+Hyp(pl[k*2]-pl[k*2-2],pl[k*2+1]-pl[k*2-1]);double a=at[first[i]];for(int k=first[i];k<first[i]+count[i];k++)at[k]-=a;len[i]=at[first[i]+count[i]-1];if(kind[i]==0)lanes.Add(i);
  }
  var st=Pak.RawFloats("life.stop");for(int i=0;i<st.Length;i+=4)stops[(int)st[i]].Add((st[i+1],(int)st[i+2],(int)st[i+3]));
  for(int i=0;i<6;i++){Body[i]="tc_"+Kinds[i].n;Wheel[i]="tw_"+Kinds[i].n;Whole[i]="car_"+Kinds[i].n;}
 }

 // ================= once per picture
 double Side(double x,double z,V3 eye,V3 look){double dx=x-eye.x,dz=z-eye.z,d=Hyp(dx,dz),l=Hyp(look.x,look.z);return d<.5||l<.01?0:Clamp((dx*look.z-dz*look.x)/(d*l),-1,1);}
 static double Loud(double d,double near,double far)=>d>far?0:near/(near+d)*(1-d/far);
 public void Step(double dt,Game g,Signals s,V3 eye,V3 look,bool dark,Func<double,double,bool> ready){
  this.dark=dark;clock+=dt;if(dt<=0)return;Rails(dt,g);Gates(dt,g,s);Streets(dt,g,s,eye,look,ready);
  // what can be heard
  var t=train;roll=horn=0;if(t.state!=0){var T=tracks[t.track];double best=1e9;V3 at=default;for(int k=0;k<=4;k++){var q=On(T,t.s-k*Long/4);double d=(q-eye).Length;if(d<best){best=d;at=q;}}roll=Loud(best,16,420)*Math.Min(1,t.v/14+(t.state==2?.10:.05));rollSide=Side(at.x,at.z,eye,look);if(t.call>0){var q=On(T,t.s);horn=Loud((q-eye).Length,60,900);hornSide=Side(q.x,q.z,eye,look);}}
  bell=0;foreach(var q in gates)if(q.ring){double b=Loud(Hyp(q.x-eye.x,q.z-eye.z),14,190);if(b>bell){bell=b;bellSide=Side(q.x,q.z,eye,look);}}
  double sum=0,sd=0;foreach(var c in autos){double l=Loud(Hyp(c.x-eye.x,c.z-eye.z),7,120)*Math.Min(1,.12+c.v/14);sum+=l;sd+=l*Side(c.x,c.z,eye,look);}cars=Math.Min(1.2,sum);carSide=sum>1e-4?sd/sum:0;
 }
 /// <summary>For the check: the train stands still at a place, barriers and cars go on for some seconds.</summary>
 public void Hold(int track,double s,bool stopped){train.track=track;train.s=s;train.v=16;train.state=1;train.stopped=stopped;}
 public void Flow(double t,Game g,Signals s,V3 eye,V3 look,bool dark,Func<double,double,bool> ready){this.dark=dark;for(;t>0;t-=1/30.0){clock+=1/30.0;Gates(1/30.0,g,s);Streets(1/30.0,g,s,eye,look,ready);}}
 /// <summary>Everything that moves as pieces for the picture.</summary>
 public void Show(List<Game.Actor> A,V3 eye){
  beams.Clear();glints.Clear();var t=train;var T=tracks[t.track];
  foreach(var b in booms){if(Hyp(b.x-eye.x,b.z-eye.z)>260)continue;double c=gates[b.gate].down;A.Add(new Game.Actor{m=b.m,p=new V3(b.x,b.y,b.z),q=Turn.Y(b.yaw)*Turn.Z(-Math.PI/2*(.985*(c*c*(3-2*c))+.0)),len=1,f=gates[b.gate].red?4:3,key=1+booms.IndexOf(b)});}
  if(t.state!=0){
   var J=On(T,t.s-Half);var F=On(T,t.s-Half+Bogie);var R=On(T,t.s-Half-Bogie);double d=(J-eye).Length;bool see=d<900;
   if(see){
    Turn Way(V3 a,V3 b){double l=Hyp(b.x-a.x,b.z-a.z);return Turn.Y(Math.Atan2(b.x-a.x,b.z-a.z))*Turn.X(-Math.Atan2(b.y-a.y,l));}
    void Add(string m,V3 p,Turn q,double f,int key)=>A.Add(new Game.Actor{m=m,p=p,q=q,len=1,f=f,key=key});var q1=Way(J,F);var q2=Way(J,R);int lit=dark?4:3;Add("train",J,q1,lit,21);Add("train",J,q2,lit,22);Add("train_lw",J,q1,4,23);Add("train_lr",J,q2,4,24);Add("train_lw",J,q2,3,25);Add("train_lr",J,q1,3,26);
    if(d<260)for(int k=0;k<3;k++){var c=k==0?F:k==1?J:R;double s=t.s-Half+(k==0?Bogie:k==1?0:-Bogie);var a=On(T,s+1.25);var b=On(T,s-1.25);var q=Way(b,a);var mid=(a+b)*.5;Add("train_bogie",mid,q,1,27+k);foreach(int e in new[]{1,-1}){var o=e>0?a:b;Add("train_axle",new V3(o.x,o.y+.42,o.z),q*Turn.X(t.spin),1,30+k*2+(e>0?1:0));}}
    var nose=J+q1.Of(new V3(0,1.2,23.4));var fw=q1.Of(new V3(0,-.05,1));if(dark)beams.Add((nose,fw,2.2));foreach(int m in new[]{1,-1}){var p=J+q1.Of(new V3(m*.8,1.18,23.1));glints.Add((p,1,.96f,.86f,.34f));p=J+q2.Of(new V3(m*.86,1.32,23.0));glints.Add((p,1,.05f,.03f,.17f));}glints.Add((J+q1.Of(new V3(0,3.40,21.7)),1,.96f,.86f,.24f));
   }
   if(d<120){       // its walls for whoever walks or drives there
    for(int k=0;k<2;k++){var e=k==0?On(T,t.s-.2):On(T,t.s-Long+.2);double l=Hyp(e.x-J.x,e.z-J.z);if(l<1)l=1;double dx=(e.x-J.x)/l,dz=(e.z-J.z)/l,w=1.42,y0=Math.Min(J.y,e.y)+.2,y1=Math.Max(J.y,e.y)+3.8;V3 P(double a,double b)=>new V3(J.x+dx*a+dz*b,0,J.z+dz*a-dx*b);var p=new[]{P(0,w),P(l-1.2,w),P(l,w*.55),P(l,-w*.55),P(l-1.2,-w),P(0,-w)};
     S.Place(sides[k*4],p[0].x,p[0].z,p[1].x,p[1].z,y0,y1);S.Place(sides[k*4+1],p[1].x,p[1].z,p[2].x,p[2].z,y0,y1);S.Place(sides[k*4+2],p[2].x,p[2].z,p[3].x,p[3].z,y0,y1);S.Place(sides[k*4+3],p[5].x,p[5].z,p[4].x,p[4].z,y0,y1);}
   }else foreach(var q in sides)S.Take(q);
  }
  foreach(var c in autos){
   if(!c.shown)continue;double d=Hyp(c.x-eye.x,c.z-eye.z);if(d>300)continue;var K=Kinds[c.kind];var q=Turn.Y(c.yaw)*Turn.X(c.pit)*Turn.Z(c.rol);var p=new V3(c.x,c.y,c.z);int f=3+(dark?1:0)+(c.brake?2:0);
   if(d<52){
    A.Add(new Game.Actor{m=Body[c.kind],p=p,q=q,len=1,f=f,key=c.id,dyed=true,r=c.r,g=c.g,b=c.b});double wx=K.W/2-.115;for(int k=0;k<4;k++){int sx=k%2==0?1:-1;bool fr=k<2;A.Add(new Game.Actor{m=Wheel[c.kind],p=p+q.Of(new V3(wx*sx,K.r,fr?K.front:K.back)),q=q*Turn.Y((fr?c.st:0)+(sx<0?Math.PI:0))*Turn.X(sx>0?c.spin:-c.spin),len=1,f=1,key=c.id*8+k});}
   }else A.Add(new Game.Actor{m=Whole[c.kind],p=p,q=q,len=1,f=f,key=c.id,lod=1,dyed=true,r=c.r,g=c.g,b=c.b});
   if(dark){
    var fwd=q.Of(new V3(0,-.075,1));if(d<75)beams.Add((p+q.Of(new V3(0,.66,K.L/2+.05)),fwd,1));foreach(int m in new[]{1,-1}){glints.Add((p+q.Of(new V3(m*K.W*.37,.69,K.L/2-.1)),1,.95f,.84f,.22f));glints.Add((p+q.Of(new V3(m*K.W*.38,.80,-K.L/2+.1)),1,.04f,.02f,c.brake?.20f:.11f));}
   }else if(c.brake&&d<160)foreach(int m in new[]{1,-1})glints.Add((p+q.Of(new V3(m*K.W*.38,.80,-K.L/2+.1)),.8f,.03f,.02f,.07f));
  }
 }
}
