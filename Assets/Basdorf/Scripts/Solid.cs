using System;
using System.Collections.Generic;

/// <summary>
/// Heights, surfaces and everything that stops a walker or a car. Exactly the collision world of the browser edition: walls are upright
/// segments, posts are circles, floors are polygons, roofs are triangles. No Unity types, so it can be tested without the editor.
/// The fields cover a window of 2.4 km that repeats; parts enter and leave it with Add and Remove.
/// </summary>
public sealed class Solid {
 public const double PS=153.6,X0=614.4,Z1=1843.2;
 public sealed class Shape {
  public byte t;                                  // 0 wall, 1 post, 2 floor, 3 roof
  public bool carOnly;public double x0,z0,x1,z1,x2,z2,y0,y1,ya,yb,r,gx,gz,e,l;public double[] p;
  public int tag,a,b,c,d;public bool placed;
 }
 // ---- what moves: taken out of its cells and put into new ones
 public void Take(Shape s){if(!s.placed)return;s.placed=false;for(int i=s.a;i<=s.b;i++)for(int j=s.c;j<=s.d;j++)L[I(i,j)]?.Remove(s);}
 void Lay(Shape s,double x0,double z0,double x1,double z1){s.a=K(x0);s.b=K(x1);s.c=K(z0);s.d=K(z1);s.placed=true;for(int i=s.a;i<=s.b;i++)for(int j=s.c;j<=s.d;j++){int k=I(i,j);(L[k]??(L[k]=new List<Shape>())).Add(s);}}
 public void Place(Shape s,double x0,double z0,double x1,double z1,double y0,double y1){Take(s);s.t=0;s.x0=x0;s.z0=z0;s.x1=x1;s.z1=z1;s.y0=y0;s.y1=s.ya=s.yb=y1;Lay(s,Math.Min(x0,x1),Math.Min(z0,z1),Math.Max(x0,x1),Math.Max(z0,z1));}
 public void Post(Shape s,double x,double z,double r,double y0,double y1){Take(s);s.t=1;s.x0=x;s.z0=z;s.r=r;s.y0=y0;s.y1=y1;Lay(s,x-r,z-r,x+r,z+r);}
 const double C=5.12;const int N=480;readonly List<Shape>[] L=new List<Shape>[N*N];int tag;
 // ---- ground: 1.2 m grid of heights, 0.6 m grid of surfaces
 const int HW=2048,KW=4096;readonly float[] H=new float[HW*HW];readonly sbyte[] HF=new sbyte[HW*HW];readonly byte[] HK=new byte[HW*HW];
 public readonly byte[] kind=new byte[KW*KW],edge=new byte[KW*KW];

 static int K(double v)=>(int)Math.Floor((v+614.4)/C);
 static int I(int a,int b)=>((a%N)+N)%N*N+((b%N)+N)%N;
 static double Hyp(double a,double b)=>Math.Sqrt(a*a+b*b);
 static double Clamp(double v,double a,double b)=>v<a?a:v>b?b:v;
 void Put(Shape s,double x0,double z0,double x1,double z1,List<Shape> own){
  s.a=K(x0);s.b=K(x1);s.c=K(z0);s.d=K(z1);own.Add(s);
  for(int i=s.a;i<=s.b;i++)for(int j=s.c;j<=s.d;j++){int k=I(i,j);(L[k]??(L[k]=new List<Shape>())).Add(s);}
 }
 /// <summary>Numbers of one part as they lie in the pack, read and changed into shapes away from the main thread.</summary>
 public sealed class Data {public int ix,iz;public List<Shape> shapes=new List<Shape>();public ushort[] h;public int h0;public byte[] hf,hk,kind,edge;}
 public static Data Load(string key,int ix,int iz,double x,double y,double z){
  var o=new Data{ix=ix,iz=iz};
  var s=Pak.Floats(key+"sg");int n=s.Length/8;
  for(int i=0;i<n;i++)o.shapes.Add(new Shape{t=0,x0=s[i]+x,z0=s[n+i]+z,x1=s[2*n+i]+x,z1=s[3*n+i]+z,y0=s[4*n+i]+y,ya=s[5*n+i]+y,yb=s[6*n+i]+y,y1=Math.Max(s[5*n+i],s[6*n+i])+y,carOnly=s[7*n+i]>.5f});
  s=Pak.Floats(key+"ci");n=s.Length/5;for(int i=0;i<n;i++)o.shapes.Add(new Shape{t=1,x0=s[i]+x,z0=s[n+i]+z,r=s[2*n+i],y0=s[3*n+i]+y,y1=s[4*n+i]+y});
  s=Pak.Floats(key+"tr");n=s.Length/9;
  for(int i=0;i<n;i++){
   var q=new Shape{t=3,x0=s[i]+x,y0=s[n+i]+y,z0=s[2*n+i]+z,x1=s[3*n+i]+x,z1=s[4*n+i]+z,x2=s[5*n+i]+x,z2=s[6*n+i]+z,gx=s[7*n+i],gz=s[8*n+i]};double D=(q.x1-q.x0)*(q.z2-q.z0)-(q.x2-q.x0)*(q.z1-q.z0);if(Math.Abs(D)<1e-6)continue;q.e=D>0?1:-1;q.l=.004*Math.Sqrt(Math.Abs(D));o.shapes.Add(q);
  }
  s=Pak.Floats(key+"po");for(int i=0;i<s.Length;){int m=(int)s[i+1];var q=new Shape{t=2,y0=s[i]+y,p=new double[m*2]};for(int j=0;j<m;j++){q.p[j*2]=s[i+2+j*2]+x;q.p[j*2+1]=s[i+3+j*2]+z;}o.shapes.Add(q);i+=2+2*m;}
  var e=Pak.Find(key+"hh");o.h0=e.a;o.h=Pak.PlaneShorts(key+"hh");o.hf=Pak.Read(key+"hf");o.hk=Pak.Read(key+"hk");
  o.kind=new byte[65536];Pak.Grid(Pak.Read(key+"kd"),0,256,256,o.kind,0,1);o.edge=new byte[65536];Pak.Grid(Pak.Read(key+"eg"),0,256,256,o.edge,0,1);return o;
 }
 public List<Shape> Add(Data q){
  int cx=(q.ix+4)&15,cz=(11-q.iz)&15;
  for(int j=0;j<129;j++)for(int i=0;i<129;i++){int s=j*129+i,o=(cz*128+j&HW-1)*HW+(cx*128+i&HW-1);H[o]=(q.h0+q.h[s])*.001f;HF[o]=(sbyte)q.hf[s];HK[o]=q.hk[s];}
  for(int j=0;j<256;j++){Buffer.BlockCopy(q.kind,j*256,kind,(cz*256+j)*KW+cx*256,256);Buffer.BlockCopy(q.edge,j*256,edge,(cz*256+j)*KW+cx*256,256);}
  var own=new List<Shape>(q.shapes.Count);
  foreach(var s in q.shapes){
   if(s.t==0)Put(s,Math.Min(s.x0,s.x1),Math.Min(s.z0,s.z1),Math.Max(s.x0,s.x1),Math.Max(s.z0,s.z1),own);
   else if(s.t==1)Put(s,s.x0-s.r,s.z0-s.r,s.x0+s.r,s.z0+s.r,own);
   else if(s.t==3)Put(s,Math.Min(s.x0,Math.Min(s.x1,s.x2)),Math.Min(s.z0,Math.Min(s.z1,s.z2)),Math.Max(s.x0,Math.Max(s.x1,s.x2)),Math.Max(s.z0,Math.Max(s.z1,s.z2)),own);
   else{double a=1e9,b=1e9,c=-1e9,d=-1e9;for(int i=0;i<s.p.Length;i+=2){a=Math.Min(a,s.p[i]);b=Math.Min(b,s.p[i+1]);c=Math.Max(c,s.p[i]);d=Math.Max(d,s.p[i+1]);}Put(s,a,b,c,d,own);}
  }
  return own;
 }
 public void Remove(List<Shape> S){if(S!=null)foreach(var s in S)for(int i=s.a;i<=s.b;i++)for(int j=s.c;j<=s.d;j++)L[I(i,j)]?.Remove(s);}

 // ---- ground
 public double Ground(double x,double z){
  double u=(x+X0)/1.2,v=(Z1-z)/1.2;int i=(int)Math.Floor(u),j=(int)Math.Floor(v);double f=u-i,g=v-j;int i0=i&HW-1,i1=i+1&HW-1,j0=(j&HW-1)*HW,j1=(j+1&HW-1)*HW;bool odd=(i+j&1)==0;
  double A(double a,double b,double c,double d)=>odd?(f>g?a+(b-a)*f+(d-b)*g:a+(d-c)*f+(c-a)*g):(f+g<1?a+(b-a)*f+(c-a)*g:d+(c-d)*(1-f)+(b-d)*(1-g));
  double y=A(H[j0+i0],H[j0+i1],H[j1+i0],H[j1+i1]);return A(HF[j0+i0],HF[j0+i1],HF[j1+i0],HF[j1+i1])<0?y-A(HK[j0+i0],HK[j0+i1],HK[j1+i0],HK[j1+i1])/1000:y;
 }
 static int Cell(double x,double z)=>((int)Math.Floor((Z1-z)/.6)&KW-1)*KW+((int)Math.Floor((x+X0)/.6)&KW-1);
 /// <summary>0 grass, 1 asphalt, 2 setts, 3 paving, 4 gravel, 5 forest floor.</summary>
 public int Surface(double x,double z)=>kind[Cell(x,z)];
 public int Edge(double x,double z)=>edge[Cell(x,z)];

 // ---- raised surfaces: platforms and level crossings
 sealed class Pad {public double x,z,c,s,d;public int nx,nz;public short[] y,h;}
 readonly Dictionary<long,List<Pad>> pads=new Dictionary<long,List<Pad>>();
 public void LoadPads(){
  pads.Clear();var f=Pak.RawFloats("pads.f");var q=Pak.RawInts("pads.i");var d=Pak.RawShorts("pads.d");
  for(int k=0;k<f.Length/5;k++){
   var p=new Pad{x=f[k*5],z=f[k*5+1],c=f[k*5+2],s=f[k*5+3],d=f[k*5+4],nx=q[k*3],nz=q[k*3+1]};int n=p.nx*p.nz,o=q[k*3+2];p.y=new short[n];p.h=new short[n];Array.Copy(d,o,p.y,0,n);Array.Copy(d,o+n,p.h,0,n);
   double a=1e9,b=1e9,e=-1e9,g=-1e9;foreach(int i in new[]{0,p.nx-1})foreach(int j in new[]{0,p.nz-1}){double u=i*p.d,v=j*p.d,x=p.x+u*p.c+v*p.s,z=p.z-u*p.s+v*p.c;a=Math.Min(a,x);b=Math.Min(b,z);e=Math.Max(e,x);g=Math.Max(g,z);}
   for(int i=(int)Math.Floor(a/16);i<=(int)Math.Floor(e/16);i++)for(int j=(int)Math.Floor(b/16);j<=(int)Math.Floor(g/16);j++){long m=(long)i<<32|(uint)j;if(!pads.TryGetValue(m,out var l))pads[m]=l=new List<Pad>();l.Add(p);}
  }
 }
 public double Lift(double x,double z){
  if(!pads.TryGetValue((long)(int)Math.Floor(x/16)<<32|(uint)(int)Math.Floor(z/16),out var l))return 0;double r=double.NaN;
  foreach(var p in l){
   double dx=x-p.x,dz=z-p.z,u=(dx*p.c-dz*p.s)/p.d,v=(dx*p.s+dz*p.c)/p.d;if(u<0||v<0||u>p.nx-1||v>p.nz-1)continue;int i=Math.Min(p.nx-2,(int)u),j=Math.Min(p.nz-2,(int)v),o=j*p.nx+i;double f=u-i,g=v-j;
   double Q(short[] A)=>(A[o]*(1-f)+A[o+1]*f)*(1-g)+(A[o+p.nx]*(1-f)+A[o+p.nx+1]*f)*g;
   if(Q(p.h)>.8){double y=Q(p.y)/200;if(double.IsNaN(r)||y>r)r=y;}
  }
  return double.IsNaN(r)?0:Math.Max(0,r-Ground(x,z));
 }
 /// <summary>Floors of the shops: NaN outside.</summary>
 public Func<double,double,double> Shop=(x,z)=>double.NaN;

 // ---- questions
 static double Roof(Shape s,double x,double z){
  double l=-s.l,a=s.e*((s.x1-s.x0)*(z-s.z0)-(x-s.x0)*(s.z1-s.z0)),b=s.e*((s.x2-s.x1)*(z-s.z1)-(x-s.x1)*(s.z2-s.z1)),c=s.e*((s.x0-s.x2)*(z-s.z2)-(x-s.x2)*(s.z0-s.z2));
  return a<l||b<l||c<l?double.NaN:s.y0+(x-s.x0)*s.gx+(z-s.z0)*s.gz;
 }
 /// <summary>Moves a circle out of walls and posts. hit: direction of the wall and how deep the circle was in it.</summary>
 public bool Push(ref double px,ref double pz,double r,double y0,double y1,out double hx,out double hz,out double deep){
  hx=hz=deep=0;bool hit=false;
  for(int it=0;it<3;it++){
   bool any=false;int t=++tag,a=K(px-r),b=K(px+r),c=K(pz-r),d=K(pz+r);
   for(int i=a;i<=b;i++)for(int j=c;j<=d;j++){
    var l=L[I(i,j)];if(l==null)continue;
    for(int q=0;q<l.Count;q++){
     var s=l[q];if(s.tag==t)continue;s.tag=t;if(s.t>1||s.y1<=y0||s.y0>=y1||s.carOnly&&r<.6)continue;double cx,cz,rr=r;
     if(s.t==1){cx=s.x0;cz=s.z0;rr=r+s.r;}
     else{double dx=s.x1-s.x0,dz=s.z1-s.z0,u=Clamp(((px-s.x0)*dx+(pz-s.z0)*dz)/(dx*dx+dz*dz+1e-9),0,1);if(s.ya!=s.yb&&s.ya+(s.yb-s.ya)*u<=y0)continue;cx=s.x0+u*dx;cz=s.z0+u*dz;}
     double nx=px-cx,nz=pz-cz,w=Hyp(nx,nz);if(w>=rr)continue;if(w<1e-5){nx=1;nz=0;}else{nx/=w;nz/=w;}double e=rr-w+1e-4;px+=nx*e;pz+=nz*e;any=hit=true;hx+=nx;hz+=nz;deep=Math.Max(deep,e);
    }
   }
   if(!any)break;
  }
  if(hit){double l=Hyp(hx,hz);if(l==0)l=1;hx/=l;hz/=l;}return hit;
 }
 public bool Hit(double x,double z,double r,double y0,double y1){
  int a=K(x-r),b=K(x+r),c=K(z-r),d=K(z+r);
  for(int i=a;i<=b;i++)for(int j=c;j<=d;j++){
   var l=L[I(i,j)];if(l==null)continue;
   for(int n=0;n<l.Count;n++){
    var s=l[n];if(s.t>1||s.y1<=y0||s.y0>=y1||s.carOnly&&r<.6)continue;double cx,cz,R=r;
    if(s.t==1){cx=s.x0;cz=s.z0;R+=s.r;}else{double ex=s.x1-s.x0,ez=s.z1-s.z0,u=Clamp(((x-s.x0)*ex+(z-s.z0)*ez)/(ex*ex+ez*ez+1e-9),0,1);if(s.ya!=s.yb&&s.ya+(s.yb-s.ya)*u<=y0)continue;cx=s.x0+u*ex;cz=s.z0+u*ez;}
    double nx=x-cx,nz=z-cz;if(nx*nx+nz*nz<R*R)return true;
   }
  }
  return false;
 }
 public bool Free(double x,double z,double r,double y0,double y1)=>!Hit(x,z,r,y0,y1);
 /// <summary>A roof between two heights over a place.</summary>
 public bool Under(double x,double z,double y0,double y1){
  int a=K(x-.02),b=K(x+.02),c=K(z-.02),d=K(z+.02);
  for(int i=a;i<=b;i++)for(int j=c;j<=d;j++){var l=L[I(i,j)];if(l!=null)foreach(var s in l)if(s.t==3){double v=Roof(s,x,z);if(v>y0&&v<y1)return true;}}
  return false;
 }
 /// <summary>Highest floor that is not above y.</summary>
 public double Floor(double x,double z,double y){
  double h=Ground(x,z)+Lift(x,z);if(y<7.9){double q=Shop(x,z);if(!double.IsNaN(q))return q;}
  int t=++tag,a=K(x-.02),b=K(x+.02),c=K(z-.02),d=K(z+.02);
  for(int i=a;i<=b;i++)for(int j=c;j<=d;j++){
   var l=L[I(i,j)];if(l==null)continue;
   foreach(var s in l){
    if(s.tag==t)continue;s.tag=t;
    if(s.t==3){double v=Roof(s,x,z);if(v<=y&&v>h)h=v;continue;}
    if(s.t!=2||s.y0>y||s.y0<=h)continue;var P=s.p;bool inside=false;int n=P.Length/2;
    for(int k=0,m=n-1;k<n;m=k++)if(P[k*2+1]>z!=P[m*2+1]>z&&x<(P[m*2]-P[k*2])*(z-P[k*2+1])/(P[m*2+1]-P[k*2+1])+P[k*2])inside=!inside;
    if(inside)h=s.y0;
   }
  }
  return h;
 }
 /// <summary>Share of the way from a to b that is free of walls and roofs: keeps the camera in front of them.</summary>
 public double Ray(double ax,double ay,double az,double bx,double by,double bz){
  double t=1,mx=(ax+bx)/2,mz=(az+bz)/2,R=Hyp(ax-bx,az-bz)/2+.3,dx=bx-ax,dz=bz-az,dy=by-ay;int g=++tag,a=K(mx-R),b=K(mx+R),c=K(mz-R),d=K(mz+R);
  for(int i=a;i<=b;i++)for(int j=c;j<=d;j++){
   var l=L[I(i,j)];if(l==null)continue;
   foreach(var s in l){
    if(s.tag==g)continue;s.tag=g;
    if(s.t==3){for(int k=0;k<2;k++){double o=k*.22,f=ay+o-s.y0-(ax-s.x0)*s.gx-(az-s.z0)*s.gz,h=by+o-s.y0-(bx-s.x0)*s.gx-(bz-s.z0)*s.gz;if(f>0==h>0)continue;double w=f/(f-h);if(w<t&&!double.IsNaN(Roof(s,ax+dx*w,az+dz*w)))t=w;}continue;}
    if(s.t!=0||s.carOnly)continue;double ex=s.x1-s.x0,ez=s.z1-s.z0,q=dx*ez-dz*ex;if(Math.Abs(q)<1e-9)continue;
    double u=((s.x0-ax)*ez-(s.z0-az)*ex)/q,v=((s.x0-ax)*dz-(s.z0-az)*dx)/q;if(u<0||u>t||v<-.02||v>1.02)continue;double y=ay+dy*u;if(y>s.y0-.1&&y<s.ya+(s.yb-s.ya)*Clamp(v,0,1)+.15)t=u;
   }
  }
  return t;
 }
}
