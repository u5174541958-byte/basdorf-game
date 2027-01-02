using System;
using System.Collections.Generic;

/// <summary>One kind of car: sizes in metres from the middle between the axles, engine, gearbox, tyres.</summary>
public sealed class Make {
 public string id,name,plate="";
 /// <summary>L wheelbase, Rear and Front the axles, nose and tail the ends of the body, WheelF and WheelR half the height of a tyre, trackF and trackR half the distance of the wheels.</summary>
 public double L=3.175,Rear=-1.587,Front=1.588,nose=2.49,tail=-2.55,Wide=1.94,WheelF=.344,WheelR=.344,trackF=.80,trackR=.808,high=1.44;
 /// <summary>Four circles against walls: places along the car and their size.</summary>
 public double[] round={1.65,.55,-.65,-1.95};public double roundR=.93;
 /// <summary>Simple drive of the first edition (Mercedes) or engine, gearbox and tyres by calculation.</summary>
 public bool simple=true;
 public double mass=1760,drag=.42,grip=.92,soft=.62,brake=8.6,hand=4.6,quick=9,steer=33,lean=1,idle=650,red=6200,limit=6500,change=.45,start=1.15,tank=90,thirst=1.25;
 public double[] turns={1000,3750,5000,6500},force={300,455,420,330},gears={3.87,2.25,1.44,1};public double back=5.59,final=2.47;
 public int cylinders=8;public bool led;
 /// <summary>two: two wheels in a row with an electric motor. beam: how strong the headlamp is, 1 = a car.</summary>
 public bool two;public double beam=1;
 public static readonly Make Scooter=new Make{id="scooter",name="Электросамокат",two=true,simple=false,led=true,beam=.30,L=.91,Front=.455,Rear=-.455,nose=.60,tail=-.62,Wide=.50,WheelF=.1305,WheelR=.1305,trackF=0,trackR=0,high=1.2,round=new[]{.42,-.42},roundR=.25,mass=95,tank=1,start=.35};
  /// <summary>Upright line around which the front doors turn: distance from the middle, metres ahead.</summary>
 public double[] hinge;
 public static readonly Make Mercedes=new Make{id="mercedes",name="Mercedes 560 SEL",hinge=new[]{.90,.80}};
 /// <summary>911 Carrera S of 2015: 3.8 litres, 400 hp at 7400, 440 Nm at 5600, seven gears with two clutches, 20 inch wheels.</summary>
 public static readonly Make Porsche=new Make{
  id="porsche",name="Porsche 911 Carrera S",hinge=new[]{.86,.70},L=2.45,Rear=-1.225,Front=1.225,nose=2.22,tail=-2.27,Wide=1.808,WheelF=.340,WheelR=.3425,trackF=.769,trackR=.758,high=1.295,round=new[]{1.42,.48,-.48,-1.44},roundR=.87,simple=false,
  mass=1490,drag=.425,grip=1.06,soft=.55,brake=11.6,hand=5.2,quick=13,steer=35,lean=.55,idle=750,red=7800,limit=7900,change=.11,start=.80,tank=64,thirst=1,
  turns=new double[]{600,1000,2000,3000,4000,5000,5600,6500,7400,7900},force=new double[]{160,260,330,368,398,428,440,424,380,330},gears=new[]{3.91,2.29,1.65,1.30,1.08,.88,.62},back=3.55,final=3.44,cylinders=6,led=true};
 public double Torque(double rpm){if(rpm<=turns[0])return force[0]*Math.Max(0,rpm/turns[0]);for(int i=1;i<turns.Length;i++)if(rpm<turns[i])return force[i-1]+(force[i]-force[i-1])*(rpm-turns[i-1])/(turns[i]-turns[i-1]);return force[force.Length-1];}
}

/// <summary>Everything in a car that can be switched on, runs, gets warm or is used up: engine, gearbox, lamps, indicators, horn, trip. No Unity types.</summary>
public sealed class Machine {
 public enum Power {Off,Crank,Run}
 public Make make;public Power power;public double rpm,throttle,crank,load;
 /// <summary>gear -1 back, 0 none, 1 and up; auto: the gearbox decides, else Up and Down; sport: later changes, firmer, louder.</summary>
 public int gear;public bool auto=true,sport;public double shift,pop;double held;
 public enum Lamps {Auto,Off,Park,Low}
 /// <summary>New car: speed that is held and the highest one in metres per second, 0 none; open exhaust, wing kept up, colour of the lights in the cabin, heaters 0 to 3, air.</summary>
 public double cruise,limit;public bool loud,wing,air=true,inner,glassF,glassR,sync=true;public int glow=2,seatL,seatR,coolL,coolR,hands,fan=2;public float tempL=21,tempR=21;
 public static readonly (string name,uint c)[] Glow={("Выкл",0),("Белый",0xdfe9ff),("Синий",0x3f7dff),("Красный",0xff3b30),("Мятный",0x4fe8c0),("Фиолетовый",0xa35bff),("Янтарь",0xff9a3c)};
 /// <summary>Dents: place, push and reach in metres of the car, how scratched.</summary>
 public struct Dint {public V3 p,d;public double r,s;}public readonly List<Dint> dents=new List<Dint>();
 public void Hit(V3 p,V3 d,double v){
  double deep=Math.Min(.14,.012*(v-1.2)),r=.26+Math.Min(.34,v*.03);if(deep<=.004)return;for(int i=0;i<dents.Count;i++){var q=dents[i];if((q.p-p).Length>.34)continue;double l=Math.Min(.17,q.d.Length+deep*.6);q.d=d*l;q.r=Math.Max(q.r,r);q.s=Math.Min(1,q.s+.3);dents[i]=q;return;}
  if(dents.Count>=10)dents.RemoveAt(0);dents.Add(new Dint{p=p,d=d*deep,r=r,s=Math.Min(1,.35+v*.06)});
 }
 /// <summary>Windows: water on them, breath in front and elsewhere, 0 to 1. Wipers 0 off, 1 by themselves, 2 slow, 3 fast. Colour of the body, 0 as it came.</summary>
 public float wet,mist,mistR,wipeT,wipeHalf=.6f,wipeC=2;public int wipers=1,paint;public bool wiping;public static readonly string[] Wipers={"Выключены","Авто","Медленно","Быстро"};
 public static readonly (string name,uint c)[] Paints={("Заводской",0),("Белый",0xe9eae7),("Чёрный",0x0a0b0d),("Графит",0x33383d),("Серебро",0xaab0b6),("Красный",0xa30f18),("Синий",0x12358c),("Бирюзовый",0x1293a8),("Жёлтый",0xe3a800),("Зелёный",0x0e4630),("Оранжевый",0xd44a08),("Фиолетовый",0x462680)};
 void Stroke(float rain){bool auto=wipers==1;wipeHalf=wipers==3||auto&&rain>.8f?.42f:.62f;wipeC=2*wipeHalf+(wipers==2?1.1f:auto?Math.Max(0,(1-rain*1.3f)*4):0);}
 /// <summary>sit: somebody breathes inside. Without the blower the windows mist over in the rain; the old car has an automatic heater.</summary>
 public void Windows(float dt,float rain,bool sit,double v){
  if(make.two)return;wet=rain>wet?Math.Min(rain,wet+dt*.4f):Math.Max(rain,wet-dt*(v>12?.10f:.035f));bool want=power!=Power.Off&&(wipers>1||wipers==1&&rain>.04f);if(wiping){wipeT+=dt;if(wipeT>=wipeC){if(want){wipeT-=wipeC;Stroke(rain);}else wiping=false;}}else if(want){wiping=true;wipeT=0;Stroke(rain);}
  if(make.simple){if(mist>.5f)glassF=true;else if(mist<.04f)glassF=false;if(mistR>.5f)glassR=true;else if(mistR<.04f)glassR=false;}bool on=power==Power.Run;float damp=rain>.05f&&sit?.011f+.022f*rain:-.012f,dry=on?fan*.0052f+(air?.010f:0):0;
  mist=Math.Max(0,Math.Min(.86f,mist+dt*(damp-dry-(on&&glassF?.17f:0))));mistR=Math.Max(0,Math.Min(.9f,mistR+dt*(damp-dry*.7f-(on&&glassR?.11f:0))));
 }
 /// <summary>Seconds since the engine runs and since it stopped: screen and radio wake up with it and go dark with it.</summary>
 public double wake,asleep=9;public static bool instant;
 public Lamps lamps;public bool high,fog,dusk,cabin;
 /// <summary>-1 left, 1 right, 2 all; lit: the lamps of the indicator burn at this moment.</summary>
 public int blink;public bool lit;public double beat;double swing,turned;public int ticks;
 public bool horn;public double brake,reverse;
 public double fuel,oil=14,water=14,volts=12.5,km=48211,trip,tripTime,used,top;
 public Machine(Make m){make=m;rpm=0;fuel=m.tank*.72;if(m==Make.Mercedes)km=187340;}
 public bool On=>power==Power.Run;
 /// <summary>The driver changes the gears.</summary>
 public bool Manual=>!auto&&!make.simple&&!make.two;
 /// <summary>Scooter: 0 Eco, 1 Drive, 2 Sport, and how fast each of them goes.</summary>
 public int mode=1;public static readonly string[] Modes={"ECO","DRIVE","SPORT"};public double TopSpeed=>mode==0?15:mode==1?25:30;public void Mode(int d){mode=(mode+d+3)%3;}
 public bool LowOn=>lamps==Lamps.Low||lamps==Lamps.Auto&&dusk&&(power!=Power.Off||after>0);
 public bool HighOn=>high&&LowOn;
 /// <summary>Daytime lamps: only where the car has them, while the engine runs.</summary>
 public bool DayOn=>make.led&&On&&lamps!=Lamps.Off;
 public bool ParkOn=>LowOn||lamps==Lamps.Park;public bool FogOn=>fog&&ParkOn;
 public bool Left=>lit&&(blink==-1||blink==2);public bool Right=>lit&&(blink==1||blink==2);
 /// <summary>Seconds the lamps of an automatic switch stay on after the engine stops.</summary>
 public double after;

 public void Start(){if(power==Power.Off&&fuel>0){power=Power.Crank;crank=0;}}
 public void Stop(){if(power==Power.Off)return;power=Power.Off;after=20;gear=0;sportOnce=false;}
 public void Key(){if(power==Power.Off)Start();else Stop();}
 public void Blink(int side){blink=blink==side?0:side;beat=0;lit=blink!=0;swing=turned=0;if(blink!=0)ticks++;}
 public void NextLamps(int d=1){lamps=(Lamps)(((int)lamps+d+4)%4);if(!LowOn)high=false;}
 /// <summary>The key for the lamps: on or off, whatever the switch says.</summary>
 public void ToggleLow(){lamps=LowOn?Lamps.Off:Lamps.Low;if(!LowOn)high=false;}
 public void ToggleHigh(){if(make.two)return;if(!LowOn){lamps=Lamps.Low;high=true;}else high=!high;}
 bool sportOnce;
 static double Mv(double a,double b,double d)=>a<b?Math.Min(a+d,b):Math.Max(a-d,b);static double E(double k)=>1-Math.Exp(-k);static double Mix(double a,double b,double t)=>a+(b-a)*t;

 /// <summary>Ratio of the gear that is in, engine to wheel.</summary>
 double Ratio(int g)=>g==0?0:(g<0?make.back:make.gears[g-1])*make.final;
 double Wheel(double v,int g)=>Math.Abs(v)/(2*Math.PI*make.WheelR)*60*Ratio(g);
 public void Up(){if(gear>=1&&gear<make.gears.Length&&shift<=0){gear++;shift=make.change;}}
 public void Down(double v){if(gear>1&&shift<=0&&Wheel(v,gear-1)<make.limit){gear--;shift=make.change;if(sport)pop=.25;}}

 /// <summary>Force at the wheels in newton for a car with a calculated drive. th -1..1, v along the car. Also runs the engine speed and the gears.</summary>
 public double Drive(double th,double v,double dt){
  double a=Math.Abs(th);if(sport&&a<.06&&throttle>.45&&rpm>3400)pop=.75;throttle+=(a-throttle)*E(dt*14);shift=Math.Max(0,shift-dt);pop=Math.Max(0,pop-dt);
  if(!On){gear=0;return 0;}
  if(Math.Abs(v)<.6){if(th>0&&gear<1)gear=1;else if(th<0&&gear>=0)gear=-1;else if(th==0&&Math.Abs(v)<.05)gear=0;if(gear>1)gear=1;}
  else if(gear==0)gear=v>0?1:-1;else if(v>.6&&gear<0)gear=1;
  if(gear>=1&&shift<=0){
   double w=Wheel(v,gear);held+=dt;
   if(auto){
    double up=sport?Mix(3900,make.red-150,Math.Pow(a,.9)):Mix(1950,make.red-250,Math.Pow(a,1.7)),down=sport?Mix(2300,4700,a):Mix(1150,3500,Math.Pow(a,1.5));
    if(w>up&&gear<make.gears.Length&&held>.25){gear++;shift=make.change;held=0;}
    else if(w<down&&gear>1&&held>.35&&Wheel(v,gear-1)<make.red-900){gear--;while(a>.95&&gear>1&&Wheel(v,gear-1)<make.red-1400)gear--;shift=make.change;held=0;if(sport&&a<.2)pop=.3;}
   }else if(w<make.idle*.85&&gear>1){gear--;shift=make.change;}
  }
  double wheel=Wheel(v,gear),grab=gear==0?0:Math.Max(wheel,make.idle+a*(sport?3300:2500)*Math.Max(0,1-Math.Abs(v)/9)),to=gear==0?make.idle+a*(make.red-make.idle):Math.Max(make.idle,grab);
  rpm+=(Math.Min(to,make.limit)-rpm)*E(dt*(shift>0?26:gear==0?6:20));
  double cut=rpm>make.limit-60||wheel>make.limit?0:1,drive=make.Torque(rpm)*a*cut*(shift>0?.35:1),drag=(16+rpm*.0098)*(1-Math.Min(1,a*4));if(gear==0)return 0;
  double f=(drive-(wheel>make.idle*1.05?drag:0))*Ratio(gear)*.90/make.WheelR;f*=make.mass/(make.mass+.15*Ratio(gear)*Ratio(gear)/(make.WheelR*make.WheelR));       // the engine itself has to be turned faster, too
  if(a<.02&&Math.Abs(v)<1.6&&gear!=0)f=0;load=drive/make.force[make.force.Length/2];return gear<0?-f:f;
 }
 /// <summary>Everything that goes on by itself. driving: somebody sits inside; yawRate and steer end an indicator after the bend.</summary>
 public void Step(double dt,double v,double yawRate,double steer,bool driving,bool braking){
  if(power==Power.Crank){crank+=dt;rpm+=((230-46*Math.Sin(crank*2*Math.PI*230/60*make.cylinders/2))-rpm)*E(dt*26);if(crank>=make.start){power=Power.Run;rpm=Math.Max(rpm,500);flare=1;}}
  else if(power==Power.Off){rpm=Mv(rpm,0,dt*(rpm>500?2600:1100));after=Math.Max(0,after-dt);load=0;}
  if(flare>0){flare=Math.Max(0,flare-dt*.55);if(Math.Abs(v)<.5){double u=1-flare,b=u<.17?Math.Sin(u/.17*Math.PI/2):Math.Exp(-(u-.17)*5.4);rpm+=(make.idle+b*(make.simple?720:1080)-rpm)*E(dt*13);}}
  if(power!=Power.Crank&&power!=Power.Off&&!driving)rpm+=(make.idle-rpm)*E(dt*3);
  if(On)wake+=instant?dt+9:dt;else{if(wake>0){wake=0;asleep=0;}asleep+=dt;}brake=braking?1:0;reverse=gear<0&&On?1:0;
  if(blink!=0){beat+=dt*1.5;if(beat>=1)beat-=1;bool b=beat<.5;if(b!=lit){lit=b;ticks++;}
   if(Math.Abs(blink)==1){swing+=yawRate*dt*blink;if(swing>.55)turned=1;if(turned>0&&steer*blink<.02)Blink(blink);}}
  else{lit=false;beat=0;}
  double run=On?1:0;km+=Math.Abs(v)*dt/1000;if(driving){trip+=Math.Abs(v)*dt/1000;if(On)tripTime+=dt;top=Math.Max(top,Math.Abs(v)*3.6);}
  if(make.two){rpm=0;fuel=Math.Max(0,Math.Min(1,fuel-run*Math.Abs(v)*dt/1000/(mode==0?55:mode==1?45:35)+(driving?0:dt/900)));if(fuel<=0&&On)Stop();return;}       // the battery fills up while nobody rides
  double burn=run*(.00022+.0000016*rpm*.1+.0023*Math.Max(0,load)*rpm/5000)*make.thirst*dt;used+=burn;fuel=Math.Max(0,fuel-burn);if(fuel<=0&&power==Power.Run)Stop();
  water+=((On?91:14)-water)*(On?dt/75:dt/900);oil+=((On?96+6*load:14)-oil)*(On?dt/140:dt/1200);volts+=((power==Power.Crank?10.4:On?14.1:12.5)-volts)*E(dt*5);
 }
 double flare;
 /// <summary>Oil pressure in bar.</summary>
 public double Oil=>On?Math.Min(5.2,1.1+rpm/7800*4.6)*(oil<60?1.08:1):0;
 public double Mean=>tripTime>1?trip/(tripTime/3600):0;public double Use=>trip>.05?used/trip*100:0;public double Range=>make.two?fuel*(mode==0?55:mode==1?45:35):fuel/Math.Max(8,Use>0?Math.Min(Use,24):12)*100;
 public void Reset(){trip=tripTime=used=top=0;}
 public string GearText=>!On?"P":make.two?Modes[mode]:gear<0?"R":gear==0?"P":auto?"D"+gear:"M"+gear;
}
