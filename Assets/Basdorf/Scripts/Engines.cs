using System;

/// <summary>
/// The sound of a flat engine with six cylinders or of a V8 with a crossed shaft, calculated, no recording. Each row of three cylinders has its own exhaust and fires every 240 degrees of the crank:
/// short pulses run through a pipe that is open at its end, get a rough edge from the gas that streams out, and the intake howls along when the throttle is open.
/// </summary>
public sealed class Boxer {
 readonly double rate;double turn;readonly float[] pipeA,pipeB;int at;readonly int size;uint seed=99;
 float a1,a2,b1,b2,la,lb,hpa,hpb,hxa,hxb,na,nb,in1,in2,tone,mech1,mech2,click,clickP,dcL,dcR,boom,boom2,env,outL,outR,crackle,low;
 static readonly float[] own={1,.93f,1.06f,.97f,1.04f,.95f};readonly float[] now={1,1,1,1,1,1,1,1};
 static readonly float[] own8={1,.95f,1.05f,.96f,1.03f,.94f,1.02f,.98f};static readonly int[] side8={0,1,0,1,1,0,1,0};readonly bool eight;readonly int all;
 /// <summary>1 right after the start: the first charges burn unevenly. Fades by itself.</summary>
 public float cold;
 public Boxer(double rate,bool eight=false){this.rate=rate;this.eight=eight;all=eight?8:6;size=(int)(rate*.02);pipeA=new float[size];pipeB=new float[size];}
 float Noise(){seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;return seed/2147483648f-1;}
 static float K(double f,double rate)=>(float)(1-Math.Exp(-2*Math.PI*f/rate));
 static float Pipe(float[] p,int at,double back){double r=at-back;if(r<0)r+=p.Length;int i=(int)r;float f=(float)(r-i);return p[i]*(1-f)+p[(i+1)%p.Length]*f;}
 /// <summary>One sample. load 0..1, open: loud exhaust (Sport) 0..1, inside 0..1, pops: unburnt fuel that burns in the exhaust 0..1, gain: 0 the engine stands still.</summary>
 public void Next(float rpm,float load,float open,float inside,float pops,float gain,out float L,out float R){
  load=Math.Max(load,cold*.75f);float xa=0,xb=0;double step=rpm/60/rate;double per=all/2;double before=turn*per;turn+=step;double after=turn*per;cold*=1-(float)(3.2/rate);
  // three pulses for each turn, from the left and the right row by turns
  if(Math.Floor(after)!=Math.Floor(before)&&gain>.001f){
   int c=(int)(Math.Floor(after)%all);float part=(float)((after-Math.Floor(after))/Math.Max(1e-9,step*per));float rough=(rpm<1100?.16f:.05f+.05f*(1-load))+.62f*cold;now[c]=(eight?own8:own)[c]*Math.Max(.1f,1+rough*Noise());float idle=Math.Max(0,1-(rpm-700)/1100);
   float p=(.34f+.66f*load+1.5f*idle)*now[c]*(.72f+.28f*Math.Min(1,rpm/5200))*6.2f;if((eight?side8[c]:c&1)==0)xa=p;else xb=p;click=1;env=1;in1+=.25f*load;_=part;
  }
  if(turn>=2)turn-=2;
  if(pops>.01f&&Noise()>1-.0011f*pops){float p=(4+9*(Noise()*.5f+.5f))*pops;if(Noise()>0)xa+=p;else xb+=p;crackle=1;}
  // shape of a pulse: soft at low load, sharp when much burns
  float k=eight?K(150+360*load+.050*rpm,rate):K(210+520*load+.045*rpm+260*open,rate);a1+=(xa-a1)*k;a2+=(a1-a2)*k;b1+=(xb-b1)*k;b2+=(b1-b2)*k;
  // gas that streams out is rough
  env*=1-K(95,rate);crackle*=1-K(26,rate);float z=Noise();na+=(z-na)*.52f;nb+=(Noise()-nb)*.52f;float rasp=(.05f+.30f*load*Math.Min(1,rpm/6000)+.5f*crackle)*(.55f+.45f*open);float ga=a2*(1+na*rasp*5),gb=b2*(1+nb*rasp*5);
  // pipes: 2.1 and .78 metres to the next open end, sound comes back upside down
  double d1=rate*(eight?.0112:.0079),d2=rate*(eight?.0043:.0027);float ra=Pipe(pipeA,at,d1),rb=Pipe(pipeB,at,d1+rate*.00022),sa=Pipe(pipeA,at,d2),sb=Pipe(pipeB,at,d2+rate*.00009);float loop=K(1500+1500*open,rate);la+=(ra-la)*loop;lb+=(rb-lb)*loop;
  float ya=ga-.50f*la-.34f*sa,yb=gb-.50f*lb-.34f*sb;pipeA[at]=ya;pipeB[at]=yb;at=(at+1)%size;
  // silencer
  float m=eight?K(430+620*load+.10*rpm,rate):K(900+1900*open+1100*load+.10*rpm,rate);hxa+=(ya-hxa)*m;hxb+=(yb-hxb)*m;hpa+=(hxa-hpa)*K(38,rate);hpb+=(hxb-hpb)*K(38,rate);float oa=hxa-hpa,ob=hxb-hpb;
  // intake: the third order rings in the box in front of the throttle, loudest from 4500 on
  double w=turn*Math.PI*2*per;float howl=load*(.10f+.90f*Smooth((rpm-2600)/3800));tone=(float)(Math.Sin(w+.4)+.46*Math.Sin(2*w+1.3)+.24*Math.Sin(3*w+.2)+.20*Math.Sin(.5*w+.9)+.12*Math.Sin(4.5*w));in2+=(z-in2)*K(700,rate);float intake=(tone*(1+in2*1.6f)*.30f+in2*.5f)*howl;
  // valves, chains, injectors
  click*=1-K(300,rate);clickP+=.42f;if(clickP>6.2831853f)clickP-=6.2831853f;mech1+=(z-mech1)*.35f;mech2+=(mech1-mech2)*.16f;float ticking=(click*(float)Math.Sin(clickP)*.055f+(mech1-mech2)*(.05f+.05f*env))*(.35f+.65f*Math.Min(1,rpm/4000));
  // in the cabin: less hiss, more of the low end
  float mono=(oa+ob)*.5f;low+=(mono-low)*K(210,rate);boom+=(mono-boom)*K(620,rate);boom2+=(intake-boom2)*K(1100,rate);float cab=low*1.15f+boom*.42f+boom2*.52f+ticking*.25f;
  float wide=.62f;float l=oa*wide+ob*(1-wide)+intake*.34f+ticking,r=ob*wide+oa*(1-wide)+intake*.34f+ticking;l+=(cab-l)*inside;r+=(cab-r)*inside;
  outL=l*gain*.60f;outR=r*gain*.60f;dcL+=(outL-dcL)*K(18,rate);dcR+=(outR-dcR)*K(18,rate);L=outL-dcL;R=outR-dcR;L/=1+Math.Abs(L)*.55f;R/=1+Math.Abs(R)*.55f;
 }
 static float Smooth(float x){x=x<0?0:x>1?1:x;return x*x*(3-2*x);}
}

/// <summary>
/// Starting the engine: the switch of the starter snaps in, the teeth of its small wheel grind over the big ring of the engine, never two of them alike, every compression holds the engine up and lets it go again, the body rings along.
/// When the engine has caught, the freed starter spins on for a moment. Calculated, no recording.
/// </summary>
public sealed class Starter {
 /// <summary>0 hum, 1 blow of a tooth, 2 unsteady speed, 3 unlike teeth, 4 rushing, 5 how much a compression brakes, 6 how much louder it gets, 7 air, 8 shaking, 9 ringing, 10 brightness, 11 pitch, 12 motor, 13 loudness.</summary>
 public static readonly float[] P={0.141f,2.04f,0.17f,1.22f,1.38f,0.656f,0.5f,0.2f,0.2f,1.25f,0.724f,1.24f,0.0333f,0.973f};
 readonly double rate;double tooth,crank,motor,t=-1,free=-1,speed,drift;uint seed=4711;float n1,n2,n3,n4,n5,lp,hit,tip,hp,comp=1;bool big;readonly float[] y1=new float[Modes],y2=new float[Modes];float[] a1,a2,g;const int Modes=15;
 static readonly float[] F={52,88,134,205,296,410,560,745,980,1290,1720,2250,2950,3900,5200},Wg={1.25f,1.1f,.8f,.62f,.52f,.58f,.74f,.66f,.50f,.42f,.36f,.27f,.19f,.12f,.07f};
 public Starter(double rate){this.rate=rate;}
 float Noise(){seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;return seed/2147483648f-1;}
 public bool Busy=>t>=0;
 /// <summary>big: the V8 of the old car, slower and deeper.</summary>
 public void Go(bool big){
  this.big=big;t=0;free=-1;speed=0;tooth=motor=0;crank=.6;a1=new float[Modes];a2=new float[Modes];g=new float[Modes];
  for(int i=0;i<Modes;i++){double f=F[i]*(big?.94:1.14)*(1+.03*Noise()),q=(i<3?3.5:5+i*.3)*P[9],r=Math.Exp(-Math.PI*f/(q*rate)),w=2*Math.PI*f/rate;a1[i]=(float)(2*r*Math.Cos(w));a2[i]=(float)(r*r);g[i]=(float)((1-r)*Math.Sqrt(1-2*r*Math.Cos(2*w)+r*r))*Wg[i];y1[i]=y2[i]=0;}
 }
 /// <summary>One sample. on: the key is still turned, else the engine has caught.</summary>
 public float Next(bool on){
  if(t<0)return 0;double d=1/rate;t+=d;if(!on&&free<0)free=0;if(free>=0){free+=d;if(free>.85){t=-1;return 0;}}float z=Noise();
  double cyl=big?4:3,ph=crank*cyl,c=Math.Pow(Math.Max(0,Math.Sin(ph)),1.6)*comp,full=big?205:238;double to=t<.045?0:free<0?full*(1.20-P[5]*c)*Math.Min(1,(t-.045)/.10+.25):full*(free<.07?1.7:1.7*Math.Exp(-(free-.07)*5.5));speed+=(to-speed)*Math.Min(1,d*(free<0?36:46));
  double was=Math.Floor(ph/(2*Math.PI));if(free<0)crank+=2*Math.PI*speed/60*d;if(Math.Floor(crank*cyl/(2*Math.PI))!=was)comp=1+.28f*Noise();
  n5+=(Noise()-n5)*.004f;drift+=(n5*16-drift)*.02;double tf=speed/60*(big?136:132)*P[11]*(1+P[2]*drift*4);double old=Math.Floor(tooth);tooth+=tf*d;motor+=tf*2.37*d;if(motor>1e4)motor-=1e4;
  if(Math.Floor(tooth)!=old){hit=1+P[3]*Noise();tip=1;}if(tooth>1e4)tooth-=1e4;tip*=(float)(1-Math.Min(.5,2600*d));
  float run=(float)Math.Min(1,speed/120),alone=free<0?0:(float)Math.Min(1,free*18),fade=free<0?1:(float)(Math.Exp(-Math.Max(0,free-.05)*6.5)*Math.Min(1,(.85-free)*6)),load=(float)(free<0?.35+P[6]*c:.42);
  n1+=(z-n1)*.55f;n4+=(n1-n4)*.06f;double u=tooth*2*Math.PI;float hum=(float)((Math.Sin(u)+.6*Math.Sin(2*u+.9)+.35*Math.Sin(3*u+2.1))*(1+.5*Math.Sin(u/9)));
  float x=(hum*P[0]+hit*tip*(.55f+.9f*n1)*P[1]+(n1-n4)*P[4]*(.35f+.65f*tip))*load*run+(float)Math.Sin(motor*2*Math.PI)*P[12]*run*(1+alone);
  double push=free<0?Math.Max(0,Math.Cos(ph))*c*2.2:0;n2+=(Noise()-n2)*.055f;n3+=(n2-n3)*.012f;float air=(n2-n3)*(float)(push*3.2)*run*P[7],thump=(float)(Math.Max(0,-Math.Cos(ph))*c)*2.6f*run*(free<0?1:0)*P[8]*(1+.6f*n2*6);
  double k0=t,k1=t-.046,k2=free-.055;x+=z*(float)(2.6*Math.Exp(-k0*420)+(k1>0?3.4*Math.Exp(-k1*300):0)+(k2>0?2.2*Math.Exp(-k2*360):0));
  float o=x*.14f*fade;for(int i=0;i<Modes;i++){float v=a1[i]*y1[i]-a2[i]*y2[i]+(x+(i<4?thump:0))*g[i];y2[i]=y1[i];y1[i]=v;o+=v*(i<3?1.5f:1)*fade;}
  o+=air*.9f;lp+=(o-lp)*P[10];hp+=(lp-hp)*.004f;return (lp-hp)*.24f*P[13];
 }
}
