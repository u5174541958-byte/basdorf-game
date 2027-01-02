using System;
using System.Collections.Generic;
using System.Globalization;

/// <summary>Where the pieces of a car sit: wheels, steering wheel, hands of the instruments, lamps, display, driver. Metres from the middle between the axles on the ground, x right, y up, z ahead.</summary>
public sealed class Rig {
 /// <summary>A hand of an instrument. what: speed, rpm, oil, press, water, fuel, volts, clockh, clockm, clocks. lo..hi is the range of the scale, from..to its turn in radians.</summary>
 public sealed class Hand {public string m,what;public V3 at,axis;public double lo,hi=1,from,to;public double[] val,turn;
  public double At(double v){if(val==null)return from+(to-from)*Math.Max(0,Math.Min(1,(v-lo)/(hi-lo)));int n=val.Length;if(v<=val[0])return turn[0];for(int i=1;i<n;i++)if(v<val[i])return turn[i-1]+(turn[i]-turn[i-1])*(v-val[i-1])/(val[i]-val[i-1]);return turn[n-1];}}
 /// <summary>A place that shines. kind: low, high, day, park, blinkf, blinkr, tail, brake, back, fogf, fogr, plate; side -1 left, 1 right, 0 middle.</summary>
 public sealed class Lamp {public string kind;public int side;public V3 at,dir;}
 public string stand;public V3 standAt;public string body,glass,steering,screen,spoiler,lift;public readonly string[] hub=new string[4];public readonly string[] wheel=new string[4];public readonly V3[] wheelAt=new V3[4];public V3 steerAt,steerAxis=new V3(0,0,1);public double steerRatio=14,steerMost=7.8;
 public readonly List<Hand> hands=new List<Hand>();public readonly List<Lamp> lamps=new List<Lamp>();
 public V3 screenAt;public Turn screenTurn=Turn.X(0);public double screenW=.2,screenH=.12;
 public V3 eye=new V3(-.386,1.249,-.1665),hip=new V3(-.386,.562,-.111),look=new V3(.065,1.197,.489);public double lean=-.111,thigh=-1.59,shin=-.59,rimR=.182,down=12,tilt=.278;
 public V3 Low(int side){foreach(var l in lamps)if(l.kind=="low"&&l.side==side)return l.at;return new V3(side*.62,.68,2.2);}
 public static readonly Rig Mercedes=Make0();
 static Rig Make0(){
  var r=new Rig{body="mercedes_body",glass="mercedes_glass",steering="mercedes_steering",steerAt=new V3(-.38559295,.91620387,.36484775),steerAxis=new V3(-.00045975,-.27486761,.96148197),screen="merc_unit",screenAt=new V3(.048,.902,.596),screenTurn=Turn.Y(.105)*Turn.X(.19),screenW=.300,screenH=.200};
  string[] n={"mercedes_fl","mercedes_fr","mercedes_bl","mercedes_br"};V3[] w={new V3(-.7994144,.34215643,1.58708995),new V3(.79941469,.34215643,1.58823835),new V3(-.80816949,.34162649,-1.58776381),new V3(.80816902,.34162652,-1.58571646)};for(int i=0;i<4;i++){r.wheel[i]=n[i];r.wheelAt[i]=w[i];}
  r.hands.Add(new Hand{m="mercedes_speedneedle",what="speed",at=new V3(-.383796375,.97584725,.6847775),axis=new V3(0,0,1),lo=0,hi=257,to=-265*Math.PI/180});r.hands.Add(new Hand{m="mercedes_rpmneedle",what="rpm",at=new V3(-.289400125,.9832195,.6849625),axis=new V3(0,0,1),lo=0,hi=7000,to=-265*Math.PI/180});
  foreach(int s in new[]{-1,1}){r.Add("low",s,s*.66,.685,2.36,0,-.02,1);r.Add("blinkf",s,s*.858,.676,2.19,s*.62,0,.78);r.Add("blinkr",s,s*.79,.742,-2.745,s*.35,0,-.94);r.Add("brake",s,s*.60,.76,-2.80,0,0,-1);r.Add("back",s,s*.45,.74,-2.80,0,0,-1);}
  return r;
 }
 void Add(string kind,int side,double x,double y,double z,double a,double b,double c)=>lamps.Add(new Lamp{kind=kind,side=side,at=new V3(x,y,z),dir=new V3(a,b,c)});
 /// <summary>One line for each piece, fields with semicolons, written by tools/unity/car.</summary>
 public static Rig Read(string text){
  var r=new Rig();var c=CultureInfo.InvariantCulture;int w=0;
  foreach(var line in text.Split('\n')){
   var q=line.Trim().Split(';');if(q.Length<2)continue;double N(int i)=>double.Parse(q[i],c);V3 P(int i)=>new V3(N(i),N(i+1),N(i+2));
   switch(q[0]){
    case "stand":r.stand=q[1];r.standAt=P(2);break;case "body":r.body=q[1];break;case "glass":r.glass=q[1];break;case "wheel":r.wheel[w]=q[1];if(r.wheel[w]=="")r.wheel[w]=null;if(q.Length>5)r.hub[w]=q[5];r.wheelAt[w++]=P(2);break;case "spoiler":r.spoiler=q[1];r.lift=q[2];break;
    case "dial":{var k=q[9].Split(' ');var h=new Hand{m=q[1],what=q[2],at=P(3),axis=P(6),val=new double[k.Length],turn=new double[k.Length]};for(int i=0;i<k.Length;i++){var z=k[i].Split(':');h.val[i]=double.Parse(z[0],c);h.turn[i]=double.Parse(z[1],c);}r.hands.Add(h);break;}
    case "steering":r.steering=q[1];r.steerAt=P(2);r.steerAxis=P(5);r.steerRatio=N(8);r.steerMost=N(9);r.rimR=N(10);r.tilt=N(11);break;
    case "hand":r.hands.Add(new Hand{m=q[1],what=q[2],at=P(3),axis=P(6),lo=N(9),hi=N(10),from=N(11),to=N(12)});break;
    case "lamp":r.Add(q[1],(int)N(2),N(3),N(4),N(5),N(6),N(7),N(8));break;
    case "screen":r.screen=q[1];r.screenAt=P(2);r.screenTurn=Turn.Y(N(5))*Turn.X(N(6))*Turn.Z(N(7));r.screenW=N(8);r.screenH=N(9);break;
    case "eye":r.eye=P(1);r.down=N(4);break;case "look":r.look=P(1);break;case "seat":r.hip=P(1);r.lean=N(4);r.thigh=N(5);r.shin=N(6);break;
   }
  }
  return r;
 }
}
