using System;
using System.Collections.Generic;
using System.Threading.Tasks;

/// <summary>Navigation on the streets of the game: shortest way on a grid of 2.4 m, distance that is left, next turn.</summary>
public sealed class Route {
 const int W=1024;const double S=2.4,X0=-614.4,Z1=1843.2;readonly byte[] road;readonly int rows;
 public readonly List<double[]> way=new List<double[]>();public int progress;public double remaining;public string name="",status="";public double[] goal;double[] planned;Task<List<double[]>> work;double wait;
 public Route(byte[] bits){if(bits.Length<W*W/8||bits.Length%(W/8)!=0)throw new Exception("Дорожная сеть повреждена");road=bits;rows=bits.Length/(W/8);}
 bool At(int n)=>n>=0&&n<W*rows&&(road[n>>3]&1<<(n&7))!=0;
 static double[] World(int i)=>new[]{X0+(i%W+.5)*S,Z1-(i/W+.5)*S};
 int Snap(double x,double z){int c=(int)Math.Floor((x-X0)/S),r=(int)Math.Floor((Z1-z)/S),best=-1,bd=int.MaxValue;for(int y=Math.Max(0,r-24);y<=Math.Min(rows-1,r+24);y++)for(int a=Math.Max(0,c-24);a<=Math.Min(W-1,c+24);a++){int i=y*W+a;if(!At(i))continue;int d=(a-c)*(a-c)+(y-r)*(y-r);if(d<bd){best=i;bd=d;}}return best;}
 /// <summary>A* over the road cells.</summary>
 public List<double[]> Search(double x,double z,double X,double Z){
  int s=Snap(x,z),t=Snap(X,Z);if(s<0||t<0)return null;int n=W*rows,tc=t%W,tr=t/W;var dist=new float[n];var parent=new int[n];var done=new bool[n];for(int i=0;i<n;i++){dist[i]=float.PositiveInfinity;parent[i]=-1;}var heap=new List<int>();var f=new List<double>();
  double H(int i){int a=Math.Abs(i%W-tc),b=Math.Abs(i/W-tr);return Math.Max(a,b)+.41421356*Math.Min(a,b);}
  void Push(int i,double p){int k=heap.Count;heap.Add(i);f.Add(p);while(k>0){int a=(k-1)>>1;if(f[a]<=p)break;heap[k]=heap[a];f[k]=f[a];k=a;}heap[k]=i;f[k]=p;}
  int Pop(){int a=heap[0],e=heap.Count-1,v=heap[e];double p=f[e];heap.RemoveAt(e);f.RemoveAt(e);if(heap.Count>0){int k=0;while(k*2+1<heap.Count){int l=k*2+1;if(l+1<heap.Count&&f[l+1]<f[l])l++;if(f[l]>=p)break;heap[k]=heap[l];f[k]=f[l];k=l;}heap[k]=v;f[k]=p;}return a;}
  dist[s]=0;Push(s,H(s));int visits=0;
  while(heap.Count>0&&visits<300000){
   int i=Pop();if(done[i])continue;done[i]=true;visits++;if(i==t){var o=new List<double[]>();for(int k=t;k>=0;k=parent[k]){o.Add(World(k));if(k==s)break;}o.Reverse();return o;}
   int c=i%W,r=i/W;for(int dy=-1;dy<=1;dy++)for(int dx=-1;dx<=1;dx++){if(dx==0&&dy==0)continue;int a=c+dx,b=r+dy,j=b*W+a;if(a<0||a>=W||b<0||b>=rows||done[j]||!At(j))continue;if(dx!=0&&dy!=0&&!At(i+dx)&&!At(i+dy*W))continue;// Prefer the interior of a street to shaving a corner along its kerb.
    double step=dx!=0&&dy!=0?Math.Sqrt(2):1;
    if(!At(j-1)||!At(j+1)||!At(j-W)||!At(j+W))step*=1.28;
    float cost=(float)(dist[i]+step);if(cost+1e-5<dist[j]){dist[j]=cost;parent[j]=i;Push(j,cost+H(j));}}
  }
  return null;
 }
 public void Plan(string n,double x,double z,double X,double Z){name=n;goal=new[]{X,Z};way.Clear();progress=0;remaining=0;status="Ищу дорогу…";planned=new[]{x,z};work=Task.Run(()=>Search(x,z,X,Z));}
 public void Clear(){goal=null;way.Clear();progress=0;remaining=0;status="";name="";work=null;}
 public static string Far(double m)=>m>=1000?(m/1000).ToString("0.0",System.Globalization.CultureInfo.InvariantCulture).Replace('.',',')+" км":Math.Round(m)+" м";
 /// <summary>The next bend on the way: metres to it, angle (right is more than 0), 0 none. chime grows by one when it is time to say so.</summary>
 public double turnIn,turnBy;public int chime;int told=-1,stage;
 void Ahead(int at){
  turnIn=turnBy=0;const double B=9;double run=0;int n=way.Count;double[] P(int i,double d,int dir){double x=way[i][0],z=way[i][1];while(d>0&&i+dir>=0&&i+dir<n){double a=way[i+dir][0]-x,b=way[i+dir][1]-z,l=Hyp(a,b);if(l>=d){return new[]{x+a/l*d,z+b/l*d};}d-=l;i+=dir;x=way[i][0];z=way[i][1];}return new[]{x,z};}
  double Bend(int i){var a=P(i,B,-1);var b=P(i,B,1);var c=way[i];if(Hyp(c[0]-a[0],c[1]-a[1])<B*.6||Hyp(b[0]-c[0],b[1]-c[1])<B*.6)return 0;return Game.Wrap(Math.Atan2(b[0]-c[0],b[1]-c[1])-Math.Atan2(c[0]-a[0],c[1]-a[1]));}
  for(int i=at+1;i<n&&run<900;i++){run+=Hyp(way[i][0]-way[i-1][0],way[i][1]-way[i-1][1]);double t=Bend(i);if(Math.Abs(t)<.62)continue;int k=i;double r=run,best=t,bestRun=run;for(int j=i+1;j<n&&r-run<16;j++){r+=Hyp(way[j][0]-way[j-1][0],way[j][1]-way[j-1][1]);double u=Bend(j);if(Math.Abs(u)>Math.Abs(best)){best=u;bestRun=r;k=j;}}
   turnIn=bestRun;turnBy=best;if(told<0||Math.Abs(k-told)>6){stage=0;}told=k;int s=turnIn<38?2:turnIn<165?1:0;if(s>stage){stage=s;chime++;}return;}
 }
 static string Near(double m)=>m<12?"":"через "+(m>=300?Math.Round(m/100)*100:m>=100?Math.Round(m/50)*50:Math.Max(10,Math.Round(m/10)*10))+" м ";
 public void Step(double dt,double x,double z,double yaw,bool car){
  if(work!=null&&work.IsCompleted){var p=work.IsFaulted?null:work.Result;work=null;way.Clear();if(p==null||p.Count==0)status="По дорогам туда не проехать";else way.AddRange(p);wait=0;}
  if(goal==null||way.Count==0||(wait-=dt)>0)return;wait=.3;
  double best=1e18;int at=progress;for(int i=Math.Max(0,progress-8);i<Math.Min(way.Count,progress+100);i++){double d=Hyp(x-way[i][0],z-way[i][1]);if(d<best){best=d;at=i;}}
  progress=at;double rem=best;for(int i=at+1;i<way.Count;i++)rem+=Hyp(way[i][0]-way[i-1][0],way[i][1]-way[i-1][1]);remaining=rem;if(rem<9){status="Ты на месте";return;}
  if(best>25&&car&&Hyp(x-planned[0],z-planned[1])>25){Plan(name,x,z,goal[0],goal[1]);return;}
  var q=way[Math.Min(way.Count-1,at+7)];double t=Game.Wrap(Math.Atan2(q[0]-x,q[1]-z)-yaw);status=best>14?"Выезжай на отмеченную дорогу":Math.Abs(t)>2.35?"Развернись":"";Ahead(at);if(status==""){string w=turnBy==0?"Прямо":Near(turnIn)+(Math.Abs(turnBy)<.95?turnBy>0?"правее":"левее":turnBy>0?"направо":"налево");status=char.ToUpper(w[0])+w.Substring(1);}
 }
 static double Hyp(double a,double b)=>Math.Sqrt(a*a+b*b);
}
