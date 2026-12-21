#if UNITY_EDITOR || DEVELOPMENT_BUILD
using System.Collections;
using UnityEngine;

public sealed partial class Basdorf {
 bool checking;
 [ContextMenu("Check gameplay in Play Mode")]
 public void RunCheck(){
  if(Application.isPlaying && !checking && actor!=null) StartCoroutine(CheckGame());
 }
 IEnumerator CheckGame(){
  checking=true;
  bool completed=false;
  try{
   ResetTown();
   yield return new WaitForFixedUpdate();
   Check(actor.enabled && view.enabled,"player and camera");
   Check(world.Materials["Ground"].shader.isSupported,"ground shader");
   Check(world.Materials["Surface0"].shader.isSupported,"roof shader");
   Check(world.Materials["Surface1"].shader.isSupported,"wall shader");
   Check(world.Materials["Solid"].shader.isSupported,"vehicle shader");
   Check(Physics.Raycast(player.position+Vector3.up,Vector3.down,2,environment),"pavement");
   var start=player.position;
   move=Vector2.down;
   for(int i=0;i<8;i++){Walk();yield return null;}
   Check(Vector3.Distance(player.position,start)>.01f,"walking");
   ResetTown();yield return new WaitForFixedUpdate();
   Use();Check(driving&&!player.gameObject.activeSelf,"enter car");
   ToggleLights();Check(lamps[0].enabled==headlights,"headlamps");ToggleLights();
   var a=rb.position;move=Vector2.up;handbrake=false;
   for(int i=0;i<85;i++)yield return new WaitForFixedUpdate();
   Check(Vector3.Dot(rb.position-a,car.forward)>.5f,"acceleration");
   move=Vector2.zero;handbrake=true;
   for(int i=0;i<120;i++)yield return new WaitForFixedUpdate();
   Check(rb.linearVelocity.magnitude<1,"braking");
   Use();Check(!driving&&actor.enabled&&actor.gameObject.activeInHierarchy,"exit car");
   var wall=new Vector3(213.38f,1,-331.87f);
   var front=Quaternion.Euler(0,-.225f*Mathf.Rad2Deg,0)*Vector3.forward;
   Check(Physics.Raycast(wall,front,12,environment),"REWE facade collider");
   completed=true;
  }finally{
   checking=false;handbrake=false;ResetTown();
   if(completed)Debug.Log("BASDORF: gameplay checks passed.");
  }
 }
 static void Check(bool ok,string stage){
  if(!ok) throw new System.InvalidOperationException("BASDORF check failed at "+stage);
 }
}
#endif
