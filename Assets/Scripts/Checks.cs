#if UNITY_EDITOR || DEVELOPMENT_BUILD
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

public sealed partial class Basdorf {
 int failed;
 [ContextMenu("Check gameplay in Play Mode")]
 public void RunCheck(){
  if(Application.isPlaying && ready && !checking) StartCoroutine(CheckGame());
 }
 /// <summary>Walks, runs, jumps, drives and tests the reported places. Start: component menu, or a development build with -check.</summary>
 IEnumerator CheckGame(){
  checking=true;bool completed=false;var list=new System.Text.StringBuilder();bool picture=SystemInfo.graphicsDeviceType!=UnityEngine.Rendering.GraphicsDeviceType.Null;
  void Check(bool ok,string stage){list.AppendLine((ok?"PASS  ":"FAIL  ")+stage);if(!ok)failed++;}
  failed=0;int previousQuality=quality;
  try{
   ResetTown();float deadline=Time.unscaledTime+90;
   while(!Waiting(true)&&Time.unscaledTime<deadline)yield return null;
   bool startReady=world.streamer.Ready(player.position.x,player.position.z,12);
   Check(startReady&&problem.Length==0&&world.streamer.Loaded>0,"parts of the map: "+world.streamer.Loaded+" loaded "+problem);
   if(!startReady)yield break;
   yield return new WaitForFixedUpdate();
   Check(actor.enabled&&view.enabled,"player and camera");
   if(picture)foreach(var r in FindObjectsByType<MeshRenderer>(FindObjectsSortMode.None))foreach(var m in r.sharedMaterials)if(!m||!m.shader.isSupported){Check(false,"material of "+r.name);break;}
   Check(Physics.Raycast(player.position+Vector3.up,Vector3.down,2,environment),"ground under the player");
   var start=player.position;move=Vector2.down;run=false;for(int i=0;i<40;i++){Walk();yield return null;}
   float walked=Vector3.Distance(player.position,start);Check(walked>.01f,"walking");
   run=true;start=player.position;for(int i=0;i<40;i++){Walk();yield return null;}Check(Vector3.Distance(player.position,start)>.02f,"running");run=false;move=Vector2.zero;
   for(int i=0;i<30;i++){Walk();yield return null;}float floor=player.position.y,top=floor;jump=true;Walk();jump=false;
   for(float t=0;t<1.4f;t+=Time.deltaTime){Walk();top=Mathf.Max(top,player.position.y);yield return null;}
   Check(top-floor>.5f&&Mathf.Abs(player.position.y-floor)<.1f,"jump "+(top-floor).ToString("F2")+" m and landing");
   ResetTown();for(int i=0;i<50;i++)yield return new WaitForFixedUpdate();
   Check(Vector3.Angle(car.up,Vector3.up)<8&&Mathf.Abs(car.position.y-world.Terrain(car.position.x,car.position.z))<.25f,"car stands on its wheels");
   Use();Check(driving&&!player.gameObject.activeSelf,"enter car");
   ToggleLights();Check(headlights,"headlamps");ToggleLights();
   var a=rb.position;move=Vector2.up;handbrake=false;for(int i=0;i<85;i++)yield return new WaitForFixedUpdate();
   Check(Vector3.Dot(rb.position-a,car.forward)>.5f,"acceleration");
   move=Vector2.zero;handbrake=true;for(int i=0;i<150;i++)yield return new WaitForFixedUpdate();
   Check(rb.linearVelocity.magnitude<1,"braking");
   handbrake=false;move=Vector2.down;a=rb.position;for(int i=0;i<85;i++)yield return new WaitForFixedUpdate();
   Check(Vector3.Dot(rb.position-a,car.forward)<-.4f,"reverse");
   move=Vector2.zero;handbrake=true;for(int i=0;i<150;i++)yield return new WaitForFixedUpdate();
   Use();Check(!driving&&actor.enabled&&actor.gameObject.activeInHierarchy,"exit car");
   Check(Physics.Raycast(new Vector3(214,2,-331),new Vector3(.22f,0,.97f).normalized,14,environment),"REWE facade stops the player");
   Check(!Physics.CheckSphere(new Vector3(144.62f,world.Terrain(144.62f,-188.38f)+1.2f,-188.38f),.5f,environment),"nothing on Prenzlauer Strasse at 144.62/-188.38");
   for(int i=0;i<4;i++){SetQuality(i);yield return null;Check(view.farClipPlane>400&&Quality==i,"quality "+i);}
   // Streaming smoke test: teleport to each built zone and to both sides of their physical grid joins.
   // This tests loading/collision availability; it is not a continuous road-drive or a visual test.
   var stops=new List<Vector2>();
   void Stop(float x,float z){if(world.Inside(x,z,0))stops.Add(new Vector2(x,z));}
   foreach(var stop in new[]{new Vector2(-430,-430),new Vector2(430,-430),new Vector2(430,430),new Vector2(-430,430)})Stop(stop.x,stop.y);
   var indices=new HashSet<Vector2Int>();foreach(var zone in world.zones)indices.Add(zone.index);
   foreach(var zone in world.zones){
    var center=world.Middle(zone);Stop(center.x,center.z);
    if(indices.Contains(zone.index+new Vector2Int(1,0))){Stop(center.x+BasdorfMap.E-2,center.z);Stop(center.x+BasdorfMap.E+2,center.z);}
    if(indices.Contains(zone.index+new Vector2Int(0,1))){Stop(center.x,center.z+BasdorfMap.E-2);Stop(center.x,center.z+BasdorfMap.E+2);}
   }
   Stop(world.playerStart.x,world.playerStart.z);
   int most=0;foreach(var stop in stops){
    actor.enabled=false;player.position=new Vector3(stop.x,world.Terrain(stop.x,stop.y)+1.5f,stop.y);actor.enabled=true;Physics.SyncTransforms();float wait=0;
    while(!Waiting(true)&&wait<60){wait+=Time.unscaledDeltaTime;yield return null;}
    bool loaded=world.streamer.Ready(stop.x,stop.y,12);
    for(int i=0;i<30;i++)yield return null;most=Mathf.Max(most,world.streamer.Loaded);
    Check(loaded&&problem.Length==0&&Physics.Raycast(new Vector3(stop.x,world.Terrain(stop.x,stop.y)+30,stop.y),Vector3.down,40,environment),$"part at {stop.x:F1}/{stop.y:F1} after {wait:F1} s, {world.streamer.Loaded} loaded");
   }
   SetQuality(0);
   bool Far(PartStreamer.Part p){
    float a=Mathf.Max(Mathf.Abs((p.index.x+.5f)*PartStreamer.Size-player.position.x)-PartStreamer.Size*.5f,0),b=Mathf.Max(Mathf.Abs((p.index.y+.5f)*PartStreamer.Size-player.position.z)-PartStreamer.Size*.5f,0);
    return Mathf.Sqrt(a*a+b*b)>230+PartStreamer.Slack;
   }
   bool HasFarLoaded(){foreach(var p in world.streamer.parts)if(p.near&&Far(p))return true;return false;}
   float dropWait=0;while(HasFarLoaded()&&dropWait<90){dropWait+=Time.unscaledDeltaTime;yield return null;}
   Check(!HasFarLoaded(),"far parts are given back, at most "+most+" of "+world.streamer.parts.Count+", final "+world.streamer.Loaded);
   // Derive an actual exterior edge from the current playable bounds; (900,900) is not outside the 4-zone world.
   Rect outer=world.limits[0];foreach(var r in world.limits)if(r.xMax>outer.xMax)outer=r;
   float mid=(outer.yMin+outer.yMax)*.5f;var inside=new Vector3(outer.xMax-1,0,mid);var outside=new Vector3(outer.xMax+10,0,mid);
   rim=0;var edge=KeepIn(outside,inside,0);
   Check(!world.Inside(outside.x,outside.z,0)&&world.Inside(edge.x,edge.z,.01f)&&rim>0,"exterior border of the current map");
   OpenMap();Check(map&&Time.timeScale==0,"map opens");OpenMap();Pause();Check(paused,"pause");Pause();
   completed=true;
  }finally{
   checking=false;handbrake=false;move=Vector2.zero;SetQuality(previousQuality);if(completed)ResetTown();
   string text="BASDORF gameplay check: "+(completed&&failed==0?"PASSED":"FAILED")+"\n"+list;
   if(completed&&failed==0)Debug.Log(text);else Debug.LogError(text);
   if(!Application.isEditor){
    System.IO.File.WriteAllText(System.IO.Path.Combine(Application.persistentDataPath,"check.txt"),text);Application.Quit(completed&&failed==0?0:1);
   }
  }
 }
}
#endif
