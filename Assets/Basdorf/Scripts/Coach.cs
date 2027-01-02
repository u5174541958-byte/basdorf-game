using System;
using System.Collections.Generic;
using System.Threading.Tasks;
using UnityEngine;
using UnityEngine.Rendering;

/// <summary>A car with its own detailed model and pictures (packs car_911_*.bpk, made by tools/unity/car). Draws the pieces that Game puts into the list of actors.</summary>
public sealed class Coach : IDisposable {
 sealed class Group {public int cl,mi,sub;}readonly Dictionary<string,List<Group>> parts=new Dictionary<string,List<Group>>();readonly Mesh mesh;readonly Material m;readonly Texture2D[] a=new Texture2D[16],b=new Texture2D[16];readonly Queue<(Texture2D[] to,int i,Pak.Entry e,Task<byte[]> t,bool srgb)> wait=new Queue<(Texture2D[],int,Pak.Entry,Task<byte[]>,bool)>();
 readonly Dictionary<string,Matrix4x4> was=new Dictionary<string,Matrix4x4>(),now=new Dictionary<string,Matrix4x4>();readonly MaterialPropertyBlock p=new MaterialPropertyBlock();
 static readonly int iNow=Shader.PropertyToID("_BfNow"),iWas=Shader.PropertyToID("_BfWas"),iA=Shader.PropertyToID("tA"),iB=Shader.PropertyToID("tB"),iOn=Shader.PropertyToID("_BfOn"),iOn2=Shader.PropertyToID("_BfOn2"),iCabin=Shader.PropertyToID("_BfCabin"),iPaint=Shader.PropertyToID("_BfPaint"),iOn3=Shader.PropertyToID("_BfOn3"),iDial=Shader.PropertyToID("tA_Dial");
 readonly string id;public readonly Make make;
 public static List<Coach> Open(){var l=new List<Coach>();foreach(var m in new[]{Make.Porsche,Make.Scooter})if(Pak.Has(m.id+".v"))l.Add(new Coach(m));return l;}
 Coach(Make make){
  this.make=make;id=make.id;var e=Pak.Find(id+".v");var v=Pak.Read(e);var i=Pak.RawInts(id+".i");mesh=new Mesh{name="car",hideFlags=HideFlags.HideAndDontSave,indexFormat=IndexFormat.UInt32};
  mesh.SetVertexBufferParams(e.a,new VertexAttributeDescriptor(VertexAttribute.Position),new VertexAttributeDescriptor(VertexAttribute.Normal,VertexAttributeFormat.SNorm8,4),new VertexAttributeDescriptor(VertexAttribute.Tangent,VertexAttributeFormat.SNorm8,4),new VertexAttributeDescriptor(VertexAttribute.Color,VertexAttributeFormat.UNorm8,4),new VertexAttributeDescriptor(VertexAttribute.TexCoord0,VertexAttributeFormat.Float32,2));
  const MeshUpdateFlags f=MeshUpdateFlags.DontRecalculateBounds|MeshUpdateFlags.DontValidateIndices;mesh.SetVertexBufferData(v,0,0,v.Length,0,f);mesh.SetIndexBufferParams(i.Length,IndexFormat.UInt32);mesh.SetIndexBufferData(i,0,0,i.Length,f);var l=Pak.Text(id+".t").Split('\n');mesh.subMeshCount=l.Length;
  for(int k=0;k<l.Length;k++){var q=l[k].Split(';');if(!parts.TryGetValue(q[0],out var g))parts[q[0]]=g=new List<Group>();g.Add(new Group{cl=int.Parse(q[1]),mi=int.Parse(q[2]),sub=k});mesh.SetSubMesh(k,new SubMeshDescriptor(int.Parse(q[3]),int.Parse(q[4])),f);}
  mesh.bounds=new Bounds(Vector3.zero,Vector3.one*1e5f);mesh.UploadMeshData(true);var s=Resources.Load<Shader>("Shaders/Coach");if(!s||!s.isSupported)throw new Exception("Шейдер Coach не найден");m=new Material(s){hideFlags=HideFlags.HideAndDontSave};
  for(int k=0;k<16;k++)foreach(var (c,to) in new[]{("a",a),("b",b)}){var n=id+"."+c+"."+k;if(!Pak.Has(n))continue;var x=Pak.Find(n);wait.Enqueue((to,k,x,Task.Run(()=>Pak.Read(x)),c=="a"));}
 }
 /// <summary>Once per picture: one picture goes to the graphics card, lamps are switched.</summary>
 int dented;readonly Vector4[] dp=new Vector4[10],dd=new Vector4[10];
 public void Tick(Game g){
  if(wait.Count>0&&wait.Peek().t.IsCompleted){var (to,i,e,t,srgb)=wait.Dequeue();var x=new Texture2D(e.a,e.b,TextureFormat.BC7,e.c,!srgb){name="car",hideFlags=HideFlags.HideAndDontSave,wrapMode=TextureWrapMode.Repeat,filterMode=FilterMode.Trilinear,anisoLevel=8};x.LoadRawTextureData(t.Result);x.Apply(false,true);to[i]=x;}
  foreach(var (k,v) in now)was[k]=v;now.Clear();foreach(var o in g.own){var q=o.mech;if(q.make!=make)continue;float B(bool v)=>v?1:0;bool sit=g.driving&&g.mech==q;m.SetVector(iOn,new Vector4(B(q.LowOn),B(q.HighOn),B(q.DayOn),B(q.ParkOn)));m.SetVector(iOn2,new Vector4(B(q.Left),B(q.Right),sit?(float)q.brake:0,(float)q.reverse));{var g0=Ink.Hex(make.two?0:Machine.Glow[q.glow].c).linear;float gk=q.power!=Machine.Power.Off&&!make.simple?.30f:0;m.SetVector(iCabin,new Vector4((q.cabin?1:0)+g0.r*gk,(q.cabin?.84f:0)+g0.g*gk,(q.cabin?.62f:0)+g0.b*gk,0));}dented=View.Fill(q.dents,dp,dd);m.SetVectorArray(View.iDent,dp);m.SetVectorArray(View.iDentD,dd);{var pc=Ink.Hex(Machine.Paints[q.paint].c).linear;m.SetVector(iPaint,new Vector4(pc.r,pc.g,pc.b,q.paint>0?1:0));}m.SetVector(iOn3,new Vector4(B(sit),B(q.On||q.power==Machine.Power.Crank),B(q.cabin),make.two?0:1));}
 }
 /// <summary>pass 0 surfaces, 1 glass, 2 shadow, 3 movement.</summary>
 public void Draw(CommandBuffer c,List<Game.Actor> A,int pass){
  if(wait.Count>0)return;foreach(var o in A){
   if(!parts.TryGetValue(o.m,out var l))continue;var w=Matrix4x4.TRS(new Vector3((float)o.p.x,(float)o.p.y,(float)o.p.z),new Quaternion((float)o.q.x,(float)o.q.y,(float)o.q.z,(float)o.q.w),Vector3.one);now[o.m]=w;if(!was.TryGetValue(o.m,out var old)||(old.GetColumn(3)-w.GetColumn(3)).sqrMagnitude>9)old=w;
   foreach(var g in l){if((g.cl>=7&&g.cl<=9)!=(pass==1)||pass==2&&g.cl==4)continue;p.Clear();p.SetMatrix(iNow,w);p.SetMatrix(iWas,old);p.SetFloat(View.iDentN,o.m.EndsWith("_body")||o.m.EndsWith("_doorl")||o.m.EndsWith("_doorr")?dented:0);p.SetFloat(iDial,g.cl==3&&o.m=="porsche_body"?1:0);if(a[g.mi])p.SetTexture(iA,a[g.mi]);if(b[g.mi])p.SetTexture(iB,b[g.mi]);c.DrawMesh(mesh,Matrix4x4.identity,m,g.sub,pass,p);}
  }
 }
 /// <summary>The windows once more with another material.</summary>
 public void Panes(CommandBuffer c,string part,Material wet,MaterialPropertyBlock b){if(wait.Count>0||!parts.TryGetValue(part,out var l))return;foreach(var g in l)if(g.cl>=7&&g.cl<=9)c.DrawMesh(mesh,Matrix4x4.identity,wet,g.sub,0,b);}
 public void Dispose(){if(mesh)UnityEngine.Object.Destroy(mesh);if(m)UnityEngine.Object.Destroy(m);foreach(var t in a)if(t)UnityEngine.Object.Destroy(t);foreach(var t in b)if(t)UnityEngine.Object.Destroy(t);}
}
