using System;using System.IO;
static class P {
 const int SR=48000;static void Wav(string f,float[] d){using var w=new BinaryWriter(File.Create(f));w.Write("RIFF".ToCharArray());w.Write(36+d.Length*2);w.Write("WAVEfmt ".ToCharArray());w.Write(16);w.Write((short)1);w.Write((short)1);w.Write(SR);w.Write(SR*2);w.Write((short)2);w.Write((short)16);w.Write("data".ToCharArray());w.Write(d.Length*2);foreach(var v in d)w.Write((short)(Math.Max(-1,Math.Min(1,v))*32000));}
 static void Main(string[] a){
  float pump=.25f;if(a.Length>0){var v=a[0].Split(',');for(int i=0;i<Starter.P.Length;i++)Starter.P[i]=float.Parse(v[i]);pump=float.Parse(v[Starter.P.Length]);}bool quick=a.Length>1;
  foreach(var (make,name) in new[]{(Make.Mercedes,"merc"),(Make.Porsche,"porsche")})foreach(bool old in quick?new[]{false}:new[]{false,true}){
   var m=new Machine(make);var box=new Boxer(SR,make.simple&&!old);var st=new Starter(SR);int n=SR*(quick?3:6);var d=new float[n];float e=0,r=0,l=0,eng=0,rpm=0,cr=0;bool turns=false;double c1=0,c2=0,c3=0,T=2*Math.PI/SR,ph=0,half=0;float n1=0,lp=0,lp2=0;uint seed=77;float Z(){seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;return seed/2147483648f-1;}
   float k=(float)(1-Math.Exp(-1/(SR*.07)));m.Start();double load=0;string trace="";
   for(int i=0;i<n;i++){
    if(i%800==0){double th=i>SR*4.2&&i<SR*5.2?.75:0;if(!make.simple){if(th>0){m.rpm+=(5200-m.rpm)*.07;m.throttle=th;}else{m.Drive(0,0,1/60.0);}}else if(th>0)m.rpm+=(3600-m.rpm)*.05;else if(m.On&&i>SR*3)m.rpm+=(make.idle-m.rpm)*.06;m.Step(1/60.0,0,0,0,true,false);eng=m.On?1:m.power==Machine.Power.Crank&&!old?pump:0;rpm=(float)m.rpm;load=m.On?th:0;if(i%(SR/5)==0)trace+=" "+rpm.ToString("0");}
    bool on=m.power==Machine.Power.Crank;e+=(eng-e)*k*(eng>e&&!old?2.4f:1);r+=(rpm-r)*k;l+=((float)load-l)*k;float o=0;
    if(!old){if(on&&!turns)st.Go(make.simple);if(!on&&turns)box.cold=1;turns=on;if(st.Busy)o+=st.Next(on);if(e>.0005f){box.Next(r,l,make.simple?.12f*l:.2f*l,0,0,e,out var L,out var R);float q=make.simple?5.6f:3.1f;o+=(L+R)*.5f*q*1.25f;}}
    else{cr+=((on?1:0)-cr)*k*1.5f;float z=Z();if(cr>.003f){double w=1+.16*Math.Sin(c2);c1+=T*295*w;c2+=T*(r/60*(make.simple?4:3));c3+=T*1180*w;float sq=(float)(Math.Sin(c1)+.5*Math.Sin(2*c1)+.35*Math.Sin(3*c1)+.22*Math.Sin(c3)),pu=(float)Math.Max(0,Math.Sin(c2));o+=cr*(sq*(.030f+.030f*pu)+n1*.10f*pu);n1+=(z-n1)*.08f;}
     if(!make.simple&&e>.0005f){box.Next(r,l,.2f*l,0,0,e,out var L,out var R);o+=(L+R)*.5f*1.55f*1.25f;}
     if(make.simple&&e>.002f){double f=r/60*4;ph+=f/SR;if(ph>=1)ph-=1;half+=f/4/SR;if(half>=1)half-=1;double t=ph*2*Math.PI,u=half*2*Math.PI;float x=(float)(Math.Sin(t)+.55*Math.Sin(2*t+.6)+.30*Math.Sin(3*t+1.9)+.16*Math.Sin(4*t+.2)+.30*Math.Sin(u+.4)+.22*Math.Sin(2*u+1.1)+.16*Math.Sin(3*u));x*=.55f+.45f*(float)Math.Sin(t*.5+.3)*.35f;n1+=(z-n1)*.08f;x+=n1*(.5f+l*1.1f);float c=.035f+l*.07f+(r-800)/6500*.06f;lp+=(x-lp)*c;lp2+=(lp-lp2)*c*1.6f;o+=lp2*e*(.16f+l*.12f+(r-800)/6500*.07f);}}
    o*=.8f;o/=1+Math.Abs(o);d[i]=o;}
   Wav((quick?a[1]:"")+name+(old?"_old":"")+".wav",d);if(quick)continue;double S(double t0,double t1){double q=0;int p=(int)(t0*SR),z=(int)(t1*SR);for(int i=p;i<z;i++)q+=d[i]*d[i];return Math.Sqrt(q/(z-p));}double pk=0;foreach(var v in d)pk=Math.Max(pk,Math.Abs(v));
   Console.WriteLine($"{name}{(old?" old":"")}: starter {S(.25,make.start-.05):0.000} catch {S(make.start+.05,make.start+.5):0.000} idle {S(3.2,4.1):0.000} revs {S(4.6,5.2):0.000} peak {pk:0.00} rpm{trace}");
  }
 }
}
