#if UNITY_EDITOR || DEVELOPMENT_BUILD
using System.Collections;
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
  failed=0;
  try{
   ResetTown();while(!Waiting(true))yield return null;yield return new WaitForFixedUpdate();
   Check(problem.Length==0&&world.streamer.Loaded>0,"parts of the map: "+world.streamer.Loaded+" loaded "+problem);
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
   // walk through the whole map: parts come and go, the ground is always there and the memory does not grow with the way
   int most=0;foreach(var stop in new[]{new Vector2(-430,-430),new Vector2(430,-430),new Vector2(430,430),new Vector2(-430,430),new Vector2(210,-331)}){
    actor.enabled=false;player.position=new Vector3(stop.x,world.Terrain(stop.x,stop.y)+1.5f,stop.y);actor.enabled=true;float wait=0;
    while(!Waiting(true)&&wait<60){wait+=Time.unscaledDeltaTime;yield return null;}
    for(int i=0;i<90;i++)yield return null;most=Mathf.Max(most,world.streamer.Loaded);
    Check(problem.Length==0&&Physics.Raycast(new Vector3(stop.x,world.Terrain(stop.x,stop.y)+30,stop.y),Vector3.down,40,environment),$"part at {stop.x:F0}/{stop.y:F0} after {wait:F1} s, {world.streamer.Loaded} loaded");
   }
   Check(most<world.streamer.parts.Count||world.streamer.parts.Count<=64&&Quality>=2,"far parts are given back, at most "+most+" of "+world.streamer.parts.Count);
   var edge=KeepIn(new Vector3(900,0,900),new Vector3(500,0,500),0);Check(world.Inside(edge.x,edge.z,.01f)&&rim>0,"border of the map");
   OpenMap();Check(map&&Time.timeScale==0,"map opens");OpenMap();Pause();Check(paused,"pause");Pause();
   completed=true;
  }finally{
   checking=false;handbrake=false;move=Vector2.zero;if(completed)ResetTown();
   string text="BASDORF gameplay check: "+(completed&&failed==0?"PASSED":"FAILED")+"\n"+list;
   if(completed&&failed==0)Debug.Log(text);else Debug.LogError(text);
   if(!Application.isEditor){
    System.IO.File.WriteAllText(System.IO.Path.Combine(Application.persistentDataPath,"check.txt"),text);Application.Quit(completed&&failed==0?0:1);
   }
  }
 }
}
#endif
