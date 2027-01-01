using System;using System.Collections.Generic;using System.IO;using System.Globalization;using System.Linq;
static class Program {
 static void Main(string[] a){
  CultureInfo.DefaultThreadCurrentCulture=CultureInfo.InvariantCulture;CultureInfo.CurrentCulture=CultureInfo.InvariantCulture;
  Pak.Open(a[0]);Console.WriteLine("blocks "+Pak.Count);var S=new Solid();S.LoadPads();S.Shop=ShopPlan.Floor;var st=Pak.RawFloats("start");var lm=Pak.RawFloats("limits");
  var g=new Game(S,new[]{new double[]{lm[0],lm[1],lm[2],lm[3]}},new double[]{st[0],st[1],st[2]},new double[]{st[3],st[4],st[5]});
  var have=new HashSet<(int,int)>();void Near(double x,double z){int i=(int)Math.Floor(x/153.6),j=(int)Math.Floor(z/153.6);for(int u=i-1;u<=i+1;u++)for(int v=j-1;v<=j+1;v++){string k=u+"_"+v+".";if(have.Contains((u,v))||!Pak.Has(k+"sg"))continue;have.Add((u,v));var t=Pak.RawFloats(k+"in");S.Add(Solid.Load(k,u,v,t[0],t[1],t[2]));}}
  double worst=0;int n=0,bad=0;
  if(a.Length>2&&a[1]=="near="){foreach(var q in a.Skip(2)){var c=q.Split(',').Select(double.Parse).ToArray();Near(c[0],c[1]);string o="";for(double r=.2;r<3;r+=.1)if(S.Hit(c[0],c[1],r,S.Ground(c[0],c[1])+.18,S.Ground(c[0],c[1])+1.48)){o=r.ToString("F1");break;}Console.WriteLine($"{q}: surface {S.Surface(c[0],c[1])}, ground {S.Ground(c[0],c[1]):F2}, nearest obstacle {o} m");}return;}
  foreach(var line in File.ReadLines(a[1])){
   var q=line.Split(';');var h=q[0].Split(',');string kind=h[0];double x=double.Parse(h[1]),z=double.Parse(h[2]),yaw=double.Parse(h[3]),mx=double.Parse(h[4]),my=double.Parse(h[5]);bool run=h[6]=="1";int steps=int.Parse(h[7]);Near(x,z);Near(x+40,z+40);Near(x-40,z-40);
   g.p=new Game.Walker{x=x,z=z,yaw=yaw};g.p.y=S.Floor(x,z,99);g.c=new Game.Car{x=x,z=z,yaw=yaw};g.c.y=S.Ground(x,z);g.driving=kind=="car";if(!g.driving){g.c.x=x+600;}g.yaw=yaw;g.NewPlace();g.wish.x=mx;g.wish.y=my;g.wish.run=run;
   double e=0;int at=-1;var R=q.Skip(1).Select(s=>s.Split(',').Select(double.Parse).ToArray()).ToArray();
   for(int i=0;i<steps;i++){g.Step(1/60.0);if(i%15==14){var r=R[i/15];double dx=g.driving?g.c.x-r[0]:g.p.x-r[0],dy=g.driving?g.c.y-r[1]:g.p.y-r[1],dz=g.driving?g.c.z-r[2]:g.p.z-r[2],d=Math.Sqrt(dx*dx+dy*dy+dz*dz);if(d>e){e=d;if(at<0&&d>.1)at=i;}}}
   n++;worst=Math.Max(worst,e);if(e>.1){bad++;Console.WriteLine($"{q[0]}: {e:F3} m, from step {at}; end C# {(g.driving?g.c.x:g.p.x):F2} {(g.driving?g.c.y:g.p.y):F2} {(g.driving?g.c.z:g.p.z):F2} JS {string.Join(" ",R[^1])}");}
  }
  Console.WriteLine($"runs {n}, different by more than 10 cm: {bad}, largest difference {worst:F4} m");
 }
}
