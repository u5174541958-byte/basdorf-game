using System;
using UnityEngine;

/// <summary>Sounds made by calculation, no recordings: eight cylinder engine, wind, tyres, steps, a bump.</summary>
public sealed class Sound : MonoBehaviour {
 public float volume=.8f;[NonSerialized] public float engine,rpm=800,load,wind,skid,inside,hit;[NonSerialized] public int steps;
 double rate=48000,ph,half;float e,r=800,l,w,s,i,h,n1,n2,n3,lp,lp2,lp3,bp1,bp2,st,stf;int seen;uint seed=12345;
 void Awake(){rate=AudioSettings.outputSampleRate;}
 float Noise(){seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;return seed/2147483648f-1;}
 /// <summary>Once per picture from the state of the game.</summary>
 public void Feed(Game g,bool live,float dt){
  bool car=live&&g.driving;float v=car?Mathf.Abs((float)g.c.v):0;engine=car?1:0;rpm=(float)g.rpm;load=car?Mathf.Abs((float)g.c.thr):0;wind=live?.20f+Mathf.Min(1,v/38)*.8f:0;inside=car&&g.view>=3?1:0;
  double sx=Math.Sin(g.c.yaw),cz=Math.Cos(g.c.yaw),side=Math.Abs(g.c.vx*cz-g.c.vz*sx);skid=car?Mathf.Clamp01(((float)side-1.6f)/3)+(g.wish.hand&&v>3?.45f:0):0;if(g.bump>0){hit=Mathf.Max(hit,(float)g.bump);g.bump=0;}
  int k=(int)Math.Floor(g.p.ph/Math.PI);if(k!=seen){seen=k;if(live&&!g.driving&&g.p.gr&&g.p.sp>.6)steps++;}
 }
 int done;
 void OnAudioFilterRead(float[] d,int ch){
  float k=(float)(1-Math.Exp(-1/(rate*.07)));int n=d.Length/ch;
  for(int a=0;a<n;a++){
   e+=(engine-e)*k;r+=(rpm-r)*k;l+=(load-l)*k;w+=(wind-w)*k*.3f;s+=(skid-s)*k;i+=(inside-i)*k;float o=0,z=Noise();
   if(e>.002f){
    double f=r/60*4;ph+=f/rate;if(ph>=1)ph-=1;half+=f/4/rate;if(half>=1)half-=1;double t=ph*2*Math.PI,u=half*2*Math.PI;
    float x=(float)(Math.Sin(t)+.55*Math.Sin(2*t+.6)+.30*Math.Sin(3*t+1.9)+.16*Math.Sin(4*t+.2)+.30*Math.Sin(u+.4)+.22*Math.Sin(2*u+1.1)+.16*Math.Sin(3*u));x*=.55f+.45f*(float)Math.Sin(t*.5+.3)*.35f;n1+=(z-n1)*.08f;x+=n1*(.5f+l*1.1f);
    float c=.035f+l*.07f+(r-800)/6500*.06f;c*=1-.45f*i;lp+=(x-lp)*c;lp2+=(lp-lp2)*c*1.6f;o+=lp2*e*(.16f+l*.12f+(r-800)/6500*.07f);
   }
   n2+=(z-n2)*.018f;n3+=(n2-n3)*.018f;o+=(n2-n3)*w*(1.2f+2.4f*w)*(1-.5f*i);
   if(s>.01f){bp1+=(z-bp1)*.19f;bp2+=(bp1-bp2)*.12f;o+=(bp1-bp2)*s*.11f;}
   if(steps!=done){done=steps;st=1;stf=.05f+.03f*(Noise()*.5f+.5f);}if(st>.001f){st*=.9982f;lp3+=(z-lp3)*stf;o+=lp3*st*st*.55f;}
   if(hit>.01f){hit*=.9994f;h+=(z*hit-h)*.02f;o+=h*.9f;}
   o*=volume;o=o/(1+Math.Abs(o));for(int c2=0;c2<ch;c2++)d[a*ch+c2]+=o;
  }
 }
}
