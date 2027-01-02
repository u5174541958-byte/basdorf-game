using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Experimental.Rendering;
using UnityEngine.Rendering;

/// <summary>Everything that the picture quality decides.</summary>
public sealed class Quality {
 public string name;public int level,shadows,shadowSize,mix,taps,grassR,bump;public float scale,s0,s1,s2,far,tree,grass,fine,near,yards,lights;public bool clouds,mist,walls,mirror,town;
 /// <summary>Small pictures for the cameras of the car.</summary>
 public static readonly Quality Camera=new Quality{name="Камера",level=1,scale=1,shadows=2,shadowSize=1024,s0=14,s1=60,s2=60,far=220,tree=.8f,grass=0,bump=1,mix=0,taps=1,fine=90,near=230,yards=60,grassR=0,lights=150};
 public static readonly Quality[] All={
  new Quality{name="Низкая",level=0,scale=.75f,shadows=2,shadowSize=1024,s0=24,s1=90,s2=90,far=420,tree=.65f,grass=0,bump=0,mix=0,taps=1,fine=130,near=230,yards=60,grassR=0,lights=150},
  new Quality{name="Средняя",level=1,scale=1,shadows=2,shadowSize=1536,s0=26,s1=120,s2=120,far=760,tree=.85f,grass=.9f,bump=1,mix=0,taps=1,fine=260,near=300,yards=90,grassR=14,lights=250,clouds=true,walls=true},
  new Quality{name="Высокая",level=2,scale=1,shadows=3,shadowSize=2048,s0=24,s1=85,s2=300,far=1300,tree=1,grass=1,bump=1,mix=1,taps=2,fine=480,near=400,yards=130,grassR=24,lights=400,clouds=true,mist=true,walls=true,mirror=true,town=true},
  new Quality{name="Ультра",level=3,scale=1,shadows=3,shadowSize=3072,s0=30,s1=110,s2=420,far=1900,tree=1.4f,grass=1.6f,bump=1,mix=1,taps=2,fine=1300,near=520,yards=200,grassR=34,lights=700,clouds=true,mist=true,walls=true,mirror=true,town=true}};
}

/// <summary>
/// Draws the town. Own renderer on top of a CommandBuffer: first a buffer with what every pixel is made of (colour, normal, roughness ...), then all light at once
/// (sun with soft shadows, sky, lamps, light from wall to wall, mirror images, mist), then glass and lamps, then the mean over time, glow and the look of a film.
/// </summary>
public sealed class View : IDisposable {
 public readonly Textures textures;public readonly Models models;public readonly World world;readonly Solid solid;public readonly Shops shops;readonly List<Coach> coach;static readonly int iPaintM=Id("_BfPaintM"),iOldCar=Id("_BfOld"),iHeadR=Id("_BfHeadR"),iHeadU=Id("_BfHeadU");
 public Quality q=Quality.All[2];public Hour hour=Hour.All[0].Set();public readonly Air air;public float lampOn,scale=1;public int draws,instances;public long triangles;
 // ---- for the check: time of every step, what a picture is made of
 public bool measure;readonly Dictionary<string,UnityEngine.Profiling.CustomSampler> marks=new Dictionary<string,UnityEngine.Profiling.CustomSampler>();UnityEngine.Profiling.CustomSampler mark;
 void Mark(string n){if(!measure&&mark==null)return;if(mark!=null)cmd.EndSample(mark);mark=null;if(n==null||!measure)return;if(!marks.TryGetValue(n,out mark)){marks[n]=mark=UnityEngine.Profiling.CustomSampler.Create("BASDORF "+n,true);mark.GetRecorder().enabled=true;}cmd.BeginSample(mark);}
 public IEnumerable<(string,double)> Times(){foreach(var (n,m) in marks)yield return (n,m.GetRecorder().gpuElapsedNanoseconds*1e-6);}
 /// <summary>Name, picture, how to show it: 0 as it is, 1 brightness of light, 2 alpha.</summary>
 public IEnumerable<(string,RenderTexture,int)> Layers(){yield return ("1colour",g[1],0);yield return ("2normal",g[2],0);yield return ("3material",g[3],0);yield return ("4own",g[0],1);yield return ("5open",near[0],2);yield return ("6walls",near[0],1);yield return ("7mirror",mirror,1);yield return ("8lit",lit,1);yield return ("9shadow",shadow[0],3);}
 public void Show(RenderTexture from,RenderTexture to,int how){var c=new CommandBuffer();c.SetGlobalTexture(iIn,from);c.SetGlobalVector(iK,new Vector4(how,0,0,0));c.SetRenderTarget(to);c.DrawProcedural(Matrix4x4.identity,mLens,5,MeshTopology.Triangles,3,1);Graphics.ExecuteCommandBuffer(c);c.Release();}
 public RenderTexture Light=>mean[(number)&1];
 public int FrameWidth=>W0;
 public int FrameHeight=>H0;
 public string Say(){var t=new Texture2D(1,1,TextureFormat.RFloat,false);var o=RenderTexture.active;RenderTexture.active=eyes[ping];t.ReadPixels(new Rect(0,0,1,1),0,0);RenderTexture.active=o;float e=t.GetPixel(0,0).r;UnityEngine.Object.Destroy(t);return "sun "+hour.up.ToString("0.0")+", eye "+e.ToString("0.00")+", tufts "+string.Join(" ",blades);}
 readonly Material mSolid,mFar,mDecal,mDecalFar,mCut,mPane,mThing,mGlass,mGround,mGroundFar,mLeaf,mGrass,mCards,mShadow,mHalo,mLight,mNear,mLens,mMoving,mFarCube,mGroundCube,mRain;
 readonly CommandBuffer cmd=new CommandBuffer{name="BASDORF"};readonly MaterialPropertyBlock mpb=new MaterialPropertyBlock();
 readonly RenderTexture[] shadow=new RenderTexture[4],g=new RenderTexture[4],mean=new RenderTexture[2],halfZ=new RenderTexture[2],near=new RenderTexture[4],glow=new RenderTexture[6],eyes=new RenderTexture[2];RenderTexture depth,lit,half,move,mirror,town,black;int shadowSize,shadowCount=-1;readonly Matrix4x4[] sm=new Matrix4x4[3];
 int tick,number,age,ping,face,faces,W0,H0;Matrix4x4 vpOld;Vector3 eyeOld;readonly ComputeBuffer sparks;readonly int[] haloTiles;bool adapt=true;
 static int Id(string s)=>Shader.PropertyToID(s);
 static readonly int iVP=Id("_BfVP"),iVP0=Id("_BfVP0"),iVPOld=Id("_BfVPOld"),iSM=Id("_BfSM"),iL=Id("_BfL"),iCam=Id("_BfCam"),iSun=Id("_BfSun"),iSunC=Id("_BfSunC"),iSplit=Id("_BfSplit"),iPar=Id("_BfPar"),iLamp=Id("_BfLamp"),iLampD=Id("_BfLampD"),iOpt=Id("_BfOpt"),iSig=Id("_BfSig"),iThings=Id("_BfThings"),iFirst=Id("_BfFirst"),iTurn=Id("_BfTurn"),
  iReach=Id("_BfReach"),iRayR=Id("_BfRayR"),iRayU=Id("_BfRayU"),iRayF=Id("_BfRayF"),iSparks=Id("_BfSparks"),iV=Id("uV"),iSize=Id("_BfSize"),iFirst2=Id("_BfFirst2"),iG=Id("uG"),iKey=Id("_BfKey"),iSky=Id("_BfSky"),iTime=Id("_BfTime"),iZ=Id("_BfZ"),iWet=Id("_BfWet"),iFogGrid=Id("_BfFogGrid"),iAir=Id("_BfAir"),iAirC=Id("_BfAirC"),iAirS=Id("_BfAirS"),iFx=Id("_BfFx"),
  iDisc=Id("_BfDisc"),iMoon=Id("_BfMoon"),iStars=Id("_BfStars"),iDepth=Id("_BfDepth"),iHalfZ=Id("tHalfZ"),iNear=Id("tNear"),iNearSize=Id("_BfNearSize"),iReachN=Id("_BfReachN"),iStep=Id("_BfStep"),iNew=Id("tNew"),iLast=Id("tLast"),iLastZ=Id("tLastZ"),iOld=Id("tOld"),iOldHalf=Id("tOldHalf"),iMirror=Id("tMirror"),iClouds=Id("tClouds"),iTown=Id("tTownCube"),iIn=Id("tIn"),iGlow=Id("tGlow"),iEye=Id("tEye"),iMove=Id("tMove"),iK=Id("_BfK"),iLens=Id("_BfLens"),iGrade=Id("_BfGrade"),iTint=Id("_BfTint"),iLinear=Id("_BfLinear"),iOldP=Id("_BfOldP"),iOldTurn=Id("_BfOldTurn");
 static readonly int[] iG4={Id("_BfG0"),Id("_BfG1"),Id("_BfG2"),Id("_BfG3")};
 static readonly int[] iShadow={Id("_BfShadow0"),Id("_BfShadow1"),Id("_BfShadow2")};

 static Material Mat(string name,params object[] v){var s=Resources.Load<Shader>("Shaders/"+name);if(s==null)throw new Exception("Шейдер "+name+" не найден");if(!s.isSupported)throw new Exception("Видеокарта не поддерживает шейдер "+name);var m=new Material(s){hideFlags=HideFlags.HideAndDontSave};for(int i=0;i<v.Length;i+=2)m.SetFloat((string)v[i],Convert.ToSingle(v[i+1]));return m;}
 const int SrcAlpha=(int)BlendMode.SrcAlpha,InvAlpha=(int)BlendMode.OneMinusSrcAlpha;
 readonly View parent;       // another eye in the same town: shares sky, cars and plates
 public View(Textures t,Models m,World w,Solid s,View parent=null){
  this.parent=parent;textures=t;models=m;world=w;solid=s;
  object[] over={"uCut_f",1,"_ZW",0,"_Src",SrcAlpha,"_Dst",InvAlpha,"_SrcA",0,"_DstA",1,"_OF",-1,"_OU",-3,"uPull",1.5e-4f};
  mSolid=Mat("Town");mFar=Mat("Town","_Cull",0,"uFar_f",1);mDecal=Mat("Town",over);mDecalFar=Mat("Town",over);mDecalFar.SetFloat("uFar_f",1);mCut=Mat("Town","uCut_f",1,"uHash_f",1,"_Cull",0);mPane=Mat("Town","uCut_f",1,"uHash_f",2,"_Cull",0,"_ZW",0,"_Dst",InvAlpha);
  mThing=Mat("Town","_BfThing",1);mGlass=Mat("Town","_BfThing",1,"_Cull",0,"_ZW",0,"_Dst",InvAlpha);mFarCube=Mat("Town","_Cull",0,"uFar_f",1,"_Dst",0);mGroundCube=Mat("Ground","_Cull",0,"uFar",1);
  mGround=Mat("Ground");mGroundFar=Mat("Ground","uFar",1);mLeaf=Mat("Leaf","_Cull",0);mGrass=Mat("Grass");mCards=Mat("Cards");mShadow=Mat("Shadow");mHalo=Mat("Halo");mLight=Mat("Deferred");mNear=Mat("Near");mLens=Mat("Lens");mMoving=Mat("Moving");mRain=Mat("Rain");mWet=Mat("Wet");
  world.Bind();textures.Bind();air=parent!=null?parent.air:new Air();shops=new Shops(Mat("Rewe","_Cull",0),Mat("Rewe","_Cull",0),Mat("Dm","_Cull",0),Mat("Dm","_Cull",0),textures);black=Flat("black",1,1,GraphicsFormat.R8G8B8A8_UNorm);var ra=RenderTexture.active;RenderTexture.active=black;GL.Clear(false,true,Color.clear);RenderTexture.active=ra;
  if(parent==null)Plates();
  // points of light
  var p=Pak.Floats("halo.p");var c=Pak.Read("halo.c");int n=p.Length/4;var d=new Spark[n];
  for(int i=0;i<n;i++){d[i].p=new Vector4(p[i],p[n+i],p[2*n+i],p[3*n+i]);d[i].a=(uint)(c[i]|c[n+i]<<8|c[2*n+i]<<16)|(uint)c[3*n+i]<<24;d[i].b=(uint)(c[4*n+i]|c[5*n+i]<<8|c[6*n+i]<<16)|(uint)c[7*n+i]<<24;}
  coach=parent!=null?parent.coach:Coach.Open();sparks=new ComputeBuffer(n,24);sparks.SetData(d);haloTiles=Pak.RawInts("halo.t");
  grass1=models.by["grass1"];grass2=models.by["grass2"];weed=models.by["weed1"];LoadDeck();
 }
 [System.Runtime.InteropServices.StructLayout(System.Runtime.InteropServices.LayoutKind.Sequential)] struct Spark {public Vector4 p;public uint a,b;}

 public void SetQuality(Quality n){q=n;tick=0;grassKey=long.MinValue;tufts.Clear();first=true;FreeTargets();}
 /// <summary>A little later or a little greyer than in the last picture.</summary>
 public void Flow(Hour h){hour=h;air.Go();}
 public void SetHour(Hour h){hour=h.Set();air.Change();tick=0;faces=0;adapt=true;}
 /// <summary>After a jump to another place: all shadow maps and the lawn at once.</summary>
 public void Refresh(){tick=0;first=true;faces=0;age=0;adapt=true;}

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
 readonly Batch main=new Batch();readonly Batch[] cast={new Batch(),new Batch(),new Batch(),new Batch()};
 static void Emit(Batch B,Models.Model m,int lod,in World.Thing t,float fade){
  if(lod>=m.sub.Length)return;int k=m.id*8+lod;var b=B.by[k]??(B.by[k]=new Bucket{m=m,lod=lod});if(b.n==0)B.list.Add(b);if(b.n==b.a.Length)Array.Resize(ref b.a,b.n*2);b.a[b.n]=t;b.a[b.n++].S.w=fade;
 }
 void Collect(Batch B,in Planes P,Vector3 eye,bool dark,int least=0){
  B.Clear();float K=q.tree;
  foreach(var p in seen){
   if(p.groups==null)continue;var T=p.things;
   foreach(var g in p.groups){
    var m=models.list[g.model];if(dark&&m.noShadow)continue;float cd=Flat(g.box,eye),last=m.dist[m.dist.Length-1]*K;if(cd>q.far||cd>last)continue;if(m.tree&&!dark&&cd>m.dist[m.dist.Length-2]*K*1.6f)continue;if(See(P,g.box)==0)continue;
    var D=m.dist;int n=D.Length;
    for(int i=g.first,e=i+g.count;i<e;i++){
     ref var t=ref T[i];float dx=t.P.x-eye.x,dy=t.P.y-eye.y,dz=t.P.z-eye.z,sc=Mathf.Max(t.S.x,t.S.y);if(!Ball(P,t.P.x,t.P.y+m.h*t.S.y*.5f,t.P.z,m.r*sc))continue;
     float d=Mathf.Sqrt(dx*dx+dy*dy+dz*dz)/K/(m.scale?Mathf.Sqrt(Mathf.Max(.25f,sc)):1);int L=0;while(L<n&&d>D[L])L++;if(L>=n)continue;
     if(dark){Emit(B,m,Mathf.Min(Mathf.Max(L,Mathf.Max(least,m.shadowLod)),m.sub.Length-1),t,1);continue;}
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
 void PutActors(List<Game.Actor> A){actorFirst=pooled;while(pooled+A.Count>pool.Length)Array.Resize(ref pool,pool.Length*2);foreach(var a in A)pool[pooled++]=new World.Thing{P=new Vector4((float)a.p.x,(float)a.p.y,(float)a.p.z,0),S=new Vector4(1,(float)a.len,1,1),T=a.dyed?new Vector4(a.r,a.g,a.b,(float)a.f):new Vector4(1,1,1,(float)a.f)};}
 readonly List<bool> away=new List<bool>();
 void DrawActors(List<Game.Actor> A,bool glass,Material m,int pass,List<bool> only=null){
  for(int i=0;i<A.Count;i++){var a=A[i];if(a.glass!=glass||only!=null&&!only[i]||!models.by.TryGetValue(a.m,out var k))continue;mpb.Clear();mpb.SetFloat(iFirst,actorFirst+i);mpb.SetVector(iTurn,new Vector4((float)a.q.x,(float)a.q.y,(float)a.q.z,(float)a.q.w));cmd.DrawMeshInstancedProcedural(models.mesh,k.sub[Mathf.Min(a.lod,k.sub.Length-1)],m,pass,1,mpb);draws++;}
 }
 // where every moving piece was in the last picture
 readonly Dictionary<(string,int),(Vector3 p,Vector4 q)> was=new Dictionary<(string,int),(Vector3,Vector4)>(),now=new Dictionary<(string,int),(Vector3,Vector4)>();
 void DrawMoving(List<Game.Actor> A){
  now.Clear();for(int i=0;i<A.Count;i++){
   var a=A[i];if(!models.by.TryGetValue(a.m,out var k))continue;var id=(a.m,a.key);for(int n=-1;now.ContainsKey(id);n--)id=(a.m,n);var P=new Vector3((float)a.p.x,(float)a.p.y,(float)a.p.z);var Q=new Vector4((float)a.q.x,(float)a.q.y,(float)a.q.z,(float)a.q.w);now[id]=(P,Q);if(!was.TryGetValue(id,out var o)||(o.p-P).sqrMagnitude>9)o=(P,Q);
   if(a.glass)continue;mpb.Clear();mpb.SetFloat(iFirst,actorFirst+i);mpb.SetVector(iTurn,Q);mpb.SetVector(iOldP,o.p);mpb.SetVector(iOldTurn,o.q);cmd.DrawMeshInstancedProcedural(models.mesh,k.sub[Mathf.Min(a.lod,k.sub.Length-1)],mMoving,0,1,mpb);draws++;
  }
  was.Clear();foreach(var (k,v) in now)was[k]=v;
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
 static RenderTexture Flat(string name,int w,int h,GraphicsFormat c,bool mips=false){var t=new RenderTexture(new RenderTextureDescriptor(w,h){graphicsFormat=c,depthStencilFormat=GraphicsFormat.None,msaaSamples=1,useMipMap=mips,autoGenerateMips=false,volumeDepth=1,dimension=TextureDimension.Tex2D}){name="BASDORF "+name,hideFlags=HideFlags.HideAndDontSave,filterMode=mips?FilterMode.Trilinear:FilterMode.Bilinear,wrapMode=TextureWrapMode.Clamp};t.Create();return t;}
 static RenderTexture Deep(string name,int w,int h){var t=new RenderTexture(new RenderTextureDescriptor(w,h){graphicsFormat=GraphicsFormat.None,depthStencilFormat=GraphicsFormat.D32_SFloat,msaaSamples=1,volumeDepth=1,dimension=TextureDimension.Tex2D,shadowSamplingMode=ShadowSamplingMode.RawDepth}){name="BASDORF "+name,hideFlags=HideFlags.HideAndDontSave,filterMode=FilterMode.Point,wrapMode=TextureWrapMode.Clamp};t.Create();return t;}
 static void Free(ref RenderTexture t){if(t){t.Release();UnityEngine.Object.Destroy(t);}t=null;}
 static void Free(RenderTexture[] l){for(int i=0;i<l.Length;i++)Free(ref l[i]);}
 void FreeTargets(){foreach(var l in new[]{g,mean,halfZ,near,glow,shadow})Free(l);Free(ref depth);Free(ref lit);Free(ref half);Free(ref move);Free(ref mirror);Free(ref town);shadowCount=-1;W0=0;}
 const GraphicsFormat Half4=GraphicsFormat.R16G16B16A16_SFloat,Small=GraphicsFormat.B10G11R11_UFloatPack32;
 void Targets(int w,int h){
  if(W0!=w||H0!=h){
   FreeTargets();W0=w;H0=h;age=0;g[0]=Flat("own light",w,h,Small);g[1]=Flat("colour",w,h,GraphicsFormat.R8G8B8A8_SRGB);g[2]=Flat("normal",w,h,GraphicsFormat.R16G16B16A16_UNorm);g[3]=Flat("material",w,h,GraphicsFormat.R8G8B8A8_UNorm);depth=Deep("depth",w,h);lit=Flat("lit",w,h,Half4);for(int i=0;i<2;i++)mean[i]=Flat("mean "+i,w,h,Half4);
   half=Flat("half",(w+1)/2,(h+1)/2,Small,true);move=Flat("moving",w,h,GraphicsFormat.R16G16_SFloat);int a=(w+1)/2,b=(h+1)/2;if(q.walls){for(int i=0;i<2;i++)halfZ[i]=Flat("half depth "+i,a,b,GraphicsFormat.R32_SFloat);for(int i=0;i<4;i++)near[i]=Flat("near "+i,a,b,Half4);}if(q.mirror)mirror=Flat("mirror",w,h,Half4);
   for(int i=0;i<glow.Length;i++)glow[i]=Flat("glow "+i,Mathf.Max(1,w>>(i+1)),Mathf.Max(1,h>>(i+1)),Small);if(!eyes[0])for(int i=0;i<2;i++)eyes[i]=Flat("eye "+i,1,1,GraphicsFormat.R32_SFloat);adapt=true;
   if(q.town){town=new RenderTexture(256,256,Half4,GraphicsFormat.D24_UNorm_S8_UInt){dimension=TextureDimension.Cube,useMipMap=true,autoGenerateMips=false,name="BASDORF town cube",hideFlags=HideFlags.HideAndDontSave,filterMode=FilterMode.Trilinear};town.Create();faces=0;}
  }
  if(shadowCount!=q.shadows||shadowSize!=q.shadowSize){Free(shadow);shadowCount=q.shadows;shadowSize=q.shadowSize;tick=0;for(int i=0;i<3;i++){int k=i<q.shadows?q.shadowSize:16;shadow[i]=Deep("shadow "+i,k,k);}}
 }
 static readonly bool Top=SystemInfo.graphicsUVStartsAtTop;
 static Matrix4x4 Bias(){var b=Matrix4x4.identity;b.m00=.5f;b.m03=.5f;b.m11=.5f;b.m13=.5f;if(!SystemInfo.usesReversedZBuffer){b.m22=.5f;b.m23=.5f;}return b;}
 static Vector3 V(V3 v)=>new Vector3((float)v.x,(float)v.y,(float)v.z);

 struct Cast {public int i;public Matrix4x4 gpu;public Planes P;}
 readonly List<Cast> casts=new List<Cast>();readonly Vector3[] castAt=new Vector3[3];readonly int[] castTick=new int[3];
 void PlanShadows(Vector3 focus,Vector3 fwd,Vector3 sun){
  casts.Clear();var B=Bias();bool one=false;
  for(int i=0;i<q.shadows;i++){
   float R=(i==0?q.s0:i==1?q.s1:q.s2)*(i==q.shadows-1?1:1.12f);var c=new Vector3(focus.x+fwd.x*R*.55f,focus.y,focus.z+fwd.z*R*.55f);
   if(i>0){ // the wide maps are drawn again only when the camera has gone on a good piece, one of them per picture
    int old=tick-castTick[i];if(tick>0&&(one||old<(i==1?2:4)||(c-castAt[i]).magnitude<R*.06f&&old<(i==1?50:130)))continue;one=tick>0;castAt[i]=c;castTick[i]=tick;}
var z=-sun;var x=Vector3.Cross(Vector3.up,z).normalized;var y=Vector3.Cross(z,x);float u=Vector3.Dot(x,c),v=Vector3.Dot(y,c),w=Vector3.Dot(z,c),tx=2*R/q.shadowSize;u=Mathf.Round(u/tx)*tx;v=Mathf.Round(v/tx)*tx;
   var V=Look(x*u+y*v+z*(w-R-120),z);var O=Matrix4x4.Ortho(-R,R,-R,R,0,2*R+180);sm[i]=B*GL.GetGPUProjectionMatrix(O,false)*V;casts.Add(new Cast{i=i,gpu=GL.GetGPUProjectionMatrix(O,true)*V,P=Cut(O*V)});
  }
  tick++;
 }
 // ---- shadows of the own headlamps: one more map, seen from between the lamps
 bool lampOk;string ownCar="";Make ownMake;Matrix4x4 lampM;static readonly int iLampMap=Id("_BfLampMap"),iLampM=Id("_BfLampM"),iLampS=Id("_BfLampS");
 void PlanLamp(Game g){
  lampOk=false;if(parent!=null||q.level<2||lampOn<.02f||g.mech.make.two||q.shadows==0)return;if(!shadow[3])shadow[3]=Deep("lamp shadow",1408,704);ownMake=g.mech.make;ownCar=ownMake.id+"_";var d=V(g.lampF).normalized;var W=Look(V(g.lampP)-d*.04f,d);var O=Matrix4x4.Perspective(46,2.35f,.30f,70);
  lampM=Bias()*GL.GetGPUProjectionMatrix(O,false)*W;casts.Add(new Cast{i=3,gpu=GL.GetGPUProjectionMatrix(O,true)*W,P=Cut(O*W)});lampOk=true;
 }
 static bool Driver(string m)=>m.StartsWith("p_")||m=="forearm"||m.StartsWith("hand_");
 void DrawShadows(Vector3 focus,List<Game.Actor> actors){
  foreach(var c in casts){
   cmd.SetRenderTarget(shadow[c.i]);cmd.ClearRenderTarget(true,false,Color.clear);cmd.SetGlobalMatrix(iL,c.gpu);var P=c.P;Find(P,focus,1e9f);bool two=c.i==0||c.i==3||c.i==1&&q.shadows>2;
   foreach(var p in seen){
    Layer(P,p,p.near,p.box,p.has,World.TSolid,mShadow,0,focus,0);if(two)Layer(P,p,p.near,p.box,p.has,World.TFine,mShadow,0,focus,0);
    if(p.fineState==2)Layer(P,p,p.fine,p.boxFine,p.hasFine,World.FSolid,mShadow,0,focus,0);else Layer(P,p,p.near,p.box,p.has,World.YSolid,mShadow,0,focus,0);
    if(c.i<2||c.i==3){Layer(P,p,p.near,p.box,p.has,World.TCut,mShadow,1,focus,0);if(p.fineState==2)Layer(P,p,p.fine,p.boxFine,p.hasFine,World.FCut,mShadow,1,focus,0);else Layer(P,p,p.near,p.box,p.has,World.YCut,mShadow,1,focus,0);}
   }
   if(c.i!=3)foreach(var p in back)if(p.farTown){cmd.DrawMesh(p.farTown,p.far_,mShadow,0,0);draws++;}
   DrawBatch(cast[c.i],false,mShadow,2);DrawBatch(cast[c.i],true,mShadow,3);foreach(var k in coach)if(c.i!=3||k.make!=ownMake)k.Draw(cmd,actors,2);if(c.i==3){away.Clear();foreach(var a in actors)away.Add(!a.m.StartsWith(ownCar)&&!Driver(a.m));DrawActors(actors,false,mShadow,2,away);}else if(c.i==0)DrawActors(actors,false,mShadow,2);else if(c.i==1){away.Clear();foreach(var a in actors){float x=(float)a.p.x-focus.x,z=(float)a.p.z-focus.z;away.Add(x*x+z*z>500);}DrawActors(actors,false,mShadow,2,away);}
  }
 }

 static float Halton(int i,int b){float f=1,r=0;while(i>0){f/=b;r+=f*(i%b);i/=b;}return r;}
 // ---- pictures of every tree from eight sides, for the distance
 RenderTexture plateA,plateB;
 void Plates(){
  const int S=256,C=8,N=16;var m=Mat("Plates");RenderTexture F(string n,int w,int h,bool mips){var t=Flat(n,w,h,GraphicsFormat.R8G8B8A8_UNorm,mips);return t;}plateA=F("trees",S*C,S*N,true);plateB=F("trees normals",S*C,S*N,true);plateA.anisoLevel=plateB.anisoLevel=4;
  RenderTexture a=F("a",S*C*2,S*2,false),b=F("b",S*C*2,S*2,false),z=Deep("z",S*C*2,S*2),ha=F("ha",S*C,S,false),hb=F("hb",S*C,S,false);int iP=Id("_BfPlate"),iR=Id("_BfPlateR"),iE=Id("_BfPlateE");var c=new CommandBuffer{name="BASDORF trees from eight sides"};
  c.SetRenderTarget(plateA);c.ClearRenderTarget(false,true,Color.clear);c.SetRenderTarget(plateB);c.ClearRenderTarget(false,true,Color.clear);
  foreach(var t in models.list){
   if(!t.tree)continue;c.SetRenderTarget(new RenderTargetIdentifier[]{a,b},z);c.ClearRenderTarget(true,true,Color.clear);
   for(int k=0;k<C;k++){
    float w=k*Mathf.PI*2/C;var e=new Vector3(Mathf.Sin(w),0,Mathf.Cos(w));float hh=(t.h+.4f)/.98f*.5f,ww=t.w/.98f;var mid=new Vector3(0,(t.h-.4f)*.5f,0);var V=Look(mid+e*60,-e);c.SetViewport(new Rect(k*S*2,0,S*2,S*2));
    c.SetGlobalMatrix(iP,GL.GetGPUProjectionMatrix(Matrix4x4.Ortho(-ww,ww,-hh,hh,1,120),true)*V);c.SetGlobalVector(iR,new Vector4(-e.z,0,e.x,0));c.SetGlobalVector(iE,e);c.DrawMesh(models.mesh,Matrix4x4.identity,m,t.sub[0],0);
   }
   foreach(var (f,g,h) in new[]{(a,ha,plateA),(b,hb,plateB)}){c.SetGlobalTexture(iIn,f);c.SetGlobalVector(iR,Vector4.zero);c.SetRenderTarget(g);c.DrawProcedural(Matrix4x4.identity,m,1,MeshTopology.Triangles,3,1);c.CopyTexture(g,0,0,0,0,S*C,S,h,0,0,0,t.row*S);}
  }
  c.GenerateMips(plateA);c.GenerateMips(plateB);Graphics.ExecuteCommandBuffer(c);c.Release();foreach(var t in new[]{a,b,z,ha,hb}){t.Release();UnityEngine.Object.Destroy(t);}UnityEngine.Object.Destroy(m);Shader.SetGlobalTexture("tI",plateA);Shader.SetGlobalTexture("tJ",plateB);
 }
 void Full(CommandBuffer c,Material m,int pass,RenderTexture to){c.SetRenderTarget(new RenderTargetIdentifier(to),RenderBufferLoadAction.DontCare,RenderBufferStoreAction.Store);c.DrawProcedural(Matrix4x4.identity,m,pass,MeshTopology.Triangles,3,1);}
 /// <summary>One side of the surroundings of the camera per picture: houses and trees for mirror images of what the picture does not show.</summary>
 void DrawTown(Vector3 eye){
  int n=faces<6?6:1;for(int k=0;k<n;k++){
   int f=face;face=(face+1)%6;var dir=f==0?Vector3.right:f==1?Vector3.left:f==2?Vector3.up:f==3?Vector3.down:f==4?Vector3.forward:Vector3.back;var up=f==2?Vector3.back:f==3?Vector3.forward:Vector3.up;
   var z=dir;var x=Vector3.Cross(up,z);var V=new Matrix4x4();V.SetRow(0,new Vector4(x.x,x.y,x.z,-Vector3.Dot(x,eye)));V.SetRow(1,new Vector4(up.x,up.y,up.z,-Vector3.Dot(up,eye)));V.SetRow(2,new Vector4(-z.x,-z.y,-z.z,Vector3.Dot(z,eye)));V.SetRow(3,new Vector4(0,0,0,1));
   var P=Matrix4x4.Perspective(90,1,.5f,420);var vp=P*V;cmd.SetGlobalMatrix(iVP,GL.GetGPUProjectionMatrix(P,false)*V);cmd.SetRenderTarget(new RenderTargetIdentifier(town),0,(CubemapFace)f);cmd.ClearRenderTarget(true,true,Color.clear);var C=Cut(vp);
   foreach(var p in world.parts){if(See(C,p.area)==0||Flat(p.area,eye)>400)continue;if(p.farTown){cmd.DrawMesh(p.farTown,p.far_,mFarCube,0,1);draws++;}if(p.farGround){cmd.DrawMesh(p.farGround,p.far_,mGroundCube,0,1);draws++;}if(p.cards){cmd.DrawMesh(p.cards,p.far_,mCards,0,1);draws++;}}
  }
  cmd.GenerateMips(town);if(faces<6)faces=6;
 }
 /// <summary>Records one picture. target: back buffer of the camera or a texture (screenshots). still: how many pictures of the same view follow each other (pictures for the check).</summary>
 public CommandBuffer Frame(Game.Shot s,float time,float dt,int W,int H,Game game,Signals signals,RenderTargetIdentifier target,bool toLinear,Vector3? walker){
  cmd.Clear();draws=instances=0;int w=Mathf.Max(64,Mathf.RoundToInt(W*scale)),h=Mathf.Max(64,Mathf.RoundToInt(H*scale));Targets(w,h);number++;var o=hour;
  Vector3 eye=V(s.p),fwd=V(s.f).normalized,focus=V(s.focus),sun=o.light;float fov=(float)s.fov,aspect=(float)W/H;var A=game.actors;
  var VW=Look(eye,fwd);float ty=Mathf.Tan(fov/2),far=q.far*1.25f;var PR=Matrix4x4.Perspective(fov*Mathf.Rad2Deg,aspect,.1f,far);var vp=PR*VW;var gpu0=GL.GetGPUProjectionMatrix(PR,true);
  float jx=(Halton(number%16+1,2)-.5f)*2/w,jy=(Halton(number%16+1,3)-.5f)*2/h;var PJ=PR;PJ.m02-=jx;PJ.m12-=jy;var gpu=GL.GetGPUProjectionMatrix(PJ,true)*VW;var vp0=gpu0*VW;if((eye-eyeOld).sqrMagnitude>400)age=0;if(age==0)vpOld=vp0;
  Mark("sky");if(parent==null)air.Sky(o,q.clouds,dt);
  // things first: one buffer for the shadow maps and the picture
  pooled=0;PlanShadows(focus,fwd,sun);PlanLamp(game);foreach(var c in casts){Find(c.P,focus,1e9f);Collect(cast[c.i],c.P,focus,true,c.i);Put(cast[c.i]);}
  var P=Cut(vp);Find(P,eye,q.far);Collect(main,P,eye,false);Put(main);PutActors(A);Send();
  // numbers for all shaders
  cmd.SetGlobalMatrix(iVP0,vp0);cmd.SetGlobalMatrix(iVPOld,vpOld);if(q.shadows==0)sm[0]=sm[1]=sm[2]=vp;else for(int i=q.shadows;i<3;i++)sm[i]=sm[q.shadows-1];cmd.SetGlobalMatrixArray(iSM,sm);
  cmd.SetGlobalVector(iCam,new Vector4(eye.x,eye.y,eye.z,time));cmd.SetGlobalVector(iSun,sun);cmd.SetGlobalVector(iSunC,o.old);cmd.SetGlobalVector(iSplit,new Vector4(q.s0,q.s1,q.shadows==0?0:q.shadows==2?q.s1:q.s2,2600));cmd.SetGlobalVector(iPar,new Vector4(1/1500f,1f/q.shadowSize,1,1));
  cmd.SetGlobalVector(iKey,new Vector4(o.key.x,o.key.y,o.key.z,o.up<=-.9f?1:0));cmd.SetGlobalVector(iSky,new Vector4(o.dark,o.day,0,q.clouds?1:0));cmd.SetGlobalVector(iTime,new Vector4(number&63,dt,0,0));cmd.SetGlobalVector(iSize,new Vector4(w,h,1f/w,1f/h));cmd.SetGlobalVector(iWet,new Vector4(o.wet,o.puddle,o.rain,o.wind));
  var zp=gpu0;cmd.SetGlobalVector(iZ,new Vector4(zp.m22,zp.m23,0,0));Vector3 rx=new Vector3(VW.m00,VW.m01,VW.m02)*(ty*aspect),ru=new Vector3(VW.m10,VW.m11,VW.m12)*ty,rf=fwd-rx*jx-ru*jy;cmd.SetGlobalVector(iRayR,rx);cmd.SetGlobalVector(iRayU,ru);cmd.SetGlobalVector(iRayF,rf);
  var hz=Air.Haze(o);cmd.SetGlobalVector(iAir,new Vector4(o.fog,o.low,0,q.clouds&&o.cloud>.02f&&o.up>1?1:0));cmd.SetGlobalVector(iAirC,hz);cmd.SetGlobalVector(iAirS,o.key);cmd.SetGlobalVector(iFogGrid,new Vector4(.6f,Mathf.Log(240/.6f,2),64,0));cmd.SetGlobalVector(iFx,new Vector4(0,0,0,0));
  cmd.SetGlobalVector(iDisc,o.disc);cmd.SetGlobalVector(iMoon,new Vector4(o.moon.x,o.moon.y,o.moon.z,o.moon.y>-.02f?.75f*Mathf.Lerp(.35f,1,o.dark):0));cmd.SetGlobalVector(iStars,new Vector4(.16f*Mathf.Clamp01((-o.up-5)/6),o.time/24*6.283f,0,0));
  Beams(eye);Own(game,eye);var lp=V(game.lampP);if(parent==null)foreach(var k in coach)k.Tick(game);{var z=game.own[0].mech;{var pc=Ink.Hex(Machine.Paints[z.paint].c).linear;cmd.SetGlobalVector(iPaintM,new Vector4(pc.r,pc.g,pc.b,z.paint>0?1:0));}float bt=Mathf.Min(.1f,Time.unscaledDeltaTime);blinkL+=((z.Left?1:0)-blinkL)*(1-Mathf.Exp(-bt*(z.Left?26:15)));blinkR+=((z.Right?1:0)-blinkR)*(1-Mathf.Exp(-bt*(z.Right?26:15)));cmd.SetGlobalVector(iOldCar,new Vector4(z.LowOn?1:0,z.brake>0&&game.driving&&game.now==0?1:z.ParkOn?.4f:0,blinkL,blinkR));}var hq=game.CarTurn;var hr=V(hq.Of(new V3(1,0,0)));var hu=V(hq.Of(new V3(0,1,0)));cmd.SetGlobalVector(iHeadR,new Vector4(hr.x,hr.y,hr.z,(float)game.rig.Low(1).x));cmd.SetGlobalVector(iHeadU,new Vector4(hu.x,hu.y,hu.z,game.mech.HighOn?1:0));cmd.SetGlobalVector(iLamp,new Vector4(lp.x,lp.y,lp.z,lampOn));var lf=V(game.lampF);cmd.SetGlobalVector(iLampD,new Vector4(lf.x,lf.y,lf.z,(float)game.brakeLight));cmd.SetGlobalVector(iOpt,new Vector4(q.bump,q.mix,q.taps,q.shadows));
  for(int i=0;i<10;i++)sig[i]=new Vector4(signals.on[i*4],signals.on[i*4+1],signals.on[i*4+2],signals.on[i*4+3]);cmd.SetGlobalVectorArray(iSig,sig);cmd.SetGlobalBuffer(iThings,things);cmd.SetGlobalVector(iTurn,new Vector4(0,0,0,1));cmd.SetGlobalFloat(iFirst,0);cmd.SetGlobalTexture(iEye,eyes[ping]);
  for(int i=0;i<3;i++)cmd.SetGlobalTexture(iShadow[i],shadow[i]);cmd.SetGlobalTexture(iLampMap,shadow[3]?shadow[3]:shadow[0]);cmd.SetGlobalMatrix(iLampM,lampM);cmd.SetGlobalFloat(iLampS,lampOk?1:0);Damage(game.own[0].mech.dents);{int b=A.FindIndex(x=>x.m=="mercedes_body");if(b>=0)cmd.SetGlobalMatrix(iMercI,Matrix4x4.TRS(V(A[b].p),new Quaternion((float)A[b].q.x,(float)A[b].q.y,(float)A[b].q.z,(float)A[b].q.w),Vector3.one).inverse);}mCards.SetFloat(iReach,q.tree);cmd.SetGlobalFloat(iLawn,q.grassR);
  if(adapt){for(int i=0;i<2;i++){cmd.SetRenderTarget(eyes[i]);cmd.ClearRenderTarget(false,true,new Color(Mathf.Lerp(.8f,2.4f,o.dark),0,0,0));}}
  Mark("shadows");DrawShadows(focus,A);Mark("town cube");if(q.town)DrawTown(eye);Mark("houses");Find(P,eye,q.far);cmd.SetGlobalMatrix(iVP,gpu);
  // what every pixel is made of: houses, fences, street furniture
  var rt=new RenderTargetIdentifier[]{g[0],g[1],g[2],g[3]};cmd.SetRenderTarget(rt,new RenderTargetIdentifier(depth));cmd.ClearRenderTarget(true,true,Color.clear);
  foreach(var p in seen){Layer(P,p,p.near,p.box,p.has,World.TSolid,mSolid,0,eye,q.far);if(p.fineState==2)Layer(P,p,p.fine,p.boxFine,p.hasFine,World.FSolid,mSolid,0,eye,q.far);else Layer(P,p,p.near,p.box,p.has,World.YSolid,mSolid,0,eye,q.far);}
  foreach(var p in seen)if(p.d<q.fine)Layer(P,p,p.near,p.box,p.has,World.TFine,mSolid,0,eye,q.fine);
  foreach(var p in back)if(p.farTown){cmd.DrawMesh(p.farTown,p.far_,mFar,0,0);draws++;}
  Mark("things");DrawBatch(main,false,mThing,0);DrawActors(A,false,mThing,0);foreach(var k in coach)k.Draw(cmd,A,0);shops.Draw(cmd,eye,walker??eye,dt,0);
  // ground, then painted on, cut out, leaves
  Mark("ground");foreach(var p in seen)Layer(P,p,p.ground,p.boxGround,p.hasGround,0,mGround,0,eye,q.far);foreach(var p in back)if(p.farGround){cmd.DrawMesh(p.farGround,p.far_,mGroundFar,0,0);draws++;}
  Mark("painted, cut out");foreach(var p in seen){Layer(P,p,p.near,p.box,p.has,World.TDecal,mDecal,0,eye,q.far);if(p.fineState==2)Layer(P,p,p.fine,p.boxFine,p.hasFine,World.FDecal,mDecal,0,eye,q.far);else Layer(P,p,p.near,p.box,p.has,World.YDecal,mDecal,0,eye,q.far);}
  foreach(var p in back)if(p.farTown&&p.farDecal){cmd.DrawMesh(p.farTown,p.far_,mDecalFar,1,0);draws++;}
  foreach(var p in seen){Layer(P,p,p.near,p.box,p.has,World.TCut,mCut,0,eye,q.far);if(p.fineState==2)Layer(P,p,p.fine,p.boxFine,p.hasFine,World.FCut,mCut,0,eye,q.far);else Layer(P,p,p.near,p.box,p.has,World.YCut,mCut,0,eye,q.far);}
  if(tyres!=null&&tyres.Marks>0){cmd.SetRenderTarget(new RenderTargetIdentifier(g[1]),new RenderTargetIdentifier(depth));tyres.DrawMarks(cmd);cmd.SetRenderTarget(rt,new RenderTargetIdentifier(depth));draws++;}
  Mark("leaves, grass");DrawBatch(main,true,mLeaf,0);Grass(focus.x,focus.z);if(grassN>0){mGrass.SetFloat(iG,q.grassR);mGrass.SetVector(iWalk,new Vector4(focus.x,focus.y,focus.z,game.driving?1.7f:.55f));int b=0;for(int i=0;i<5;i++){int n=blades[i];if(n>0){var m=i<2?grass1:i<4?grass2:weed;mpb.Clear();mpb.SetBuffer(iThings,grass);mpb.SetFloat(iFirst,b);cmd.DrawMeshInstancedProcedural(models.mesh,m.sub[i<4?i&1:0],i<4?mGrass:mLeaf,0,n,mpb);draws++;instances+=n;b+=n;}}}
  Mark("cards");foreach(var p in seen)Cards(p);foreach(var p in back)Cards(p);
  // what moves by itself
  cmd.SetRenderTarget(new RenderTargetIdentifier(move),new RenderTargetIdentifier(depth));cmd.ClearRenderTarget(false,true,new Color(-99,-99,0,0));DrawMoving(A);foreach(var k in coach)k.Draw(cmd,A,3);
  for(int i=0;i<4;i++)cmd.SetGlobalTexture(iG4[i],g[i]);cmd.SetGlobalTexture(iDepth,depth);cmd.SetGlobalTexture(iMove,move);
  // light from wall to wall, mirror images, clouds, mist
  Mark("light from walls");int now=number&1,last=now^1;var old=mean[last];bool known=age>1;cmd.SetGlobalTexture(iOld,old);cmd.SetGlobalTexture(iOldHalf,half);cmd.SetGlobalVector(iReachN,new Vector4(q.level>1?3.2f:2.2f,q.level>1?1:0,known?1:0,0));
  if(q.walls){
   int a=halfZ[0].width,b=halfZ[0].height;cmd.SetGlobalVector(iNearSize,new Vector4(a,b,1f/a,1f/b));Full(cmd,mNear,0,halfZ[now]);cmd.SetGlobalTexture(iHalfZ,halfZ[now]);cmd.SetGlobalTexture(iLastZ,halfZ[last]);Full(cmd,mNear,1,near[0]);
   cmd.SetGlobalTexture(iNew,near[0]);cmd.SetGlobalTexture(iLast,near[1+last]);Full(cmd,mNear,2,near[1+now]);cmd.SetGlobalTexture(iNew,near[1+now]);cmd.SetGlobalVector(iStep,new Vector4(1,0,0,0));Full(cmd,mNear,3,near[3]);cmd.SetGlobalTexture(iNew,near[3]);cmd.SetGlobalVector(iStep,new Vector4(0,1,0,0));Full(cmd,mNear,3,near[0]);cmd.SetGlobalTexture(iNear,near[0]);
  }
  Mark("mirrors");if(q.mirror){Full(cmd,mNear,4,mirror);cmd.SetGlobalTexture(iMirror,mirror);}
  Mark("clouds");if(q.clouds)cmd.SetGlobalTexture(iClouds,air.Clouds(cmd,o,w,h,eye,rf,rx,ru,number&63,mNear,Full));
  Mark("mist");if(q.mist){cmd.SetGlobalVector(iFogGrid,new Vector4(.6f,Mathf.Log(240/.6f,2),64,1));air.Mist(cmd,o,w,h,known);}
  cmd.SetGlobalVector(iFx,new Vector4(q.mirror?1:0,q.walls?1:0,q.town?1:0,0));if(q.town)cmd.SetGlobalTexture(iTown,town);
  // all light at once, then glass and lamps over it
  Mark("light");Full(cmd,mLight,0,lit);Mark("glass, lamps");cmd.SetRenderTarget(new RenderTargetIdentifier(lit),new RenderTargetIdentifier(depth));
  foreach(var p in seen){if(p.d>260)continue;Layer(P,p,p.near,p.box,p.has,World.TCut,mPane,1,eye,260);if(p.fineState==2)Layer(P,p,p.fine,p.boxFine,p.hasFine,World.FCut,mPane,1,eye,260);}
  shops.Draw(cmd,eye,walker??eye,0,1);DrawActors(A,true,mGlass,1);foreach(var k in coach)k.Draw(cmd,A,1);tyres?.DrawSmoke(cmd,eye);if(parent==null&&age>0)Windows(game,eye,time,old);Lights(eye,P,w,h,fov);Glints(h,fov);Rain(eye,game);
  // mean over time
  Mark("mean, glow");
  cmd.SetGlobalTexture(iIn,lit);cmd.SetGlobalTexture(iOld,mean[last]);cmd.SetGlobalVector(iK,new Vector4(age>0?1:0,age<12?1f/(age+1):0,0,0));Full(cmd,mLens,0,mean[now]);
  // smaller and smaller for the glow and for blurred mirror images; brightness
  for(int i=0;i<glow.Length;i++){var from=i==0?mean[now]:glow[i-1];cmd.SetGlobalTexture(iIn,from);cmd.SetGlobalVector(iK,new Vector4(1f/glow[i].width,1f/glow[i].height,.5f/from.width*(i==0?1:1),.5f/from.height));cmd.SetGlobalVector(iLens,new Vector4(i==0?1:0,1.2f,0,0));Full(cmd,mLens,1,glow[i]);if(i==0){cmd.CopyTexture(glow[0],0,0,0,0,Mathf.Min(glow[0].width,half.width),Mathf.Min(glow[0].height,half.height),half,0,0,0,0);cmd.GenerateMips(half);}}
  cmd.SetGlobalTexture(iIn,half);cmd.SetGlobalTexture(iOld,eyes[ping]);cmd.SetGlobalVector(iK,new Vector4(o.Want,Mathf.Lerp(.30f,.9f,o.dark),o.Open,adapt||age<2?1:1-Mathf.Exp(-dt*1.6f)));ping^=1;Full(cmd,mLens,3,eyes[ping]);cmd.SetGlobalTexture(iEye,eyes[ping]);
  for(int i=glow.Length-1;i>0;i--){var from=glow[i];cmd.SetGlobalTexture(iIn,from);cmd.SetGlobalVector(iK,new Vector4(1f/glow[i-1].width,1f/glow[i-1].height,1f/from.width,1f/from.height));cmd.SetGlobalVector(iLens,new Vector4(.92f,0,0,0));cmd.SetRenderTarget(glow[i-1]);cmd.DrawProcedural(Matrix4x4.identity,mLens,2,MeshTopology.Triangles,3,1);}
  cmd.SetGlobalTexture(iIn,mean[now]);cmd.SetGlobalTexture(iGlow,glow[0]);cmd.SetGlobalVector(iK,new Vector4(1f/w,1f/h,0,0));cmd.SetGlobalVector(iLens,new Vector4(0,0,q.level>0?.55f:.2f,.28f));cmd.SetGlobalVector(iGrade,new Vector4(1.15f,1.30f,.20f,Mathf.Lerp(.022f,.034f,o.dark)));cmd.SetGlobalVector(iTint,Vector4.one);cmd.SetGlobalFloat(iLinear,toLinear?1:0);cmd.Blit(mean[now],target,mLens,4);
  Mark(null);vpOld=vp0;eyeOld=eye;age++;adapt=false;return cmd;
 }
 readonly Vector4[] sig=new Vector4[10];
 void Cards(World.Part p){if(!p.cards||p.d>900*q.tree)return;cmd.DrawMesh(p.cards,p.far_,mCards,0,0);draws++;}

 // ---- points of light in the distance
 void Lights(Vector3 eye,in Planes P,int w,int h,float fov){
  float dk=hour.dark;if(dk<.12f)return;cmd.SetGlobalBuffer(iSparks,sparks);cmd.SetGlobalVector(iV,new Vector4(h/(2*Mathf.Tan(fov/2)),Mathf.Max(1.6f,h/480f),dk,h*.55f));int a=-1,n=0;
  for(int i=0;i<=haloTiles.Length;i+=4){
   bool ok=false;if(i<haloTiles.Length){float x=(haloTiles[i]+.5f)*51.2f-614.4f,z=(haloTiles[i+1]+.5f)*51.2f-614.4f,dx=Mathf.Max(0,Mathf.Abs(x-eye.x)-25.6f),dz=Mathf.Max(0,Mathf.Abs(z-eye.z)-25.6f);ok=dx*dx+dz*dz<q.lights*q.lights&&See(P,new Bounds(new Vector3(x,12,z),new Vector3(56,60,56)))>0;}
   if(ok&&a>=0&&haloTiles[i+2]==a+n){n+=haloTiles[i+3];continue;}if(a>=0){mpb.Clear();mpb.SetFloat(iFirst2,a);cmd.DrawProcedural(Matrix4x4.identity,mHalo,0,MeshTopology.Triangles,n*6,1,mpb);draws++;a=-1;}if(ok){a=haloTiles[i+2];n=haloTiles[i+3];}
  }
 }

 public static readonly int iDent=Id("_BfDent"),iDentD=Id("_BfDentD"),iDentN=Id("_BfDentN"),iMercI=Id("_BfMercI");readonly Vector4[] dp=new Vector4[10],dd=new Vector4[10];
 public static int Fill(List<Machine.Dint> l,Vector4[] a,Vector4[] b){for(int i=0;i<l.Count;i++){var q=l[i];a[i]=new Vector4((float)q.p.x,(float)q.p.y,(float)q.p.z,(float)q.r);b[i]=new Vector4((float)q.d.x,(float)q.d.y,(float)q.d.z,(float)q.s);}return l.Count;}
 void Damage(List<Machine.Dint> l){int n=Fill(l,dp,dd);cmd.SetGlobalVectorArray(iDent,dp);cmd.SetGlobalVectorArray(iDentD,dd);cmd.SetGlobalFloat(iDentN,n);}
 // ---- windows of the own cars: drops, wipers, breath
 public Tyres tyres;readonly Material mWet;readonly MaterialPropertyBlock wb=new MaterialPropertyBlock();static readonly int iCar=Id("_BfCar"),iWA=Id("_BfWetA"),iWB=Id("_BfWetB"),iWC=Id("_BfWetC"),iWD=Id("_BfWetD"),iBack=Id("tBack"),iSoft=Id("tSoft");
 void Windows(Game g,Vector3 eye,float time,Texture back){
  foreach(var o in g.own){
   var m=o.mech;if(m.make.two||m.wet<.004f&&m.mist<.01f&&m.mistR<.01f)continue;bool old=m.make.simple;string id=m.make.id;
   foreach(var part in old?new[]{"mercedes_glass","mercedes_doorl_glass","mercedes_doorr_glass"}:new[]{o.rig.body,id+"_doorl",id+"_doorr"}){
    int i=g.actors.FindIndex(x=>x.m==part);if(i<0)continue;var b=g.actors[i];var at=V(b.p);if((at-eye).sqrMagnitude>3600)continue;
    cmd.SetGlobalTexture(iBack,back);cmd.SetGlobalTexture(iSoft,half);wb.Clear();wb.SetMatrix(iCar,Matrix4x4.TRS(at,new Quaternion((float)b.q.x,(float)b.q.y,(float)b.q.z,(float)b.q.w),Vector3.one));wb.SetVector(iWA,new Vector4(m.wet,time%3600,(float)Math.Abs(g.CarOf(g.own.IndexOf(o)).v),m.mist));
    wb.SetVector(iWB,old?new Vector4(.84f,1.0f,1.85f,m.mistR):new Vector4(.845f,.905f,2.27f,m.mistR));wb.SetVector(iWC,new Vector4(m.wipeT,m.wipeHalf,m.wipeC,m.wiping?1:0));wb.SetVector(iWD,old?new Vector4(-.44f,.10f,.10f,.60f):new Vector4(-.42f,.09f,.09f,.56f));
    if(old)cmd.DrawMesh(models.mesh,Matrix4x4.identity,mWet,models.by[part].sub[0],0,wb);else foreach(var k in coach)if(k.make==m.make)k.Panes(cmd,part,mWet,wb);draws++;
   }
  }
 }
 // ---- rain: streaks around the camera, rings on the ground; none under a roof and in the car
 static readonly int iRain=Id("_BfRain");
 void Rain(Vector3 eye,Game g){
  float r=hour.rain;if(r<.02f)return;double y=solid.Ground(eye.x,eye.z);bool shop=!double.IsNaN(solid.Shop(eye.x,eye.z)),car=g.driving&&g.view>=3;float hole=shop?16:car?1.9f:solid.Under(eye.x,eye.z,eye.y-.2,eye.y+25)?4.5f:0;
  cmd.SetGlobalVector(iRain,new Vector4(r,hole,r,0));int n=q.level>2?16000:q.level>1?11000:q.level>0?6000:3000;cmd.DrawProcedural(Matrix4x4.identity,mRain,0,MeshTopology.Triangles,n*6,1);cmd.SetRenderTarget(lit);cmd.DrawProcedural(Matrix4x4.identity,mRain,1,MeshTopology.Triangles,(q.level>1?3600:1600)*6,1);draws+=2;
 }
 // ---- lamps of everything that moves: light cones for the deferred light, points of light
 /// <summary>Bulbs of the indicators of the old car: they glow up and cool down.</summary>
 float blinkL,blinkR;public Life life;ComputeBuffer glint;Spark[] spark=new Spark[128];readonly Vector4[] beamP=new Vector4[8],beamD=new Vector4[8];static readonly int iBeamP=Id("_BfBeamP"),iBeamD=Id("_BfBeamD"),iBeamN=Id("_BfBeamN");readonly List<(float d,int i)> order=new List<(float,int)>();
 void Beams(Vector3 eye){
  int n=0;if(life!=null){order.Clear();for(int i=0;i<life.beams.Count;i++){var p=V(life.beams[i].p+life.beams[i].f*9);order.Add(((p-eye).sqrMagnitude/(float)life.beams[i].k,i));}order.Sort((a,b)=>a.d.CompareTo(b.d));n=Mathf.Min(q.level>1?8:q.level>0?5:2,order.Count);for(int i=0;i<n;i++){var b=life.beams[order[i].i];var f=V(b.f).normalized;var p=V(b.p);beamP[i]=new Vector4(p.x,p.y,p.z,(float)b.k);beamD[i]=new Vector4(f.x,f.y,f.z,b.k<1.5?1:0);}}
  cmd.SetGlobalVectorArray(iBeamP,beamP);cmd.SetGlobalVectorArray(iBeamD,beamD);cmd.SetGlobalFloat(iBeamN,n);
 }
 readonly Vector4[] smallP=new Vector4[10],smallD=new Vector4[10],smallC=new Vector4[10];static readonly int iSmallP=Id("_BfSmallP"),iSmallD=Id("_BfSmallD"),iSmallC=Id("_BfSmallC"),iSmallN=Id("_BfSmallN");readonly List<(V3 p,float r,float g,float b,float size)> shine=new List<(V3,float,float,float,float)>();
 /// <summary>Lamps of the cars of the player: a lens dazzles only who stands in its beam; indicators and brake lights colour the road.</summary>
 void Own(Game game,Vector3 eye){
  shine.Clear();int n=0;for(int i=0;i<game.own.Count;i++){
   var o=game.own[i];var m=o.mech;var c=game.CarOf(i);var q=Turn.Y(c.yaw)*Turn.X(c.pit)*Turn.Z(c.rol);if((new Vector3((float)c.x,(float)c.y,(float)c.z)-eye).sqrMagnitude>90000)continue;bool sit=game.driving&&i==game.now;
   foreach(var l in o.rig.lamps){
    var r=q.Of(l.at);var at=new V3(c.x+r.x,c.y+.012+r.y,c.z+r.z);var d=V(q.Of(l.dir)).normalized;var v=(eye-V(at)).normalized;float f=Vector3.Dot(v,d),up=Vector3.Dot(v,V(q.Of(new V3(0,1,0))));float cr=1,cg=.95f,cb=.86f,k=0,size=.5f,light=0;bool mine=l.side<0?m.Left:m.Right;
    switch(l.kind){
     case "low":if(m.LowOn){k=(Mathf.SmoothStep(0,1,(f-.62f)/.36f)*(up<.03f?.85f:.16f)+.03f*Mathf.Clamp01(f*3));size=m.make.two?.55f:1.15f;if(!m.make.simple){cr=.86f;cg=.93f;cb=1;}}break;
     case "high":if(m.HighOn){k=Mathf.SmoothStep(0,1,(f-.8f)/.18f)*1.4f;size=2;cr=.88f;cg=.94f;cb=1;}break;
     case "day":if(m.DayOn||m.ParkOn){k=Mathf.Clamp01(f*1.6f)*(m.DayOn?.35f:.15f);size=.22f;cr=.88f;cg=.94f;cb=1;}break;
     case "blinkf":case "blinkr":case "blinks":if(mine){k=.55f*Mathf.Clamp01(f*1.8f+.25f);size=m.make.simple?.36f:.75f;light=l.kind=="blinks"?.5f:1;cr=1;cg=.36f;cb=.02f;}break;
     case "tail":k=(m.ParkOn?.16f:0)+(sit&&m.brake>0?.5f:0);k*=Mathf.Clamp01(f*1.6f+.1f);size=.8f;light=sit&&m.brake>0?1.3f:0;cr=1;cg=.02f;cb=.01f;break;
     case "brake":if(sit&&m.brake>0){light=1.1f;cr=1;cg=.02f;cb=.01f;}break;
     case "stop":if(sit&&m.brake>0){k=.35f*Mathf.Clamp01(f*1.6f);size=.6f;cr=1;cg=.02f;cb=.01f;}break;
     case "back":if(m.reverse>0){k=.4f*Mathf.Clamp01(f*1.6f);size=.6f;light=.9f;}break;
     case "plate":if(m.ParkOn)light=.05f;break;
    }
    if(m.make.two&&l.kind!="low"){k*=.5f;size*=.4f;light*=.13f;}       // small lamps of the scooter
    if(k>.01f)shine.Add((at,cr*k*.55f,cg*k*.55f,cb*k*.55f,size));if(light>0&&n<10&&q0>0){smallP[n]=new Vector4((float)at.x,(float)at.y,(float)at.z,light>.2f?9:1.5f);smallD[n]=d;smallC[n]=new Vector4(cr,cg,cb,0)*(light*(cr>.99f&&cg<.1f?.20f:.46f));n++;}
   }
  }
  cmd.SetGlobalVectorArray(iSmallP,smallP);cmd.SetGlobalVectorArray(iSmallD,smallD);cmd.SetGlobalVectorArray(iSmallC,smallC);cmd.SetGlobalFloat(iSmallN,n);
 }
 int q0=>q.level;
 void Glints(int h,float fov){
  if(life==null)return;int all=life.glints.Count,n=all+shine.Count;if(n==0)return;if(n>spark.Length)Array.Resize(ref spark,Mathf.NextPowerOfTwo(n));uint B(float v)=>(uint)Mathf.RoundToInt(Mathf.Sqrt(Mathf.Clamp01(v))*255);
  for(int i=0;i<n;i++){var g=i<all?life.glints[i]:shine[i-all];spark[i]=new Spark{p=new Vector4((float)g.p.x,(float)g.p.y,(float)g.p.z,g.size),a=B(g.r)|B(g.g)<<8|B(g.b)<<16,b=255u<<16};}
  if(glint==null||glint.count<n){glint?.Release();glint=new ComputeBuffer(Mathf.NextPowerOfTwo(Mathf.Max(128,n)),24);}glint.SetData(spark,0,0,n);cmd.SetGlobalVector(iV,new Vector4(h/(2*Mathf.Tan(fov/2)),Mathf.Max(1.6f,h/480f),Mathf.Max(.45f,hour.dark),h*.55f));mpb.Clear();mpb.SetBuffer(iSparks,glint);mpb.SetFloat(iFirst2,0);cmd.DrawProcedural(Matrix4x4.identity,mHalo,0,MeshTopology.Triangles,n*6,1,mpb);draws++;
 }

 // ---- blades of grass and weeds around the player, always the same ones at the same place
 const float GT=3.6f;sealed class Tuft {public readonly World.Thing[][] a=new World.Thing[3][];public readonly int[][] k=new int[3][];}
 readonly Models.Model grass1,grass2,weed;ComputeBuffer grass;readonly Dictionary<long,Tuft> tufts=new Dictionary<long,Tuft>();readonly int[] blades=new int[5];static readonly int iWalk=Id("_BfWalk"),iLawn=Id("_BfLawn");World.Thing[] lawn=new World.Thing[32768];int grassN,grassWait;long grassKey=long.MinValue;bool grassOpen;
 readonly List<World.Thing>[] grow={new List<World.Thing>(),new List<World.Thing>(),new List<World.Thing>()};readonly List<int>[] grown={new List<int>(),new List<int>(),new List<int>()};
 readonly Dictionary<long,List<float[]>> deck=new Dictionary<long,List<float[]>>();
 void LoadDeck(){var d=Pak.RawFloats("deck");for(int i=0;i+7<=d.Length;i+=7){var r=new float[7];Array.Copy(d,i,r,0,7);int a=Mathf.FloorToInt(r[0]/8),b=Mathf.FloorToInt(r[2]/8);for(int x=a-1;x<=a+1;x++)for(int z=b-1;z<=b+1;z++){long k=(long)x<<32|(uint)z;if(!deck.TryGetValue(k,out var l))deck[k]=l=new List<float[]>();l.Add(r);}}}
 bool OnDeck(float x,float z){if(!deck.TryGetValue((long)Mathf.FloorToInt(x/8)<<32|(uint)Mathf.FloorToInt(z/8),out var l))return false;foreach(var r in l){float d=x-r[0],e=z-r[2],c=Mathf.Cos(r[3]),s=Mathf.Sin(r[3]);if(Mathf.Abs(d*c-e*s)<r[4]*.5f+.06f&&Mathf.Abs(d*s+e*c)<r[6]*.5f+.06f)return true;}return false;}
 /// <summary>One piece of lawn of 3.6 m with as many blades as the quality allows; farther away only the first ones of them are drawn.</summary>
 Tuft Grow(int i,int j,int m){
  var t=new Tuft();for(int q=0;q<3;q++){grow[q].Clear();grown[q].Clear();}uint s=unchecked((uint)(i*73856093^j*19349663));
  for(int k=0;k<m;k++){
   float px=(i+Rn(ref s))*GT,pz=(j+Rn(ref s))*GT,r0=Rn(ref s),r1=Rn(ref s),r2=Rn(ref s);int kd=solid.Surface(px,pz),ed=solid.Edge(px,pz);if(kd!=0&&kd!=5||kd==5&&r0>(q.level>=2?.244f:.16f)||ed<4||OnDeck(px,pz))continue;double y=solid.Ground(px,pz);if(solid.Hit(px,pz,.12,y+.02,y+.4))continue;
   float w=Mathf.Sin(px*.071f+1.3f)*Mathf.Cos(pz*.063f)+.6f*Mathf.Sin(px*.23f+pz*.19f),wild=Mathf.Clamp01((w-.45f)*1.5f);if(kd==5)wild=Mathf.Max(wild,.45f);float h=.045f+.030f*r1+wild*(.04f+.19f*r2*r2);int c=wild>.3f&&r2>.972f||r2>.9985f?2:r1>.55f-.3f*wild?1:0;float wd=c==2?.75f+.6f*r1:.88f+.34f*r2;
   if(c==2){wd/=2.6f;h=(.75f+.5f*r0)/2.6f;}grow[c].Add(new World.Thing{P=new Vector4(px,(float)y-(c==2?.004f:.008f),pz,r0*6.283f),S=new Vector4(wd,h,wd,1),T=new Vector4(.94f+.12f*r1,.96f+.08f*r2,.92f+.10f*r0,.0042f+.0016f*wild)});grown[c].Add(k);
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
  const float close=9f;
  for(int g=0;g<5;g++){                                       // lawn near, lawn far, meadow near, meadow far, herbs
   int c=g/2,from=total;for(int i=a-n;i<=a+n;i++)for(int j=b-n;j<=b+n;j++){
    float ex=(i+.5f)*GT-x,ez=(j+.5f)*GT-z,dd=Mathf.Sqrt(ex*ex+ez*ez);if(dd>R+GT||g<4&&dd<close!=(g%2==0)||!tufts.TryGetValue((long)i<<32|(uint)j,out var t))continue;float dn=Mathf.Clamp(1.25f-dd/R,.22f,1);int m=Mathf.RoundToInt(full*dn);var A=t.a[c];var K=t.k[c];int e=A.Length;while(e>0&&K[e-1]>=m)e--;while(total+e>lawn.Length)Array.Resize(ref lawn,lawn.Length*2);Array.Copy(A,0,lawn,total,e);if(dn<.6f&&g<4)for(int k=total;k<total+e;k++){lawn[k].S.x*=1.35f;lawn[k].S.z*=1.35f;}total+=e;
   }
   blades[g]=total-from;
  }
  grassN=total;if(total==0)return;if(grass==null||grass.count<total){grass?.Release();grass=new ComputeBuffer(Mathf.NextPowerOfTwo(Mathf.Max(32768,total)),48);}grass.SetData(lawn,0,0,total);
 }
 bool first=true;
 /// <summary>For the check: why no grass grows at a place.</summary>
 public char Why(float x,float z){int k=solid.Surface(x,z),e=solid.Edge(x,z);if(k!=0&&k!=5)return (char)('0'+k);if(e<4)return 'e';if(OnDeck(x,z))return 'd';double y=solid.Ground(x,z);return solid.Hit(x,z,.12,y+.02,y+.4)?'h':k==5?'f':'.';}
 static float Rn(ref uint s){unchecked{s=s*1664525u+1013904223u;}return (float)(s/4294967296.0);}

 public void Dispose(){
  FreeTargets();Free(eyes);Free(ref black);Free(ref plateA);Free(ref plateB);if(parent==null){air.Dispose();foreach(var k in coach)k.Dispose();}cmd.Release();sparks.Release();grass?.Release();glint?.Release();foreach(var b in ring)b?.Release();shops.Dispose();foreach(var m in new[]{mSolid,mFar,mDecal,mDecalFar,mCut,mPane,mThing,mGlass,mGround,mGroundFar,mLeaf,mGrass,mCards,mShadow,mHalo,mLight,mNear,mLens,mMoving,mFarCube,mGroundCube,mRain,mWet})if(m)UnityEngine.Object.Destroy(m);
 }
}
