using System;
using System.Collections;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Linq;
using UnityEngine;
using UnityEngine.Rendering;

/// <summary>BASDORF, Unity edition. Starts by itself in any scene, loads the map packs, runs the game and draws it.</summary>
[DefaultExecutionOrder(-50)]
public sealed class App : MonoBehaviour {
 public enum State {Loading,Failed,Menu,Play,Map}
 public static App I;public State state=State.Loading;public string message="Загружаем карту",note="";public float progress;public bool veil,started,flying,fpsOn,vsync=true;public int quality=2,hour;public float sharp=1,volume=.8f,keysLeft,flySpeed=12;public Vector3 fly;
 public Game game;public World world;public View view;public Textures textures;public Models models;public Solid solid;public Signals signals;public Route route;public Maps maps;public Hud hud;public Controls controls;public Sound sound;public Life life;Ink ink;Camera cam;byte[] lanes;
 float time,hold,saved,tip,fps=60,frameTime,small;string tipText="";Game.Shot shot;bool ready,mapFromMenu;

 [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)] static void Start0(){if(I!=null)return;var o=new GameObject("BASDORF");DontDestroyOnLoad(o);I=o.AddComponent<App>();}
 void Awake(){
  I=this;CultureInfo.DefaultThreadCurrentCulture=CultureInfo.InvariantCulture;foreach(var c in FindObjectsByType<Camera>(FindObjectsSortMode.None))c.gameObject.SetActive(false);foreach(var l in FindObjectsByType<AudioListener>(FindObjectsSortMode.None))l.enabled=false;
  cam=gameObject.AddComponent<Camera>();cam.cullingMask=0;cam.clearFlags=CameraClearFlags.SolidColor;cam.backgroundColor=new Color(.04f,.08f,.075f);cam.allowMSAA=false;cam.allowHDR=false;cam.useOcclusionCulling=false;cam.nearClipPlane=.1f;cam.farClipPlane=10;
  gameObject.AddComponent<AudioListener>();sound=gameObject.AddComponent<Sound>();
  controls=new Controls();controls.Load();quality=PlayerPrefs.GetInt("bf.quality",SystemInfo.graphicsMemorySize>=5500?3:SystemInfo.graphicsMemorySize>=3500?2:1);quality=Mathf.Clamp(quality,0,3);hour=Mathf.Clamp(PlayerPrefs.GetInt("bf.hour",0),0,3);weather=Mathf.Clamp(PlayerPrefs.GetInt("bf.weather",0),0,3);flows=PlayerPrefs.GetInt("bf.flows",1)==1;clockTime=PlayerPrefs.GetFloat("bf.clock",Hour.All[hour].time);grey=weather==1?1:0;rain=weather==2?1:0;fogged=weather==3?1:0;sharp=PlayerPrefs.GetFloat("bf.sharp",1);volume=PlayerPrefs.GetFloat("bf.volume",.8f);vsync=PlayerPrefs.GetInt("bf.vsync",1)==1;fpsOn=PlayerPrefs.GetInt("bf.fps",0)==1;sound.volume=volume;Sync();
  var n=Resources.Load<Font>("Fonts/Inter-Medium");var b=Resources.Load<Font>("Fonts/Inter-Bold");if(!n)n=Resources.GetBuiltinResource<Font>("LegacyRuntime.ttf");if(!b)b=n;ink=new Ink(n,b);hud=new Hud(this,n,b);Run(Load());
 }
 void Sync(){QualitySettings.vSyncCount=vsync?1:0;Application.targetFrameRate=vsync?-1:240;}
 /// <summary>A coroutine whose errors end on the screen and in the log.</summary>
 IEnumerator Safe(IEnumerator e){
  var s=new Stack<IEnumerator>();s.Push(e);while(s.Count>0){var t=s.Peek();bool on;try{on=t.MoveNext();}catch(Exception x){Fail(x);yield break;}if(!on)s.Pop();else if(t.Current is IEnumerator n)s.Push(n);else yield return t.Current;}
 }
 public void Run(IEnumerator e)=>StartCoroutine(Safe(e));
 void Fail(Exception x){Debug.LogException(x);state=State.Failed;message=x.Message+"\n\n"+SystemInfo.graphicsDeviceName+", "+SystemInfo.graphicsDeviceType;controls.Lock(false);}
 static string Data=>Path.Combine(Application.streamingAssetsPath,"basdorf");
 IEnumerator Load(){
  if(!Directory.Exists(Data)||Directory.GetFiles(Data,"*.bpk").Length==0)throw new Exception("Нет карты: папка StreamingAssets/basdorf пуста.");
  if(!SystemInfo.supportsComputeShaders||!SystemInfo.supports2DArrayTextures)throw new Exception("Нужна видеокарта с DirectX 11.");
  yield return null;Pak.Open(Data);textures=new Textures();message="Готовим материалы";while(!textures.Load(14)){progress=.45f*textures.Progress;yield return null;}
  progress=.46f;message="Строим город";yield return null;models=new Models();yield return null;solid=new Solid();solid.LoadPads();solid.Shop=ShopPlan.Floor;world=new World(solid,models);while(!world.LoadFar(14)){progress=.48f+.27f*world.ready/Mathf.Max(1,world.FarCount);yield return null;}
  progress=.76f;yield return null;view=new View(textures,models,world,solid);view.SetQuality(Quality.All[quality]);view.SetHour(Hour.Any(clockTime,grey,rain,fogged));view.scale=sharp;life=view.life=new Life(solid);life.want=Traffic[quality];
  var st=Pak.RawFloats("start");var L=Pak.RawFloats("limits");var lim=new double[L.Length/4][];for(int i=0;i<lim.Length;i++)lim[i]=new double[]{L[i*4],L[i*4+1],L[i*4+2],L[i*4+3]};
  game=new Game(solid,lim,new double[]{st[0],st[1],st[2]},new double[]{st[3],st[4],st[5]});signals=new Signals(Pak.RawFloats("push"),Pak.RawFloats("radar"));route=new Route(Pak.Read("nav"));lanes=Pak.Read("lanes");maps=new Maps(textures,ink,game,route);
  var a=Place();double x=a!=null?a[0]>.5?a[5]:a[1]:st[0],z=a!=null?a[0]>.5?a[6]:a[3]:st[1];if(!game.Inside(x,z,1)){a=null;x=st[0];z=st[1];}yield return Near(x,z,.78f,1);game.Reset();started=a!=null&&game.Recall(a);ready=true;maps.Display(-1);state=State.Menu;progress=1;
 }
 /// <summary>Waits until the surroundings of a place are there.</summary>
 IEnumerator Near(double x,double z,float from,float to){var q=view.q;float t0=Time.realtimeSinceStartup;while(!world.Ready(x,z,130)||!world.FineReady(x,z,40)){world.Tick(x,z,q.near,q.yards,24);int n=0,k=0;foreach(var p in world.parts){if(Math.Abs(p.at.x-x)>210||Math.Abs(p.at.z-z)>210)continue;n++;if(p.state==2)k++;}progress=Mathf.Lerp(from,to,n==0?1:(float)k/n);if(Time.realtimeSinceStartup-t0>90)throw new Exception("Участок карты не загрузился. "+world.error);yield return null;}view.Refresh();}
 double[] Place(){try{var s=PlayerPrefs.GetString("bf.place","");if(s=="")return null;return s.Split(' ').Select(v=>double.Parse(v,CultureInfo.InvariantCulture)).ToArray();}catch(Exception){return null;}}
 /// <summary>A check of the game leaves the settings and the place of the player alone.</summary>
 void Save(Action f){if(test==null)f();}
 void Keep(){if(!ready||test!=null)return;saved=0;PlayerPrefs.SetFloat("bf.clock",clockTime);PlayerPrefs.SetString("bf.place",string.Join(" ",game.Note().Select(v=>v.ToString("R",CultureInfo.InvariantCulture))));PlayerPrefs.Save();}

 // ---- commands of the menu
 public void Resume(){if(!started){started=true;keysLeft=14;}state=State.Play;note="";controls.Lock(true);}
 public void Pause(){state=State.Menu;controls.Lock(false);Keep();}
 public void OpenMap(){mapFromMenu=state==State.Menu;state=State.Map;controls.Lock(false);}
 public void CloseMap(){if(mapFromMenu)state=State.Menu;else{state=State.Play;controls.Lock(true);}}
 static readonly int[] Traffic={10,16,22,28};
 public void SetQuality(int i){quality=i;if(life!=null)life.want=Traffic[i];Save(()=>PlayerPrefs.SetInt("bf.quality",i));view.SetQuality(Quality.All[i]);}
 public void SetHour(int i){hour=i;clockTime=Hour.All[i].time;Save(()=>{PlayerPrefs.SetInt("bf.hour",i);PlayerPrefs.SetFloat("bf.clock",clockTime);});view.SetHour(Hour.Any(clockTime,grey,rain,fogged));}
 // ---- weather and the time that goes on by itself: a whole day in 48 minutes
 public int weather;public bool flows=true;public float clockTime=15.7f;float grey,rain,fogged,skyWait;
 public void SetWeather(int i){weather=i;Save(()=>PlayerPrefs.SetInt("bf.weather",i));}
 public void SetFlows(bool on){flows=on;Save(()=>PlayerPrefs.SetInt("bf.flows",on?1:0));}
 public string ClockText=>((int)clockTime%24).ToString("00")+":"+((int)(clockTime%1*60)).ToString("00");
 void Sky(float dt){
  float a=weather==1?1:0,b=weather==2?1:0,c=weather==3?1:0;bool change=grey!=a||rain!=b||fogged!=c;if(change){grey=Mathf.MoveTowards(grey,a,dt/6);rain=Mathf.MoveTowards(rain,b,dt/9);fogged=Mathf.MoveTowards(fogged,c,dt/9);}
  bool go=flows&&state==State.Play&&test==null;if(go)clockTime=(clockTime+dt/120)%24;if(!change&&!go||(skyWait-=dt)>0)return;skyWait=change?.1f:.5f;view.Flow(Hour.Any(clockTime,grey,rain,fogged));float u=Hour.Height(clockTime);hour=u>9?0:u>1?1:u>-7?2:3;
 }
 public void SetSharp(float v){sharp=v;view.scale=v;Save(()=>PlayerPrefs.SetFloat("bf.sharp",v));}public void SetVolume(float v){volume=v;sound.volume=v;Save(()=>PlayerPrefs.SetFloat("bf.volume",v));}
 public void SetVsync(bool on){vsync=on;Save(()=>PlayerPrefs.SetInt("bf.vsync",on?1:0));Sync();}public void SetFps(bool on){fpsOn=on;Save(()=>PlayerPrefs.SetInt("bf.fps",on?1:0));}
 public void ToggleScreen(){if(Screen.fullScreen){int h=Mathf.RoundToInt(Display.main.systemHeight*.75f);Screen.SetResolution(h*16/9,h,FullScreenMode.Windowed);}else Screen.SetResolution(Display.main.systemWidth,Display.main.systemHeight,FullScreenMode.FullScreenWindow);}
 public void Quit(){Keep();
#if UNITY_EDITOR
  UnityEditor.EditorApplication.isPlaying=false;
#else
  Application.Quit();
#endif
 }
 public void SetGoal(string n,double x,double z)=>route.Plan(n,game.driving?game.c.x:game.p.x,game.driving?game.c.z:game.p.z,x,z);
 public void Travel(Places.Place p){if(state==State.Loading)return;Run(Go(p,true));}
 public IEnumerator Go(Places.Place p,bool play){
  state=State.Loading;veil=true;message="Загружаем район";progress=0;flying=false;if(p.hour>=0)SetHour(p.hour);yield return Near(p.x,p.z,0,1);double a=p.yaw*Math.PI/180;game.Reset();
  game.p=new Game.Walker{x=p.x,z=p.z,yaw=a};double f=ShopPlan.Floor(p.x,p.z);game.p.y=!double.IsNaN(f)?f:solid.Floor(p.x,p.z,99);var c=p.car??new[]{p.x+Math.Sin(a)*5.2,p.z+Math.Cos(a)*5.2,p.yaw};game.c=new Game.Car{x=c[0],z=c[1],y=solid.Ground(c[0],c[1]),yaw=c[2]*Math.PI/180};
  if(p.eye){game.view=3;game.pit=-p.up*Math.PI/180;}else game.view=0;game.yaw=a;game.NewPlace();life.Fresh();hold=0;veil=false;started=true;if(play){state=State.Play;controls.Lock(true);}
 }

 // ---- hints
 void Say(string t,float s){tipText=t;tip=s;}
 public string Hint{get{if(hold>.35f)return world.error!=""?"Участок карты не загрузился: "+world.error:"Загружаю участок карты…";if(game.rim>0)return "Край карты: дальше ещё не построено";if(game.outT>0)return "Отсюда не выбраться. Возвращаю назад";if(tip>0)return tipText;if(!game.driving&&!flying&&game.Dist<=3.6)return "F — сесть в Mercedes";return "";}}
 public string FpsText=>Mathf.RoundToInt(fps)+" кадров · "+frameTime.ToString("0.0")+" мс";
 public Vector3 Me=>flying?new Vector3(fly.x,(float)game.yaw,fly.z):game.driving?new Vector3((float)game.c.x,(float)game.c.yaw,(float)game.c.z):new Vector3((float)game.p.x,(float)game.p.yaw,(float)game.p.z);

 // ---- once per picture
 void Update(){
  float raw=Time.unscaledDeltaTime,dt=Mathf.Min(raw,.066f);frameTime+=(raw*1000-frameTime)*.05f;fps=1000/Mathf.Max(.1f,frameTime);if(!ready||state==State.Failed)return;
  if(test==null&&state==State.Play&&!Application.isFocused&&!Application.isEditor)Pause();
  bool play=state==State.Play;if(test==null)controls.Poll(game,dt,play,flying);time+=dt;tip-=dt;if(play&&keysLeft>0)keysLeft-=dt;
  if(controls.Hit(Controls.Act.Fps))SetFps(!fpsOn);if(controls.Hit(Controls.Act.Screen))ToggleScreen();if(controls.Hit(Controls.Act.Picture))Picture();
  if(controls.Hit(Controls.Act.Pause)){if(play)Pause();else if(state==State.Map)CloseMap();else if(state==State.Menu)Resume();play=state==State.Play;}
  if(controls.Hit(Controls.Act.Map)&&(play||state==State.Map)){if(play)OpenMap();else CloseMap();play=state==State.Play;}
  if(state!=State.Loading&&controls.Hit(Controls.Act.Hour)){SetHour((hour+1)%4);Say(Hour.All[hour].name,2);}
  if(state!=State.Loading&&controls.Hit(Controls.Act.Weather)){SetWeather((weather+1)%4);Say(Hour.Weather[weather],2);}Sky(dt);
  if(play){if(controls.Hit(Controls.Act.Goals)){Pause();hud.page=1;play=false;}}
  if(play&&controls.Hit(Controls.Act.Fly))Fly();if(play&&!flying)Commands();
  var eye=flying?fly:new Vector3((float)(game.driving?game.c.x:game.p.x),0,(float)(game.driving?game.c.z:game.p.z));if(state!=State.Loading||veil==false)world.Tick(eye.x,eye.z,view.q.near,view.q.yards,3.5f);
  if(play&&flying)FlyStep(dt);
  else if(play){hold=world.Ready(eye.x,eye.z,game.driving?26:12)?0:hold+dt;game.rim=Math.Max(0,game.rim-dt);game.outT=Math.Max(0,game.outT-dt);int n=Mathf.Max(1,Mathf.CeilToInt(dt*60-.2f));if(hold==0)for(int i=0;i<n;i++)game.Step(dt/n);}
  game.time=time;signals.Step(play?dt:0,game);route.Step(dt,game.driving?game.c.x:game.p.x,game.driving?game.c.z:game.p.z,game.driving?game.c.yaw:game.yaw,game.driving);if(play&&(saved+=dt)>4)Keep();
  if(!frozen)life.Step(play&&hold==0?dt:0,game,signals,shot.p,shot.f,view.hour.dark>.25f||view.hour.rain>.3f,(x,z)=>world.Ready(x,z,1));game.Pose(flying);life.Show(game.actors,shot.p);sound.Feed(game,life,view.hour,play,dt);if(state!=State.Loading||shot.fov==0)shot=game.Camera(play?dt:.0001);if(flying)shot=new Game.Shot{p=new V3(fly.x,fly.y,fly.z),f=Dir(),fov=60*Math.PI/180,focus=new V3(fly.x,fly.y,fly.z)};
  int dim=view.hour.dark>.3f||rain>.6f||fogged>.5f?1:0;if(dim!=dusk&&state!=State.Loading){dusk=dim;game.lights=dim==1;}       // headlights go on by themselves in the dark, in rain and fog, and off again
  view.lampOn=game.lights?1:0;maps.Display(time);if((small-=dt)<=0&&play){small=.03f;int k=Mathf.RoundToInt(226*Mathf.Clamp(Screen.height/1080f,.66f,3));maps.Mini(k,k,k/226f,Me,flying);}
 }
 void LateUpdate(){
  if(!ready||state==State.Failed)return;try{var c=view.Frame(shot,time,Mathf.Min(Time.unscaledDeltaTime,.066f),Screen.width,Screen.height,game,signals,BuiltinRenderTextureType.CameraTarget,QualitySettings.activeColorSpace==ColorSpace.Linear,game.driving||flying?(Vector3?)null:new Vector3((float)game.p.x,(float)game.p.y,(float)game.p.z));if(!added){cam.AddCommandBuffer(CameraEvent.AfterEverything,c);added=true;}}catch(Exception x){Fail(x);}
 }
 bool added;
 void Commands(){
  var g=game;if(controls.Hit(Controls.Act.Use)){if(!g.driving&&g.Dist>3.6){if(g.Dist>14)Bring();else Say("Подойди к машине ближе",2);}else if(g.driving&&Math.Abs(g.c.v)>=1)Say("Сначала остановись",2);else{bool d=g.driving;g.Enter();if(!d&&g.driving&&PlayerPrefs.GetInt("bf.drove",0)==0){PlayerPrefs.SetInt("bf.drove",1);keysLeft=10;}}}
  if(controls.Hit(Controls.Act.Bring)&&!g.driving)Bring();if(controls.Hit(Controls.Act.Lights)){g.lights=!g.lights;}if(controls.Hit(Controls.Act.View))g.NextView();if(controls.Hit(Controls.Act.Jump))g.Jump();
 }
 void Bring(){double d=game.Bring(lanes,(x,z,r)=>world.Ready(x,z,r));Say(d<0?"Рядом нет свободной улицы. Подойди ближе к дороге":"Машина ждёт на улице, "+Math.Round(d)+" м",4);}
 // ---- free camera
 V3 Dir(){double k=Math.Cos(game.pit);return new V3(Math.Sin(game.yaw)*k,-Math.Sin(game.pit),Math.Cos(game.yaw)*k);}
 void Fly(){flying=!flying;if(flying){fly=new Vector3((float)shot.p.x,(float)shot.p.y,(float)shot.p.z);return;}if(game.driving)return;double x=fly.x,z=fly.z;if(game.Inside(x,z,0)&&world.Ready(x,z,14)&&solid.Free(x,z,.3,solid.Ground(x,z)+.36,solid.Ground(x,z)+1.7)){game.p=new Game.Walker{x=x,z=z,y=solid.Ground(x,z)+.05,yaw=game.yaw};game.NewPlace();}}
 void FlyStep(float dt){
  var f=Dir();float y=(float)game.yaw;bool K(KeyCode k)=>Input.GetKey(k);float a=(K(KeyCode.W)?1:0)-(K(KeyCode.S)?1:0),b=(K(KeyCode.D)?1:0)-(K(KeyCode.A)?1:0),u=(K(KeyCode.E)||K(KeyCode.Space)?1:0)-(K(KeyCode.Q)||K(KeyCode.LeftControl)?1:0),v=flySpeed*(K(KeyCode.LeftShift)||K(KeyCode.RightShift)?4:1)*(K(KeyCode.LeftAlt)?.25f:1)*dt;
  fly+=(new Vector3((float)f.x,(float)f.y,(float)f.z)*a+new Vector3(Mathf.Cos(y),0,-Mathf.Sin(y))*b+Vector3.up*u)*v;float s=Input.mouseScrollDelta.y;if(s!=0)flySpeed=Mathf.Clamp(flySpeed*Mathf.Pow(1.2f,s),1,300);
 }
 void Picture(){try{var d=Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.MyPictures),"BASDORF");Directory.CreateDirectory(d);var f=Path.Combine(d,"basdorf-"+DateTime.Now.ToString("yyyy-MM-dd-HH-mm-ss")+".png");ScreenCapture.CaptureScreenshot(f);Say("Снимок сохранён в папку Изображения, BASDORF",3);}catch(Exception x){Say("Снимок не сохранился: "+x.Message,4);}}
 void OnGUI(){if(hud!=null&&!quiet)hud.Draw();}
 void OnApplicationPause(bool p){if(p)Keep();}void OnApplicationQuit()=>Keep();
 void OnDestroy(){if(I==this)I=null;controls?.Lock(false);view?.Dispose();world?.Dispose();models?.Dispose();textures?.Dispose();maps?.Dispose();ink?.Dispose();}
 // ---- for the automatic check
 [NonSerialized] public bool frozen;int dusk=-1;
 [NonSerialized] public object test;[NonSerialized] public bool quiet;public Game.Shot CurrentShot=>shot;public float Clock=>time;
}
