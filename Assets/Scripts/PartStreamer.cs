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
 }
 public List<Part> parts=new List<Part>();
 public const float Size=WorldData.PartSize,Slack=50;
 static readonly float[] Reach={230,300,400,400};
 readonly Dictionary<Vector2Int,Part> at=new Dictionary<Vector2Int,Part>();
 Part busy;bool leaving;float next;int gone;
 /// <summary>Text for the screen when a part cannot be loaded.</summary>
 public string problem="";

 public static Vector2Int Index(float x,float z)=>new Vector2Int(Mathf.FloorToInt(x/Size),Mathf.FloorToInt(z/Size));
 static float Distance(Vector2Int i,float x,float z){
  float a=Mathf.Max(Mathf.Abs((i.x+.5f)*Size-x)-Size*.5f,0),b=Mathf.Max(Mathf.Abs((i.y+.5f)*Size-z)-Size*.5f,0);return Mathf.Sqrt(a*a+b*b);
 }
 static string Name(Part p)=>System.IO.Path.GetFileNameWithoutExtension(p.scene);
 // at the first use and not in Awake: scenes that are open in the editor count as loaded, and they load one after the other
 void Prepare(){if(at.Count>0)return;foreach(var p in parts){at[p.index]=p;p.near=SceneManager.GetSceneByName(Name(p)).isLoaded;if(p.far)p.far.SetActive(!p.near);}}
 /// <summary>The full version of a part stands in the scene; in the editor outside of Play mode no light versions are shown at all.</summary>
 public bool Near(Vector2Int i){if(!Application.isPlaying)return true;Prepare();return at.TryGetValue(i,out var p)&&p.near;}
 public int Loaded{get{int n=0;foreach(var p in parts)if(p.near)n++;return n;}}
 /// <summary>Everything within r metres stands ready. Places outside of the map count as ready.</summary>
 public bool Ready(float x,float z,float r){
  Prepare();
  for(int i=0;i<5;i++){float a=x+(i==1?r:i==2?-r:0),b=z+(i==3?r:i==4?-r:0);if(at.TryGetValue(Index(a,b),out var p)&&!p.near)return false;}
  return true;
 }
 /// <summary>Call every frame with the place of the player. One part is loaded or unloaded at a time, the nearest missing one first.</summary>
 public void Tick(float x,float z,bool urgent){
  Prepare();
  if(busy!=null){
   if(busy.work!=null&&!busy.work.isDone)return;
   busy.near=!leaving;busy.work=null;if(busy.near&&busy.far)busy.far.SetActive(false);busy=null;next=0;
  }
  if(Time.unscaledTime<next)return;next=Time.unscaledTime+.25f;
  float reach=Reach[Mathf.Clamp(Basdorf.Quality,0,3)];Part load=null,drop=null;
  foreach(var p in parts){
   p.distance=Distance(p.index,x,z);
   if(!p.near&&p.distance<reach&&(load==null||p.distance<load.distance))load=p;
   if(p.near&&p.distance>reach+Slack&&(drop==null||p.distance>drop.distance))drop=p;
  }
  if(load!=null&&(urgent||drop==null||load.distance<reach*.6f)){
   Application.backgroundLoadingPriority=urgent?ThreadPriority.High:ThreadPriority.Low;
   load.work=SceneManager.LoadSceneAsync(Name(load),LoadSceneMode.Additive);
   if(load.work==null){problem="Участок карты "+load.scene+" не найден. BASDORF → Построить карту.";next=Time.unscaledTime+5;return;}
   busy=load;leaving=false;
  }else if(drop!=null){
   if(drop.far)drop.far.SetActive(true);
   drop.work=SceneManager.UnloadSceneAsync(Name(drop));busy=drop;leaving=true;drop.near=false;
   if(++gone%8==0)Resources.UnloadUnusedAssets();
  }
 }
}
