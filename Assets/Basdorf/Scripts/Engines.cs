using System;

/// <summary>
/// The sound of a flat engine with six cylinders, calculated, no recording. Each row of three cylinders has its own exhaust and fires every 240 degrees of the crank:
/// short pulses run through a pipe that is open at its end, get a rough edge from the gas that streams out, and the intake howls along when the throttle is open.
/// </summary>
public sealed class Boxer {
 readonly double rate;double turn;readonly float[] pipeA,pipeB;int at;readonly int size;uint seed=99;
 float a1,a2,b1,b2,la,lb,hpa,hpb,hxa,hxb,na,nb,in1,in2,tone,mech1,mech2,click,clickP,dcL,dcR,boom,boom2,env,outL,outR,crackle,low;
 static readonly float[] own={1,.93f,1.06f,.97f,1.04f,.95f};readonly float[] now={1,1,1,1,1,1};
 public Boxer(double rate){this.rate=rate;size=(int)(rate*.02);pipeA=new float[size];pipeB=new float[size];}
 float Noise(){seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;return seed/2147483648f-1;}
 static float K(double f,double rate)=>(float)(1-Math.Exp(-2*Math.PI*f/rate));
 static float Pipe(float[] p,int at,double back){double r=at-back;if(r<0)r+=p.Length;int i=(int)r;float f=(float)(r-i);return p[i]*(1-f)+p[(i+1)%p.Length]*f;}
 /// <summary>One sample. load 0..1, open: loud exhaust (Sport) 0..1, inside 0..1, pops: unburnt fuel that burns in the exhaust 0..1, gain: 0 the engine stands still.</summary>
 public void Next(float rpm,float load,float open,float inside,float pops,float gain,out float L,out float R){
  float xa=0,xb=0;double step=rpm/60/rate;double before=turn*3;turn+=step;double after=turn*3;
  // three pulses for each turn, from the left and the right row by turns
  if(Math.Floor(after)!=Math.Floor(before)&&gain>.001f){
   int c=(int)(Math.Floor(after)%6);float part=(float)((after-Math.Floor(after))/Math.Max(1e-9,step*3));float rough=rpm<1100?.16f:.05f+.05f*(1-load);now[c]=own[c]*(1+rough*Noise());float idle=Math.Max(0,1-(rpm-700)/1100);
   float p=(.34f+.66f*load+.60f*idle)*now[c]*(.72f+.28f*Math.Min(1,rpm/5200))*6.2f;if((c&1)==0)xa=p;else xb=p;click=1;env=1;in1+=.25f*load;_=part;
  }
  if(turn>=2)turn-=2;
  if(pops>.01f&&Noise()>1-.0011f*pops){float p=(4+9*(Noise()*.5f+.5f))*pops;if(Noise()>0)xa+=p;else xb+=p;crackle=1;}
  // shape of a pulse: soft at low load, sharp when much burns
  float k=K(210+520*load+.045*rpm+260*open,rate);a1+=(xa-a1)*k;a2+=(a1-a2)*k;b1+=(xb-b1)*k;b2+=(b1-b2)*k;
  // gas that streams out is rough
  env*=1-K(95,rate);crackle*=1-K(26,rate);float z=Noise();na+=(z-na)*.52f;nb+=(Noise()-nb)*.52f;float rasp=(.05f+.30f*load*Math.Min(1,rpm/6000)+.5f*crackle)*(.55f+.45f*open);float ga=a2*(1+na*rasp*5),gb=b2*(1+nb*rasp*5);
  // pipes: 2.1 and .78 metres to the next open end, sound comes back upside down
  double d1=rate*.0079,d2=rate*.0027;float ra=Pipe(pipeA,at,d1),rb=Pipe(pipeB,at,d1+rate*.00022),sa=Pipe(pipeA,at,d2),sb=Pipe(pipeB,at,d2+rate*.00009);float loop=K(1500+1500*open,rate);la+=(ra-la)*loop;lb+=(rb-lb)*loop;
  float ya=ga-.50f*la-.34f*sa,yb=gb-.50f*lb-.34f*sb;pipeA[at]=ya;pipeB[at]=yb;at=(at+1)%size;
  // silencer
  float m=K(900+1900*open+1100*load+.10*rpm,rate);hxa+=(ya-hxa)*m;hxb+=(yb-hxb)*m;hpa+=(hxa-hpa)*K(38,rate);hpb+=(hxb-hpb)*K(38,rate);float oa=hxa-hpa,ob=hxb-hpb;
  // intake: the third order rings in the box in front of the throttle, loudest from 4500 on
  double w=turn*Math.PI*2*3;float howl=load*(.10f+.90f*Smooth((rpm-2600)/3800));tone=(float)(Math.Sin(w+.4)+.46*Math.Sin(2*w+1.3)+.24*Math.Sin(3*w+.2)+.20*Math.Sin(.5*w+.9)+.12*Math.Sin(4.5*w));in2+=(z-in2)*K(700,rate);float intake=(tone*(1+in2*1.6f)*.30f+in2*.5f)*howl;
  // valves, chains, injectors
  click*=1-K(300,rate);clickP+=.42f;if(clickP>6.2831853f)clickP-=6.2831853f;mech1+=(z-mech1)*.35f;mech2+=(mech1-mech2)*.16f;float ticking=(click*(float)Math.Sin(clickP)*.055f+(mech1-mech2)*(.05f+.05f*env))*(.35f+.65f*Math.Min(1,rpm/4000));
  // in the cabin: less hiss, more of the low end
  float mono=(oa+ob)*.5f;low+=(mono-low)*K(210,rate);boom+=(mono-boom)*K(620,rate);boom2+=(intake-boom2)*K(1100,rate);float cab=low*1.15f+boom*.42f+boom2*.52f+ticking*.25f;
  float wide=.62f;float l=oa*wide+ob*(1-wide)+intake*.34f+ticking,r=ob*wide+oa*(1-wide)+intake*.34f+ticking;l+=(cab-l)*inside;r+=(cab-r)*inside;
  outL=l*gain*.60f;outR=r*gain*.60f;dcL+=(outL-dcL)*K(18,rate);dcR+=(outR-dcR)*K(18,rate);L=outL-dcL;R=outR-dcR;L/=1+Math.Abs(L)*.55f;R/=1+Math.Abs(R)*.55f;
 }
 static float Smooth(float x){x=x<0?0:x>1?1:x;return x*x*(3-2*x);}
}
