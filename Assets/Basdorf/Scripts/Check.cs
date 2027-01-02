using System;
using System.Collections;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.IO.Compression;
using System.Linq;
using System.Text;
using UnityEngine;
using Debug=UnityEngine.Debug;

/// <summary>
/// Checks the whole game by itself: walks, drives, saves pictures of many places at all times of day, measures the speed, looks for errors.
/// In the editor it starts when a file named "check.txt" lies in the folder Check next to Assets (menu BASDORF, "Проверка"), in the built game with -check and
/// the same file next to the .exe. Results: Check/log.txt, pictures, result.zip.
/// </summary>
public sealed class Check : MonoBehaviour {
 public static string Folder=>Path.Combine(Directory.GetParent(Application.dataPath).FullName,"Check");App a;readonly StringBuilder log=new StringBuilder();int errors,warnings;readonly HashSet<string> seen=new HashSet<string>();
 [RuntimeInitializeOnLoadMethod(RuntimeInitializeLoadType.BeforeSceneLoad)] static void Go(){if(!Application.isEditor&&Array.IndexOf(Environment.GetCommandLineArgs(),"-check")<0||!File.Exists(Path.Combine(Folder,"check.txt")))return;var o=new GameObject("BASDORF check");DontDestroyOnLoad(o);o.AddComponent<Check>();}
 void L(string s){log.AppendLine(s);try{File.WriteAllText(Path.Combine(Folder,"log.txt"),log.ToString());}catch(Exception){}}
 void Heard(string m,string st,LogType t){if(t==LogType.Log)return;if(t==LogType.Warning)warnings++;else errors++;if(seen.Count<60&&seen.Add(m))L("["+t+"] "+m+(t==LogType.Exception?"\n"+st:""));}
 IEnumerator Start(){
  string job=File.ReadAllText(Path.Combine(Folder,"check.txt"));foreach(var f in Directory.GetFiles(Folder,"*.png").Concat(Directory.GetFiles(Folder,"*.jpg")))File.Delete(f);Application.logMessageReceived+=Heard;Application.runInBackground=true;
  L("BASDORF check, "+DateTime.Now.ToString("yyyy-MM-dd HH:mm")+", Unity "+Application.unityVersion+", "+SystemInfo.graphicsDeviceName+" "+SystemInfo.graphicsMemorySize+" MB, "+SystemInfo.graphicsDeviceType+", "+SystemInfo.graphicsDeviceVersion+", colour space "+QualitySettings.activeColorSpace+", screen "+Screen.width+"x"+Screen.height+" "+Screen.fullScreenMode+", monitor "+Display.main.systemWidth+"x"+Display.main.systemHeight+(Application.isBatchMode?", no window":""));
  var w=Stopwatch.StartNew();while(App.I==null)yield return null;a=App.I;a.test=this;if(a.radio)a.radio.keep=false;bool seenLoading=Application.isBatchMode;while(a.state==App.State.Loading){if(!seenLoading&&w.Elapsed.TotalSeconds>.4){seenLoading=true;yield return Screenshot("loading");}if(w.Elapsed.TotalSeconds>240){L("loading takes more than 240 s: "+a.message+" "+a.progress);yield break;}yield return null;}
  L("loading: "+w.Elapsed.TotalSeconds.ToString("0.0")+" s, state "+a.state+", "+a.message);if(a.state==App.State.Failed){End();yield break;}
  foreach(var line in job.Split('\n')){
   var q=line.Trim().Split(' ');if(q.Length<1||q[0]==""||q[0][0]=='#')continue;
   if(q[0]=="quality"){a.SetQuality(int.Parse(q[1]));yield return null;}
   else if(q[0]=="why"){var tx=new StringBuilder("grass around "+q[1]+" "+q[2]+", north up, 1 m:\n");for(int j=8;j>=-8;j--){for(int i=-12;i<=12;i++)tx.Append(a.view.Why(F(q[1])+i,F(q[2])+j));tx.Append('\n');}L(tx.ToString());}
   else if(q[0]=="train"){a.frozen=true;a.life.Hold(int.Parse(q[1]),F(q[2]),q.Length>3);}      // train: track, place of the nose, has it been at the platform
   else if(q[0]=="flow"){a.frozen=true;flow=F(q[1]);}          // seconds the traffic runs before every picture
   else if(q[0]=="live"){a.frozen=false;flow=0;}
   else if(q[0]=="rows")rows=int.Parse(q[1]);                  // pictures in a row before one is saved
   else if(q[0]=="raw")raw=q[1]=="1";                             // light before the film curve, half size, 16 bit floats
   else if(q[0]=="layers")layers=q[1]=="1";                       // save what the picture is made of, too
   else if(q[0]=="parts")yield return Parts(int.Parse(q[1]),int.Parse(q[2]));
   else if(q[0]=="time"){a.view.SetHour(Hour.Any(F(q[1]),q.Length>2?F(q[2]):0,q.Length>3?F(q[3]):0,q.Length>4?F(q[4]):0));yield return null;}        // hour of the day, overcast, rain, fog
   else if(q[0]=="hour"){a.SetHour(int.Parse(q[1]));yield return null;}
   else if(q[0]=="place"){int i=int.Parse(q[1]);yield return Visit(Places.All[i]);yield return Shoot("place"+i.ToString("00")+(q.Length>2?q[2]:""));}
   else if(q[0]=="places"){for(int i=0;i<Places.All.Length;i++){yield return Visit(Places.All[i]);yield return Shoot("place"+i.ToString("00"));}}
   else if(q[0]=="at"){yield return Visit(new Places.Place{name="at",x=F(q[2]),z=F(q[3]),yaw=F(q[4]),up=F(q[5]),eye=true});yield return Shoot(q[1]);}              // at name x z yaw up
   else if(q[0]=="eye"){yield return Visit(new Places.Place{name="eye",x=F(q[2]),z=F(q[4]),yaw=F(q[5]),up=F(q[6]),eye=true});a.fly=new Vector3(F(q[2]),F(q[3]),F(q[4]));a.flying=true;yield return Shoot(q[1]);a.flying=false;}     // eye name x y z yaw up
   else if(q[0]=="car"){yield return Visit(new Places.Place{name="car",x=F(q[2]),z=F(q[3]),yaw=F(q[4]),car=new double[]{F(q[2]),F(q[3]),F(q[4])},eye=false});a.game.driving=true;a.game.view=int.Parse(q[5]);a.game.NewPlace();a.game.pit=(q[5]=="3"?a.game.rig.down:12)*Math.PI/180;yield return Wait(1.2f);yield return Shoot(q[1]);if(!Application.isBatchMode)yield return Screenshot(q[1]+"window");a.game.driving=false;a.game.view=0;}     // car name x z yaw view
   else if(q[0]=="ui"){a.game.driving=true;for(int i=0;i<2;i++){a.ui.Shot(i);Save(a.ui.strip,"strip"+i);}Save(a.ui.gauge,"gauge");for(int i=0;i<5;i++){a.media.page=i;a.media.Draw(a.Clock+20+i*3,(float)a.game.rig.screenW,(float)a.game.rig.screenH,true);Save(a.media.t,"page"+i);}a.media.page=0;a.game.driving=false;}
   else if(q[0]=="look"){double hd=F(q[4])*Math.PI/180;yield return Visit(new Places.Place{name="look",x=F(q[2])+30,z=F(q[3]),yaw=0,car=new double[]{F(q[2]),F(q[3]),F(q[4])},eye=false});var g=a.game;float d=F(q[5]),e=F(q[6]),h=F(q[7]);g.driving=true;g.p.x=g.c.x;g.p.z=g.c.z;a.fly=new Vector3((float)(g.c.x+Math.Sin(hd)*d+Math.Cos(hd)*e),(float)g.c.y+h,(float)(g.c.z+Math.Cos(hd)*d-Math.Sin(hd)*e));a.flying=true;g.yaw=Math.Atan2(g.c.x-a.fly.x,g.c.z-a.fly.z);g.pit=Math.Atan2(h-F(q[8]),Math.Sqrt(d*d+e*e));string o=q.Length>9?q[9]:"";if(o=="parked"){g.driving=false;g.p.x+=25;}yield return Wait(.9f);g.mech.brake=o=="brake"?1:0;yield return Shoot(q[1]);a.flying=false;g.driving=false;}       // look name, car x z yaw, camera ahead, right, up, height it looks at
   else if(q[0]=="lean"){a.game.driving=true;a.game.view=3;a.Touch(true);yield return Wait(1);yield return Shoot(q[1]);a.Touch(false);a.game.driving=false;a.game.view=0;}
   else if(q[0]=="logic"){       // presses everything once in the car that is taken
    var g=a.game;var m=g.mech;var k=a.controls;var W2=new List<string>();void T(string n,bool ok)=>W2.Add((ok?"ok ":"WRONG ")+n);yield return Visit(new Places.Place{name="logic",x=F(q[1]),z=F(q[2]),yaw=F(q[3]),car=new double[]{F(q[1]),F(q[2]),F(q[3])},eye=false});g.p.x=g.c.x+1.6;g.p.z=g.c.z;m.power=Machine.Power.Off;m.blink=0;m.lamps=Machine.Lamps.Off;m.high=false;
    k.Force(Controls.Act.Use);yield return Wait(.3f);T("sits",g.driving);k.Force(Controls.Act.Engine);yield return Wait(1.6f);T("engine "+m.rpm.ToString("0"),m.On&&(m.make.two||m.rpm>500));k.Force(Controls.Act.Left);yield return Wait(.1f);T("left",m.blink==-1);k.Force(Controls.Act.Hazard);yield return Wait(.1f);T("hazard",m.blink==2);k.Force(Controls.Act.Hazard);k.Force(Controls.Act.Lights);yield return Wait(.1f);T("low beam",m.LowOn&&m.blink==0);k.Force(Controls.Act.High);yield return Wait(.1f);T("high beam",m.HighOn!=m.make.two);
    k.Force(Controls.Act.Panel);yield return Wait(.1f);T("panel",a.ui.open);k.Force(Controls.Act.Ok);a.ui.Feed(Vector2.zero,false,k,.016f);T("panel stops the engine",!m.On);T("radio of "+a.radio.stations.Count+" stations, on "+a.radio.on,a.radio.stations.Count>0);a.ui.Close();
    k.radio=true;yield return Wait(.45f);bool wh=a.wave.open;k.pull=new Vector2(.9f,-.4f);yield return Wait(.45f);int pk=a.wave.pick;string heard=a.radio.Q.name;k.radio=false;yield return Wait(.2f);T("radio wheel: "+pk+", "+heard,wh&&!a.wave.open&&a.radio.on&&a.radio.at==pk);int pw=a.radio.at;k.radio=true;yield return null;yield return null;k.radio=false;yield return Wait(.2f);T("short press: "+a.radio.Q.name,a.radio.at!=pw||a.radio.stations.Count<2);a.radio.Tune(0);a.ui.Close();
    k.Force(Controls.Act.Touch);yield return Wait(.8f);T("touch screen",a.touch!=m.make.two);if(!m.make.two){a.media.page=0;a.media.Point(.06f,m.make.simple?.35f:.5f,true,true);a.media.Draw(a.Clock+99,(float)g.rig.screenW,(float)g.rig.screenH,true);T("finger: page "+a.media.page,a.media.page==(m.make.simple?1:3));a.media.Point(-1,-1,false,false);a.media.page=0;a.Touch(false);}else{m.mode=0;k.Force(Controls.Act.Up);yield return Wait(.1f);T("mode "+Machine.Modes[m.mode],m.mode==1);k.Force(Controls.Act.Down);yield return Wait(.1f);T("mode "+Machine.Modes[m.mode],m.mode==0);}
    m.Start();yield return Wait(1.5f);g.wish.y=1;g.wish.run=true;double top=0;int gear=0;for(float e=Time.realtimeSinceStartup+6.5f;Time.realtimeSinceStartup<e;){top=Math.Max(top,g.c.v);gear=Math.Max(gear,m.gear);yield return null;}g.view=3;g.NewPlace();yield return null;yield return Shoot("speed"+a.game.now);T("drives "+(top*3.6).ToString("0")+" km/h, gear "+gear+", "+m.rpm.ToString("0")+" rpm",top>(m.make.two?3.9:12));g.wish.y=-1;yield return Wait(4);g.wish.y=0;g.wish.run=false;yield return Wait(.6f);T("stands "+g.c.v.ToString("0.0"),Math.Abs(g.c.v)<4);g.c.vx=g.c.vz=g.c.v=0;int was=g.now;a.Swap();yield return Wait(.2f);{string why="";if(g.now==was)foreach(double u in g.own[(was+1)%g.own.Count].mech.make.round){double X=g.c.x+Math.Sin(g.c.yaw)*u,Z=g.c.z+Math.Cos(g.c.yaw)*u,Y=g.S.Ground(X,Z),r=.1;while(r<3&&g.S.Free(X,Z,r,Y+.25,Y+1.4))r+=.05;why+=" "+X.ToString("0.0")+"/"+Z.ToString("0.0")+"/"+Y.ToString("0.00")+" free "+r.ToString("0.00");}if(why!="")W2.Add(a.Hint+", speed "+g.c.v.ToString("0.00")+", driving "+g.driving+why);}T("other vehicle "+g.mech.make.name,g.own.Count<2||g.now!=was);g.c.vx=g.c.vz=g.c.v=0;k.Force(Controls.Act.Use);yield return Wait(.3f);T("gets out",!g.driving);k.Force(Controls.Act.Bring);yield return Wait(.3f);T("call: "+g.Dist.ToString("0")+" m",true);L(string.Join("\n",W2));}
   else if(q[0]=="radio"){       // every station once, the wheel, the order, the sound from outside
    var g=a.game;var r=a.radio;var W3=new List<string>();yield return Visit(new Places.Place{name="radio",x=F(q[1]),z=F(q[2]),yaw=F(q[3]),car=new double[]{F(q[1]),F(q[2]),F(q[3])},eye=false});g.driving=true;g.view=3;g.mech.power=Machine.Power.Run;r.SetVolume(.6f);yield return Wait(1);
    for(int i=0;i<r.stations.Count;i++){var st=r.stations[i];var was=st.pos;var iw=st.Now;r.Tune(i);float t0=Time.realtimeSinceStartup;int n=0;float first=-1,worst=0;for(float e=t0+4;Time.realtimeSinceStartup<e;){worst=Mathf.Max(worst,Time.unscaledDeltaTime);if(first<0&&r.Playing&&r.Loud()>.004f)first=Time.realtimeSinceStartup-t0;n++;yield return null;}W3.Add(st.name+" ("+st.items.Count+"): "+st.Now.title+" at "+(was/60).ToString("0.0")+" -> "+(st.pos/60).ToString("0.00")+" of "+(st.Now.length/60).ToString("0")+" min, same "+(iw==st.Now)+", heard after "+first.ToString("0.00")+" s, loud "+r.Loud().ToString("0.000")+", slowest picture "+(worst*1000).ToString("0")+" ms");}
    r.Tune(0);var h=r.Q;string order=h.Now.title;for(int i=0;i<9;i++){r.Skip();order+=" | "+h.Now.title;yield return null;}W3.Add("order: "+order);yield return Wait(2);W3.Add("after skipping: "+h.Now.title+" "+(h.pos/60).ToString("0.0")+" min, loud "+r.Loud().ToString("0.000"));
    h.pos=h.Now.length-6;a.radio.Off();yield return Wait(1);r.Tune(0);var bf=h.Now;yield return Wait(7);W3.Add("end of a piece: "+bf.title+" -> "+h.Now.title+", "+h.pos.ToString("0.0")+" s, loud "+r.Loud().ToString("0.000"));
    a.wave.Open();a.controls.wheel=true;a.controls.pull=new Vector2(0,.9f);for(int i=0;i<30;i++){a.wave.Wheel();yield return null;}a.media.page=0;a.media.Draw(a.Clock+9,(float)g.rig.screenW,(float)g.rig.screenH,true);a.media.Draw(a.Clock+99,(float)g.rig.screenW,(float)g.rig.screenH,true);a.wave.Sign();Save(a.wave.dial,"dial");Save(a.wave.sign,"sign");Save(a.media.t,"screen");a.wave.open=false;
    g.mech.power=Machine.Power.Run;a.controls.Force(Controls.Act.Use);yield return Wait(2);W3.Add("outside, "+g.Dist.ToString("0.0")+" m, driving "+g.driving+", engine "+g.mech.power+": loud "+r.Loud().ToString("0.000")+", playing "+r.Playing);g.driving=false;L(string.Join("\n",W3));}
   else if(q[0]=="screens"){       // every page of the screen of the car, seen from the seat and as a picture
    var g=a.game;yield return Visit(new Places.Place{name="screens",x=F(q[2]),z=F(q[3]),yaw=F(q[4]),car=new double[]{F(q[2]),F(q[3]),F(q[4])},eye=false});g.driving=true;g.view=3;g.mech.power=Machine.Power.Run;a.media.always=true;float slow=0;a.radio.Tune(0);g.c.st=q.Length>5?F(q[5]):0;
    foreach(int i in g.mech.make.simple?new[]{0,1}:new[]{5,6,7,3,0}){a.media.page=i;for(int j=0;j<40;j++){if(q.Length>5)g.c.st=F(q[5]);a.media.Draw(a.Clock+9+j,(float)g.rig.screenW,(float)g.rig.screenH,true);yield return null;if(j==9)slow=0;slow+=Time.unscaledDeltaTime;}L("page "+i+": "+(slow/31*1000).ToString("0.0")+" ms a picture"+(a.cams!=null?", cameras "+a.cams.Length:""));Save(a.media.t,q[1]+i);}
    a.media.page=g.mech.make.simple?0:6;a.Touch(true);yield return Wait(1.2f);yield return Shoot(q[1]+"lean");a.Touch(false);a.media.page=0;a.media.always=false;a.ui.Shot(0);Save(a.ui.strip,q[1]+"strip");Save(a.ui.gauge,q[1]+"gauge");g.driving=false;g.view=0;}
   else if(q[0]=="paint")for(int i=0;i<a.game.own.Count;i++)a.game.own[i].mech.paint=int.Parse(q[1]);
   else if(q[0]=="wet"){       // wet name x z yaw seconds view breath: the windows in the rain
    var g=a.game;yield return Visit(new Places.Place{name="wet",x=F(q[2]),z=F(q[3]),yaw=F(q[4]),car=new double[]{F(q[2]),F(q[3]),F(q[4])},eye=false});g.driving=true;g.view=int.Parse(q[6]);g.NewPlace();g.pit=(g.view==3?g.rig.down:10)*Math.PI/180;g.mech.power=Machine.Power.Run;g.mech.fan=2;yield return Wait(F(q[5]));g.mech.mist=g.mech.mistR=F(q[7]);yield return null;for(float e=Time.realtimeSinceStartup+2;Time.realtimeSinceStartup<e&&!(g.mech.wiping&&g.mech.wipeT>g.mech.wipeHalf*1.25f&&g.mech.wipeT<g.mech.wipeHalf*1.5f);)yield return null;L("water "+g.mech.wet.ToString("0.00")+", breath "+g.mech.mist.ToString("0.00")+", wipers "+g.mech.wiping+" "+g.mech.wipeT.ToString("0.00"));yield return Shoot(q[1]);g.driving=false;g.view=0;}
   else if(q[0]=="slide"){       // slide name x z yaw: hand brake and steering at speed
    var g=a.game;yield return Visit(new Places.Place{name="slide",x=F(q[2]),z=F(q[3]),yaw=F(q[4]),car=new double[]{F(q[2]),F(q[3]),F(q[4])},eye=false});g.driving=true;g.view=0;g.mech.power=Machine.Power.Run;g.wish.y=1;g.wish.run=true;yield return Wait(4.5f);double v0=g.c.v;g.wish.y=0;g.wish.x=.75;g.wish.hand=true;yield return Wait(.95f);L("slides from "+(v0*3.6).ToString("0")+" km/h, marks "+a.tyres.Marks+", smoke "+a.tyres.Smoke);yield return Shoot(q[1]);g.wish.hand=false;g.wish.x=0;g.wish.run=false;g.driving=false;}
   else if(q[0]=="ride"){       // scooter: each mode at full speed, a bend, stop, step off
    var g=a.game;var m=g.mech;yield return Visit(new Places.Place{name="ride",x=F(q[1]),z=F(q[2]),yaw=F(q[3]),car=new double[]{F(q[1]),F(q[2]),F(q[3])},eye=false});g.driving=true;g.view=0;m.power=Machine.Power.Run;
    for(int i=0;i<3;i++){m.mode=i;g.c=new Game.Car{x=F(q[1]),z=F(q[2]),yaw=F(q[3])*Math.PI/180};g.Settle(g.c,m.make);g.wish.y=1;double t0=-1,b=Time.realtimeSinceStartup;for(float e=Time.realtimeSinceStartup+9;Time.realtimeSinceStartup<e;){if(t0<0&&g.c.v*3.6>m.TopSpeed*.95)t0=Time.realtimeSinceStartup-b;yield return null;}L(Machine.Modes[i]+": "+(g.c.v*3.6).ToString("0.0")+" km/h, 95 % after "+t0.ToString("0.0")+" s, battery "+(m.fuel*100).ToString("0.0"));}
    g.wish.x=.5;yield return Wait(1.2f);L("bend: lean "+(g.c.rol*57.3).ToString("0")+" degrees, "+(g.c.v*3.6).ToString("0")+" km/h");yield return Shoot("bend");g.wish.x=0;g.wish.y=-1;yield return Wait(2);g.wish.y=0;L("stands "+g.c.v.ToString("0.00"));g.c.v=g.c.vx=g.c.vz=0;a.controls.Force(Controls.Act.Use);yield return Wait(.3f);L("stepped off "+!g.driving);a.Call(g.now);yield return Wait(.2f);L("called, "+g.Dist.ToString("0.0")+" m");m.power=Machine.Power.Run;m.lamps=Machine.Lamps.Low;m.mode=2;m.blink=-1;m.lit=true;g.driving=true;g.c.v=8.3;a.ui.Shot(0);a.media.Draw(a.Clock+9,(float)g.rig.screenW,(float)g.rig.screenH,true);Save(a.ui.gauge,"gauge");Save(a.ui.strip,"strip");Save(a.media.bar,"bar");g.c.v=0;g.driving=false;}
   else if(q[0]=="take"){a.game.driving=false;a.game.Take(int.Parse(q[1]));for(int i=0;i<a.game.own.Count;i++)if(i!=a.game.now)a.game.own[i].c=new Game.Car{x=-9000-i*50,z=-9000};a.game.c.x=a.game.p.x+3;a.game.c.z=a.game.p.z;L("car "+a.game.mech.make.name);}
   else if(q[0]=="lights"){var m=a.game.mech;m.power=Machine.Power.Run;m.rpm=F(q[1]);m.lamps=q[2]=="1"?Machine.Lamps.Low:Machine.Lamps.Off;m.high=q[3]=="1";m.blink=int.Parse(q[4]);m.lit=m.blink!=0;m.beat=.1;m.power=Machine.Power.Run;a.media.Draw(a.Clock+9,(float)a.game.rig.screenW,(float)a.game.rig.screenH,true);}
   else if(q[0]=="body"){yield return Visit(new Places.Place{name="body",x=F(q[2]),z=F(q[3]),yaw=F(q[4]),eye=false});a.game.view=0;a.game.NewPlace();yield return Wait(1);yield return Shoot(q[1]);}
   else if(q[0]=="menu"){a.hud.page=int.Parse(q[1]);a.Pause();yield return Wait(.4f);yield return Screenshot("menu"+q[1]);a.hud.page=0;a.state=App.State.Play;}
   else if(q[0]=="map"){
    if(Application.isBatchMode){a.maps.All();a.maps.Big(1600,900,1.4f,a.Me,false);Save(a.maps.big,"map");a.maps.Center(a.Me);a.maps.Big(1600,900,1.4f,a.Me,false);Save(a.maps.big,"mapnear");a.maps.All();a.maps.Mini(452,452,2,a.Me,false);Save(a.maps.mini,"mapsmall");}
    else{a.OpenMap();yield return Wait(.5f);yield return Screenshot("map");a.CloseMap();}}
   else if(q[0]=="hud"){yield return Wait(.5f);yield return Screenshot("hud"+(q.Length>1?q[1]:""));}
   else if(q[0]=="speed")yield return Speed(q.Length>1?float.Parse(q[1]):4);
   else if(q[0]=="render")yield return Render(int.Parse(q[1]),int.Parse(q[2]));
   else if(q[0]=="drive")yield return Drive(F(q[1]),F(q[2]),F(q[3]),F(q[4]));
   else if(q[0]=="forget"){for(int i=1;i<q.Length;i++)PlayerPrefs.DeleteKey("bf."+q[i]);PlayerPrefs.Save();}                // saved settings: quality hour sharp volume vsync fps place drove sens zoom flip follow
   else if(q[0]=="size"){Screen.SetResolution(int.Parse(q[1]),int.Parse(q[2]),false);yield return Wait(1);}
   if(a.state==App.State.Failed){L("FAILED "+a.message);break;}
  }
  End();
 }
 static float F(string s)=>float.Parse(s,System.Globalization.CultureInfo.InvariantCulture);
 void End(){L("errors "+errors+", warnings "+warnings+"\nDONE");
  try{var z=Path.Combine(Folder,"result.zip");File.Delete(z);using(var f=new FileStream(z,FileMode.Create))using(var q=new ZipArchive(f,ZipArchiveMode.Create))foreach(var n in Directory.GetFiles(Folder)){if(n.EndsWith(".zip"))continue;using(var t=q.CreateEntry(Path.GetFileName(n),System.IO.Compression.CompressionLevel.Fastest).Open())using(var r=new FileStream(n,FileMode.Open,FileAccess.Read,FileShare.ReadWrite))r.CopyTo(t);}}catch(Exception x){Debug.LogException(x);}try{File.Delete(Path.Combine(Folder,"check.txt"));}catch(Exception){}
#if UNITY_EDITOR
  UnityEditor.EditorApplication.isPlaying=false;
#else
  Application.Quit();
#endif
 }
 IEnumerator Wait(float s){float t=Time.realtimeSinceStartup+s;while(Time.realtimeSinceStartup<t)yield return null;}
 float flow;
 IEnumerator Visit(Places.Place p){yield return Visit0(p);if(flow>0){var s=a.CurrentShot;a.life.Flow(flow,a.game,a.signals,s.p,s.f,a.view.hour.dark>.25f,(x,z)=>a.world.Ready(x,z,1));L("cars "+a.life.autos.Count+", gates "+a.life.gates[0].down.ToString("0.00")+" "+a.life.gates[1].down.ToString("0.00"));yield return null;yield return null;}}
 IEnumerator Visit0(Places.Place p){var w=Stopwatch.StartNew();a.Run(a.Go(p,false));yield return null;while(a.veil&&a.state!=App.State.Failed)yield return null;a.state=App.State.Play;double ms=w.Elapsed.TotalMilliseconds;float end=Time.realtimeSinceStartup+6;while(Time.realtimeSinceStartup<end&&!(a.world.Ready(p.x,p.z,a.view.q.near-10)&&a.world.FineReady(p.x,p.z,a.view.q.yards-10)))yield return null;yield return Wait(.25f);L(p.name+": "+ms.ToString("0")+" ms until walking, "+w.Elapsed.TotalSeconds.ToString("0.0")+" s until everything is there, draws "+a.view.draws+", things "+a.view.instances+", y "+a.game.p.y.ToString("0.00"));}
 /// <summary>One view many times in a row, so that the mean over time, the light from wall to wall and the brightness have settled.</summary>
 IEnumerator Shoot(string name){
  yield return null;int W=1600,H=900;var rt=new RenderTexture(W,H,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);rt.Create();var g=a.game;var s=a.CurrentShot;var who=g.driving||a.flying?(Vector3?)null:new Vector3((float)g.p.x,(float)g.p.y,(float)g.p.z);a.view.Refresh();
  for(int i=0;i<rows;i++)Graphics.ExecuteCommandBuffer(a.view.Frame(s,a.Clock+i*.016f,.016f,W,H,g,a.signals,rt,true,who));
  var old=RenderTexture.active;RenderTexture.active=rt;var t=new Texture2D(W,H,TextureFormat.RGB24,false);t.ReadPixels(new Rect(0,0,W,H),0,0);t.Apply();RenderTexture.active=old;File.WriteAllBytes(Path.Combine(Folder,name+".jpg"),t.EncodeToJPG(90));var p=t.GetPixels32();long sum=0;int dark=0;for(int i=0;i<p.Length;i+=97){int v=p[i].r+p[i].g+p[i].b;sum+=v;if(v<12)dark++;}L("picture "+name+": mean "+(sum*97/3/p.Length)+", black "+(dark*9700L/p.Length)+" %, "+a.view.Say());Destroy(t);rt.Release();Destroy(rt);
  if(raw){var q=new RenderTexture(800,450,0,RenderTextureFormat.ARGBHalf);q.Create();Graphics.Blit(a.view.Light,q);RenderTexture.active=q;var f=new Texture2D(800,450,TextureFormat.RGBAHalf,false);f.ReadPixels(new Rect(0,0,800,450),0,0);f.Apply();RenderTexture.active=null;File.WriteAllBytes(Path.Combine(Folder,name+".half"),f.GetRawTextureData());Destroy(f);q.Release();Destroy(q);}
  if(layers)foreach(var (n,b,k) in a.view.Layers()){if(!b)continue;var q=new RenderTexture(b.width,b.height,0,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);q.Create();a.view.Show(b,q,k);Save(q,name+"-"+n);q.Release();Destroy(q);}
 }
 int rows=28;bool layers,raw;
 void Save(RenderTexture r,string name){var old=RenderTexture.active;RenderTexture.active=r;var t=new Texture2D(r.width,r.height,TextureFormat.RGB24,false);t.ReadPixels(new Rect(0,0,r.width,r.height),0,0);t.Apply();RenderTexture.active=old;File.WriteAllBytes(Path.Combine(Folder,name+".jpg"),t.EncodeToJPG(90));Destroy(t);}
 IEnumerator Screenshot(string name){yield return new WaitForEndOfFrame();var t=ScreenCapture.CaptureScreenshotAsTexture();File.WriteAllBytes(Path.Combine(Folder,name+".jpg"),t.EncodeToJPG(88));Destroy(t);}
 /// <summary>Time of a picture with everything in view, without waiting for the screen.</summary>
 IEnumerator Speed(float s){int v=QualitySettings.vSyncCount,f=Application.targetFrameRate;QualitySettings.vSyncCount=0;Application.targetFrameRate=-1;yield return Wait(.5f);var l=new List<float>();float end=Time.realtimeSinceStartup+s;double cpu=0;int n=0;while(Time.realtimeSinceStartup<end){yield return null;l.Add(Time.unscaledDeltaTime*1000);FrameTimingManager.CaptureFrameTimings();var ft=new FrameTiming[1];if(FrameTimingManager.GetLatestTimings(1,ft)==1&&ft[0].gpuFrameTime>0){cpu+=ft[0].gpuFrameTime;n++;}a.game.TurnBy(.01,0);}QualitySettings.vSyncCount=v;Application.targetFrameRate=f;l.Sort();L("speed, quality "+a.quality+", "+Hour.All[a.hour].name+", "+Screen.width+"x"+Screen.height+": "+(1000/l.Average()).ToString("0")+" pictures/s, middle "+l[l.Count/2].ToString("0.0")+" ms, slowest 1 % "+l[l.Count*99/100].ToString("0.0")+" ms, longest "+l[l.Count-1].ToString("0.0")+" ms"+(n>0?", graphics card "+(cpu/n).ToString("0.0")+" ms":"")+", draws "+a.view.draws);}
 /// <summary>Time that the graphics card needs for the steps of a picture.</summary>
 IEnumerator Parts(int W,int H){
  yield return null;var rt=new RenderTexture(W,H,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);rt.Create();var sum=new Dictionary<string,(double t,int n)>();var order=new List<string>();a.view.measure=true;
  for(int i=0;i<60;i++){Graphics.ExecuteCommandBuffer(a.view.Frame(a.CurrentShot,a.Clock+i*.016f,.016f,W,H,a.game,a.signals,rt,true,null));yield return null;if(i<16)continue;foreach(var (n,t) in a.view.Times()){if(!sum.TryGetValue(n,out var o))order.Add(n);sum[n]=(o.t+t,o.n+1);}}
  a.view.measure=false;rt.Release();Destroy(rt);double all=0;var w=new StringBuilder();foreach(var n in order){double t=sum[n].t/Math.Max(1,sum[n].n);all+=t;w.Append(", "+n+" "+t.ToString("0.00"));}L("steps "+W+"x"+H+", quality "+a.quality+": together "+all.ToString("0.0")+" ms"+w);
 }
 /// <summary>Time of a picture of a given size without a window: processor and graphics card one after the other, so a real picture is faster.</summary>
 IEnumerator Render(int W,int H){
  yield return null;var rt=new RenderTexture(W,H,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB);rt.Create();var t=new Texture2D(1,1,TextureFormat.RGB24,false);var g=a.game;double cpu=0,all=0;int n=0;var shot=a.CurrentShot;var w=new Stopwatch();
  for(int i=0;i<70;i++){w.Restart();var c=a.view.Frame(shot,a.Clock+i*.016f,.016f,W,H,g,a.signals,rt,true,null);Graphics.ExecuteCommandBuffer(c);double x=w.Elapsed.TotalMilliseconds;RenderTexture.active=rt;t.ReadPixels(new Rect(0,0,1,1),0,0);RenderTexture.active=null;double y=w.Elapsed.TotalMilliseconds;if(i>=10){cpu+=x;all+=y;n++;}}
  L("render "+W+"x"+H+", quality "+a.quality+", "+Hour.All[a.hour].name+": "+(all/n).ToString("0.0")+" ms together, processor "+(cpu/n).ToString("0.0")+" ms, draws "+a.view.draws+", things "+a.view.instances+", memory of the graphics card "+UnityEngine.Profiling.Profiler.GetAllocatedMemoryForGraphicsDriver()/1048576+" MB, C# "+GC.GetTotalMemory(false)/1048576+" MB");Destroy(t);rt.Release();Destroy(rt);
 }
 /// <summary>Drives along the navigation from one place to another and notes jolts of the picture while the map loads.</summary>
 IEnumerator Drive(float x,float z,float X,float Z){
  yield return Visit(new Places.Place{name="drive",x=x,z=z,yaw=0,car=new double[]{x,z,0},eye=false});var g=a.game;var r=new Route(Pak.Read("nav"));var w=r.Search(x,z,X,Z);if(w==null){L("drive: no way");yield break;}g.driving=true;g.view=0;g.c.x=w[0][0];g.c.z=w[0][1];g.c.y=a.solid.Ground(g.c.x,g.c.z);g.c.yaw=Math.Atan2(w[6][0]-w[0][0],w[6][1]-w[0][1]);g.NewPlace();int at=0,jolts=0,n=0;float worst=0,still=0,end=Time.realtimeSinceStartup+120;double far=0;QualitySettings.vSyncCount=0;
  while(Time.realtimeSinceStartup<end&&at<w.Count-4){
   int b=at;double d=1e9;for(int i=at;i<Math.Min(w.Count,at+30);i++){double q=Math.Sqrt((w[i][0]-g.c.x)*(w[i][0]-g.c.x)+(w[i][1]-g.c.z)*(w[i][1]-g.c.z));if(q<d){d=q;b=i;}}at=b;int k=Math.Min(w.Count-1,at+4+(int)(Math.Abs(g.c.v)*.35));double t=Game.Wrap(Math.Atan2(w[k][0]-g.c.x,w[k][1]-g.c.z)-g.c.yaw);g.wish.x=Math.Max(-1,Math.Min(1,t*2.2));double want=Math.Abs(t)>.5?5:Math.Abs(t)>.2?9:14;g.wish.y=g.c.v<want?1:g.c.v>want+2?-1:0;
   if(still>2){g.c.x=w[k][0];g.c.z=w[k][1];g.c.y=a.solid.Ground(g.c.x,g.c.z);still=0;L("drive: stuck at "+w[at][0].ToString("0")+" "+w[at][1].ToString("0"));}if(Math.Abs(g.c.v)<.4)still+=Time.unscaledDeltaTime;else still=0;
   yield return null;float ms=Time.unscaledDeltaTime*1000;n++;if(ms>34)jolts++;worst=Mathf.Max(worst,ms);far+=Math.Abs(g.c.v)*Time.unscaledDeltaTime;
  }
  g.wish.x=g.wish.y=0;g.driving=false;QualitySettings.vSyncCount=a.vsync?1:0;L("drive: "+far.ToString("0")+" m, "+n+" pictures, longer than 34 ms: "+jolts+", longest "+worst.ToString("0")+" ms, reached "+(at>=w.Count-4));
 }
}
