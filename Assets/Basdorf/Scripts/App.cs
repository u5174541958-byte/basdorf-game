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
 public Game game;public World world;public View view;public Textures textures;public Models models;public Solid solid;public Signals signals;public Route route;public Maps maps;public Hud hud;public Controls controls;public Sound sound;public Life life;public Radio radio;public Media media;public CarUi ui;public RadioUi wave;public View[] cams;public RenderTexture[] camT;public int camSide;int camTurn;bool camBad;Ink ink;Camera cam;byte[] lanes;
 float time,hold,saved,tip,fps=60,frameTime,small;string tipText="";Game.Shot shot;bool ready,mapFromMenu;

 [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.AfterSceneLoad)] static void Start0(){if(I!=null)return;var o=new GameObject("BASDORF");DontDestroyOnLoad(o);I=o.AddComponent<App>();}
 void Awake(){
  I=this;CultureInfo.DefaultThreadCurrentCulture=CultureInfo.InvariantCulture;foreach(var c in FindObjectsByType<Camera>(FindObjectsSortMode.None))c.gameObject.SetActive(false);foreach(var l in FindObjectsByType<AudioListener>(FindObjectsSortMode.None))l.enabled=false;
  cam=gameObject.AddComponent<Camera>();cam.cullingMask=0;cam.clearFlags=CameraClearFlags.SolidColor;cam.backgroundColor=new Color(.04f,.08f,.075f);cam.allowMSAA=false;cam.allowHDR=false;cam.useOcclusionCulling=false;cam.nearClipPlane=.1f;cam.farClipPlane=10;
  gameObject.AddComponent<AudioListener>();sound=gameObject.AddComponent<Sound>();var music=new GameObject("music of the car");music.transform.SetParent(transform);radio=music.AddComponent<Radio>();
  RestoreScreen();
  controls=new Controls();controls.Load();quality=PlayerPrefs.GetInt("bf.quality",SystemInfo.graphicsMemorySize>=5500?3:SystemInfo.graphicsMemorySize>=3500?2:1);quality=Mathf.Clamp(quality,0,3);hour=Mathf.Clamp(PlayerPrefs.GetInt("bf.hour",0),0,3);weather=Mathf.Clamp(PlayerPrefs.GetInt("bf.weather",0),0,3);flows=PlayerPrefs.GetInt("bf.flows",1)==1;clockTime=PlayerPrefs.GetFloat("bf.clock",Hour.All[hour].time);grey=weather==1?1:0;rain=weather==2?1:0;fogged=weather==3?1:0;sharp=Mathf.Clamp(PlayerPrefs.GetFloat("bf.sharp",Quality.All[quality].scale),.5f,1);volume=PlayerPrefs.GetFloat("bf.volume",.8f);vsync=PlayerPrefs.GetInt("bf.vsync",1)==1;fpsOn=PlayerPrefs.GetInt("bf.fps",0)==1;sound.volume=volume;Sync();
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
  game=new Game(solid,lim,new double[]{st[0],st[1],st[2]},new double[]{st[3],st[4],st[5]});signals=new Signals(Pak.RawFloats("push"),Pak.RawFloats("radar"));route=new Route(Pak.Read(Pak.Has("south.nav")?"south.nav":"nav"));fuelPumps=Pak.Has("south.esso")?Pak.RawFloats("south.esso"):Array.Empty<float>();lanes=Pak.Read("lanes");maps=new Maps(textures,ink,game,route);media=new Media(this,ink);game.push=media.push;game.keys=Array.ConvertAll(Media.Keys80,q=>new V3(q.x/1000,q.y/1000,0));ui=new CarUi(this,ink);wave=new RadioUi(this,ink);radio.mood=Mood;game.mech.power=Machine.Power.Off;game.mech.rpm=0;if(Pak.Has("porsche.rig"))game.own.Add(new Game.Own{c=new Game.Car(),mech=new Machine(Make.Porsche),rig=Rig.Read(Pak.Text("porsche.rig"))});if(Pak.Has("scooter.rig"))game.own.Add(new Game.Own{c=new Game.Car(),mech=new Machine(Make.Scooter){lamps=Machine.Lamps.Auto},rig=Rig.Read(Pak.Text("scooter.rig"))});
  var a=Place();double x=a!=null?a[0]>.5?a[5]:a[1]:st[0],z=a!=null?a[0]>.5?a[6]:a[3]:st[1];if(!game.Inside(x,z,1)){a=null;x=st[0];z=st[1];}yield return Near(x,z,.78f,1);game.Reset();started=a!=null&&game.Recall(a);Garage();ready=true;media.Draw(0,1.6f,.9f,false);state=State.Menu;progress=1;
 }
 /// <summary>Waits until the surroundings of a place are there.</summary>
 IEnumerator Near(double x,double z,float from,float to){var q=view.q;float t0=Time.realtimeSinceStartup;while(!world.Ready(x,z,130)||!world.FineReady(x,z,40)){world.Tick(x,z,q.near,q.yards,24);int n=0,k=0;foreach(var p in world.parts){if(Math.Abs(p.at.x-x)>210||Math.Abs(p.at.z-z)>210)continue;n++;if(p.state==2)k++;}progress=Mathf.Lerp(from,to,n==0?1:(float)k/n);if(Time.realtimeSinceStartup-t0>90)throw new Exception("Участок карты не загрузился. "+world.error);yield return null;}view.Refresh();}
 double[] Place(){try{var s=PlayerPrefs.GetString("bf.place","");if(s=="")return null;return s.Split(' ').Select(v=>double.Parse(v,CultureInfo.InvariantCulture)).ToArray();}catch(Exception){return null;}}
 // ---- the cars of the player: where they stand, what is switched on, what is in the tank
 int drove;
 void Garage(){
  var g=game;var had=new bool[g.own.Count];g.own[g.now].c=g.c;int who=0;bool inside=g.driving;
  try{
   var l=PlayerPrefs.GetString("bf.cars","").Split('|');for(int i=1;i<l.Length;i++){
    var q=l[i].Split(' ');int k=g.own.FindIndex(o=>o.mech.make.id==q[0]);if(k<0||q.Length<14)continue;var v=new double[q.Length];for(int j=1;j<q.Length;j++){v[j]=double.Parse(q[j],CultureInfo.InvariantCulture);if(double.IsNaN(v[j])||double.IsInfinity(v[j]))throw new FormatException();}
    var m=g.own[k].mech;if(g.Inside(v[1],v[2],1)){g.own[k].c=new Game.Car{x=v[1],z=v[2],yaw=v[3]};had[k]=true;}m.fuel=Math.Max(m.make.two?.05:6,Math.Min(m.make.tank,v[4]));if(m.make.two)m.mode=Mathf.Clamp((int)v[11],0,2);m.km=v[5];m.trip=v[6];m.tripTime=v[7];m.used=v[8];m.top=v[9];m.lamps=(Machine.Lamps)Mathf.Clamp((int)v[10],0,3);m.sport=!m.make.two&&v[11]>.5;m.auto=v[12]>.5;if(v[13]>.5)who=k;
   }
  }catch(Exception){}
  // the place that was kept with the player counts for the car he was in or next to
  if(!had[0]||g.own.Count==1)g.own[0].c=g.c;else if(inside){g.own[who].c=g.c;}g.now=who;g.c=g.own[who].c;g.mech=g.own[who].mech;g.rig=g.own[who].rig;foreach(var o in g.own)o.mech.paint=Mathf.Clamp(PlayerPrefs.GetInt("bf.paint."+o.mech.make.id,0),0,Machine.Paints.Length-1);drove=who;foreach(var o in g.own)g.Settle(o.c,o.mech.make);
  for(int i=1;i<g.own.Count;i++)if(!had[i]&&!(inside&&i==who)){double d=g.Bring(lanes,(x,z,r)=>world.Ready(x,z,r),i);if(d<0){var c=g.CarOf(0);g.own[i].c=new Game.Car{x=c.x+Math.Cos(c.yaw)*2.9,z=c.z-Math.Sin(c.yaw)*2.9,yaw=c.yaw};g.Settle(g.own[i].c,g.own[i].mech.make);}}
  g.c=g.own[g.now].c;if(inside){g.p.x=g.c.x;g.p.z=g.c.z;}
 }
 string Cars(){var g=game;var b=new System.Text.StringBuilder("1");for(int i=0;i<g.own.Count;i++){var c=g.CarOf(i);var m=g.own[i].mech;b.Append('|').Append(m.make.id);foreach(double v in new[]{c.x,c.z,c.yaw,m.fuel,m.km,m.trip,m.tripTime,m.used,m.top,(int)m.lamps,m.make.two?m.mode:m.sport?1:0,m.auto?1:0,i==g.now?1:0})b.Append(' ').Append(v.ToString("0.####",CultureInfo.InvariantCulture));}return b.ToString();}
 /// <summary>A check of the game leaves the settings and the place of the player alone.</summary>
 void Save(Action f){if(test==null)f();}
 void Keep(){if(!ready||test!=null)return;saved=0;PlayerPrefs.SetFloat("bf.clock",clockTime);PlayerPrefs.SetString("bf.place",string.Join(" ",game.Note().Select(v=>v.ToString("R",CultureInfo.InvariantCulture))));PlayerPrefs.SetString("bf.cars",Cars());PlayerPrefs.Save();}

 // ---- commands of the menu
 public void Resume(){if(!started){started=true;keysLeft=14;}state=State.Play;note="";controls.Lock(true);}
 public void Pause(){Hands();state=State.Menu;controls.Lock(false);Keep();}
 public void OpenMap(){Hands();mapFromMenu=state==State.Menu;state=State.Map;controls.Lock(false);}
 public void CloseMap(){if(mapFromMenu)state=State.Menu;else{state=State.Play;controls.Lock(true);}}
 static readonly int[] Traffic={10,16,22,28};
 bool manualScale;
 public void SetQuality(int i){if(!manualScale&&!PlayerPrefs.HasKey("bf.sharp"))sharp=view.scale=Quality.All[i].scale;quality=i;if(life!=null)life.want=Traffic[i];Save(()=>PlayerPrefs.SetInt("bf.quality",i));view.SetQuality(Quality.All[i]);}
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
 public void SetSharp(float v){manualScale=true;v=Mathf.Clamp(v,.5f,1);sharp=v;view.scale=v;Save(()=>PlayerPrefs.SetFloat("bf.sharp",v));}public void SetVolume(float v){volume=v;sound.volume=v;Save(()=>PlayerPrefs.SetFloat("bf.volume",v));}
 public void SetVsync(bool on){vsync=on;Save(()=>PlayerPrefs.SetInt("bf.vsync",on?1:0));Sync();}public void SetFps(bool on){fpsOn=on;Save(()=>PlayerPrefs.SetInt("bf.fps",on?1:0));}
 // Unity can remember a small test window between launches. Only persist a
 // windowed preference chosen in the game. Leave explicit launch flags alone.
 void RestoreScreen(){
  if(Application.isEditor||Application.isBatchMode)return;
  var args=Environment.GetCommandLineArgs();
  if(args.Any(x=>x=="-check"||x.StartsWith("-screen-",StringComparison.OrdinalIgnoreCase)||x=="-popupwindow"))return;
  bool windowed=PlayerPrefs.GetInt("bf.windowed",0)==1;
  if(windowed==Screen.fullScreen||(!windowed&&(Screen.width!=Display.main.systemWidth||Screen.height!=Display.main.systemHeight)))ApplyScreen(windowed);
 }
 static void ApplyScreen(bool windowed){
  int w=Display.main.systemWidth,h=Display.main.systemHeight;
  if(w<=0||h<=0)return;
  if(windowed)Screen.SetResolution(Mathf.RoundToInt(w*.75f),Mathf.RoundToInt(h*.75f),FullScreenMode.Windowed);
  else Screen.SetResolution(w,h,FullScreenMode.FullScreenWindow);
 }
 public void ToggleScreen(){
  bool windowed=Screen.fullScreen;
  ApplyScreen(windowed);
  Save(()=>PlayerPrefs.SetInt("bf.windowed",windowed?1:0));
 }
 public void NativeScreen(){
  SetSharp(1);
  if(Application.isEditor)return;
  ApplyScreen(false);
  Save(()=>PlayerPrefs.SetInt("bf.windowed",0));
 }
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
  Hands();state=State.Loading;veil=true;message="Загружаем район";progress=0;flying=false;if(p.hour>=0)SetHour(p.hour);yield return Near(p.x,p.z,0,1);double a=p.yaw*Math.PI/180;game.Reset();
  game.p=new Game.Walker{x=p.x,z=p.z,yaw=a};double f=ShopPlan.Floor(p.x,p.z);game.p.y=!double.IsNaN(f)?f:solid.Floor(p.x,p.z,99);var c=p.car??new[]{p.x+Math.Sin(a)*5.2,p.z+Math.Cos(a)*5.2,p.yaw};game.c=new Game.Car{x=c[0],z=c[1],yaw=c[2]*Math.PI/180};game.own[game.now].c=game.c;game.Settle(game.c,game.mech.make);
  if(p.eye){game.view=3;game.pit=-p.up*Math.PI/180;}else game.view=0;game.yaw=a;game.NewPlace();life.Fresh();Night(900);hold=0;veil=false;started=true;if(play){state=State.Play;controls.Lock(true);}
 }

 // ---- hints
 float[] fuelPumps=Array.Empty<float>();
 public bool AtFuelPump{get{
  if(!game.driving||game.mech.make!=Make.Mercedes||flying)return false;
  for(int i=2;i+1<fuelPumps.Length;i+=2){double x=game.c.x-fuelPumps[i],z=game.c.z-fuelPumps[i+1];if(x*x+z*z<4.2*4.2)return true;}
  return false;
 }}
 public string FuelStatus=>Math.Abs(game.c.v)>.4?"Остановись":game.mech.power!=Machine.Power.Off?"Заглуши двигатель":game.mech.fuel>=game.mech.make.tank-.05?"Бак полон":"До полного бака";
 public void Refuel(){
  if(!AtFuelPump)return;
  var m=game.mech;if(Math.Abs(game.c.v)>.4||m.power!=Machine.Power.Off||m.fuel>=m.make.tank-.05){Say(FuelStatus,3);return;}
  double liters=m.make.tank-m.fuel;m.fuel=m.make.tank;Say("Заправлено "+liters.ToString("0.0")+" л",4);
 }
 void Say(string t,float s){tipText=t;tip=s;}
 public string Hint{get{if(hold>.35f)return world.error!=""?"Участок карты не загрузился: "+world.error:"Загружаю участок карты…";if(game.rim>0)return "Край карты: дальше ещё не построено";if(game.outT>0)return "Отсюда не выбраться. Возвращаю назад";if(tip>0)return tipText;if(!game.driving&&!flying&&game.Dist<=3.6)return game.mech.make.two?"F — встать на самокат":"F — сесть в "+game.mech.make.name;if(game.driving&&!flying&&state==State.Play&&!ui.open){if(touch)return "Щелчок: нажать на экран · Esc: назад за руль";if(aim)return "Щелчок: наклониться к экрану";if(game.mech.power==Machine.Power.Off&&Math.Abs(game.c.v)<.5)return game.mech.make.two?"W или T — включить самокат":"W или T — завести двигатель";}return "";}}
 public string FpsText=>Mathf.RoundToInt(fps)+" кадров · "+frameTime.ToString("0.0")+" мс";
 public Vector3 Me=>flying?new Vector3(fly.x,(float)game.yaw,fly.z):game.driving?new Vector3((float)game.c.x,(float)game.c.yaw,(float)game.c.z):new Vector3((float)game.p.x,(float)game.p.yaw,(float)game.p.z);

 // ---- once per picture
 void Update(){
  float raw=Time.unscaledDeltaTime,dt=Mathf.Min(raw,.066f);frameTime+=(raw*1000-frameTime)*.05f;fps=1000/Mathf.Max(.1f,frameTime);if(!ready||state==State.Failed)return;
  if(test==null&&state==State.Play&&!Application.isFocused&&!Application.isEditor)Pause();
  bool play=state==State.Play;if(test==null)controls.Poll(game,dt,play,flying);time+=dt;tip-=dt;if(play&&keysLeft>0)keysLeft-=dt;
  if(controls.Hit(Controls.Act.Fps))SetFps(!fpsOn);if(controls.Hit(Controls.Act.Screen))ToggleScreen();if(controls.Hit(Controls.Act.Picture))Picture();
  if(play&&controls.Hit(Controls.Act.Back))ui.Close();if(controls.Hit(Controls.Act.Pause)){if(play&&ui.open)ui.Close();else if(play&&touch)Touch(false);else if(play)Pause();else if(state==State.Map)CloseMap();else if(state==State.Menu)Resume();play=state==State.Play;}
  if(controls.Hit(Controls.Act.Map)&&(play||state==State.Map)){if(play)OpenMap();else CloseMap();play=state==State.Play;}
  if(state!=State.Loading&&controls.Hit(Controls.Act.Hour)){SetHour((hour+1)%4);Say(Hour.All[hour].name,2);}
  if(state!=State.Loading&&controls.Hit(Controls.Act.Weather)){SetWeather((weather+1)%4);Say(Hour.Weather[weather],2);}Sky(dt);
  if(play){if(controls.Hit(Controls.Act.Goals)){Pause();hud.page=1;play=false;}}
  if(play&&controls.Hit(Controls.Act.Fly)){Hands();Fly();}if(play&&!flying)Commands();Fingers(play,dt);if(play&&!flying&&game.driving&&!Alive&&controls.radio&&tip<=0)Say("Радио включится вместе с двигателем",2);wave.Feed(play&&!flying&&game.driving&&Alive,controls,raw);slow=Mathf.MoveTowards(slow,play&&(wave.open||ui.open&&game.driving&&Math.Abs(game.c.v)>3)?.4f:1,dt*4);dt*=slow;
  var eye=flying?fly:new Vector3((float)(game.driving?game.c.x:game.p.x),0,(float)(game.driving?game.c.z:game.p.z));if(state!=State.Loading||veil==false)world.Tick(eye.x,eye.z,view.q.near,view.q.yards,3.5f);
  if(play&&flying)FlyStep(dt);
  else if(play){hold=world.Ready(eye.x,eye.z,game.driving?26:12)?0:hold+dt;game.rim=Math.Max(0,game.rim-dt);game.outT=Math.Max(0,game.outT-dt);int n=Mathf.Max(1,Mathf.CeilToInt(dt*60-.2f));if(hold==0)for(int i=0;i<n;i++)game.Step(dt/n);}
  game.time=time;game.clock=clockTime;signals.Step(play?dt:0,game);route.Step(dt,game.driving?game.c.x:game.p.x,game.driving?game.c.z:game.p.z,game.driving?game.c.yaw:game.yaw,game.driving);if(play&&(saved+=dt)>4)Keep();
  if(!frozen)life.Step(play&&hold==0?dt:0,game,signals,shot.p,shot.f,view.hour.dark>.25f||view.hour.rain>.3f,(x,z)=>world.Ready(x,z,1));game.Pose(flying);life.Show(game.actors,shot.p);sound.Feed(game,life,view.hour,play,dt);Listen(play||state==State.Map,raw);if(play)Weather(dt);Guide();if(game.slam){game.slam=false;sound.Door();}if(game.latch){game.latch=false;radio.Tick();}if(game.seated){game.seated=false;drove=game.now;if(PlayerPrefs.GetInt("bf.drove2",0)==0)Save(()=>{PlayerPrefs.SetInt("bf.drove2",1);keysLeft=14;});}if(state!=State.Loading||shot.fov==0)shot=game.Camera(play?dt:.0001);Glide(raw);if(play||!touch)lean=Mathf.MoveTowards(lean,touch?1:0,raw*3.2f);if(lean>.001f&&game.driving&&game.view==3)shot=Bend(shot,game.Lean(),lean*lean*(3-2*lean));if(flying)shot=new Game.Shot{p=new V3(fly.x,fly.y,fly.z),f=Dir(),fov=60*Math.PI/180,focus=new V3(fly.x,fly.y,fly.z)};
  int dim=view.hour.dark>.3f||rain>.6f||fogged>.5f?1:0;if(dim!=dusk&&state!=State.Loading){bool one=dusk<0;dusk=dim;foreach(var o in game.own)o.mech.dusk=dim==1;if(one)Night(900);}       // the switch for the lamps stands on "auto": on in the dark, in rain and fog, and off again
  view.lampOn=game.mech.LowOn?(float)game.mech.make.beam:0;if(game.driving||game.Dist<14){media.Draw(time,(float)game.rig.screenW,(float)game.rig.screenH,game.view>=3);game.knobL=media.knobL;game.knobR=media.knobR;}if((small-=dt)<=0&&play){small=.03f;int k=Mathf.RoundToInt(226*Mathf.Clamp(Screen.height/1080f,.66f,3));maps.Mini(k,k,k/226f,Me,flying);}
 }
 void LateUpdate(){
  if(!ready||state==State.Failed)return;if(media.Camera)Cameras();Mirrors();try{var c=view.Frame(shot,time,Mathf.Min(Time.unscaledDeltaTime,.066f),Screen.width,Screen.height,game,signals,BuiltinRenderTextureType.CameraTarget,QualitySettings.activeColorSpace==ColorSpace.Linear,game.driving||flying?(Vector3?)null:new Vector3((float)game.p.x,(float)game.p.y,(float)game.p.z));if(!added){cam.AddCommandBuffer(CameraEvent.AfterEverything,c);added=true;}}catch(Exception x){Fail(x);}
 }
 bool added;
 // ---- mirrors: one wide camera at the tail, three pieces of glass show their part of it
 View back;RenderTexture backT;int backN;static readonly int iRear=Shader.PropertyToID("_BfRear"),iMir=Shader.PropertyToID("_BfMir");readonly Vector4[] mir=new Vector4[3];
 void Mirrors(){
  bool want=game.driving&&game.view==3&&!flying&&!game.mech.make.two&&view.q.level>0&&!camBad;if(!want){Shader.SetGlobalVector(iRear,Vector4.zero);return;}
  try{
   if(back==null){back=new View(textures,models,world,solid,view){life=view.life};back.SetQuality(Quality.Camera);backT=new RenderTexture(960,300,0,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB){name="mirrors",hideFlags=HideFlags.HideAndDontSave,wrapMode=TextureWrapMode.Clamp};backT.Create();Shader.SetGlobalTexture("tRear",backT);}
   if((backN++&1)==0){var q=game.CarTurn;var f=q.Of(new V3(0,-.05,-1));back.hour=view.hour;back.lampOn=view.lampOn;Graphics.ExecuteCommandBuffer(back.Frame(new Game.Shot{p=game.Cabin(q,new V3(0,1.16,game.mech.make.tail-.04)),f=f*(1/f.Length),fov=2*Math.Atan(.5),focus=new V3(game.c.x,game.c.y+.5,game.c.z)},time,Mathf.Min(Time.unscaledDeltaTime*2,.1f),960,300,game,signals,backT,true,null));
    var z=new Vector3((float)f.x,(float)f.y,(float)f.z).normalized;var x=Vector3.Cross(Vector3.up,z).normalized;var y=Vector3.Cross(z,x);Shader.SetGlobalVector("_BfRearX",x);Shader.SetGlobalVector("_BfRearY",y);Shader.SetGlobalVector("_BfRearZ",z);}
   for(int i=0;i<3;i++){var m=game.Mirror(i);mir[i]=new Vector4((float)m.x,(float)m.y,(float)m.z,0);}Shader.SetGlobalVectorArray(iMir,mir);Shader.SetGlobalVector(iRear,new Vector4(1.6f,.5f,1,0));
  }catch(Exception e){camBad=true;Shader.SetGlobalVector(iRear,Vector4.zero);Debug.LogWarning("mirrors: "+e);}
 }
 /// <summary>Rain on the windows, wipers, marks of the tyres.</summary>
 /// <summary>What the host of the radio can talk about now.</summary>
 List<string> Mood(){var l=new List<string>{"id1","id2","id3","id4","talk1","talk2","talk3","talk4","talk5"};float h=clockTime;string t=h<5||h>=22?"night":h<11?"morning":h<17?"day":"evening";l.Add(t);l.Add(t);if(weather==2){l.Add("rain1");l.Add("rain2");l.Add("rain1");}else if(weather==3){l.Add("fog");l.Add("fog");}else if(weather==1)l.Add("cloud");else if(t!="night"){l.Add("sun1");l.Add("sun2");}foreach(var g in life.gates)if(g.Shut){l.Add("train");l.Add("train");l.Add("train");}return l;}
 // ---- the navigation speaks in the new car, in the old one there is only the gong
 string told="";float hush;
 void Guide(){
  hush-=Time.unscaledDeltaTime;bool car=game.driving&&!game.mech.make.two&&game.mech.wake>2.3,voice=car&&!game.mech.make.simple;bool has=route.goal!=null&&route.way.Count>0;string s=!has?"":route.status=="Ты на месте"?"end":route.status=="Развернись"?"u":"way";
  if(s!=told){var was=told;told=s;if(car&&s=="end"){if(!(voice&&radio.Say("end")))radio.Chime();}else if(voice&&s=="u"&&hush<=0){radio.Say("u");hush=14;}else if(voice&&was==""&&s=="way"&&hush<=0){radio.Say("go");hush=3;}}
  if(chimed==route.chime)return;chimed=route.chime;if(!car||s!="way")return;double m=route.turnIn,b=route.turnBy;string k=Math.Abs(b)<.95?b>0?"sr":"sl":b>0?"r":"l";if(m>=38)k+=m>120?"150":m>72?"100":"50";if(!(voice&&radio.Say(k)))radio.Chime();
 }
 public Tyres tyres;int blade,chimed;
 void Weather(float dt){
  if(tyres==null)view.tyres=tyres=new Tyres();float rain=view.hour.rain;for(int i=0;i<game.own.Count;i++){var m=game.own[i].mech;bool sit=game.driving&&i==game.now;m.Windows(dt,rain,sit,Math.Abs(game.CarOf(i).v));if(sit&&m.wiping){int b=m.wipeT<m.wipeHalf?1:m.wipeT<2*m.wipeHalf?2:0;if(b!=blade){blade=b;if(b>0&&game.view>=3)radio.Swish();}}}
  tyres.Feed(game,dt,rain);
 }
 public void Paint(int i,int c){game.own[i].mech.paint=(c%Machine.Paints.Length+Machine.Paints.Length)%Machine.Paints.Length;Save(()=>PlayerPrefs.SetInt("bf.paint."+game.own[i].mech.make.id,game.own[i].mech.paint));}
 /// <summary>The cameras of the new car: from above and in the direction that was chosen, each gets a new picture every other time.</summary>
 public void Cameras(){
  if(camBad)return;try{
   if(cams==null){cams=new View[2];camT=new RenderTexture[2];for(int i=0;i<2;i++){cams[i]=new View(textures,models,world,solid,view){life=view.life};cams[i].SetQuality(Quality.Camera);camT[i]=new RenderTexture(i==0?408:640,i==0?544:400,0,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB){name="camera of the car",hideFlags=HideFlags.HideAndDontSave,wrapMode=TextureWrapMode.Clamp};camT[i].Create();}}
   int k=camTurn^=1;var v=cams[k];v.hour=view.hour;v.lampOn=view.lampOn;Graphics.ExecuteCommandBuffer(v.Frame(game.Eye(k==0?0:camSide+1),time,Mathf.Min(Time.unscaledDeltaTime*2,.1f),camT[k].width,camT[k].height,game,signals,camT[k],true,null));
  }catch(Exception x){camBad=true;Debug.LogWarning("camera of the car: "+x);}
 }
 void Commands(){
  var g=game;var m=g.mech;if(g.step>0){for(int i=0;i<(int)Controls.Act.Count;i++)if(i!=(int)Controls.Act.View)controls.Hit((Controls.Act)i);if(controls.Hit(Controls.Act.View)&&!g.driving)g.NextView();return;}if(controls.Hit(Controls.Act.Use)){if(!g.driving&&g.Dist>3.6){if(g.Dist>14)Bring();else Say(g.mech.make.two?"Подойди к самокату ближе":"Подойди к машине ближе",2);}else if(g.driving&&Math.Abs(g.c.v)>=1)Say("Сначала остановись",2);else Sit();}
  if(controls.Hit(Controls.Act.Bring)&&!g.driving)Bring();if(controls.Hit(Controls.Act.Lights)&&(g.driving||g.Dist<14))m.ToggleLow();if(controls.Hit(Controls.Act.View)){if(touch)Touch(false);g.NextView();}if(controls.Hit(Controls.Act.Jump))g.Jump();
  if(controls.Hit(Controls.Act.Panel)){if(touch)Touch(false);ui.Toggle();}if(!g.driving)return;
  if(controls.Hit(Controls.Act.Engine))m.Key();if(controls.Hit(Controls.Act.High))m.ToggleHigh();if(controls.Hit(Controls.Act.Left))m.Blink(-1);if(controls.Hit(Controls.Act.Right))m.Blink(1);if(controls.Hit(Controls.Act.Hazard))m.Blink(2);
  if(m.make.two){int d=controls.Hit(Controls.Act.Up)?1:controls.Hit(Controls.Act.Down)?-1:0;if(d!=0){m.Mode(d);Say("Режим "+Machine.Modes[m.mode]+", до "+m.TopSpeed.ToString("0")+" км/ч",2);}}if(controls.Hit(Controls.Act.Up)&&m.Manual)m.Up();if(controls.Hit(Controls.Act.Down)&&m.Manual)m.Down(g.c.v);if(controls.Hit(Controls.Act.Touch))Touch(!touch);if(controls.Hit(Controls.Act.Track)&&Alive)radio.Turn(1);
 }
 // the picture does not jump from the street onto the seat
 Game.Shot old;float glide;bool satOld;
 void Glide(float dt){
  if(game.driving!=satOld){satOld=game.driving;if(!game.quick&&!game.mech.make.two&&old.fov>0&&(old.p-shot.p).Length>.25)glide=.38f;}
  if(glide>0){glide-=dt;double e=1-Math.Max(0,glide)/.38;e=e*e*(3-2*e);var f=old.f+(shot.f-old.f)*e;shot.p=old.p+(shot.p-old.p)*e;if(f.Length>1e-3)shot.f=f*(1/f.Length);shot.fov=old.fov+(shot.fov-old.fov)*e;}else old=shot;
 }
 /// <summary>In or out.</summary>
 void Sit(){var g=game;if(g.step>0)return;if(!g.mech.make.two&&g.Board()){Hands();return;}Hands();bool d=g.driving;g.Enter();if(d==g.driving){if(d)Say("Здесь не выйти: нет места",2);return;}if(!g.mech.make.two)sound.Door();if(g.driving){drove=g.now;if(PlayerPrefs.GetInt("bf.drove2",0)==0){PlayerPrefs.SetInt("bf.drove2",1);keysLeft=14;}}}
 /// <summary>The car he drove last comes; it is here already: the other one.</summary>
 void Bring(){var g=game;int i=g.DistTo(drove)<25&&g.own.Count>1?(drove+1)%g.own.Count:drove;Call(i);}
 public void Call(int i){var g=game;if(g.driving||g.step>0||i<0||i>=g.own.Count)return;if(g.DistTo(i)<=3.6){g.Take(i);if(g.now==i)Sit();return;}ui.Close();double d=g.Bring(lanes,(x,z,r)=>world.Ready(x,z,r),i);if(d>=0){drove=i;g.own[i].mech.after=Math.Max(g.own[i].mech.after,60);}Say(d<0?"Рядом нет свободной улицы. Подойди ближе к дороге":g.own[i].mech.make.name+" ждёт на улице, "+Math.Round(d)+" м",4);}
 public void Swap(){var g=game;if(Math.Abs(g.c.v)>=1){Say("Сначала остановись",2);return;}if(g.Swap((g.now+1)%g.own.Count)){Hands();drove=g.now;sound.Door();Say(g.mech.make.name,2);}else Say("Здесь мало места для другой машины",2);}
 // ---- hands: on the wheel, on the switches, on the touch screen
 float tabT;public bool touch;bool aim,loose;float lean,slow=1;int viewWas;
 /// <summary>Everything back to driving.</summary>
 public void Hands(){ui?.Close();Touch(false);}
 /// <summary>The radio: clear on the seat, through the glass when the camera follows, only the basses from outside for a minute after he got out. The starter takes its current away.</summary>
 /// <summary>The on-board computer runs: it starts a moment after the engine and goes out with it.</summary>
 public bool Alive=>game.mech.wake>(game.mech.make.two?.3:1.2);bool woke;
 float gone=99;void Listen(bool live,float dt){
  string id=null;float near=0,clear=620;bool up=game.driving&&Alive;if(up&&!woke&&radio.on&&radio.Q!=null)radio.sign=4.5f;woke=up;if(up&&!flying){var m=game.mech;bool seat=game.view>=3||m.make.two;id=m.make.id;near=seat?1:.85f;clear=seat?22000:10000;}
  else if(!flying&&!game.driving){int k=game.own.FindIndex(o=>o.mech.make.id==radio.car&&o.mech.On);double d=k<0?99:game.DistTo(k);gone+=dt;if(k>=0&&!game.own[k].mech.make.two)near=(float)(.45/(1+d*d/11))*Mathf.Clamp01((60-gone)/6);}if(game.driving)gone=0;
  radio.Feed(live,id,near,clear,volume,dt);
 }
 public void Touch(bool on){if(on==touch||on&&(!game.driving||flying||game.rig.screen==null))return;touch=on;if(on){if(!game.mech.On)Say("Экран включится вместе с двигателем",2.5f);ui.Close();viewWas=game.view;if(game.view!=3){game.view=3;game.yaw=game.c.yaw;game.pit=12*Math.PI/180;game.NewPlace();lean=0;}}else if(viewWas!=3&&game.driving){game.view=viewWas;game.NewPlace();lean=0;}}
 /// <summary>Lamps of parked cars stay on for a while, where the player comes to a place in the dark.</summary>
 void Night(double s){foreach(var o in game.own)o.mech.after=Math.Max(o.mech.after,s);}
 static Game.Shot Bend(Game.Shot a,Game.Shot b,double k){var f=a.f*(1-k)+b.f*k;return new Game.Shot{p=a.p*(1-k)+b.p*k,f=f*(1/f.Length),fov=a.fov+(b.fov-a.fov)*k,focus=a.focus};}
 bool Finger(Vector2 m,out float u,out float v){
  u=v=-1;var f=new Vector3((float)shot.f.x,(float)shot.f.y,(float)shot.f.z);var r=Vector3.Cross(Vector3.up,f).normalized;var h=Vector3.Cross(f,r);float t=Mathf.Tan((float)shot.fov/2);var d=f+r*((m.x/Screen.width*2-1)*t*Screen.width/Screen.height)+h*((1-m.y/Screen.height*2)*t);if(!game.OnScreen(shot.p,new V3(d.x,d.y,d.z),out var a,out var b))return false;u=(float)a;v=(float)b;return true;
 }
 void Fingers(bool play,float dt){
  aim=false;if(test!=null)return;if(!play||flying){if(ui.open)ui.Close();ui.Feed(Vector2.zero,false,controls,dt);controls.panel=controls.touch=loose=false;media.Point(-1,-1,false,false);return;}
  var m=new Vector2(Input.mousePosition.x,Screen.height-Input.mousePosition.y);bool click=Input.GetMouseButtonDown(0),down=Input.GetMouseButton(0),used=ui.Feed(m,click,controls,dt);if(ui.open&&Input.GetKey(KeyCode.Tab))tabT+=dt;else{if(ui.open&&tabT>.4f)ui.LetGo();tabT=0;}controls.panel=ui.open;controls.touch=touch;if(controls.Free!=loose){loose=controls.Free;controls.Lock(!loose);}
  float u=-1,v=-1;bool on=false;if(game.driving&&game.view==3){if(loose)on=!used&&!ui.Under(m)&&Finger(m,out u,out v);else if(Finger(new Vector2(Screen.width/2f,Screen.height/2f),out _,out _)){aim=true;if(click)Touch(true);}}
  media.Point(on?u:-1,v,on&&click,on&&down);
 }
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
 void OnDestroy(){if(I==this)I=null;controls?.Lock(false);view?.Dispose();world?.Dispose();models?.Dispose();textures?.Dispose();maps?.Dispose();media?.Dispose();ui?.Dispose();ink?.Dispose();}
 // ---- for the automatic check
 [NonSerialized] public bool frozen;int dusk=-1;
 [NonSerialized] public object test;[NonSerialized] public bool quiet;public Game.Shot CurrentShot=>shot;public float Clock=>time;
}
