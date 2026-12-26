using UnityEngine;
/// <summary>Developer mode: F2 = free flight through walls (noclip) to look for problems.
/// WASD move, mouse with right button held = look, E / Space up, Q / Ctrl down, Shift fast, Alt slow, mouse wheel = speed.
/// F2 again: back to the game; on foot the walker is put on the ground under the camera.</summary>
public sealed class DevFly : MonoBehaviour {
 Basdorf game;PartStreamer streamer;Camera cam;bool on;float yaw,pitch,speed=12;GUIStyle style;
 [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
 static void Create(){if(FindFirstObjectByType<DevFly>())return;var g=new GameObject("DevFly");DontDestroyOnLoad(g);g.AddComponent<DevFly>();}
 void Update(){
  if(Input.GetKeyDown(KeyCode.F2))Toggle();
  if(!on||!cam)return;
  float dt=Time.unscaledDeltaTime;
  if(Input.GetMouseButton(1)){yaw+=Input.GetAxis("Mouse X")*3;pitch=Mathf.Clamp(pitch-Input.GetAxis("Mouse Y")*3,-89,89);}
  speed=Mathf.Clamp(speed*Mathf.Pow(1.2f,Input.mouseScrollDelta.y),1,300);
  float k=speed*(Input.GetKey(KeyCode.LeftShift)?4:1)*(Input.GetKey(KeyCode.LeftAlt)?.25f:1);
  var r=Quaternion.Euler(pitch,yaw,0);var m=Vector3.zero;
  if(Input.GetKey(KeyCode.W))m+=Vector3.forward;if(Input.GetKey(KeyCode.S))m+=Vector3.back;if(Input.GetKey(KeyCode.D))m+=Vector3.right;if(Input.GetKey(KeyCode.A))m+=Vector3.left;
  var up=(Input.GetKey(KeyCode.E)||Input.GetKey(KeyCode.Space)?1:0)-(Input.GetKey(KeyCode.Q)||Input.GetKey(KeyCode.LeftControl)?1:0);
  cam.transform.SetPositionAndRotation(cam.transform.position+(r*m+Vector3.up*up)*k*dt,r);
  if(streamer)streamer.Tick(cam.transform.position.x,cam.transform.position.z,false);
 }
 void Toggle(){
  game=game?game:FindFirstObjectByType<Basdorf>();streamer=streamer?streamer:FindFirstObjectByType<PartStreamer>();cam=Camera.main;if(!cam)return;
  on=!on;
  if(on){if(game)game.enabled=false;var e=cam.transform.eulerAngles;yaw=e.y;pitch=e.x>180?e.x-360:e.x;}
  else{
   var cc=FindFirstObjectByType<CharacterController>();
   if(cc&&cc.gameObject.activeInHierarchy&&Physics.Raycast(cam.transform.position+Vector3.up*500,Vector3.down,out var hit,2000,~0,QueryTriggerInteraction.Ignore)){cc.enabled=false;cc.transform.position=hit.point+Vector3.up*.1f;cc.enabled=true;}
   if(game)game.enabled=true;
  }
 }
 void OnGUI(){
  if(!on)return;style??=new GUIStyle(GUI.skin.box){fontSize=15,alignment=TextAnchor.UpperLeft};var p=cam?cam.transform.position:Vector3.zero;
  GUI.Box(new Rect(10,10,430,58),$"РЕЖИМ РАЗРАБОТЧИКА (F2 выход)  скорость {speed:0} м/с\nX {p.x:0.0}  Y {p.y:0.0}  Z {p.z:0.0}   WASD, E/Q, ПКМ обзор, колесо",style);
 }
}
