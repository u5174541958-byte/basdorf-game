using System;
using UnityEngine;

/// <summary>
/// Sounds made by calculation, no recordings. Own car: eight cylinder engine, wind, tyres, steps, a bump. Town: trains, horn and bell of the level crossing, other cars,
/// birds by day, crickets at night, rain. Everything of the town comes from its side.
/// </summary>
public sealed class Sound : MonoBehaviour {
 public float volume=.8f;[NonSerialized] public float engine,rpm=800,load,wind,skid,inside,hit;[NonSerialized] public int steps;
 double rate=48000,ph,half;float e,r=800,l,w,s,i,h,n1,n2,n3,lp,lp2,lp3,bp1,bp2,st,stf;int seen;uint seed=12345;
 // the town: loudness and side, written by the game, followed softly by the audio thread
 volatile float gRoll,gRollP,gHorn,gHornP,gBell,gBellP,gCars,gCarsP,gHonk,gHonkP,gHiss,gRain,gDay,gNight,gLive,gWet;float roll,rollP,horn,hornP,bell,bellP,cars,carsP,honk,honkP,hiss,rain,day,night,wet;
 float ra,rb,rc,rd,ca,cb,cc,cd,ha,wa,wb,wc,drop,dropf,da;double p1,p2,p3,p4,bt,b1,b2,b3,k1,k2,k3;
 sealed class Bird {public double wait,t,len,f0,f1,p,gap;public int left;public float pan,gain,trill;}readonly Bird[] birds={new Bird{wait=1},new Bird{wait=3.5},new Bird{wait=6}};
 void Awake(){rate=AudioSettings.outputSampleRate;}
 float Noise(){seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;return seed/2147483648f-1;}float One(){return Noise()*.5f+.5f;}
 /// <summary>Once per picture from the state of the game.</summary>
 public void Feed(Game g,Life q,Hour o,bool live,float dt){
  bool car=live&&g.driving;float v=car?Mathf.Abs((float)g.c.v):0;engine=car?1:0;rpm=(float)g.rpm;load=car?Mathf.Abs((float)g.c.thr):0;wind=live?.20f+Mathf.Min(1,v/38)*.8f:0;inside=car&&g.view>=3?1:0;
  double sx=Math.Sin(g.c.yaw),cz=Math.Cos(g.c.yaw),side=Math.Abs(g.c.vx*cz-g.c.vz*sx);skid=car?Mathf.Clamp01(((float)side-1.6f)/3)+(g.wish.hand&&v>3?.45f:0):0;if(g.bump>0){hit=Mathf.Max(hit,(float)g.bump);g.bump=0;}
  int k=(int)Math.Floor(g.p.ph/Math.PI);if(k!=seen){seen=k;if(live&&!g.driving&&g.p.gr&&g.p.sp>.6)steps++;}
  float a=live?inside>.5f?.45f:1:0;gLive=a;gRoll=a*(float)q.roll;gRollP=(float)q.rollSide;gHorn=a*(float)q.horn;gHornP=(float)q.hornSide;gBell=a*(float)q.bell;gBellP=(float)q.bellSide;gCars=a*(float)q.cars;gCarsP=(float)q.carSide;gHonk=q.honk>.25?a:0;gHonkP=(float)q.honkSide;gHiss=a*(float)(q.hiss*q.roll*6);
  gRain=(live?inside>.5f?.6f:1:0)*o.rain;gWet=a*o.wet;gDay=a*Mathf.Clamp01(1-o.dark*3)*(1-Mathf.Clamp01(o.rain*2));gNight=a*Mathf.Clamp01(o.dark*2-.6f)*(1-Mathf.Clamp01(o.rain*2));
 }
 int done;
 void OnAudioFilterRead(float[] d,int ch){
  float k=(float)(1-Math.Exp(-1/(rate*.07))),k0=k*.4f;int n=d.Length/ch;double T=2*Math.PI/rate;
  for(int a=0;a<n;a++){
   e+=(engine-e)*k;r+=(rpm-r)*k;l+=(load-l)*k;w+=(wind-w)*k*.3f;s+=(skid-s)*k;i+=(inside-i)*k;float o=0,z=Noise(),L=0,R=0;
   if(e>.002f){
    double f=r/60*4;ph+=f/rate;if(ph>=1)ph-=1;half+=f/4/rate;if(half>=1)half-=1;double t=ph*2*Math.PI,u=half*2*Math.PI;
    float x=(float)(Math.Sin(t)+.55*Math.Sin(2*t+.6)+.30*Math.Sin(3*t+1.9)+.16*Math.Sin(4*t+.2)+.30*Math.Sin(u+.4)+.22*Math.Sin(2*u+1.1)+.16*Math.Sin(3*u));x*=.55f+.45f*(float)Math.Sin(t*.5+.3)*.35f;n1+=(z-n1)*.08f;x+=n1*(.5f+l*1.1f);
    float c=.035f+l*.07f+(r-800)/6500*.06f;c*=1-.45f*i;lp+=(x-lp)*c;lp2+=(lp-lp2)*c*1.6f;o+=lp2*e*(.16f+l*.12f+(r-800)/6500*.07f);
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
   L=(o+L*1.25f)*volume;R=(o+R*1.25f)*volume;L/=1+Math.Abs(L);R/=1+Math.Abs(R);if(ch==1)d[a]+=(L+R)*.5f;else{d[a*ch]+=L;d[a*ch+1]+=R;}
  }
 }
}
