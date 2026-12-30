using System.Collections;
using UnityEngine;

/// <summary>Walking, driving, camera and graphics levels. The city is built by the BASDORF menu: BasdorfMap in the main scene, its parts in scenes of their own (PartStreamer).</summary>
public sealed partial class Basdorf : MonoBehaviour {
 BasdorfMap world;string problem="";
 Transform player,car;CharacterController actor;Rigidbody rb;Camera view;Light sun;
 readonly WheelCollider[] wheels=new WheelCollider[4];     // front left, rear left, front right, rear right
 Vector2 move,stick;Vector3 focus;
 bool ready,checking=false,driving,paused,map,headlights,handbrake,run,jump,braking;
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
  if(!world||!world.streamer||world.limits==null||world.limits.Length==0||!world.player||!world.car||!world.carBody||!world.sun||!world.hips||!world.chest||!CompleteRig(world.axles,4)||!CompleteRig(world.legs,2)||!CompleteRig(world.shins,2)||!CompleteRig(world.arms,2)||!CompleteRig(world.forearms,2)){FailStart("Карта ещё не построена или повреждена.\nВ Unity: меню BASDORF → Построить карту, затем снова Play.");yield break;}
  view.clearFlags=CameraClearFlags.Skybox;view.cullingMask=~0;
  sun=world.sun;RenderSettings.sun=sun;                     // light colours, haze and exposure: BasdorfSurface.cginc
  player=world.player;car=world.car;actor=player.gameObject.AddComponent<CharacterController>();
  actor.height=1.78f;actor.radius=.28f;actor.center=Vector3.up*.91f;actor.stepOffset=.36f;actor.slopeLimit=50;actor.skinWidth=.03f;actor.minMoveDistance=0;
  SetupCar();SetQuality(Application.isMobilePlatform||Touch?1:2);ResetTown();Recall();
  float deadline=Time.unscaledTime+90;
  while(!Waiting(true)){                                    // the parts around the start
   if(Time.unscaledTime>=deadline){FailStart(problem.Length==0?"Не удалось загрузить стартовый участок карты. BASDORF → Построить карту.":problem);yield break;}
   yield return null;
  }
  Settle();ready=true;
  #if UNITY_EDITOR || DEVELOPMENT_BUILD
  if(System.Array.IndexOf(System.Environment.GetCommandLineArgs(),"-check")>=0)RunCheck();
  #endif
 }

 static bool CompleteRig(Transform[] joints,int count){if(joints==null||joints.Length!=count)return false;foreach(var t in joints)if(!t)return false;return true;}
 void FailStart(string message){
  problem=message;Debug.LogError(message);
  #if UNITY_EDITOR || DEVELOPMENT_BUILD
  if(!Application.isEditor&&System.Array.IndexOf(System.Environment.GetCommandLineArgs(),"-check")>=0)Application.Quit(1);
  #endif
 }
 /// <summary>Loads the parts around the player; true only when the required geometry is ready.</summary>
 bool Waiting(bool urgent){
  Vector3 p=(driving?car:player).position;world.streamer.Tick(p.x,p.z,urgent);
  problem=world.streamer.problem;
  return world.streamer.Ready(p.x,p.z,driving?26:12);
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
  paused=map=driving=handbrake=run=jump=braking=false;Time.timeScale=1;stick=move=Vector2.zero;delay=phase=vertical=steer=pace=air=0;cameraMode=0;pitch=9;
  Vector3 c=world.carStart,p=world.playerStart;
  Freeze(true);kept=keptTurn=Vector3.zero;rb.position=new Vector3(c.x,world.Terrain(c.x,c.z)+.06f,c.z);rb.rotation=Turn(c.y);
  car.SetPositionAndRotation(rb.position,rb.rotation);actor.enabled=false;player.gameObject.SetActive(true);
  player.SetPositionAndRotation(new Vector3(p.x,world.Terrain(p.x,p.z)+.03f,p.z),Turn(yaw=p.y));actor.enabled=true;Physics.SyncTransforms();
  focus=player.position+Vector3.up*1.46f;Pose(0,true,.02f);way.Clear();rim=saved=0;
 }

 // ---- ground under the car, border of the map, last place, rescue
 bool frozen;Vector3 kept,keptTurn;float hold,rim,saved,wayTime,tryTime,helped;Vector3 tryFrom;readonly System.Collections.Generic.List<Vector3> way=new System.Collections.Generic.List<Vector3>();
 /// <summary>Without ground below it the car would fall: it stands still until its part of the map is loaded and then goes on as before.</summary>
 void Freeze(bool on){
  if(on==frozen)return;frozen=on;
  if(on){kept=rb.linearVelocity;keptTurn=rb.angularVelocity;rb.linearVelocity=rb.angularVelocity=Vector3.zero;rb.collisionDetectionMode=CollisionDetectionMode.ContinuousSpeculative;rb.isKinematic=true;}
  else{rb.isKinematic=false;rb.collisionDetectionMode=CollisionDetectionMode.ContinuousDynamic;rb.linearVelocity=kept;rb.angularVelocity=keptTurn;}
 }
 bool Bedded=>world.streamer.Ready(rb.position.x,rb.position.z,driving?26:5);
 /// <summary>After loading: car and player stand on the ground, nobody inside a wall.</summary>
 void Settle(){
  kept=keptTurn=Vector3.zero;Physics.SyncTransforms();Vector3 p=player.position;p.y=BasdorfMap.Height(p.x,p.z,p.y+1.2f,out _)+.03f;
  if(Physics.CheckCapsule(p+Vector3.up*.7f,p+Vector3.up*1.5f,.26f,environment)){ResetTown();return;}
  actor.enabled=false;player.position=p;actor.enabled=true;focus=p+Vector3.up*1.46f;
 }
 void Remember(){
  if(checking)return;Vector3 p=driving?car.position:player.position,c=rb.position;PlayerPrefs.SetString("place",string.Join(";",System.Array.ConvertAll(new[]{p.x,p.y,p.z,yaw,c.x,c.y,c.z,car.eulerAngles.y},v=>v.ToString("R",System.Globalization.CultureInfo.InvariantCulture))));PlayerPrefs.Save();
 }
 void Recall(){
  var q=PlayerPrefs.GetString("place","").Split(';');if(q.Length!=8)return;var v=new float[8];
  for(int i=0;i<8;i++)if(!float.TryParse(q[i],System.Globalization.NumberStyles.Float,System.Globalization.CultureInfo.InvariantCulture,out v[i])||float.IsNaN(v[i])||float.IsInfinity(v[i]))return;
  if(!world.Inside(v[0],v[2],0)||!world.Inside(v[4],v[6],-2)||Mathf.Abs(v[1]-world.Terrain(v[0],v[2]))>12)return;
  if(Mathf.Abs(v[5]-world.Terrain(v[4],v[6]))<1.5f){rb.position=new Vector3(v[4],v[5]+.05f,v[6]);rb.rotation=Turn(v[7]);car.SetPositionAndRotation(rb.position,rb.rotation);}
  actor.enabled=false;player.SetPositionAndRotation(new Vector3(v[0],v[1],v[2]),Turn(yaw=v[3]));actor.enabled=true;Physics.SyncTransforms();focus=player.position+Vector3.up*1.46f;
 }
 /// <summary>Slides along the border of the built map.</summary>
 Vector3 KeepIn(Vector3 p,Vector3 from,float margin){
  if(world.Inside(p.x,p.z,margin))return p;rim=1.6f;
  if(world.Inside(p.x,from.z,margin))p.z=from.z;else if(world.Inside(from.x,p.z,margin))p.x=from.x;else{p.x=from.x;p.z=from.z;}
  if(world.Inside(p.x,p.z,margin))return p;
  Vector3 best=p;float near=float.MaxValue;foreach(var r in world.limits){if(r.xMin-margin>r.xMax+margin||r.yMin-margin>r.yMax+margin)continue;var q=new Vector3(Mathf.Clamp(p.x,r.xMin-margin,r.xMax+margin),p.y,Mathf.Clamp(p.z,r.yMin-margin,r.yMax+margin));float d=(q-p).sqrMagnitude;if(d<near){near=d;best=q;}}
  return best;
 }
 /// <summary>No way out of a slot of 4.5 m around a place: flood fill in steps of 0.35 m with the free width of a person.</summary>
 bool Closed(Vector3 at){
  const float s=.35f;const int n=13,w=2*n+1;var seen=new bool[w*w];var list=new System.Collections.Generic.List<int>{n*w+n};seen[n*w+n]=true;
  for(int h=0;h<list.Count;h++){
   int i=list[h]/w,j=list[h]%w;if(i==0||j==0||i==w-1||j==w-1)return false;
   foreach(var d in new[]{new Vector2Int(1,0),new Vector2Int(-1,0),new Vector2Int(0,1),new Vector2Int(0,-1)}){
    int k=(i+d.x)*w+j+d.y;if(seen[k])continue;seen[k]=true;float x=at.x+(i+d.x-n)*s,z=at.z+(j+d.y-n)*s,y=BasdorfMap.Height(x,z,at.y+.4f,out _);
    if(!Physics.CheckCapsule(new Vector3(x,y+.66f,z),new Vector3(x,y+1.5f,z),.26f,environment,QueryTriggerInteraction.Ignore))list.Add(k);
   }
  }
  return true;
 }
 /// <summary>Whoever walks for four seconds without getting on and has no way out goes back to the last open place of his way.</summary>
 void Rescue(float dt,bool want){
  var p=player.position;wayTime+=dt;if(wayTime>1){wayTime=0;if(actor.isGrounded){way.Add(p);if(way.Count>40)way.RemoveAt(0);}}
  if(!want){tryTime=0;return;}if(tryTime<=0)tryFrom=p;tryTime+=dt;if(tryTime<4)return;tryTime=0;
  if(new Vector2(p.x-tryFrom.x,p.z-tryFrom.z).magnitude>3||!Closed(p))return;
  for(int i=way.Count-1;i>=0;i--){
   var a=way[i];way.RemoveAt(i);if(new Vector2(a.x-p.x,a.z-p.z).magnitude<=2||!world.Inside(a.x,a.z,0)||!world.streamer.Ready(a.x,a.z,5)||Closed(a))continue;
   actor.enabled=false;player.position=a;actor.enabled=true;Physics.SyncTransforms();vertical=0;helped=2.5f;return;
  }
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
   Vector3 p=car.position+car.right*side.x+car.forward*side.y;
   if(!world.Inside(p.x,p.z,0)||!world.streamer.Ready(p.x,p.z,12)||!Physics.Raycast(new Vector3(p.x,car.position.y+1.4f,p.z),Vector3.down,out var hit,3,environment,QueryTriggerInteraction.Ignore))continue;
   p.y=hit.point.y+.03f;
   if(Mathf.Abs(p.y-car.position.y)>.8f||Physics.CheckCapsule(p+Vector3.up*.70f,p+Vector3.up*1.50f,.28f,environment))continue;
   player.SetPositionAndRotation(p,Turn(car.eulerAngles.y));player.gameObject.SetActive(true);vertical=pace=0;driving=false;break;
  }
 }
 void ToggleLights(){headlights=!headlights;}

 void FixedUpdate(){
  if(!ready)return;
  Freeze(!Bedded);if(frozen)return;
  if(!world.Inside(rb.position.x,rb.position.z,-2)){
   var q=KeepIn(rb.position,rb.position,-2);var v=rb.linearVelocity;if((q.x-rb.position.x)*v.x<0)v.x=0;if((q.z-rb.position.z)*v.z<0)v.z=0;rb.position=q;rb.linearVelocity=v*.9f;if(!driving)rim=0;
  }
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
  var inside=KeepIn(player.position,before,0);if(inside!=player.position){actor.enabled=false;player.position=inside;actor.enabled=true;}
  Rescue(dt,move.sqrMagnitude>.01f);
  if(dir.sqrMagnitude>.01f)player.rotation=Quaternion.Slerp(player.rotation,Quaternion.LookRotation(dir),1-Mathf.Exp(-12*dt));
  var step=player.position-before;step.y=0;Pose(step.magnitude,actor.isGrounded,dt);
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
  bool stands=Waiting(hold>0);hold=stands?0:hold+Time.unscaledDeltaTime;rim=Mathf.Max(0,rim-Time.deltaTime);helped=Mathf.Max(0,helped-Time.deltaTime);
  if(checking)return;
  if((saved+=Time.unscaledDeltaTime)>5){saved=0;if(stands)Remember();}
  fps=Mathf.Lerp(fps,1/Mathf.Max(.001f,Time.unscaledDeltaTime),.08f);
  if(Hit(KeyCode.Escape)){if(map)OpenMap();else Pause();}
  if(!paused&&Hit(KeyCode.M))OpenMap();
  if(paused||map)return;
  if(Hit(KeyCode.F))Use();if(Hit(KeyCode.L))ToggleLights();if(Hit(KeyCode.C))cameraMode=(cameraMode+1)%3;
  run=Held(KeyCode.LeftShift)||Held(KeyCode.RightShift);handbrake=Held(KeyCode.Space);jump=Hit(KeyCode.Space);
  Inputs();
  move=Vector2.ClampMagnitude(stick+new Vector2((Held(KeyCode.D)||Held(KeyCode.RightArrow)?1:0)-(Held(KeyCode.A)||Held(KeyCode.LeftArrow)?1:0),(Held(KeyCode.W)||Held(KeyCode.UpArrow)?1:0)-(Held(KeyCode.S)||Held(KeyCode.DownArrow)?1:0)),1);
  if(!driving&&stands)Walk();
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
 void OnApplicationFocus(bool active){if(!active&&ready)Remember();if(!active&&ready&&!paused&&!map&&!Application.isEditor)Pause();}
 void OnDestroy(){Time.timeScale=1;}
}
