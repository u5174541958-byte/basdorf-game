using System.Collections;
using UnityEngine;

/// <summary>Walking, driving, camera and graphics levels. The city itself is part of the scene (BasdorfMap, built by the BASDORF menu).</summary>
public sealed partial class Basdorf : MonoBehaviour {
 BasdorfMap world;string problem="";
 Transform player,car;CharacterController actor;Rigidbody rb;Camera view;Light sun;
 readonly WheelCollider[] wheels=new WheelCollider[4];     // front left, rear left, front right, rear right
 Vector2 move,stick;Vector3 focus;
 bool ready,driving,paused,map,headlights,handbrake,run,jump,braking;
 float yaw,pitch,phase,vertical,delay,steer,fps,pace,air,distance=5;
 int cameraMode,quality=1;
 static readonly float[] CarView={7.25f,10,4.6f},FootView={4.2f,6.65f,2.6f};
 /// <summary>0 low, 1 medium, 2 high, 3 ultra.</summary>
 public static int Quality{get;private set;}=1;
 const int environment=1<<BasdorfMap.Layer;
 const float WheelRadius=.325f;
 float Speed=>Vector3.Dot(rb.linearVelocity,car.forward);
 static Quaternion Turn(float y)=>Quaternion.Euler(0,y,0);
 static bool Held(KeyCode k)=>Input.GetKey(k);
 static bool Hit(KeyCode k)=>Input.GetKeyDown(k);

 [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)]
 static void Boot(){
  if(FindFirstObjectByType<Basdorf>()==null)new GameObject("BASDORF").AddComponent<Basdorf>();
 }

 IEnumerator Start(){
  // Browsers pace frames themselves; a fixed rate there causes stutter.
  Application.targetFrameRate=Application.platform==RuntimePlatform.WebGLPlayer?-1:60;
  foreach(var c in FindObjectsByType<Camera>(FindObjectsSortMode.None))c.gameObject.SetActive(false);
  view=new GameObject("Follow Camera",typeof(AudioListener)).AddComponent<Camera>();view.tag="MainCamera";
  view.nearClipPlane=.12f;view.fieldOfView=60;view.allowHDR=false;view.allowMSAA=true;
  view.backgroundColor=new Color(.06f,.10f,.13f);view.clearFlags=CameraClearFlags.SolidColor;view.cullingMask=0;
  SetupUI();yield return null;
  world=FindFirstObjectByType<BasdorfMap>();
  if(!world){problem="Карта ещё не построена.\nВ Unity: меню BASDORF → Построить карту, затем снова Play.";yield break;}
  atlas=world.picture;view.clearFlags=CameraClearFlags.Skybox;view.cullingMask=~0;
  sun=world.sun;RenderSettings.sun=sun;                     // light colours, haze and exposure: BasdorfSurface.cginc
  player=world.player;car=world.car;actor=player.gameObject.AddComponent<CharacterController>();
  actor.height=1.78f;actor.radius=.28f;actor.center=Vector3.up*.91f;actor.stepOffset=.36f;actor.slopeLimit=50;actor.skinWidth=.03f;actor.minMoveDistance=0;
  SetupCar();SetQuality(Application.isMobilePlatform||Touch?1:2);ResetTown();ready=true;
  #if UNITY_EDITOR || DEVELOPMENT_BUILD
  if(System.Array.IndexOf(System.Environment.GetCommandLineArgs(),"-check")>=0)RunCheck();
  #endif
 }

 void SetupCar(){
  rb=car.gameObject.AddComponent<Rigidbody>();rb.mass=1490;rb.angularDamping=.6f;rb.interpolation=RigidbodyInterpolation.Interpolate;
  rb.collisionDetectionMode=CollisionDetectionMode.ContinuousDynamic;
  var box=car.gameObject.AddComponent<BoxCollider>();box.center=Vector3.up*.82f;box.size=new Vector3(1.83f,1.00f,4.68f);
  rb.centerOfMass=new Vector3(0,.32f,-.02f);
  for(int i=0;i<4;i++){
   var anchor=new GameObject("Suspension "+i).transform;anchor.SetParent(car,false);anchor.localPosition=world.axles[i].localPosition+Vector3.up*.10f;
   var w=wheels[i]=anchor.gameObject.AddComponent<WheelCollider>();w.radius=WheelRadius;w.mass=24;w.suspensionDistance=.20f;w.forceAppPointDistance=.1f;
   var s=w.suspensionSpring;s.spring=44000;s.damper=5200;s.targetPosition=.5f;w.suspensionSpring=s;
   w.ConfigureVehicleSubsteps(5,6,3);
  }
 }

 void ResetTown(){
  paused=map=driving=false;Time.timeScale=1;stick=move=Vector2.zero;delay=phase=vertical=steer=pace=air=0;cameraMode=0;pitch=9;
  Vector3 c=world.carStart,p=world.playerStart;
  rb.linearVelocity=rb.angularVelocity=Vector3.zero;rb.position=new Vector3(c.x,world.Terrain(c.x,c.z)+.06f,c.z);rb.rotation=Turn(c.y);
  car.SetPositionAndRotation(rb.position,rb.rotation);actor.enabled=false;player.gameObject.SetActive(true);
  player.SetPositionAndRotation(new Vector3(p.x,world.Terrain(p.x,p.z)+.03f,p.z),Turn(yaw=p.y));actor.enabled=true;Physics.SyncTransforms();
  focus=player.position+Vector3.up*1.46f;Pose(0,true,.02f);
 }

 void SetQuality(int level){
  // Whole objects change their level of detail, never single parts (LOD groups made by CityBuilder).
  quality=Quality=level;QualitySettings.antiAliasing=new[]{0,2,4,8}[level];
  QualitySettings.lodBias=new[]{.7f,1f,1.5f,2.4f}[level];
  QualitySettings.shadows=level==0?ShadowQuality.Disable:ShadowQuality.All;
  QualitySettings.shadowDistance=new[]{0,70,130,240}[level];QualitySettings.shadowCascades=level>=2?4:2;
  QualitySettings.shadowProjection=ShadowProjection.StableFit;QualitySettings.shadowResolution=level>=2?ShadowResolution.VeryHigh:ShadowResolution.High;
  QualitySettings.anisotropicFiltering=level==0?AnisotropicFiltering.Disable:level==3?AnisotropicFiltering.ForceEnable:AnisotropicFiltering.Enable;
  QualitySettings.globalTextureMipmapLimit=level==0?1:0;
  QualitySettings.streamingMipmapsActive=SystemInfo.supportsMipStreaming;QualitySettings.streamingMipmapsMemoryBudget=new[]{160,256,512,1024}[level];
  sun.shadows=level==0?LightShadows.None:LightShadows.Soft;
  view.farClipPlane=new[]{450f,800f,1300f,1600f}[level];Shader.SetGlobalFloat("_BfPlain",level==0?1:0);
 }

 void Use(){
  if(paused||map)return;
  if(!driving){
   if(Vector3.Distance(car.position,player.position)>3.6f)return;
   player.gameObject.SetActive(false);driving=true;yaw=car.eulerAngles.y;pitch=11;delay=0;return;
  }
  if(rb.linearVelocity.magnitude>1)return;
  foreach(var side in new[]{new Vector2(-1.45f,.1f),new Vector2(1.45f,.1f),new Vector2(-1.5f,-1.6f),new Vector2(1.5f,-1.6f),new Vector2(0,-3.1f),new Vector2(0,3.1f)}){
   Vector3 p=car.position+car.right*side.x+car.forward*side.y;p.y=BasdorfMap.Height(p.x,p.z,car.position.y+1.4f,out _)+.03f;
   if(Mathf.Abs(p.y-car.position.y)>.8f||Physics.CheckCapsule(p+Vector3.up*.70f,p+Vector3.up*1.50f,.28f,environment))continue;
   player.SetPositionAndRotation(p,Turn(car.eulerAngles.y));player.gameObject.SetActive(true);vertical=pace=0;driving=false;break;
  }
 }
 void ToggleLights(){headlights=!headlights;}

 void FixedUpdate(){
  if(!ready)return;
  float speed=Speed;
  steer=Mathf.MoveTowards(steer,(driving?move.x:0)*32/(1+Mathf.Abs(speed)*.045f),Time.fixedDeltaTime*75);
  bool brake=!driving||handbrake||speed*move.y<-.35f;
  for(int i=0;i<4;i++){
   var w=wheels[i];bool front=i%2==0;w.steerAngle=front?steer:0;
   w.motorTorque=brake||front||speed>30||speed< -8?0:move.y*1230;
   w.brakeTorque=brake?(handbrake&&!front?5200:1850):Mathf.Abs(move.y)<.08f?145:0;
  }
  // anti-roll bars: press the lighter wheel of an axle down
  for(int i=0;i<2;i++){
   float l=Travel(wheels[i]),r=Travel(wheels[i+2]),f=(l-r)*9000;
   if(l<1)rb.AddForceAtPosition(car.up*-f,wheels[i].transform.position);if(r<1)rb.AddForceAtPosition(car.up*f,wheels[i+2].transform.position);
  }
  braking=brake&&driving;
 }
 // 0 pressed in, 1 hanging
 float Travel(WheelCollider w)=>w.GetGroundHit(out var h)?Mathf.Clamp01((-w.transform.InverseTransformPoint(h.point).y-w.radius)/w.suspensionDistance):1;

 void Walk(){
  float dt=Time.deltaTime;if(dt<=0)return;
  var dir=Turn(yaw)*new Vector3(move.x,0,move.y);
  if(actor.isGrounded)vertical=jump?5.1f:-1.6f;
  vertical-=12*dt;var before=player.position;actor.Move((dir*(run?5.6f:2.15f)+Vector3.up*vertical)*dt);
  if(dir.sqrMagnitude>.01f)player.rotation=Quaternion.Slerp(player.rotation,Quaternion.LookRotation(dir),1-Mathf.Exp(-12*dt));
  var way=player.position-before;way.y=0;Pose(way.magnitude,actor.isGrounded,dt);
 }
 /// <summary>Walk and run cycle: the lower foot always stands on the ground, the stride follows the distance covered.</summary>
 void Pose(float way,bool grounded,float dt){
  pace=Mathf.Lerp(pace,way/dt,1-Mathf.Exp(-12*dt));air=grounded?0:air+dt;bool flying=air>.06f;
  float r=Mathf.Clamp01((pace-2.3f)/2.6f),w=Mathf.Clamp01(pace/1.2f),a=Mathf.Lerp(.43f,.80f,r)*w,low=0;
  if(grounded)phase=(phase+way/Mathf.Lerp(1.36f,2.65f,Mathf.Clamp01((pace-2.2f)/3))*2*Mathf.PI)%(2*Mathf.PI);
  for(int i=0;i<2;i++){
   float f=phase+(i==0?0:Mathf.PI),h=a*Mathf.Sin(f)+r*.10f*w,k=.06f+w*Mathf.Lerp(.95f,1.65f,r)*Mathf.Pow(Mathf.Max(0,Mathf.Cos(f-.25f)),1.6f)+r*.22f*w;
   if(flying){h=i==0?.55f:.12f;k=i==0?1.05f:.75f;}
   world.legs[i].localRotation=Turn3(-h,0,0);world.shins[i].localRotation=Turn3(k,0,0);
   low=Mathf.Min(low,-.025f-.42f*Mathf.Cos(h)-.47f*Mathf.Cos(h-k));
   float swing=-Mathf.Sin(f)*Mathf.Lerp(.42f,.75f,r)*w+(flying?.35f:0),bend=Mathf.Lerp(.18f+.12f*w,1.45f,r*w)+Mathf.Max(0,swing)*.35f;
   world.arms[i].localRotation=Turn3(0,0,(i==0?-1:1)*(.10f+.02f*Mathf.Sin(Time.time*1.7f)))*Turn3(-swing,0,0);world.forearms[i].localRotation=Turn3(-bend,0,0);
  }
  world.hips.localPosition=Vector3.up*(.002f-low);
  world.chest.localRotation=Turn3(r*.20f*w+(flying?.08f:0),0,0)*Turn3(0,Mathf.Sin(phase)*.10f*w,0);
 }
 static Quaternion Turn3(float x,float y,float z)=>Quaternion.Euler(x*Mathf.Rad2Deg,y*Mathf.Rad2Deg,z*Mathf.Rad2Deg);

 void Update(){
  if(!ready)return;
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
  move=Vector2.ClampMagnitude(stick+new Vector2((Held(KeyCode.D)||Held(KeyCode.RightArrow)?1:0)-(Held(KeyCode.A)||Held(KeyCode.LeftArrow)?1:0),(Held(KeyCode.W)||Held(KeyCode.UpArrow)?1:0)-(Held(KeyCode.S)||Held(KeyCode.DownArrow)?1:0)),1);
  if(!driving)Walk();
  delay-=Time.deltaTime;
  if(driving&&delay<0&&Mathf.Abs(Speed)>1.2f)yaw=Mathf.LerpAngle(yaw,car.eulerAngles.y,1-Mathf.Exp(-2.6f*Time.deltaTime));
 }

 static readonly int LampAt=Shader.PropertyToID("_BfLamp"),LampTo=Shader.PropertyToID("_BfLampDir");
 static Vector4 WithW(Vector3 v,float w)=>new Vector4(v.x,v.y,v.z,w);
 void LateUpdate(){
  if(!ready)return;
  float dt=Time.deltaTime,sum=0;
  for(int i=0;i<4;i++){wheels[i].GetWorldPose(out var pos,out var rot);world.axles[i].SetPositionAndRotation(pos,rot);sum+=world.axles[i].localPosition.y;}
  // the body sits on the wheels whatever the springs do
  world.carBody.localPosition=Vector3.Lerp(world.carBody.localPosition,Vector3.up*Mathf.Clamp(sum/4-WheelRadius,-.15f,.15f),1-Mathf.Exp(-14*dt));
  Shader.SetGlobalVector(LampAt,WithW(car.TransformPoint(new Vector3(0,.68f,2.2f)),headlights?1:0));
  Shader.SetGlobalVector(LampTo,WithW(car.TransformDirection(new Vector3(0,-.10f,.995f)),braking?1:headlights?.4f:0));
  var target=(driving?car:player).position+Vector3.up*(driving?1.14f:1.46f);
  if((target-focus).sqrMagnitude>36)focus=target;
  float level=1-Mathf.Exp(-dt*(driving?26:20));focus=new Vector3(Mathf.Lerp(focus.x,target.x,level),Mathf.Lerp(focus.y,target.y,1-Mathf.Exp(-dt*11)),Mathf.Lerp(focus.z,target.z,level));
  var turn=Quaternion.Euler(pitch,yaw,0);var back=turn*Vector3.back;float free=(driving?CarView:FootView)[cameraMode];
  if(Physics.SphereCast(focus,.18f,back,out var hit,free,environment,QueryTriggerInteraction.Ignore))free=Mathf.Max(.6f,hit.distance-.05f);
  distance=Mathf.Lerp(distance,free,1-Mathf.Exp(-dt*(free<distance?22:3.2f)));
  var eye=focus+back*distance;eye.y=Mathf.Max(eye.y,world.Terrain(eye.x,eye.z)+.26f);
  view.transform.SetPositionAndRotation(eye,turn);view.fieldOfView=driving?62+Mathf.Clamp(Mathf.Abs(Speed)*.35f,0,9):60;
 }
 void OnApplicationFocus(bool active){if(!active&&ready&&!paused&&!map&&!Application.isEditor)Pause();}
 void OnDestroy(){Time.timeScale=1;}
}
