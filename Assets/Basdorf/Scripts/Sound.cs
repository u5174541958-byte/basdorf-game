using System;
using UnityEngine;

/// <summary>
/// Sounds made by calculation, no recordings. Own cars: eight and six cylinder engine, starter, relay of the indicators, horn, doors, wind, tyres, steps, a bump. Town: trains, horn and bell of the level crossing, other cars,
/// birds by day, crickets at night, rain. Everything of the town comes from its side.
/// </summary>
public sealed class Sound : MonoBehaviour {
 public float volume=.8f;[NonSerialized] public float engine,rpm=800,load,wind,skid,inside,hit;[NonSerialized] public int steps;
 // own car: kind of engine, starter, loud exhaust, pops in the exhaust, horn; ticks of the relay and doors are counted
 volatile float gSix,gCrank,gOpen,gPop,gHoot,gRoad;volatile int gTicks,gDoors,gCracks,gDings;volatile float gEl,gElV;float el,elV,ding,dingT;double ew;int dings;bool rang;float six,crank,open,pop,hoot,road,rd1,rd2,tick,tickF,door,doorN,doorT,crack;double cr1,cr2,cr3,h1,h2,tk,dr;int ticks,doors,cracks,gears=1;Boxer boxer;
 public void Door(){gDoors++;}
 double rate=48000,ph,half;float e,r=800,l,w,s,i,h,n1,n2,n3,lp,lp2,lp3,bp1,bp2,st,stf;int seen;uint seed=12345;
 // the town: loudness and side, written by the game, followed softly by the audio thread
 volatile float gRoll,gRollP,gHorn,gHornP,gBell,gBellP,gCars,gCarsP,gHonk,gHonkP,gHiss,gRain,gDay,gNight,gLive,gWet;float roll,rollP,horn,hornP,bell,bellP,cars,carsP,honk,honkP,hiss,rain,day,night,wet;
 float ra,rb,rc,rd,ca,cb,cc,cd,ha,wa,wb,wc,drop,dropf,da;double p1,p2,p3,p4,bt,b1,b2,b3,k1,k2,k3;
 sealed class Bird {public double wait,t,len,f0,f1,p,gap;public int left;public float pan,gain,trill;}readonly Bird[] birds={new Bird{wait=1},new Bird{wait=3.5},new Bird{wait=6}};
 void Awake(){rate=AudioSettings.outputSampleRate;Ready();}
 public void Ready(){boxer=new Boxer(rate);}
 float Noise(){seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;return seed/2147483648f-1;}float One(){return Noise()*.5f+.5f;}
 /// <summary>Once per picture from the state of the game.</summary>
 public void Feed(Game g,Life q,Hour o,bool live,float dt){
  bool car=live&&g.driving;float v=car?Mathf.Abs((float)g.c.v):0;var m=g.mech;bool two=m.make.two;engine=car&&m.On&&!two?1:0;gEl=car&&two&&m.On?1:0;gElV=v;if(two&&m.horn&&live&&!rang)gDings++;rang=m.horn;rpm=(float)g.rpm;load=car&&two?Mathf.Clamp01((float)g.c.thr):car&&m.On?(float)(m.make.simple?Math.Abs(g.c.thr):m.throttle*(m.shift>0?.25:1)):0;gSix=m.make.simple?0:1;gCrank=car&&!two&&m.power==Machine.Power.Crank?1:0;gOpen=m.sport||m.loud?1:0;gPop=car&&m.pop>0?1:0;gHoot=live&&m.horn&&!two?1:0;gTicks=car?m.ticks:gTicks;gRoad=car?Mathf.Clamp01(v/48):0;if(car&&m.gear>gears&&gears>0&&!m.make.simple&&m.throttle>.55)gCracks++;gears=m.gear;wind=live?.20f+Mathf.Min(1,v/38)*.8f+(car&&!m.make.simple&&!two&&m.On?m.fan*.035f:0):0;inside=car&&g.view>=3?1:0;
  double sx=Math.Sin(g.c.yaw),cz=Math.Cos(g.c.yaw),side=Math.Abs(g.c.vx*cz-g.c.vz*sx);skid=car?Mathf.Clamp01(((float)side-1.6f)/3)+(g.wish.hand&&v>3?.45f:0):0;if(g.bump>0){hit=Mathf.Max(hit,(float)g.bump);g.bump=0;}
  int k=(int)Math.Floor(g.p.ph/Math.PI);if(k!=seen){seen=k;if(live&&!g.driving&&g.p.gr&&g.p.sp>.6)steps++;}
  float a=live?inside>.5f?.45f:1:0;gLive=a;gRoll=a*(float)q.roll;gRollP=(float)q.rollSide;gHorn=a*(float)q.horn;gHornP=(float)q.hornSide;gBell=a*(float)q.bell;gBellP=(float)q.bellSide;gCars=a*(float)q.cars;gCarsP=(float)q.carSide;gHonk=q.honk>.25?a:0;gHonkP=(float)q.honkSide;gHiss=a*(float)(q.hiss*q.roll*6);
  gRain=(live?inside>.5f?.6f:1:0)*o.rain;gWet=a*o.wet;gDay=a*Mathf.Clamp01(1-o.dark*3)*(1-Mathf.Clamp01(o.rain*2));gNight=a*Mathf.Clamp01(o.dark*2-.6f)*(1-Mathf.Clamp01(o.rain*2));
 }
 int done;
 /// <summary>Music and everything else together: what is too loud is bent, not cut off.</summary>
 static float Round(float x){float a=x<0?-x:x;if(a<=.7f)return x;a=.7f+.3f*(float)Math.Tanh((a-.7f)/.3f);return x<0?-a:a;}
 void OnAudioFilterRead(float[] d,int ch){
  float k=(float)(1-Math.Exp(-1/(rate*.07))),k0=k*.4f;int n=d.Length/ch;double T=2*Math.PI/rate;
  for(int a=0;a<n;a++){
   e+=(engine-e)*k;r+=(rpm-r)*k;l+=(load-l)*k;w+=(wind-w)*k*.3f;s+=(skid-s)*k;i+=(inside-i)*k;float o=0,z=Noise(),L=0,R=0;
   six+=(gSix-six)*k;open+=(gOpen-open)*k0;pop+=(gPop-pop)*k*2;crank+=(gCrank-crank)*k*1.5f;hoot+=(gHoot-hoot)*k*6;road+=(gRoad-road)*k0;
   if(six>.01f&&(e>.0005f||pop>.01f)){if(cracks!=gCracks){cracks=gCracks;crack=1;}crack*=1-(float)(28/rate);boxer.Next(r,l,open*.8f+.2f*l,i,Math.Min(1,pop*.8f+crack*(.35f+.65f*open)),e,out var bl,out var br);float q=1.55f*six;L+=bl*q;R+=br*q;}
   if(crank>.003f){        // starter: small motor that runs slower against each compression
    double w=1+.16*Math.Sin(cr2);cr1+=T*295*w;cr2+=T*(r/60*(gSix>.5f?3:4));cr3+=T*1180*w;if(cr2>1e5)cr2-=1e5-1e5%(2*Math.PI);float sq=(float)(Math.Sin(cr1)+.5*Math.Sin(2*cr1)+.35*Math.Sin(3*cr1)+.22*Math.Sin(cr3)),pu=(float)Math.Max(0,Math.Sin(cr2));o+=crank*(sq*(.030f+.030f*pu)+n1*.10f*pu)*(1-.35f*i);n1+=(z-n1)*.08f;}
   el+=(gEl-el)*k*2;elV+=(gElV-elV)*k;if(el>.01f&&elV>.05f){ew+=T*elV*18.3;if(ew>1e5)ew-=1e5-1e5%(2*Math.PI);o+=(float)(Math.Sin(ew)*.5+Math.Sin(ew*6)*(.16+.5*l)+Math.Sin(ew*12+.6)*(.05+.20*l)+Math.Sin(ew*18)*.10*l)*el*Math.Min(1,elV/1.6f)*.050f;}
   if(dings!=gDings){dings=gDings;ding=1;dingT=0;}if(ding>.001f){ding*=(float)(1-4.2/rate);dingT+=(float)(1/rate);float b2=dingT>.16f?(float)Math.Exp(-(dingT-.16f)*4.2):0;o+=(float)(Math.Sin(dingT*T*rate*2480)+.6*Math.Sin(dingT*T*rate*3925)+.35*Math.Sin(dingT*T*rate*6130))*(ding*ding*.6f+b2*b2*.6f)*.060f;}
   if(hoot>.002f){h1+=T*418;h2+=T*526;double a0=0;for(int q=1;q<=9;q++)a0+=(Math.Sin(h1*q)+Math.Sin(h2*q+.7*q))/(.55+q*.45)*(q==4||q==5?1.5:1);o+=(float)a0*hoot*.055f*(1-.45f*i);}
   if(ticks!=gTicks){ticks=gTicks;tick=1;tickF=(ticks&1)!=0?1:.72f;tk=0;}if(tick>.002f){tick*=(float)(1-170/rate);tk+=T*tickF;o+=(float)(Math.Sin(tk*2150)*tick*tick+.7*Math.Sin(tk*930)*tick+.35*z*tick*tick*tick)*(.018f+.040f*i);}
   if(doors!=gDoors){doors=gDoors;door=1;doorT=0;dr=0;}if(door>.002f){door*=(float)(1-13/rate);doorT+=(float)(1/rate);dr+=T*(64+30*door);doorN+=(z-doorN)*.055f;float la=doorT>.055f?(float)Math.Exp(-(doorT-.055f)*190)*.5f:0;o+=((float)Math.Sin(dr)*door*door*.34f+doorN*door*door*1.2f+(z*.4f+(float)Math.Sin(dr*19)*.6f)*la*.22f);}
   if(road>.01f){rd1+=(z-rd1)*(.020f+.030f*road);rd2+=(rd1-rd2)*.010f;o+=(rd1-rd2)*road*(.25f+.95f*i);}
   if(six<.99f&&e>.002f){
    double f=r/60*4;ph+=f/rate;if(ph>=1)ph-=1;half+=f/4/rate;if(half>=1)half-=1;double t=ph*2*Math.PI,u=half*2*Math.PI;
    float x=(float)(Math.Sin(t)+.55*Math.Sin(2*t+.6)+.30*Math.Sin(3*t+1.9)+.16*Math.Sin(4*t+.2)+.30*Math.Sin(u+.4)+.22*Math.Sin(2*u+1.1)+.16*Math.Sin(3*u));x*=.55f+.45f*(float)Math.Sin(t*.5+.3)*.35f;n1+=(z-n1)*.08f;x+=n1*(.5f+l*1.1f);
    float c=.035f+l*.07f+(r-800)/6500*.06f;c*=1-.45f*i;lp+=(x-lp)*c;lp2+=(lp-lp2)*c*1.6f;o+=lp2*e*(1-six)*(.16f+l*.12f+(r-800)/6500*.07f);
   }
   n2+=(z-n2)*.018f;n3+=(n2-n3)*.018f;o+=(n2-n3)*w*(1.2f+2.4f*w)*(1-.5f*i);
   if(s>.01f){bp1+=(z-bp1)*.19f;bp2+=(bp1-bp2)*.12f;o+=(bp1-bp2)*s*.11f;}
   if(steps!=done){done=steps;st=1;stf=.05f+.03f*(Noise()*.5f+.5f);}if(st>.001f){st*=.9982f;lp3+=(z-lp3)*stf;o+=lp3*st*st*.55f;}
   if(hit>.01f){hit*=.9994f;h+=(z*hit-h)*.02f;o+=h*.9f;}
   // ---- the town
   float y=Noise();roll+=(gRoll-roll)*k0;rollP+=(gRollP-rollP)*k0;horn+=(gHorn-horn)*k;hornP=gHornP;bell+=(gBell-bell)*k;bellP+=(gBellP-bellP)*k0;cars+=(gCars-cars)*k0;carsP+=(gCarsP-carsP)*k0;honk+=(gHonk-honk)*k*2;honkP=gHonkP;hiss+=(gHiss-hiss)*k0;rain+=(gRain-rain)*k0;day+=(gDay-day)*k0;night+=(gNight-night)*k0;wet+=(gWet-wet)*k0;
   void To(float v,float p){p=p<-1?-1:p>1?1:p;L+=v*(float)Math.Sqrt(.5*(1-p*.82));R+=v*(float)Math.Sqrt(.5*(1+p*.82));}
   if(roll>.0005f){ra+=(y-ra)*.022f;rb+=(ra-rb)*.022f;rc+=(y-rc)*.13f;rd+=(rc-rd)*.07f;p4+=T*(46+30*roll);To((rb*7.5f+(rc-rd)*.55f+(float)Math.Sin(p4)*.05f)*roll*1.5f,rollP);}
   if(hiss>.002f){ha+=(y-ha)*.45f;To((y-ha)*hiss*.16f,rollP);}
   if(horn>.001f){p1+=T*370;p2+=T*466.2;double q=Math.Sin(p1)+.62*Math.Sin(2*p1)+.44*Math.Sin(3*p1)+.24*Math.Sin(4*p1)+.9*Math.Sin(p2)+.55*Math.Sin(2*p2)+.40*Math.Sin(3*p2);To((float)q*horn*.15f,hornP);}else{p1=p2=0;}
   if(bell>.001f){bt+=1/rate;if(bt>.225)bt-=.225;double v=Math.Exp(-bt*9)*(1-Math.Exp(-bt*2500));b1+=T*1046;b2+=T*2890;b3+=T*5130;To((float)((Math.Sin(b1)*.5+Math.Sin(b2)*.42*Math.Exp(-bt*6)+Math.Sin(b3)*.22*Math.Exp(-bt*16))*v)*bell*.42f,bellP);}
   if(cars>.0005f){ca+=(y-ca)*.10f;cb+=(ca-cb)*.045f;cc+=(y-cc)*.016f;cd+=(cc-cd)*.016f;float hiss2=y-wa;wa+=(y-wa)*.38f;To(((ca-cb)*.62f+cd*3.4f+hiss2*.20f*wet)*cars*.85f,carsP);}
   if(honk>.003f){p3+=T*415;k1+=T*523;double q=Math.Sin(p3)+.5*Math.Sin(3*p3)+.3*Math.Sin(5*p3)+Math.Sin(k1)+.5*Math.Sin(3*k1);To((float)q*honk*.05f,honkP);}
   if(day>.01f)foreach(var b in birds){
    b.wait-=1/rate;if(b.wait>0)continue;
    if(b.left<=0){b.left=3+(int)(One()*8);b.pan=Noise();b.gain=.006f+.030f*One()*One();b.f0=2300+One()*3200;b.gap=.05+One()*.10;b.trill=One()<.35f?1:0;b.t=0;b.len=.05+One()*.09;b.f1=b.f0*(.78+One()*.5);}
    b.t+=1/rate;double u=b.t/b.len;if(u>=1){b.left--;b.t=0;b.wait=b.left>0?b.gap:1.2+One()*7.5;if(b.trill<.5f){b.len=.045+One()*.10;b.f1=b.f0*(.72+One()*.62);}continue;}
    double f=b.f0+(b.f1-b.f0)*u;b.p+=T*f;double env=Math.Sin(Math.PI*u);To((float)(Math.Sin(b.p)*env*env)*b.gain*day,b.pan);
   }
   if(night>.01f){k2+=1/rate;if(k2>.72)k2-=.72;k3+=T*4150;double g=k2<.30?Math.Max(0,Math.Sin(k2*2*Math.PI*33)):0;To((float)(Math.Sin(k3)*g)*.0075f*night,-.5f);To((float)(Math.Sin(k3*1.047)*(k2>.36&&k2<.62?Math.Max(0,Math.Sin(k2*2*Math.PI*36)):0))*.005f*night,.6f);}
   if(rain>.003f){float q=Noise();wb+=(y-wb)*.28f;wc+=(q-wc)*.28f;L+=(y-wb)*rain*.075f;R+=(q-wc)*rain*.075f;if(One()<.0011f*rain){drop=.5f+.5f*One();dropf=.08f+.25f*One();}if(drop>.01f){drop*=.993f;da+=(y*drop-da)*dropf;L+=da*.16f*rain;R+=da*.13f*rain;}}
   L=(o+L*1.25f)*volume;R=(o+R*1.25f)*volume;L/=1+Math.Abs(L);R/=1+Math.Abs(R);if(ch==1)d[a]=Round(d[a]+(L+R)*.5f);else{d[a*ch]=Round(d[a*ch]+L);d[a*ch+1]=Round(d[a*ch+1]+R);}
  }
 }
}
