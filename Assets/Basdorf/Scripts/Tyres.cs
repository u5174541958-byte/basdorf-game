using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

/// <summary>What sliding tyres leave behind: dark marks that stay on the road and smoke that drifts away.</summary>
public sealed class Tyres : IDisposable {
 struct Mark {public Vector3 a;public float sa;public Vector3 b;public float sb;public Vector3 side;public float at;}
 struct Puff {public Vector3 p;public float size,a,turn,low,grey;}
 sealed class Live {public Vector3 p,v;public float age,life,size,a,turn,low;}
 const int N=2048,Most=230;readonly Mark[] marks=new Mark[N];int next,used;bool fresh;ComputeBuffer mb,pb;readonly List<Live> puffs=new List<Live>();readonly Puff[] show=new Puff[Most];
 readonly Vector3[] last=new Vector3[4];readonly float[] was=new float[4],run=new float[4],due=new float[4];readonly bool[] on=new bool[4];readonly System.Random rnd=new System.Random(3);readonly Material m;static readonly int iMarks=Shader.PropertyToID("_BfMarks"),iPuffs=Shader.PropertyToID("_BfPuffs");
 public int Marks=>used;public int Smoke=>puffs.Count;
 public Tyres(){m=new Material(Resources.Load<Shader>("Shaders/Tyres")){hideFlags=HideFlags.HideAndDontSave};}
 float R(float a,float b)=>a+(b-a)*(float)rnd.NextDouble();
 void Put(Vector3 a,float sa,Vector3 b,float sb,float wide,float at){var d=b-a;d.y=0;if(d.sqrMagnitude<1e-5f)return;d.Normalize();marks[next]=new Mark{a=a,sa=sa,b=b,sb=sb,side=new Vector3(d.z,0,-d.x)*wide,at=at};next=(next+1)%N;used=Math.Min(N,used+1);fresh=true;}
 public void Feed(Game g,float dt,float rain){
  for(int i=puffs.Count-1;i>=0;i--){var q=puffs[i];q.age+=dt;if(q.age>=q.life){puffs.RemoveAt(i);continue;}q.size+=dt*Mathf.Max(.25f,1.25f-q.age*.55f);q.v*=Mathf.Exp(-dt*1.7f);q.p+=(q.v+new Vector3(.35f,.10f,.12f))*dt;}
  var M=g.mech.make;if(!g.driving||M.two||dt<=0){for(int i=0;i<4;i++)on[i]=false;return;}
  var c=g.c;double s=Math.Sin(c.yaw),k=Math.Cos(c.yaw),side=c.vx*k-c.vz*s,v=Math.Abs(c.v);
  for(int i=0;i<4;i++){
   bool front=i<2;double u=(i%2==0?-1:1)*(front?M.trackF:M.trackR),z=front?M.Front:M.Rear,lat=Math.Abs(side+c.r*z*(M.simple?0:1));float slip=Mathf.Clamp01((float)(lat-1.4)/2.8f);
   if(!front&&g.wish.hand&&v>2.5)slip=Mathf.Max(slip,.85f);if(c.brk>.9&&v>7)slip=Mathf.Max(slip,M.simple?.50f:.16f);if(!front&&!M.simple&&g.mech.sport&&c.thr>.95&&c.v>.3&&c.v<8)slip=Mathf.Max(slip,.6f);
   var p=new Vector3((float)(c.x+k*u+s*z),(float)c.w[i],(float)(c.z-s*u+k*z));float mark=slip*(1-.65f*rain),wide=M.simple?.10f:front?.115f:.145f;if(on[i]&&(p-last[i]).sqrMagnitude>6)on[i]=false;
   if(slip>.05f){if(!on[i]){on[i]=true;last[i]=p;was[i]=0;}else if((p-last[i]).sqrMagnitude>.02f){Put(last[i],was[i],p,mark,wide,run[i]);run[i]+=(p-last[i]).magnitude;last[i]=p;was[i]=mark;}}else if(on[i]){Put(last[i],was[i],p,0,wide,run[i]);on[i]=false;}
   if(slip>.42f&&rain<.35f&&v>1.2){due[i]+=dt*30*slip;while(due[i]>1&&puffs.Count<Most){due[i]-=1;puffs.Add(new Live{p=p+new Vector3(R(-.14f,.14f),R(.08f,.20f),R(-.14f,.14f)),v=new Vector3((float)c.vx*.16f+R(-.4f,.4f),R(.25f,.7f),(float)c.vz*.16f+R(-.4f,.4f)),life=R(1.3f,2.5f),size=R(.18f,.30f),a=R(.22f,.38f)*slip,turn=R(0,6.28f),low=p.y});}}
  }
 }
 public void DrawMarks(CommandBuffer c){if(used==0)return;if(mb==null)mb=new ComputeBuffer(N,48);if(fresh){mb.SetData(marks);fresh=false;}c.SetGlobalBuffer(iMarks,mb);c.DrawProcedural(Matrix4x4.identity,m,0,MeshTopology.Triangles,used*6,1);}
 public void DrawSmoke(CommandBuffer c,Vector3 eye){
  int n=puffs.Count;if(n==0)return;puffs.Sort((a,b)=>(b.p-eye).sqrMagnitude.CompareTo((a.p-eye).sqrMagnitude));for(int i=0;i<n;i++){var q=puffs[i];float t=q.age/q.life;show[i]=new Puff{p=q.p,size=q.size,a=q.a*Mathf.Min(1,q.age*9)*Mathf.Pow(1-t,1.4f),turn=q.turn+q.age*.3f,low=q.low,grey=.92f};}
  if(pb==null)pb=new ComputeBuffer(Most,32);pb.SetData(show,0,0,n);c.SetGlobalBuffer(iPuffs,pb);c.DrawProcedural(Matrix4x4.identity,m,1,MeshTopology.Triangles,n*6,1);
 }
 public void Dispose(){mb?.Release();pb?.Release();if(m)UnityEngine.Object.Destroy(m);}
}
