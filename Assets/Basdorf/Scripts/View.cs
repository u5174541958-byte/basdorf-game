using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Experimental.Rendering;
using UnityEngine.Rendering;

/// <summary>Everything that the picture quality decides.</summary>
public sealed class Quality {
 public string name;public int level,msaa,shadows,shadowSize,mix,taps,grassR,lamps,bump;public float scale,s0,s1,s2,far,tree,grass,fine,near,yards,lights;
 public static readonly Quality[] All={
  new Quality{name="Низкая",level=0,scale=.8f,msaa=1,shadows=0,shadowSize=64,far=420,tree=.65f,grass=0,bump=0,mix=0,taps=1,fine=130,near=230,yards=60,grassR=0,lamps=0,lights=150},
  new Quality{name="Средняя",level=1,scale=1,msaa=2,shadows=2,shadowSize=1536,s0=26,s1=110,s2=110,far=760,tree=.85f,grass=.9f,bump=1,mix=0,taps=1,fine=260,near=300,yards=90,grassR=14,lamps=6,lights=250},
  new Quality{name="Высокая",level=2,scale=1,msaa=4,shadows=3,shadowSize=2048,s0=24,s1=85,s2=300,far=1300,tree=1,grass=1,bump=1,mix=1,taps=2,fine=480,near=400,yards=130,grassR=24,lamps=10,lights=400},
  new Quality{name="Ультра",level=3,scale=1,msaa=4,shadows=3,shadowSize=3072,s0=30,s1=110,s2=420,far=1900,tree=1.4f,grass=1.6f,bump=1,mix=1,taps=2,fine=1300,near=520,yards=200,grassR=34,lamps=14,lights=700}};
}
/// <summary>Light of a time of day. Direction, brightness and colour are the same numbers as in the browser edition.</summary>
public sealed class Hour {
 public string name;public Vector4 sun;public float dim,height,azimuth,dark,glow;public bool evening;
 public Vector3 Dir{get{float a=height*Mathf.Deg2Rad,b=azimuth*Mathf.Deg2Rad;return new Vector3(Mathf.Sin(b)*Mathf.Cos(a),Mathf.Sin(a),Mathf.Cos(b)*Mathf.Cos(a));}}
 public static readonly Hour[] All={
  new Hour{name="День",sun=new Vector4(3.06f,2.61f,2.03f,0),dim=1,height=39,azimuth=-132,dark=0,glow=0},
  new Hour{name="Закат",sun=new Vector4(3.95f,1.39f,.48f,0),dim=.97f,height=11,azimuth=-102,evening=true,glow=.17f,dark=-1},
  new Hour{name="Сумерки",sun=new Vector4(.113f,.148f,.209f,1),dim=.765f,height=7,azimuth=-102,dark=.82f,glow=.29f},
  new Hour{name="Ночь",sun=new Vector4(.04f,.05f,.09f,0),dim=.80f,height=32,azimuth=124,dark=-1,glow=.54f}};
 /// <summary>0 by day, 1 at night: how strong lamps are seen.</summary>
 public float Dark{get{if(dark>=0)return dark;float t=Mathf.Clamp01((sun.y-.12f)/1.67f);return 1-t*t*(3-2*t);}}
}

/// <summary>
/// Draws the town. Own renderer on top of a CommandBuffer: three shadow maps, one picture in display values, glow, final pass.
/// The shaders are those of the browser edition, turned into HLSL (tools/unity), so both editions look alike.
/// </summary>
public sealed class View : IDisposable {
 public readonly Textures textures;public readonly Models models;public readonly World world;readonly Solid solid;public readonly Shops shops;
 public Quality q=Quality.All[2];public Hour hour=Hour.All[0];public float lampOn,scale=1;public int draws,instances;public long triangles;
 readonly Material mSolid,mFar,mDecal,mDecalFar,mCut,mThing,mGlass,mGround,mGroundFar,mLeaf,mGrass,mCards,mSky,mShadow,mScreen,mHalo;
 readonly CommandBuffer cmd=new CommandBuffer{name="BASDORF"};readonly MaterialPropertyBlock mpb=new MaterialPropertyBlock();
 readonly RenderTexture[] shadow=new RenderTexture[3];RenderTexture color,depth,glow0,glow1,sky;int shadowSize,shadowCount=-1;readonly Matrix4x4[] sm=new Matrix4x4[3];
 bool skyOld=true;int tick;readonly ComputeBuffer sparks;readonly int[] haloTiles;
 readonly float[] lamps;readonly Vector4[] lampList=new Vector4[28];int lampCount,lampPick;readonly int[] best=new int[14];readonly float[] bestV=new float[14];
 static int Id(string s)=>Shader.PropertyToID(s);
 static readonly int iVP=Id("_BfVP"),iSM=Id("_BfSM"),iL=Id("_BfL"),iCam=Id("_BfCam"),iSun=Id("_BfSun"),iSunC=Id("_BfSunC"),iSplit=Id("_BfSplit"),iPar=Id("_BfPar"),iLamp=Id("_BfLamp"),iLampD=Id("_BfLampD"),iOpt=Id("_BfOpt"),iSig=Id("_BfSig"),iThings=Id("_BfThings"),iFirst=Id("_BfFirst"),iTurn=Id("_BfTurn"),
  iReach=Id("_BfReach"),iRayR=Id("_BfRayR"),iRayU=Id("_BfRayU"),iRayF=Id("_BfRayF"),iFace=Id("uF_f"),iDir=Id("uS"),iSky=Id("tE"),iF=Id("tF"),iHalo=Id("tHalo"),iPM=Id("tPM"),iP=Id("tP"),iDepthMS=Id("_BfDepthMS"),iLinear=Id("_BfLinear"),iK=Id("uK"),iLens=Id("uLens"),iSolar=Id("uSolar"),iPass=Id("uPass_f"),
  iSparks=Id("_BfSparks"),iV=Id("uV"),iSize=Id("_BfSize"),iFirst2=Id("_BfFirst2"),iGN=Id("uGN_f"),iGL=Id("uGL"),iG=Id("uG"),iA2C=Id("uA2C_f");
 static readonly int[] iShadow={Id("_BfShadow0"),Id("_BfShadow1"),Id("_BfShadow2")};

 static Material Mat(string name,params object[] v){var s=Resources.Load<Shader>("Shaders/"+name);if(s==null)throw new Exception("Шейдер "+name+" не найден");if(!s.isSupported)throw new Exception("Видеокарта не поддерживает шейдер "+name);var m=new Material(s){hideFlags=HideFlags.HideAndDontSave};for(int i=0;i<v.Length;i+=2)m.SetFloat((string)v[i],Convert.ToSingle(v[i+1]));return m;}
 const int SrcAlpha=(int)BlendMode.SrcAlpha,InvAlpha=(int)BlendMode.OneMinusSrcAlpha;
 public View(Textures t,Models m,World w,Solid s){
  textures=t;models=m;world=w;solid=s;
  mSolid=Mat("Town");mFar=Mat("Town","_Cull",0,"uFar_f",1);
  mDecal=Mat("Town","uCut_f",1,"_ZW",0,"_Src",SrcAlpha,"_Dst",InvAlpha,"_OF",-1,"_OU",-3,"uPull",1.5e-4f);mDecalFar=Mat("Town","uCut_f",1,"uFar_f",1,"_ZW",0,"_Src",SrcAlpha,"_Dst",InvAlpha,"_OF",-1,"_OU",-3,"uPull",1.5e-4f);
  mCut=Mat("Town","uCut_f",1,"_Cull",0);mThing=Mat("Town","_BfThing",1);mGlass=Mat("Town","_BfThing",1,"_Cull",0,"_ZW",0,"_Src",SrcAlpha,"_Dst",InvAlpha);
  mGround=Mat("Ground");mGroundFar=Mat("Ground","uFar",1);mLeaf=Mat("Leaf","_Cull",0);mGrass=Mat("Leaf","_Cull",0);mCards=Mat("Cards","_Cull",0);
  mSky=Mat("Sky");mShadow=Mat("Shadow");mScreen=Mat("Screen");mHalo=Mat("Halo");
  world.Bind();textures.Bind();shops=new Shops(Mat("Rewe","_Cull",0),Mat("Rewe","_Cull",0,"_ZW",0,"_Src",SrcAlpha,"_Dst",InvAlpha),Mat("Dm","_Cull",0),Mat("Dm","_Cull",0,"_ZW",0,"_Src",SrcAlpha,"_Dst",InvAlpha),textures);
  // points of light
  var p=Pak.Floats("halo.p");var c=Pak.Read("halo.c");int n=p.Length/4;var d=new Spark[n];
  for(int i=0;i<n;i++){d[i].p=new Vector4(p[i],p[n+i],p[2*n+i],p[3*n+i]);d[i].a=(uint)(c[i]|c[n+i]<<8|c[2*n+i]<<16)|(uint)c[3*n+i]<<24;d[i].b=(uint)(c[4*n+i]|c[5*n+i]<<8|c[6*n+i]<<16)|(uint)c[7*n+i]<<24;}
  sparks=new ComputeBuffer(n,24);sparks.SetData(d);haloTiles=Pak.RawInts("halo.t");lamps=Pak.Floats("lamps");
  grass1=models.by["grass1"];grass2=models.by["grass2"];weed=models.by["weed1"];LoadDeck();
 }
 [System.Runtime.InteropServices.StructLayout(System.Runtime.InteropServices.LayoutKind.Sequential)] struct Spark {public Vector4 p;public uint a,b;}

 public void SetQuality(Quality n){q=n;tick=0;grassKey=long.MinValue;tufts.Clear();first=true;FreeTargets();}
 public void SetHour(Hour h){hour=h;skyOld=true;tick=0;lampCount=0;}
 /// <summary>After a jump to another place: all shadow maps and the lawn at once.</summary>
 public void Refresh(){tick=0;first=true;}

 // ---- matrices and visibility
 struct Planes {public Vector4 a,b,c,d,e,f;}
 static Matrix4x4 Look(Vector3 p,Vector3 dir){var z=dir.normalized;var x=Vector3.Cross(Mathf.Abs(z.y)>.9995f?Vector3.forward:Vector3.up,z).normalized;var y=Vector3.Cross(z,x);var m=new Matrix4x4();m.SetRow(0,new Vector4(x.x,x.y,x.z,-Vector3.Dot(x,p)));m.SetRow(1,new Vector4(y.x,y.y,y.z,-Vector3.Dot(y,p)));m.SetRow(2,new Vector4(-z.x,-z.y,-z.z,Vector3.Dot(z,p)));m.SetRow(3,new Vector4(0,0,0,1));return m;}
 static Vector4 Norm(Vector4 v){float l=Mathf.Sqrt(v.x*v.x+v.y*v.y+v.z*v.z);return v*(1/l);}
 static Planes Cut(Matrix4x4 m){var r=m.GetRow(3);var x=m.GetRow(0);var y=m.GetRow(1);var z=m.GetRow(2);return new Planes{a=Norm(r+x),b=Norm(r-x),c=Norm(r+y),d=Norm(r-y),e=Norm(r+z),f=Norm(r-z)};}
 static float Side(in Vector4 p,in Vector3 c,in Vector3 e,out float r){r=Mathf.Abs(p.x)*e.x+Mathf.Abs(p.y)*e.y+Mathf.Abs(p.z)*e.z;return p.x*c.x+p.y*c.y+p.z*c.z+p.w;}
 /// <summary>0 outside, 1 partly, 2 completely inside.</summary>
 static int See(in Planes P,in Bounds b){
  Vector3 c=b.center,e=b.extents;int s=2;float r,d;
  d=Side(P.a,c,e,out r);if(d<-r)return 0;if(d<r)s=1;d=Side(P.b,c,e,out r);if(d<-r)return 0;if(d<r)s=1;d=Side(P.c,c,e,out r);if(d<-r)return 0;if(d<r)s=1;
  d=Side(P.d,c,e,out r);if(d<-r)return 0;if(d<r)s=1;d=Side(P.e,c,e,out r);if(d<-r)return 0;if(d<r)s=1;d=Side(P.f,c,e,out r);if(d<-r)return 0;if(d<r)s=1;return s;
 }
 static bool Ball(in Planes P,float x,float y,float z,float r)=>P.a.x*x+P.a.y*y+P.a.z*z+P.a.w>=-r&&P.b.x*x+P.b.y*y+P.b.z*z+P.b.w>=-r&&P.c.x*x+P.c.y*y+P.c.z*z+P.c.w>=-r&&P.d.x*x+P.d.y*y+P.d.z*z+P.d.w>=-r&&P.e.x*x+P.e.y*y+P.e.z*z+P.e.w>=-r&&P.f.x*x+P.f.y*y+P.f.z*z+P.f.w>=-r;
 static float Flat(in Bounds b,in Vector3 c){var m=b.center;var e=b.extents;float x=Mathf.Max(0,Mathf.Abs(c.x-m.x)-e.x),z=Mathf.Max(0,Mathf.Abs(c.z-m.z)-e.z);return Mathf.Sqrt(x*x+z*z);}

 // ---- things that stand in the town many times: one list per model and level of detail
 sealed class Bucket {public Models.Model m;public int lod,n,first;public World.Thing[] a=new World.Thing[16];}
 sealed class Batch {public readonly List<Bucket> list=new List<Bucket>();public readonly Bucket[] by=new Bucket[8*256];public void Clear(){foreach(var b in list)b.n=0;list.Clear();}}
 readonly Batch main=new Batch();readonly Batch[] cast={new Batch(),new Batch(),new Batch()};
 static void Emit(Batch B,Models.Model m,int lod,in World.Thing t,float fade){
  if(lod>=m.sub.Length)return;int k=m.id*8+lod;var b=B.by[k]??(B.by[k]=new Bucket{m=m,lod=lod});if(b.n==0)B.list.Add(b);if(b.n==b.a.Length)Array.Resize(ref b.a,b.n*2);b.a[b.n]=t;b.a[b.n++].S.w=fade;
 }
 void Collect(Batch B,in Planes P,Vector3 eye,bool dark){
  B.Clear();float K=q.tree;
  foreach(var p in seen){
   if(p.groups==null)continue;var T=p.things;
   foreach(var g in p.groups){
    var m=models.list[g.model];if(dark&&m.noShadow)continue;float cd=Flat(g.box,eye),last=m.dist[m.dist.Length-1]*K;if(cd>q.far||cd>last)continue;if(m.tree&&!dark&&cd>m.dist[m.dist.Length-2]*K*1.6f)continue;if(See(P,g.box)==0)continue;
    var D=m.dist;int n=D.Length;
    for(int i=g.first,e=i+g.count;i<e;i++){
     ref var t=ref T[i];float dx=t.P.x-eye.x,dy=t.P.y-eye.y,dz=t.P.z-eye.z,sc=Mathf.Max(t.S.x,t.S.y);if(!Ball(P,t.P.x,t.P.y+m.h*t.S.y*.5f,t.P.z,m.r*sc))continue;
     float d=Mathf.Sqrt(dx*dx+dy*dy+dz*dz)/K/(m.scale?Mathf.Sqrt(Mathf.Max(.25f,sc)):1);int L=0;while(L<n&&d>D[L])L++;if(L>=n)continue;
     if(dark){Emit(B,m,Mathf.Min(Mathf.Max(L,m.shadowLod),m.sub.Length-1),t,1);continue;}
     float g1=(D[L]-d)/(D[L]*.06f);
     if(g1<1&&(L+1<n||m.tree)){Emit(B,m,L,t,Mathf.Max(.02f,L+1<n?Mathf.Min(1,g1*2):g1));if(L+1<n)Emit(B,m,L+1,t,g1>.5f?-(g1*2-1):1);}else Emit(B,m,L,t,1);
    }
   }
  }
 }
 ComputeBuffer things;World.Thing[] pool=new World.Thing[8192];int pooled;readonly ComputeBuffer[] ring=new ComputeBuffer[3];int turn;
 void Put(Batch B){foreach(var b in B.list){if(pooled+b.n>pool.Length)Array.Resize(ref pool,Mathf.Max(pool.Length*2,pooled+b.n));b.first=pooled;Array.Copy(b.a,0,pool,pooled,b.n);pooled+=b.n;}}
 void Send(){turn=(turn+1)%3;ref var b=ref ring[turn];if(b==null||b.count<pooled){b?.Release();b=new ComputeBuffer(Mathf.NextPowerOfTwo(Mathf.Max(8192,pooled)),48);}b.SetData(pool,0,0,pooled);things=b;}

 // ---- actors: car, driver, figure. Every piece has its own turn
 int actorFirst;
 void PutActors(List<Game.Actor> A){actorFirst=pooled;if(pooled+A.Count>pool.Length)Array.Resize(ref pool,pool.Length*2);foreach(var a in A)pool[pooled++]=new World.Thing{P=new Vector4((float)a.p.x,(float)a.p.y,(float)a.p.z,0),S=new Vector4(1,(float)a.len,1,1),T=new Vector4(1,1,1,(float)a.f)};}
 void DrawActors(List<Game.Actor> A,bool glass,Material m,int pass){
  for(int i=0;i<A.Count;i++){var a=A[i];if(a.glass!=glass||!models.by.TryGetValue(a.m,out var k))continue;mpb.Clear();mpb.SetFloat(iFirst,actorFirst+i);mpb.SetVector(iTurn,new Vector4((float)a.q.x,(float)a.q.y,(float)a.q.z,(float)a.q.w));cmd.DrawMeshInstancedProcedural(models.mesh,k.sub[0],m,pass,1,mpb);draws++;}
 }
 void DrawBatch(Batch B,bool leaf,Material m,int pass){foreach(var b in B.list){if(b.m.leaf!=leaf)continue;mpb.Clear();mpb.SetFloat(iFirst,b.first);cmd.DrawMeshInstancedProcedural(models.mesh,b.m.sub[b.lod],m,pass,b.n,mpb);draws++;instances+=b.n;}}

 // ---- parts of the town in view
 readonly List<World.Part> seen=new List<World.Part>(),back=new List<World.Part>();readonly Dictionary<World.Part,int> how=new Dictionary<World.Part,int>();
 void Find(in Planes P,Vector3 eye,float far){
  seen.Clear();back.Clear();how.Clear();foreach(var p in world.parts){int s=See(P,p.area);if(s==0)continue;p.d=Flat(p.area,eye);if(p.d>far)continue;how[p]=s;if(p.state==2)seen.Add(p);else back.Add(p);}
  seen.Sort(Nearer);back.Sort(Nearer);
 }
 static readonly Comparison<World.Part> Nearer=(a,b)=>a.d.CompareTo(b.d);
 void Layer(in Planes P,World.Part p,Mesh mesh,Bounds[] box,bool[] has,int set,Material m,int pass,Vector3 eye,float reach){
  if(!mesh||!has[set]||how[p]!=2&&See(P,box[set])==0||reach>0&&Flat(box[set],eye)>reach)return;cmd.DrawMesh(mesh,p.near_,m,set,pass);draws++;
 }

 // ---- the picture
 RenderTexture Target(int w,int h,GraphicsFormat c,GraphicsFormat d,int ms,bool bind,string name){var t=new RenderTexture(new RenderTextureDescriptor(w,h){graphicsFormat=c,depthStencilFormat=d,msaaSamples=ms,bindMS=bind,useMipMap=false,autoGenerateMips=false,volumeDepth=1,dimension=TextureDimension.Tex2D,shadowSamplingMode=ShadowSamplingMode.None}){name=name,hideFlags=HideFlags.HideAndDontSave,filterMode=c==GraphicsFormat.None?FilterMode.Point:FilterMode.Bilinear,wrapMode=TextureWrapMode.Clamp};t.Create();return t;}
 static void Free(ref RenderTexture t){if(t){t.Release();UnityEngine.Object.Destroy(t);}t=null;}
 void FreeTargets(){Free(ref color);Free(ref depth);Free(ref glow0);Free(ref glow1);for(int i=0;i<3;i++)Free(ref shadow[i]);shadowCount=-1;}
 void Targets(int w,int h){
  if(!color||color.width!=w||color.height!=h||color.antiAliasing!=q.msaa){
   Free(ref color);Free(ref depth);Free(ref glow0);Free(ref glow1);color=Target(w,h,GraphicsFormat.R8G8B8A8_UNorm,GraphicsFormat.None,q.msaa,false,"BASDORF picture");depth=Target(w,h,GraphicsFormat.None,GraphicsFormat.D32_SFloat,q.msaa,q.msaa>1,"BASDORF depth");
   int k=q.level==1?5:4;glow0=Target((w+k-1)/k,(h+k-1)/k,GraphicsFormat.R8G8B8A8_UNorm,GraphicsFormat.None,1,false,"BASDORF glow 0");glow1=Target(glow0.width,glow0.height,GraphicsFormat.R8G8B8A8_UNorm,GraphicsFormat.None,1,false,"BASDORF glow 1");
  }
  if(shadowCount!=q.shadows||shadowSize!=q.shadowSize){for(int i=0;i<3;i++)Free(ref shadow[i]);shadowCount=q.shadows;shadowSize=q.shadowSize;tick=0;for(int i=0;i<3;i++){int s=i<q.shadows?q.shadowSize:16;shadow[i]=new RenderTexture(s,s,32,RenderTextureFormat.Shadowmap){name="BASDORF shadow "+i,hideFlags=HideFlags.HideAndDontSave,filterMode=FilterMode.Bilinear,wrapMode=TextureWrapMode.Clamp};shadow[i].Create();}}
  if(!sky){sky=new RenderTexture(512,512,0,RenderTextureFormat.ARGBHalf){dimension=TextureDimension.Cube,useMipMap=true,autoGenerateMips=false,name="BASDORF sky",hideFlags=HideFlags.HideAndDontSave,filterMode=FilterMode.Trilinear,wrapMode=TextureWrapMode.Clamp};sky.Create();skyOld=true;}
 }
 static readonly bool Top=SystemInfo.graphicsUVStartsAtTop;
 static Matrix4x4 Bias(){var b=Matrix4x4.identity;b.m00=.5f;b.m03=.5f;b.m11=.5f;b.m13=.5f;if(!SystemInfo.usesReversedZBuffer){b.m22=.5f;b.m23=.5f;}return b;}
 static Vector3 V(V3 v)=>new Vector3((float)v.x,(float)v.y,(float)v.z);

 /// <summary>Surroundings for reflections and ambient light. Drawn at once, not with the next picture of the camera: that one may be skipped while the window is hidden.</summary>
 void Sky(Vector3 sun){
  skyOld=false;var c=new CommandBuffer{name="BASDORF sky"};for(int i=0;i<6;i++){c.SetRenderTarget(sky,0,(CubemapFace)i);mpb.Clear();mpb.SetFloat(iFace,i);mpb.SetVector(iDir,sun);c.DrawProcedural(Matrix4x4.identity,mSky,1,MeshTopology.Triangles,3,1,mpb);}c.GenerateMips(sky);Graphics.ExecuteCommandBuffer(c);c.Release();Shader.SetGlobalTexture(iSky,sky);
 }
 struct Cast {public int i;public Matrix4x4 gpu;public Planes P;}
 readonly List<Cast> casts=new List<Cast>();
 void PlanShadows(Vector3 focus,Vector3 fwd,Vector3 sun){
  casts.Clear();var B=Bias();
  for(int i=0;i<q.shadows;i++){
   if(tick>0&&(i==1&&tick%2!=0||i==2&&tick%5!=0))continue;float R=(i==0?q.s0:i==1?q.s1:q.s2)*(i==q.shadows-1?1:1.12f);var c=new Vector3(focus.x+fwd.x*R*.55f,focus.y,focus.z+fwd.z*R*.55f);var z=-sun;var x=Vector3.Cross(Vector3.up,z).normalized;var y=Vector3.Cross(z,x);float u=Vector3.Dot(x,c),v=Vector3.Dot(y,c),w=Vector3.Dot(z,c),tx=2*R/q.shadowSize;u=Mathf.Round(u/tx)*tx;v=Mathf.Round(v/tx)*tx;
   var V=Look(x*u+y*v+z*(w-R-120),z);var O=Matrix4x4.Ortho(-R,R,-R,R,0,2*R+180);sm[i]=B*GL.GetGPUProjectionMatrix(O,false)*V;casts.Add(new Cast{i=i,gpu=GL.GetGPUProjectionMatrix(O,true)*V,P=Cut(O*V)});
  }
  tick++;
 }
 void DrawShadows(Vector3 focus,List<Game.Actor> actors){
  foreach(var c in casts){
   cmd.SetRenderTarget(shadow[c.i]);cmd.ClearRenderTarget(true,false,Color.clear);cmd.SetGlobalMatrix(iL,c.gpu);var P=c.P;Find(P,focus,1e9f);bool two=c.i==0||c.i==1&&q.shadows>2;
   foreach(var p in seen){
    Layer(P,p,p.near,p.box,p.has,World.TSolid,mShadow,0,focus,0);if(two)Layer(P,p,p.near,p.box,p.has,World.TFine,mShadow,0,focus,0);
    if(p.fineState==2)Layer(P,p,p.fine,p.boxFine,p.hasFine,World.FSolid,mShadow,0,focus,0);else Layer(P,p,p.near,p.box,p.has,World.YSolid,mShadow,0,focus,0);
    if(c.i<2){Layer(P,p,p.near,p.box,p.has,World.TCut,mShadow,1,focus,0);if(p.fineState==2)Layer(P,p,p.fine,p.boxFine,p.hasFine,World.FCut,mShadow,1,focus,0);else Layer(P,p,p.near,p.box,p.has,World.YCut,mShadow,1,focus,0);}
   }
   foreach(var p in back)if(p.farTown){cmd.DrawMesh(p.farTown,p.far_,mShadow,0,0);draws++;}
   DrawBatch(cast[c.i],false,mShadow,2);DrawBatch(cast[c.i],true,mShadow,3);if(c.i<2)DrawActors(actors,false,mShadow,2);
  }
 }

 /// <summary>Records one picture. target: back buffer of the camera or a texture (screenshots).</summary>
 public CommandBuffer Frame(Game.Shot s,float time,float dt,int W,int H,Game game,Signals signals,RenderTargetIdentifier target,bool toLinear,Vector3? walker){
  cmd.Clear();draws=instances=0;int w=Mathf.Max(64,Mathf.RoundToInt(W*q.scale*scale)),h=Mathf.Max(64,Mathf.RoundToInt(H*q.scale*scale));Targets(w,h);
  Vector3 eye=V(s.p),fwd=V(s.f).normalized,focus=V(s.focus),sun=hour.Dir;float fov=(float)s.fov,aspect=(float)W/H;var A=game.actors;
  var VW=Look(eye,fwd);var PR=Matrix4x4.Perspective(fov*Mathf.Rad2Deg,aspect,.12f,q.far*1.25f);var vp=PR*VW;var gpu=GL.GetGPUProjectionMatrix(PR,true)*VW;
  if(skyOld)Sky(sun);
  // things first: one buffer for the shadow maps and the picture
  pooled=0;PlanShadows(focus,fwd,sun);foreach(var c in casts){Find(c.P,focus,1e9f);Collect(cast[c.i],c.P,focus,true);Put(cast[c.i]);}
  var P=Cut(vp);Find(P,eye,q.far);Collect(main,P,eye,false);Put(main);PutActors(A);Send();
  // numbers for all shaders
  cmd.SetGlobalMatrix(iVP,gpu);if(q.shadows==0)sm[0]=sm[1]=sm[2]=vp;else for(int i=q.shadows;i<3;i++)sm[i]=sm[q.shadows-1];cmd.SetGlobalMatrixArray(iSM,sm);
  cmd.SetGlobalVector(iCam,new Vector4(eye.x,eye.y,eye.z,time));cmd.SetGlobalVector(iSun,sun);cmd.SetGlobalVector(iSunC,hour.sun);cmd.SetGlobalVector(iSplit,new Vector4(q.s0,q.s1,q.shadows==0?0:q.shadows==2?q.s1:q.s2,0));cmd.SetGlobalVector(iPar,new Vector4(1/1500f,1f/q.shadowSize,1,.70f*hour.dim));
  var lp=V(game.lampP);cmd.SetGlobalVector(iLamp,new Vector4(lp.x,lp.y,lp.z,lampOn));var lf=V(game.lampF);cmd.SetGlobalVector(iLampD,new Vector4(lf.x,lf.y,lf.z,(float)game.brakeLight));cmd.SetGlobalVector(iOpt,new Vector4(q.bump,q.mix,q.taps,q.shadows));
  for(int i=0;i<10;i++)sig[i]=new Vector4(signals.on[i*4],signals.on[i*4+1],signals.on[i*4+2],signals.on[i*4+3]);cmd.SetGlobalVectorArray(iSig,sig);cmd.SetGlobalBuffer(iThings,things);cmd.SetGlobalVector(iTurn,new Vector4(0,0,0,1));cmd.SetGlobalFloat(iFirst,0);
  for(int i=0;i<3;i++)cmd.SetGlobalTexture(iShadow[i],shadow[i]);
  DrawShadows(focus,A);Find(P,eye,q.far);
  float ms=q.msaa>1?1:0;mCut.SetFloat("_A2C",ms);mLeaf.SetFloat("_A2C",ms);mGrass.SetFloat("_A2C",ms);mCards.SetFloat("_A2C",ms);mLeaf.SetFloat(iA2C,ms);mGrass.SetFloat(iA2C,ms);mCards.SetFloat(iA2C,ms);mCards.SetFloat(iReach,q.tree);
  cmd.SetRenderTarget(new RenderTargetIdentifier(color),new RenderTargetIdentifier(depth));cmd.ClearRenderTarget(true,true,new Color(.6f,.7f,.8f,1));
  // houses, fences, streets furniture
  foreach(var p in seen){Layer(P,p,p.near,p.box,p.has,World.TSolid,mSolid,0,eye,q.far);if(p.fineState==2)Layer(P,p,p.fine,p.boxFine,p.hasFine,World.FSolid,mSolid,0,eye,q.far);else Layer(P,p,p.near,p.box,p.has,World.YSolid,mSolid,0,eye,q.far);}
  foreach(var p in seen)if(p.d<q.fine)Layer(P,p,p.near,p.box,p.has,World.TFine,mSolid,0,eye,q.fine);
  foreach(var p in back)if(p.farTown){cmd.DrawMesh(p.farTown,p.far_,mFar,0,0);draws++;}
  DrawBatch(main,false,mThing,0);DrawActors(A,false,mThing,0);
  // ground
  Shine(eye,fwd);foreach(var p in seen)Layer(P,p,p.ground,p.boxGround,p.hasGround,0,mGround,0,eye,q.far);foreach(var p in back)if(p.farGround){cmd.DrawMesh(p.farGround,p.far_,mGroundFar,0,0);draws++;}
  // painted on, cut out, leaves
  foreach(var p in seen){Layer(P,p,p.near,p.box,p.has,World.TDecal,mDecal,0,eye,q.far);if(p.fineState==2)Layer(P,p,p.fine,p.boxFine,p.hasFine,World.FDecal,mDecal,0,eye,q.far);else Layer(P,p,p.near,p.box,p.has,World.YDecal,mDecal,0,eye,q.far);}
  foreach(var p in back)if(p.farTown&&p.farDecal){cmd.DrawMesh(p.farTown,p.far_,mDecalFar,1,0);draws++;}
  foreach(var p in seen){Layer(P,p,p.near,p.box,p.has,World.TCut,mCut,0,eye,q.far);if(p.fineState==2)Layer(P,p,p.fine,p.boxFine,p.hasFine,World.FCut,mCut,0,eye,q.far);else Layer(P,p,p.near,p.box,p.has,World.YCut,mCut,0,eye,q.far);}
  DrawBatch(main,true,mLeaf,0);Grass(focus.x,focus.z);if(grassN>0){mGrass.SetFloat(iG,q.grassR);int o=0;for(int i=0;i<3;i++){int n=blades[i];if(n>0){mpb.Clear();mpb.SetBuffer(iThings,grass);mpb.SetFloat(iFirst,o);cmd.DrawMeshInstancedProcedural(models.mesh,(i==0?grass1:i==1?grass2:weed).sub[0],mGrass,0,n,mpb);draws++;o+=n;}}}
  foreach(var p in seen)Cards(p);foreach(var p in back)Cards(p);
  // sky
  float ty=Mathf.Tan(fov/2);Vector3 rx=new Vector3(VW.m00,VW.m01,VW.m02),ru=new Vector3(VW.m10,VW.m11,VW.m12);mpb.Clear();mpb.SetVector(iRayR,rx*ty*aspect);mpb.SetVector(iRayU,ru*ty*(Top?-1:1));mpb.SetVector(iRayF,fwd);cmd.DrawProcedural(Matrix4x4.identity,mSky,0,MeshTopology.Triangles,3,1,mpb);
  shops.Draw(cmd,eye,walker??eye,dt);DrawActors(A,true,mGlass,0);Lights(eye,P,w,h,fov);
  // glow, contact shadows, display
  cmd.ResolveAntiAliasedSurface(color);float halo=0;cmd.SetGlobalTexture(q.msaa>1?iPM:iP,depth);cmd.SetGlobalFloat(iDepthMS,ms);
  if(hour.glow>0&&q.level>0){
   halo=hour.glow;int gw=glow0.width,gh=glow0.height;
   for(int i=0;i<3;i++){var from=i==0?color:i==1?glow0:glow1;var to=i==1?glow1:glow0;cmd.SetGlobalTexture(iF,from);cmd.SetGlobalVector(iK,new Vector4(1,1,.5f/(i==0?w:gw),.5f/(i==0?h:gh)));cmd.SetGlobalFloat(iPass,i);cmd.Blit(from,to,mScreen,0);}
  }
  cmd.SetGlobalTexture(iF,color);cmd.SetGlobalTexture(iHalo,halo>0?glow0:color);cmd.SetGlobalVector(iK,new Vector4(1,1,.5f/w,.5f/h));cmd.SetGlobalVector(iLens,new Vector4(.12f/(q.far*1.25f),2*ty/h,q.level,halo));
  var sp=vp*new Vector4(sun.x,sun.y,sun.z,0);bool day=hour.sun.y>2||hour.evening;cmd.SetGlobalVector(iSolar,new Vector4(.5f+.5f*sp.x/Mathf.Max(.1f,sp.w),.5f+.5f*sp.y/Mathf.Max(.1f,sp.w),day&&sp.w>.4f?hour.evening?.96f:.45f:0,hour.evening?1:0));cmd.SetGlobalFloat(iLinear,toLinear?1:0);cmd.Blit(color,target,mScreen,1);return cmd;
 }
 readonly Vector4[] sig=new Vector4[10];
 void Cards(World.Part p){if(!p.cards||p.d>900*q.tree)return;cmd.DrawMesh(p.cards,p.far_,mCards,0,0);draws++;}

 // ---- the strongest lamps in view light up the ground
 void Shine(Vector3 eye,Vector3 fwd){
  int N=q.lamps;float dk=hour.Dark;if(N==0||dk<.3f){cmd.SetGlobalFloat(iGN,0);return;}
  if((lampPick++&3)==0||lampCount==0){
   int n=lamps.Length/7,k=0;
   for(int i=0;i<n;i++){
    float x=lamps[i]-eye.x,z=lamps[2*n+i]-eye.z,d=Mathf.Sqrt(x*x+z*z);if(d>125)continue;float c=(x*fwd.x+z*fwd.z)/(d+4);if(c<-.1f&&d>9)continue;float v=lamps[3*n+i]/(d*d+140)*(.35f+Mathf.Max(0,c));if(k==N&&v<=bestV[N-1])continue;
    int j=k<N?k++:N-1;while(j>0&&bestV[j-1]<v){bestV[j]=bestV[j-1];best[j]=best[j-1];j--;}bestV[j]=v;best[j]=i;
   }
   lampCount=k;for(int i=0;i<k;i++){int o=best[i];lampList[i*2]=new Vector4(lamps[o],lamps[n+o],lamps[2*n+o],lamps[3*n+o]);lampList[i*2+1]=new Vector4(lamps[4*n+o],lamps[5*n+o],lamps[6*n+o],0);}
  }
  cmd.SetGlobalFloat(iGN,lampCount);cmd.SetGlobalVectorArray(iGL,lampList);
 }
 void Lights(Vector3 eye,in Planes P,int w,int h,float fov){
  float dk=hour.Dark;if(dk<.12f)return;cmd.SetGlobalBuffer(iSparks,sparks);cmd.SetGlobalVector(iV,new Vector4(h/(2*Mathf.Tan(fov/2)),Mathf.Max(1.6f,h/480f),dk,h*.55f));cmd.SetGlobalVector(iSize,new Vector4(w,h,1f/w,1f/h));int a=-1,n=0;
  for(int i=0;i<=haloTiles.Length;i+=4){
   bool ok=false;if(i<haloTiles.Length){float x=(haloTiles[i]+.5f)*51.2f-614.4f,z=(haloTiles[i+1]+.5f)*51.2f-614.4f,dx=Mathf.Max(0,Mathf.Abs(x-eye.x)-25.6f),dz=Mathf.Max(0,Mathf.Abs(z-eye.z)-25.6f);ok=dx*dx+dz*dz<q.lights*q.lights&&See(P,new Bounds(new Vector3(x,12,z),new Vector3(56,60,56)))>0;}
   if(ok&&a>=0&&haloTiles[i+2]==a+n){n+=haloTiles[i+3];continue;}if(a>=0){mpb.Clear();mpb.SetFloat(iFirst2,a);cmd.DrawProcedural(Matrix4x4.identity,mHalo,0,MeshTopology.Triangles,n*6,1,mpb);draws++;a=-1;}if(ok){a=haloTiles[i+2];n=haloTiles[i+3];}
  }
 }

 // ---- blades of grass and weeds around the player, always the same ones at the same place
 const float GT=3.6f;sealed class Tuft {public readonly World.Thing[][] a=new World.Thing[3][];public readonly int[][] k=new int[3][];}
 readonly Models.Model grass1,grass2,weed;ComputeBuffer grass;readonly Dictionary<long,Tuft> tufts=new Dictionary<long,Tuft>();readonly int[] blades=new int[3];World.Thing[] lawn=new World.Thing[32768];int grassN,grassWait;long grassKey=long.MinValue;bool grassOpen;
 readonly List<World.Thing>[] grow={new List<World.Thing>(),new List<World.Thing>(),new List<World.Thing>()};readonly List<int>[] grown={new List<int>(),new List<int>(),new List<int>()};
 readonly Dictionary<long,List<float[]>> deck=new Dictionary<long,List<float[]>>();
 void LoadDeck(){var d=Pak.RawFloats("deck");for(int i=0;i+7<=d.Length;i+=7){var r=new float[7];Array.Copy(d,i,r,0,7);int a=Mathf.FloorToInt(r[0]/8),b=Mathf.FloorToInt(r[2]/8);for(int x=a-1;x<=a+1;x++)for(int z=b-1;z<=b+1;z++){long k=(long)x<<32|(uint)z;if(!deck.TryGetValue(k,out var l))deck[k]=l=new List<float[]>();l.Add(r);}}}
 bool OnDeck(float x,float z){if(!deck.TryGetValue((long)Mathf.FloorToInt(x/8)<<32|(uint)Mathf.FloorToInt(z/8),out var l))return false;foreach(var r in l){float d=x-r[0],e=z-r[2],c=Mathf.Cos(r[3]),s=Mathf.Sin(r[3]);if(Mathf.Abs(d*c-e*s)<r[4]*.5f+.06f&&Mathf.Abs(d*s+e*c)<r[6]*.5f+.06f)return true;}return false;}
 /// <summary>One piece of lawn of 3.6 m with as many blades as the quality allows; farther away only the first ones of them are drawn.</summary>
 Tuft Grow(int i,int j,int m){
  var t=new Tuft();for(int q=0;q<3;q++){grow[q].Clear();grown[q].Clear();}uint s=unchecked((uint)(i*73856093^j*19349663));
  for(int k=0;k<m;k++){
   float px=(i+Rn(ref s))*GT,pz=(j+Rn(ref s))*GT,r0=Rn(ref s),r1=Rn(ref s),r2=Rn(ref s);int kd=solid.Surface(px,pz),ed=solid.Edge(px,pz);if(kd!=0&&kd!=5||kd==5&&r0>(q.level>=2?.244f:.16f)||ed<14||OnDeck(px,pz))continue;double y=solid.Ground(px,pz);if(solid.Hit(px,pz,.12,y+.02,y+.4))continue;
   float w=Mathf.Sin(px*.071f+1.3f)*Mathf.Cos(pz*.063f)+.6f*Mathf.Sin(px*.23f+pz*.19f),wild=Mathf.Clamp01((w-.55f)*1.6f),h=(.018f+.069f*r1*r1+wild*(.054f+.155f*r2))*(kd==5?1.28f:1);int c=wild>.35f&&r2>.93f?2:r1>.5f?1:0;float wd=(.087f+.19f*r2)*(1+wild*.57f);
   grow[c].Add(new World.Thing{P=new Vector4(px,(float)y,pz,r0*6.283f),S=new Vector4(wd,c==2?h*1.5f:h*1.25f,wd,1),T=new Vector4(.94f+.12f*r1,.96f+.08f*r2,.92f+.10f*r0,1)});grown[c].Add(k);
  }
  for(int c=0;c<3;c++){t.a[c]=grow[c].ToArray();t.k[c]=grown[c].ToArray();}return t;
 }
 void Grass(float x,float z){
  int R=q.grassR;if(R==0){grassN=0;return;}int a=Mathf.FloorToInt(x/GT),b=Mathf.FloorToInt(z/GT);long key=(long)a*100000+b;if(key==grassKey&&!grassOpen)return;if(key==grassKey&&grassWait-->0&&grassN>0)return;
  float end=Time.realtimeSinceStartup+.0016f;int n=Mathf.CeilToInt(R/GT)+1,full=Mathf.RoundToInt(GT*GT*q.grass*16);bool open=false,fresh=key!=grassKey;if(fresh&&tufts.Count>5000)tufts.Clear();
  for(int r=0;r<=n&&!open;r++)for(int i=a-r;i<=a+r&&!open;i++)for(int j=b-r;j<=b+r;j+=i==a-r||i==a+r?1:Mathf.Max(1,2*r)){
   float ex=(i+.5f)*GT-x,ez=(j+.5f)*GT-z;if(ex*ex+ez*ez>(R+GT)*(R+GT))continue;long id=(long)i<<32|(uint)j;if(tufts.ContainsKey(id))continue;var p=world.Find(World.Cell((i+.5)*GT),World.Cell((j+.5)*GT));if(p==null)continue;if(p.state!=2||Time.realtimeSinceStartup>end&&!first){open=true;break;}tufts[id]=Grow(i,j,full);fresh=true;
  }
  grassKey=key;grassOpen=open;grassWait=5;if(!open)first=false;if(!fresh)return;int total=0;
  for(int c=0;c<3;c++){
   int from=total;for(int i=a-n;i<=a+n;i++)for(int j=b-n;j<=b+n;j++){
    float ex=(i+.5f)*GT-x,ez=(j+.5f)*GT-z,dd=Mathf.Sqrt(ex*ex+ez*ez);if(dd>R+GT||!tufts.TryGetValue((long)i<<32|(uint)j,out var t))continue;float dn=Mathf.Clamp(1.25f-dd/R,.22f,1);int m=Mathf.RoundToInt(full*dn);var A=t.a[c];var K=t.k[c];int e=A.Length;while(e>0&&K[e-1]>=m)e--;if(total+e>lawn.Length)Array.Resize(ref lawn,lawn.Length*2);Array.Copy(A,0,lawn,total,e);if(dn<.6f)for(int k=total;k<total+e;k++){lawn[k].S.x*=1.5f;lawn[k].S.z*=1.5f;}total+=e;
   }
   blades[c]=total-from;
  }
  grassN=total;if(total==0)return;if(grass==null||grass.count<total){grass?.Release();grass=new ComputeBuffer(Mathf.NextPowerOfTwo(Mathf.Max(32768,total)),48);}grass.SetData(lawn,0,0,total);
 }
 bool first=true;
 static float Rn(ref uint s){unchecked{s=s*1664525u+1013904223u;}return (float)(s/4294967296.0);}

 public void Dispose(){
  FreeTargets();Free(ref sky);cmd.Release();sparks.Release();grass?.Release();foreach(var b in ring)b?.Release();shops.Dispose();foreach(var m in new[]{mSolid,mFar,mDecal,mDecalFar,mCut,mThing,mGlass,mGround,mGroundFar,mLeaf,mGrass,mCards,mSky,mShadow,mScreen,mHalo})if(m)UnityEngine.Object.Destroy(m);
 }
}
