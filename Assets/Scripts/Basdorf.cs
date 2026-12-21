using System;
using UnityEngine;
using UnityEngine.Rendering;

public sealed partial class Basdorf : MonoBehaviour {
 readonly BasdorfWorld world=new BasdorfWorld();
 Transform P(string key)=>world.Part[key];
 Transform player,car;
 CharacterController actor;
 Rigidbody rb;
 Camera view;
 WheelCollider[] wheels=new WheelCollider[4];
 Light[] lamps=new Light[2];
 Light sun;
 Vector2 move,stick;
 bool driving,paused,map,headlights,handbrake,run,jump;
 float yaw,pitch,phase,vertical,delay,steer,fps,clock;
 int cameraMode,quality=1;
 const int environment=1<<BasdorfWorld.Scenery;
 float Speed=>Vector3.Dot(rb.linearVelocity,car.forward);
 static Quaternion Turn(float y)=>Quaternion.Euler(0,y,0);
 static bool Held(KeyCode k)=>Input.GetKey(k);
 static bool Hit(KeyCode k)=>Input.GetKeyDown(k);
 [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
 static void Boot(){
  if(FindFirstObjectByType<Basdorf>()==null)new GameObject("BASDORF").AddComponent<Basdorf>();
 }
 void Start(){
  Application.targetFrameRate=60;
  foreach(var c in FindObjectsByType<Camera>(FindObjectsSortMode.None))c.gameObject.SetActive(false);
  foreach(var l in FindObjectsByType<Light>(FindObjectsSortMode.None))l.enabled=false;
  world.Load();
  view=new GameObject("Follow Camera",typeof(AudioListener)).AddComponent<Camera>();view.tag="MainCamera";
  view.nearClipPlane=.065f;view.fieldOfView=61;
  view.backgroundColor=new Color(.58f,.74f,.87f);
  sun=new GameObject("Afternoon").AddComponent<Light>();sun.type=LightType.Directional;
  sun.transform.rotation=Quaternion.Euler(42,53,0);sun.color=new Color(1,.94f,.82f);sun.intensity=1.18f;
  sun.shadowStrength=.8f;sun.shadowNormalBias=.34f;RenderSettings.sun=sun;
  RenderSettings.ambientMode=AmbientMode.Trilight;
  RenderSettings.ambientSkyColor=new Color(.64f,.74f,.89f);RenderSettings.ambientEquatorColor=new Color(.55f,.57f,.59f);RenderSettings.ambientGroundColor=new Color(.37f,.33f,.27f);
  RenderSettings.fog=true;RenderSettings.fogMode=FogMode.Linear;RenderSettings.fogColor=new Color(.78f,.84f,.88f);
  var sky=new Material(Resources.Load<Shader>("Daylight"));RenderSettings.skybox=sky;
  player=P("Player");car=P("Car");actor=player.gameObject.AddComponent<CharacterController>();
  actor.height=1.84f;actor.radius=.295f;actor.center=Vector3.up*.92f;actor.stepOffset=.25f;actor.skinWidth=.033f;actor.minMoveDistance=0;
  SetupCar();SetupUI();DetailLights();SetQuality(Application.isMobilePlatform?0:1);ResetTown();
 }
 void SetupCar(){
  rb=car.gameObject.AddComponent<Rigidbody>();rb.mass=1490;rb.interpolation=RigidbodyInterpolation.Interpolate;
  rb.collisionDetectionMode=CollisionDetectionMode.ContinuousDynamic;rb.constraints=RigidbodyConstraints.FreezeRotationX|RigidbodyConstraints.FreezeRotationZ;
  var box=car.gameObject.AddComponent<BoxCollider>();box.center=Vector3.up*.62f;box.size=new Vector3(1.88f,.79f,4.68f);
  rb.centerOfMass=new Vector3(0,.35f,0);
  for(int i=0;i<4;i++){
   var anchor=new GameObject("Suspension"+i).transform;anchor.SetParent(car,false);anchor.localPosition=P("Axle"+i).localPosition+Vector3.up*.19f;
   var w=wheels[i]=anchor.gameObject.AddComponent<WheelCollider>();w.radius=.348f;w.mass=24;w.suspensionDistance=.24f;
   var sp=w.suspensionSpring;sp.spring=44000;sp.damper=5200;sp.targetPosition=.38f;w.suspensionSpring=sp;
   w.ConfigureVehicleSubsteps(5,6,3);
   if(i<2){
    var l=lamps[i]=new GameObject("Low beam").AddComponent<Light>();l.transform.SetParent(car,false);
    l.transform.localPosition=new Vector3(i==0?-.62f:.62f,.69f,2.45f);l.transform.localRotation=Quaternion.Euler(6,0,0);
    l.type=LightType.Spot;l.range=38;l.intensity=6;l.spotAngle=53;l.color=new Color(1,.96f,.86f);l.enabled=false;
   }
  }
 }
 void ResetTown(){
  paused=map=driving=false;Time.timeScale=1;stick=move=Vector2.zero;delay=phase=vertical=steer=0;cameraMode=0;pitch=7;
  rb.linearVelocity=rb.angularVelocity=Vector3.zero;rb.position=new Vector3(218.4f,.06f,-335.1f);rb.rotation=Turn(-103.247f);
  car.SetPositionAndRotation(rb.position,rb.rotation);actor.enabled=false;player.gameObject.SetActive(true);
  player.SetPositionAndRotation(new Vector3(216.66f,.025f,-337.83f),Turn(yaw=-17.82f));actor.enabled=true;Physics.SyncTransforms();
 }
 void SetQuality(int level){
  quality=level;QualitySettings.antiAliasing=level==0?0:level==1?2:4;
  QualitySettings.shadows=level==0?ShadowQuality.Disable:ShadowQuality.All;
  QualitySettings.shadowDistance=level==1?55:95;sun.shadows=level==0?LightShadows.None:LightShadows.Soft;
  view.farClipPlane=level==0?145:level==1?245:395;RenderSettings.fogEndDistance=view.farClipPlane-6;RenderSettings.fogStartDistance=view.farClipPlane*.4f;
 }
 void Use(){
  if(paused||map)return;
  if(!driving){
   if(Vector3.Distance(car.position,player.position)>3.6f||player.position.y>.25f)return;
   player.gameObject.SetActive(false);driving=true;yaw=car.eulerAngles.y;pitch=13;delay=0;
  }else{
   if(rb.linearVelocity.magnitude>1)return;
   foreach(float side in new[]{-1.66f,1.66f,-2.4f,2.4f}){
    Vector3 p=car.position+car.right*side;p.y=.03f;
    if(Physics.CheckCapsule(p+Vector3.up*.31f,p+Vector3.up*1.52f,.3f,environment))continue;
    player.SetPositionAndRotation(p,Turn(car.eulerAngles.y));player.gameObject.SetActive(true);vertical=0;driving=false;break;
   }
  }
 }
 void ToggleLights(){
  headlights=!headlights;foreach(var l in lamps)l.enabled=headlights;
  world.Materials["Light"].SetFloat("_Glow",headlights?1.8f:0);
 }
 void FixedUpdate(){
  float speed=Speed;
  steer=Mathf.MoveTowards(steer,(driving?move.x:0)*32/(1+Mathf.Abs(speed)*.045f),Time.fixedDeltaTime*120);
  bool brake=!driving||handbrake||speed*move.y<-.35f;
  for(int i=0;i<4;i++){
   var w=wheels[i];bool front=i%2==0;w.steerAngle=front?steer:0;
   w.motorTorque=brake||front||speed>30||speed< -8?0:move.y*1230;
   w.brakeTorque=brake?(handbrake&&!front?5200:1850):Mathf.Abs(move.y)<.08f?145:0;
  }
  world.Materials["Tail"].SetFloat("_Glow",brake&&driving?2:.05f);
 }
 void Walk(){
  float dt=Time.deltaTime;var dir=Turn(yaw)*new Vector3(move.x,0,move.y);
  if(actor.isGrounded)vertical=jump?5.1f:-1.6f;
  vertical-=12*dt;actor.Move((dir*(run?5.6f:2.15f)+Vector3.up*vertical)*dt);
  if(dir.sqrMagnitude>.01f)player.rotation=Quaternion.Slerp(player.rotation,Quaternion.LookRotation(dir),1-Mathf.Exp(-14*dt));
  float w=dir.magnitude;phase+=dt*(run?12:8)*w;
  P("Torso").localPosition=Vector3.up*(.91f+.028f*w*Mathf.Abs(Mathf.Sin(phase)));
  P("Torso").localRotation=Quaternion.Euler(run?7*w:0,0,0);
  for(int i=0;i<2;i++){
   float t=phase+i*Mathf.PI,s=Mathf.Sin(t)*w,b=Mathf.Max(0,Mathf.Cos(t))*w;
   P("Leg"+i).localRotation=Quaternion.Euler(actor.isGrounded?-s*(run?48:30)-10*b:i==0?-36:15,0,0);
   P("LegB"+i).localRotation=Quaternion.Euler(actor.isGrounded?b*(run?65:34):42,0,0);
   P("Arm"+i).localRotation=Quaternion.Euler(s*38,0,i==0?-6:6);
   P("ArmB"+i).localRotation=Quaternion.Euler(-11-w*(run?55:14),0,0);
  }
 }
 void Update(){
  #if UNITY_EDITOR || DEVELOPMENT_BUILD
  if(checking)return;
  #endif
  fps=Mathf.Lerp(fps,1/Mathf.Max(.001f,Time.unscaledDeltaTime),.08f);
  if(Hit(KeyCode.Escape)){if(map)OpenMap();else Pause();}
  if(!paused&&Hit(KeyCode.M))OpenMap();
  if(paused||map)return;
  if(Hit(KeyCode.F))Use();if(Hit(KeyCode.L))ToggleLights();if(Hit(KeyCode.C))cameraMode=(cameraMode+1)%3;
  run=Held(KeyCode.LeftShift)||Held(KeyCode.RightShift);handbrake=Held(KeyCode.Space);jump=Hit(KeyCode.Space);
  Inputs();
  move=Vector2.ClampMagnitude(stick+new Vector2((Held(KeyCode.D)?1:0)-(Held(KeyCode.A)?1:0),(Held(KeyCode.W)?1:0)-(Held(KeyCode.S)?1:0)),1);
  if(!driving)Walk();
  delay-=Time.deltaTime;
  if(driving&&delay<0)yaw=Mathf.LerpAngle(yaw,car.eulerAngles.y,1-Mathf.Exp(-5*Time.deltaTime));
 }
 void LateUpdate(){
  UpdateContact();
  for(int i=0;i<4;i++){wheels[i].GetWorldPose(out var pos,out var rot);P("Axle"+i).SetPositionAndRotation(pos,rot);}
  var focus=(driving?car:player).position+Vector3.up*(driving?1.14f:1.26f);
  var rotCam=Quaternion.Euler(pitch,yaw,0);var back=rotCam*Vector3.back;
  float d=driving?(cameraMode==0?7.25f:cameraMode==1?10:4.6f):(cameraMode==0?6.65f:cameraMode==1?9:3.1f);
  if(Physics.SphereCast(focus,.16f,back,out var h,d,environment))d=Mathf.Max(.25f,h.distance-.16f);
  view.transform.SetPositionAndRotation(focus+back*d,rotCam);
  if(Time.unscaledTime>=clock){
   clock=Time.unscaledTime+.4f;float distance=view.farClipPlane+21;
   foreach(var r in world.Blocks)r.enabled=r.bounds.SqrDistance(focus)<distance*distance;
  }
 }
 void OnApplicationFocus(bool active){if(!active&&view&&!paused&&!map)Pause();}
 void OnDestroy(){Time.timeScale=1;}
}
