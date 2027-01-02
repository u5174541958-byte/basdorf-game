using System;
using System.Collections.Generic;
using System.Threading.Tasks;
using UnityEngine;
using UnityEngine.Experimental.Rendering;
using UnityEngine.Rendering;

/// <summary>
/// The town: 256 parts of 153.6 m. Every part has a light version that is always there (house shells, coarse ground, trees as cards) and
/// a full version that is loaded around the player. Reading and unpacking run in the background, only the upload to the graphics card happens here.
/// </summary>
public sealed class World : IDisposable {
 public const float PS=153.6f,CS=51.2f;
 /// <summary>Layers of the full mesh: town solid, fine details, painted on, cut out; yards and streets in their plain version solid, painted on, cut out.</summary>
 public const int TSolid=0,TFine=1,TDecal=2,TCut=3,YSolid=4,YDecal=5,YCut=6,FSolid=0,FDecal=1,FCut=2;
 public struct Group {public int model,first,count;public Bounds box;}
 public sealed class Part {
  public int ix,iz;public string key;public Vector3 at;public float farY;public Matrix4x4 near_,far_;public Bounds area;
  public Mesh farTown,farGround,cards;public bool farDecal;public int farIndex;
  public Mesh near,ground,fine;public bool[] has,hasFine,hasGround;public Bounds[] box,boxFine,boxGround;
  public Thing[] things;public Group[] groups;public List<Solid.Shape> solid;
  public int state,fineState;                       // 0 away, 1 on its way, 2 there
  public Task<Load> task;public Task<Fine> fineTask;public float d;public int uploads;
 }
 /// <summary>Place and heading, size and fade, tint: the same 48 bytes the shaders read.</summary>
 [System.Runtime.InteropServices.StructLayout(System.Runtime.InteropServices.LayoutKind.Sequential)]
 public struct Thing {public Vector4 P,S,T;}
 public sealed class Load {public Corner[] v,g;public int[] i,gi,t,gt;public float[] b,gb;public Thing[] things;public Group[] groups;public Solid.Data solid;public byte[] pb,pr,pm,pa;}
 public sealed class Fine {public Corner[] v;public int[] i,t;public float[] b;}
 sealed class Far {public Corner[] v,g;public int[] i,gi,t;public float[] b;public Card[] cards;public float[] info;}
 [System.Runtime.InteropServices.StructLayout(System.Runtime.InteropServices.LayoutKind.Sequential)]
 struct Card {public Vector3 p;public uint t;public Vector4 q,s;}
 public readonly List<Part> parts=new List<Part>();readonly Dictionary<long,Part> at=new Dictionary<long,Part>();
 public readonly Solid solid;readonly Models models;
 public Texture2D ground,roofs,surface,light;       // pictures of 2.4 km that repeat: ground colour, roof colour, signed distances, forest and sky light
 public int loading,ready,version;public string error="";
 static long Id(int x,int z)=>(long)x<<32|(uint)z;
 public Part Find(int x,int z)=>at.TryGetValue(Id(x,z),out var p)?p:null;
 public static int Cell(double v)=>(int)Math.Floor(v/PS);

 static readonly VertexAttributeDescriptor[] Layout={new VertexAttributeDescriptor(VertexAttribute.Position,VertexAttributeFormat.Float32,3),new VertexAttributeDescriptor(VertexAttribute.Normal,VertexAttributeFormat.UNorm8,4),new VertexAttributeDescriptor(VertexAttribute.Color,VertexAttributeFormat.UNorm8,4),new VertexAttributeDescriptor(VertexAttribute.TexCoord0,VertexAttributeFormat.SNorm16,2)};
 static readonly VertexAttributeDescriptor[] CardLayout={new VertexAttributeDescriptor(VertexAttribute.Position,VertexAttributeFormat.Float32,3),new VertexAttributeDescriptor(VertexAttribute.Color,VertexAttributeFormat.UNorm8,4),new VertexAttributeDescriptor(VertexAttribute.TexCoord0,VertexAttributeFormat.Float32,4),new VertexAttributeDescriptor(VertexAttribute.TexCoord1,VertexAttributeFormat.Float32,4)};
 const MeshUpdateFlags Quiet=MeshUpdateFlags.DontRecalculateBounds|MeshUpdateFlags.DontValidateIndices|MeshUpdateFlags.DontNotifyMeshUsers|MeshUpdateFlags.DontResetBoneBounds;
 static readonly Bounds Wide=new Bounds(Vector3.zero,Vector3.one*400);
 /// <summary>Mesh with one submesh per range of indices.</summary>
 public static Mesh Make<T>(string name,T[] v,VertexAttributeDescriptor[] layout,int[] ix,int[] ranges,int every=1) where T:struct{
  if(v.Length==0||ix.Length==0)return null;var m=new Mesh{name=name,hideFlags=HideFlags.HideAndDontSave};
  m.SetVertexBufferParams(v.Length,layout);m.SetVertexBufferData(v,0,0,v.Length,0,Quiet);m.SetIndexBufferParams(ix.Length,IndexFormat.UInt32);m.SetIndexBufferData(ix,0,0,ix.Length,Quiet);
  int n=ranges==null?1:ranges.Length/2;m.subMeshCount=n;for(int i=0;i<n;i++)m.SetSubMesh(i,new SubMeshDescriptor(ranges==null?0:ranges[i*2],ranges==null?ix.Length:ranges[i*2+1],MeshTopology.Triangles){bounds=Wide,firstVertex=0,vertexCount=v.Length},Quiet);
  m.bounds=Wide;m.UploadMeshData(true);return m;
 }
 public static Mesh Town(string name,Corner[] v,int[] ix,int[] ranges)=>Make(name,v,Layout,ix,ranges);

 public World(Solid s,Models m){
  solid=s;models=m;
  for(int x=-64;x<=64;x++)for(int z=-64;z<=64;z++){var k=x+"_"+z+".";if(!Pak.Has(k+"in"))continue;var p=new Part{ix=x,iz=z,key=k};parts.Add(p);at[Id(x,z)]=p;}
  ground=Window("ground colour",512,TextureFormat.DXT1,8);roofs=Window("roof colour",256,TextureFormat.DXT1,7);surface=Window("surfaces",256,TextureFormat.RGBA32,9);light=Window("forest and light",256,TextureFormat.RG16,9);
 }
 public void Bind(){
  Shader.SetGlobalTexture("tB",ground);Shader.SetGlobalTexture("tR",roofs);Shader.SetGlobalTexture("t1",surface);Shader.SetGlobalTexture("t2",light);
  var south=Vector4.zero;if(Pak.Has("south.bounds")){var b=Pak.RawFloats("south.bounds");south=new Vector4(b[0],b[1],b[2],-490);}
  Shader.SetGlobalVector("_BfSouthArea",south);
 }
 static Texture2D Window(string name,int tile,TextureFormat f,int mips){var t=new Texture2D(tile*16,tile*16,f,mips,true){name=name,wrapMode=TextureWrapMode.Repeat,filterMode=FilterMode.Trilinear,anisoLevel=8,hideFlags=HideFlags.HideAndDontSave};t.Apply(false,true);return t;}

 // ---- light versions: all of them, behind the loading screen
 public int FarCount=>parts.Count;int farNext;readonly Queue<(Part,Task<Far>)> farWork=new Queue<(Part,Task<Far>)>();
 /// <summary>Goes on loading the light versions; true when all are there.</summary>
 public bool LoadFar(float ms){
  float end=Time.realtimeSinceStartup+ms/1000;
  while(farWork.Count<12&&farNext<parts.Count){var p=parts[farNext++];farWork.Enqueue((p,Task.Run(()=>ReadFar(p.key))));}
  while(farWork.Count>0&&Time.realtimeSinceStartup<end){
   var (p,t)=farWork.Peek();if(!t.IsCompleted)return false;farWork.Dequeue();var q=t.Result;p.at=new Vector3(q.info[0],q.info[1],q.info[2]);p.farY=q.info[3];p.near_=Matrix4x4.Translate(p.at);p.far_=Matrix4x4.Translate(new Vector3(p.at.x,p.farY,p.at.z));
   p.farTown=Town("far "+p.key,q.v,q.i,Whole(q.t));p.farDecal=q.t.Length>=40&&q.t[39]>0;p.farGround=Town("far ground "+p.key,q.g,q.gi,null);if(q.cards.Length>0){var ix=new int[q.cards.Length/4*6];for(int i=0,k=0;k<q.cards.Length;k+=4){ix[i++]=k;ix[i++]=k+2;ix[i++]=k+1;ix[i++]=k+1;ix[i++]=k+2;ix[i++]=k+3;}p.cards=Make("cards "+p.key,q.cards,CardLayout,ix,null);}
   float lo=Mathf.Min(-20,q.b[19*6+1])+p.farY,hi=Mathf.Max(30,q.b[19*6+4])+p.farY;p.area=new Bounds();p.area.SetMinMax(new Vector3(p.at.x-PS/2-9,lo,p.at.z-PS/2-9),new Vector3(p.at.x+PS/2+9,hi,p.at.z+PS/2+9));ready++;
  }
  return farNext>=parts.Count&&farWork.Count==0;
 }
 Far ReadFar(string k){
  var q=new Far{info=Pak.RawFloats(k+"in"),v=Pak.Town(k+"av"),i=Pak.Indices(k+"ai"),t=Pak.RawInts(k+"at"),b=Pak.RawFloats(k+"ab"),g=Pak.Ground(k+"ev"),gi=Pak.Indices(k+"ei")};
  var d=Pak.Floats(k+"td");int n=d.Length/10;var g=Pak.RawInts(k+"tg");var c=new Card[n*4];float y0=q.info[1]-q.info[3];
  for(int a=0;a<g.Length;a+=4){var m=models.list[g[a+1]];for(int i=g[a+2],e=i+g[a+3];i<e;i++){
   float sx=d[4*n+i],sy=d[5*n+i];var o=new Card{p=new Vector3(d[i],d[n+i]+y0,d[2*n+i]),t=Pack(d[7*n+i],d[8*n+i],d[9*n+i]),s=new Vector4(m.w*sx,(m.h+.4f)*sy,.4f*sy,Mathf.Max(sx,sy))};
   for(int j=0;j<4;j++){o.q=new Vector4((j&1)==0?-1:1,j>>1,d[3*n+i],m.row);c[i*4+j]=o;}
  }}
  q.cards=c;return q;
 }
 static uint Pack(float r,float g,float b){uint U(float v)=>(uint)Mathf.Clamp(Mathf.RoundToInt(v*127.5f),0,255);return U(r)|U(g)<<8|U(b)<<16|0xff000000u;}

 // ---- full versions around the player
 // Additional rails on original tiles. Insert into the opaque range without replacing any old mesh.
 static void Spur(string k,Load q){
  if(!Pak.Has(k+"rv"))return;
  var vertices=Pak.Town(k+"rv");var indices=Pak.Indices(k+"ri");int n=q.v.Length;
  Array.Resize(ref q.v,n+vertices.Length);Array.Copy(vertices,0,q.v,n,vertices.Length);
  int end=q.t[18]+q.t[19],count=indices.Length;var combined=new int[q.i.Length+count];
  Array.Copy(q.i,combined,end);
  for(int i=0;i<count;i++)combined[end+i]=n+indices[i];
  Array.Copy(q.i,end,combined,end+count,q.i.Length-end);q.i=combined;
  q.t[19]+=count;
  for(int i=38;i<q.t.Length;i+=20)q.t[i]+=count;
  var b=Pak.RawFloats(k+"rb");
  for(int i=54;i<57;i++){q.b[i]=Math.Min(q.b[i],b[i]);q.b[i+3]=Math.Max(q.b[i+3],b[i+3]);}
 }
 Load ReadNear(Part p){
  string k=p.key;var q=new Load{v=Pak.Town(k+"nv"),i=Pak.Indices(k+"ni"),t=Pak.RawInts(k+"nt"),b=Pak.RawFloats(k+"nb"),g=Pak.Ground(k+"gv"),gi=Pak.Indices(k+"gi"),gt=Pak.RawInts(k+"gt"),gb=Pak.RawFloats(k+"gb"),pb=Pak.Read(k+"pb"),pr=Pak.Read(k+"pr")};
  Spur(k,q);var L=new List<Thing>();var G=new List<Group>();
  foreach(var w in new[]{"t","o"}){
   var d=Pak.Floats(k+w+"d");int n=d.Length/10,f0=L.Count;var g=Pak.RawInts(k+w+"g");var b=Pak.RawFloats(k+w+"b");
   for(int i=0;i<n;i++)L.Add(new Thing{P=new Vector4(d[i]+p.at.x,d[n+i]+p.at.y,d[2*n+i]+p.at.z,d[3*n+i]),S=new Vector4(d[4*n+i],d[5*n+i],d[6*n+i],1),T=new Vector4(d[7*n+i],d[8*n+i],d[9*n+i],0)});
   for(int a=0;a<g.Length/4;a++){var box=new Bounds();box.SetMinMax(new Vector3(b[a*6],b[a*6+1],b[a*6+2])+p.at,new Vector3(b[a*6+3],b[a*6+4],b[a*6+5])+p.at);G.Add(new Group{model=g[a*4+1],first=f0+g[a*4+2],count=g[a*4+3],box=box});}
  }
  q.things=L.ToArray();q.groups=G.ToArray();q.solid=Solid.Load(k,p.ix,p.iz,p.at.x,p.at.y,p.at.z);q.pm=Planes(Pak.Read(k+"pm"),4);q.pa=Planes(Pak.Read(k+"pa"),2);return q;
 }
 static byte[] Planes(byte[] s,int ch){var o=new byte[s.Length];int a=0;for(int w=256;w>=1;w>>=1){for(int c=0;c<ch;c++)Pak.Grid(s,a+c*w*w,w,w,o,a+c,ch);a+=w*w*ch;}return o;}
 Fine ReadFine(Part p){string k=p.key;return new Fine{v=Pak.Town(k+"fv"),i=Pak.Indices(k+"fi"),t=Pak.RawInts(k+"ft"),b=Pak.RawFloats(k+"fb")};}
 /// <summary>The tables of the packs list nine cells and the whole for every layer; here the whole is used.</summary>
 static int[] Whole(int[] t){int n=t.Length/20;var o=new int[n*2];for(int i=0;i<n;i++){o[i*2]=t[i*20+18];o[i*2+1]=t[i*20+19];}return o;}
 static void Boxes(float[] b,int[] t,Vector3 at,out Bounds[] box,out bool[] has){int n=t.Length/20;box=new Bounds[n];has=new bool[n];for(int i=0;i<n;i++){int k=(i*10+9)*6;has[i]=t[i*20+19]>0;box[i].SetMinMax(new Vector3(b[k],b[k+1],b[k+2])+at,new Vector3(b[k+3],b[k+4],b[k+5])+at);}}
 void Tile(Texture2D to,int size,TextureFormat f,int mips,byte[] data,Part p){
  var t=new Texture2D(size,size,f,mips,true){hideFlags=HideFlags.HideAndDontSave};t.LoadRawTextureData(data);t.Apply(false,true);int x=(p.ix+4&15)*size,y=(11-p.iz&15)*size;
  for(int m=0;m<mips;m++)Graphics.CopyTexture(t,0,m,0,0,Mathf.Max(1,size>>m),Mathf.Max(1,size>>m),to,0,m,x>>m,y>>m);UnityEngine.Object.Destroy(t);
 }
 /// <summary>One small step of the upload, so that no single picture takes long. True when the part is complete.</summary>
 bool Upload(Part p,Load q){
  switch(p.uploads++){
   case 0:p.near=Town("town "+p.key,q.v,q.i,Whole(q.t));Boxes(q.b,q.t,p.at,out p.box,out p.has);return false;
   case 1:p.ground=Town("ground "+p.key,q.g,q.gi,Whole(q.gt));Boxes(q.gb,q.gt,p.at,out p.boxGround,out p.hasGround);return false;
   case 2:Tile(ground,512,TextureFormat.DXT1,8,q.pb,p);Tile(roofs,256,TextureFormat.DXT1,7,q.pr,p);return false;
   case 3:Tile(surface,256,TextureFormat.RGBA32,9,q.pm,p);Tile(light,256,TextureFormat.RG16,9,q.pa,p);return false;
   default:p.things=q.things;p.groups=q.groups;p.solid=solid.Add(q.solid);version++;return true;
  }
 }
 static float Distance(Part p,double x,double z){double a=Math.Max(Math.Abs(p.at.x-x)-PS/2,0),b=Math.Max(Math.Abs(p.at.z-z)-PS/2,0);return (float)Math.Sqrt(a*a+b*b);}
 /// <summary>Call every picture with the place of the player. near, fine: distances up to which the full version and the detailed yards are shown.</summary>
 public void Tick(double x,double z,float near,float fine,float ms){
  float end=Time.realtimeSinceStartup+ms/1000;loading=0;int busy=0;Part best=null,bestFine=null;
  foreach(var p in parts){
   p.d=Distance(p,x,z);if(p.state==1||p.fineState==1)busy++;
   if(p.state==0&&p.d<near){loading++;if(best==null||p.d<best.d)best=p;}else if(p.state==2&&p.d>near+60)Drop(p);
   if(p.fineState==0&&p.state==2&&p.d<fine&&(bestFine==null||p.d<bestFine.d))bestFine=p;else if(p.fineState==2&&p.d>fine+50)DropFine(p);
  }
  if(busy<4){var p=best!=null&&(bestFine==null||best.d<=bestFine.d+40)?best:null;if(p!=null){p.state=1;p.uploads=0;p.task=Task.Run(()=>ReadNear(p));}else if(bestFine!=null){var q=bestFine;q.fineState=1;q.fineTask=Task.Run(()=>ReadFine(q));}}
  foreach(var p in parts){
   if(p.task!=null&&p.task.IsCompleted){if(p.task.IsFaulted){Fail(p,p.task.Exception);p.task=null;p.state=0;continue;}loading++;while(p.task!=null){if(Upload(p,p.task.Result)){p.state=2;p.task=null;}if(Time.realtimeSinceStartup>end)return;}}
   if(p.fineTask!=null&&p.fineTask.IsCompleted){if(p.fineTask.IsFaulted){Fail(p,p.fineTask.Exception);p.fineTask=null;p.fineState=0;continue;}var q=p.fineTask.Result;p.fine=Town("yards "+p.key,q.v,q.i,Whole(q.t));Boxes(q.b,q.t,p.at,out p.boxFine,out p.hasFine);p.fineState=2;p.fineTask=null;if(Time.realtimeSinceStartup>end)return;}
  }
 }
 void Fail(Part p,Exception e){error=(e.InnerException??e).Message;Debug.LogError("BASDORF: map part "+p.key+" "+e);}
 /// <summary>Everything within r metres is there.</summary>
 public bool Ready(double x,double z,double r){foreach(var p in parts)if(p.state!=2&&Distance(p,x,z)<r)return false;return true;}
 public bool FineReady(double x,double z,double r){foreach(var p in parts)if(p.fineState!=2&&Distance(p,x,z)<r)return false;return true;}
 static void Kill(ref Mesh m){if(m)UnityEngine.Object.Destroy(m);m=null;}
 void DropFine(Part p){Kill(ref p.fine);p.fineState=0;}
 void Drop(Part p){if(p.fineState==2)DropFine(p);Kill(ref p.near);Kill(ref p.ground);solid.Remove(p.solid);p.solid=null;p.things=null;p.groups=null;p.state=0;}
 public void Dispose(){
  foreach(var p in parts){try{p.task?.Wait();p.fineTask?.Wait();}catch(Exception){}Kill(ref p.near);Kill(ref p.ground);Kill(ref p.fine);Kill(ref p.farTown);Kill(ref p.farGround);Kill(ref p.cards);}
  foreach(var t in new[]{ground,roofs,surface,light})if(t)UnityEngine.Object.Destroy(t);
 }
}

/// <summary>All things that stand in the town many times, the car and the figure: one mesh, one submesh per model and level of detail.</summary>
public sealed class Models : IDisposable {
 public sealed class Model {public string name;public int id,row;public int[] sub;public float[] dist;public float r,h,w;public bool leaf,tree,noShadow,scale;public int shadowLod;}
 public readonly List<Model> list=new List<Model>();public readonly Dictionary<string,Model> by=new Dictionary<string,Model>();public Mesh mesh;
 public Models(){
  var c=System.Globalization.CultureInfo.InvariantCulture;var ranges=new List<int>();int row=0;
  foreach(var line in Pak.Text("models.t").Split('\n')){
   var f=line.Split(';');var m=new Model{name=f[0],id=list.Count,r=float.Parse(f[3],c),h=float.Parse(f[4],c),w=float.Parse(f[5],c),leaf=f[6]=="1",tree=f[7]=="1",noShadow=f[8]=="1",shadowLod=int.Parse(f[9]),scale=f[10]=="1"};
   var l=f[1].Split(',');m.sub=new int[l.Length];for(int i=0;i<l.Length;i++){var q=l[i].Split(':');m.sub[i]=ranges.Count/2;ranges.Add(int.Parse(q[0]));ranges.Add(int.Parse(q[1]));}
   var d=f[2].Split(',');m.dist=new float[d.Length];for(int i=0;i<d.Length;i++)m.dist[i]=float.Parse(d[i],c);if(m.tree)m.row=row++;list.Add(m);by[m.name]=m;
  }
  var p=Pak.Floats("models.p");int n=p.Length/3;var b=Pak.Read("models.r");var v=new Corner[n];
  for(int i=0;i<n;i++){v[i].x=p[i];v[i].y=p[n+i];v[i].z=p[2*n+i];v[i].n=(uint)(b[i]^128)|(uint)(b[n+i]^128)<<8|(uint)(b[2*n+i]^128)<<16|(uint)b[3*n+i]<<24;v[i].u=(short)(b[4*n+i]|b[5*n+i]<<8);v[i].v=(short)(b[6*n+i]|b[7*n+i]<<8);v[i].c=(uint)b[8*n+i]|(uint)b[9*n+i]<<8|(uint)b[10*n+i]<<16|(uint)b[11*n+i]<<24;}
  mesh=World.Town("models",v,Pak.PlaneInts("models.i"),ranges.ToArray());
 }
 public void Dispose(){if(mesh)UnityEngine.Object.Destroy(mesh);}
}
