using System;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.SceneManagement;

/// <summary>
/// Loads the scenes of the map parts (153.6 m squares) around the player and gives back what lies far behind.
/// A part that is not loaded shows its light version: house shells, coarse ground, trees as cards.
/// The index of a part counts from the origin of the whole map, so parts of all zones fit into one grid.
/// </summary>
public sealed class PartStreamer : MonoBehaviour {
 [Serializable] public sealed class Part {
  public Vector2Int index;public string scene;public GameObject far;
  [NonSerialized] public bool near;[NonSerialized] public AsyncOperation work;[NonSerialized] public float distance;
  [NonSerialized] public float retryAt;[NonSerialized] public string error;
 }
 public List<Part> parts=new List<Part>();
 public const float Size=WorldData.PartSize,Slack=50;
 static readonly float[] Reach={230,300,400,400};
 readonly Dictionary<Vector2Int,Part> at=new Dictionary<Vector2Int,Part>();
 Part busy;bool leaving,prepared,invalid;float next;int gone;AsyncOperation cleanup;
 int minX=int.MaxValue,minZ=int.MaxValue,maxX=int.MinValue,maxZ=int.MinValue;
 /// <summary>Text for the screen when a part cannot be loaded.</summary>
 public string problem="";

 public static Vector2Int Index(float x,float z)=>new Vector2Int(Mathf.FloorToInt(x/Size),Mathf.FloorToInt(z/Size));
 static float Distance(Vector2Int i,float x,float z){
  float a=Mathf.Max(Mathf.Abs((i.x+.5f)*Size-x)-Size*.5f,0),b=Mathf.Max(Mathf.Abs((i.y+.5f)*Size-z)-Size*.5f,0);return Mathf.Sqrt(a*a+b*b);
 }
 static bool Finite(float v)=>!float.IsNaN(v)&&!float.IsInfinity(v);
 static string Name(Part p)=>System.IO.Path.GetFileNameWithoutExtension(p.scene);
 static void Show(Part p,bool loaded){p.near=loaded;if(p.far)p.far.SetActive(!loaded);}
 // At the first use rather than Awake: scenes that are open in the editor count as loaded.
 void Prepare(){
  if(prepared)return;prepared=true;var names=new HashSet<string>(StringComparer.Ordinal);
  foreach(var p in parts){
   if(p==null||string.IsNullOrEmpty(p.scene)||at.ContainsKey(p.index)||!names.Add(Name(p))){invalid=true;continue;}
   at.Add(p.index,p);minX=Mathf.Min(minX,p.index.x);maxX=Mathf.Max(maxX,p.index.x);minZ=Mathf.Min(minZ,p.index.y);maxZ=Mathf.Max(maxZ,p.index.y);
   Show(p,SceneManager.GetSceneByName(Name(p)).isLoaded);
  }
  if(invalid||at.Count==0){invalid=true;problem="Список участков карты повреждён. BASDORF → Построить карту.";}
 }
 /// <summary>The full version of a part stands in the scene; in the editor outside of Play mode no light versions are shown at all.</summary>
 public bool Near(Vector2Int i){if(!Application.isPlaying)return true;Prepare();return !invalid&&at.TryGetValue(i,out var p)&&p.near;}
 public int Loaded{get{int n=0;foreach(var p in parts)if(p!=null&&p.near)n++;return n;}}
 /// <summary>Every existing section intersecting the requested disk must be ready, including diagonal sections. Outside the built map is ignored.</summary>
 public bool Ready(float x,float z,float r){
  Prepare();if(invalid||!Finite(x)||!Finite(z)||!Finite(r)||r<0)return false;
  if(x+r<minX*Size||x-r>(maxX+1)*Size||z+r<minZ*Size||z-r>(maxZ+1)*Size)return true;
  var first=Index(Mathf.Max(x-r,minX*Size),Mathf.Max(z-r,minZ*Size));var last=Index(Mathf.Min(x+r,(maxX+1)*Size),Mathf.Min(z+r,(maxZ+1)*Size));
  for(int a=first.x;a<=last.x;a++)for(int b=first.y;b<=last.y;b++){
   var cell=new Vector2Int(a,b);
   if(at.TryGetValue(cell,out var p)&&!p.near&&Distance(cell,x,z)<=r)return false;
  }
  return true;
 }
 void Failure(Part p,string message){
  p.work=null;p.retryAt=Time.unscaledTime+5;p.error=message;Show(p,SceneManager.GetSceneByName(Name(p)).isLoaded);
  problem="Участок карты "+p.scene+": "+message+". BASDORF → Построить карту.";Debug.LogWarning(problem);
 }
 void RefreshProblem(){
  problem="";foreach(var p in parts)if(!string.IsNullOrEmpty(p.error)){problem="Участок карты "+p.scene+": "+p.error+". BASDORF → Построить карту.";break;}
 }
 /// <summary>Call every frame with the place of the player. One part is loaded or unloaded at a time, the nearest missing one first.</summary>
 public void Tick(float x,float z,bool urgent){
  Prepare();if(invalid||!Finite(x)||!Finite(z))return;
  if(busy!=null){
   if(busy.work!=null&&!busy.work.isDone)return;
   bool loaded=SceneManager.GetSceneByName(Name(busy)).isLoaded;
   if(loaded==leaving)Failure(busy,leaving?"не удалось выгрузить":"не удалось загрузить");
   else{Show(busy,loaded);busy.work=null;busy.error=null;busy.retryAt=0;RefreshProblem();if(leaving)gone++;}
   busy=null;next=0;
  }
  // Only release unused assets after a completed unload; never queue overlapping cleanup operations.
  if(cleanup!=null&&cleanup.isDone)cleanup=null;
  if(Time.unscaledTime<next&&!urgent)return;next=Time.unscaledTime+.25f;
  float reach=Reach[Mathf.Clamp(Basdorf.Quality,0,3)];Part load=null,drop=null;
  foreach(var p in parts){
   if(p.retryAt>Time.unscaledTime)continue;
   p.distance=Distance(p.index,x,z);
   if(!p.near&&p.distance<reach&&(load==null||p.distance<load.distance))load=p;
   if(p.near&&p.distance>reach+Slack&&(drop==null||p.distance>drop.distance))drop=p;
  }
  if(load!=null&&(urgent||drop==null||load.distance<reach*.6f)){
   Application.backgroundLoadingPriority=urgent?ThreadPriority.High:ThreadPriority.Low;
   AsyncOperation work;
   try{work=SceneManager.LoadSceneAsync(Name(load),LoadSceneMode.Additive);}catch(Exception e){Failure(load,e.Message);return;}
   if(work==null){Failure(load,"сцена не найдена");return;}
   load.work=work;busy=load;leaving=false;
  }else if(drop!=null){
   AsyncOperation work;
   try{work=SceneManager.UnloadSceneAsync(Name(drop));}catch(Exception e){Failure(drop,e.Message);return;}
   if(work==null){Failure(drop,"не удалось начать выгрузку");return;}
   drop.work=work;busy=drop;leaving=true;Show(drop,false);
  }else if(!urgent&&gone>=8&&cleanup==null){gone=0;cleanup=Resources.UnloadUnusedAssets();}
 }
}
