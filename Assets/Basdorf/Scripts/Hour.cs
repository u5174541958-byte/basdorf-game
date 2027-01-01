using System;
using UnityEngine;

/// <summary>A moment of the day: where sun and moon stand over Basdorf, how bright they are, how the air and the weather are.</summary>
public sealed class Hour {
 public string name;public float time;              // hours, summer time
 public float cloud=.42f,haze=1.15f,fog=1/5200f,low=1/160f,wind=.25f,wet,puddle,rain,mist=.25f;
 public static readonly Hour[] All={new Hour{name="День",time=15.7f,cloud=.60f},new Hour{name="Закат",time=20.12f,cloud=.55f,haze=1.6f,fog=1/3000f,low=1/90f,mist=.35f,wind=.12f},new Hour{name="Сумерки",time=21.22f,cloud=.45f,haze=1.4f,fog=1/2400f,low=1/70f,mist=.45f,wind=.08f,wet=.25f},new Hour{name="Ночь",time=.6f,cloud=.42f,haze=1.1f,fog=1/2200f,low=1/60f,mist=.55f,wind=.1f,wet=.45f,puddle=.5f}};
 // ---- what follows from the time
 public Vector3 sun,moon,light;                     // directions; light = the one that throws shadows
 public Vector3 key,disc;public float up,dark,day,moonlight;public bool night;public Vector4 old;
 const float Lat=52.72f*Mathf.Deg2Rad,Tilt=20*Mathf.Deg2Rad,Strength=3.3f;
 static Vector3 At(float turn,float tilt){float s=Mathf.Sin(Lat)*Mathf.Sin(tilt)+Mathf.Cos(Lat)*Mathf.Cos(tilt)*Mathf.Cos(turn),c=Mathf.Sqrt(Mathf.Max(1e-6f,1-s*s));return new Vector3(-Mathf.Cos(tilt)*Mathf.Sin(turn),s,(Mathf.Sin(tilt)-Mathf.Sin(Lat)*s)/Mathf.Cos(Lat)/c*c).normalized;}
 static float Ease(float a,float b,float x){x=Mathf.Clamp01((x-a)/(b-a));return x*x*(3-2*x);}
 /// <summary>Share of the light that gets through the air from a height given by the sine of its angle.</summary>
 static Vector3 Through(float mu,float haze){
  const double R=6360,T=6460;double r=R+.05,d=r*r*(mu*mu-1)+T*T,L=-r*mu+Math.Sqrt(Math.Max(0,d)),a=0,b=0,c=0;if(mu<-.004f)return Vector3.zero;const int N=48;
  for(int i=0;i<N;i++){double s=(i+.5)/N;s*=s;double w=(2*(i+.5)/N)/N*L;s*=L;double h=Math.Max(0,Math.Sqrt(r*r+s*s+2*r*mu*s)-R),q=Math.Exp(-h/8),m=Math.Exp(-h/1.2)*haze*4.436e-3,o=Math.Max(0,1-Math.Abs(h-25)/15)*1e-3;a+=(5.802e-3*q+m+.650*o)*w;b+=(13.558e-3*q+m+1.881*o)*w;c+=(33.1e-3*q+m+.085*o)*w;}
  return new Vector3((float)Math.Exp(-a),(float)Math.Exp(-b),(float)Math.Exp(-c))*Ease(-.004f,.012f,mu);
 }
 /// <summary>Height of the sun in degrees.</summary>
 public static float Height(float time)=>Mathf.Asin(At((time-13.05f)*15*Mathf.Deg2Rad,Tilt).y)*Mathf.Rad2Deg;
 public static readonly string[] Weather={"Ясно","Пасмурно","Дождь","Туман"};
 /// <summary>Any hour with any weather: the four hours of the menu are the corner stones. Shares of an overcast sky, rain and fog from 0 to 1.</summary>
 public static Hour Any(float time,float grey,float rain,float fog){
  float u=Height(time),s=1-Ease(5,17,u),d=1-Ease(-4,2,u),n=1-Ease(-11,-5,u);float M(float a,float b,float c,float e)=>Mathf.Lerp(Mathf.Lerp(Mathf.Lerp(a,b,s),c,d),e,n);var A=All;
  var h=new Hour{name="",time=time,cloud=M(A[0].cloud,A[1].cloud,A[2].cloud,A[3].cloud),haze=M(A[0].haze,A[1].haze,A[2].haze,A[3].haze),fog=M(A[0].fog,A[1].fog,A[2].fog,A[3].fog),low=M(A[0].low,A[1].low,A[2].low,A[3].low),mist=M(A[0].mist,A[1].mist,A[2].mist,A[3].mist),wind=M(A[0].wind,A[1].wind,A[2].wind,A[3].wind),wet=M(A[0].wet,A[1].wet,A[2].wet,A[3].wet),puddle=M(A[0].puddle,A[1].puddle,A[2].puddle,A[3].puddle)};
  float g=Mathf.Max(grey,rain);h.cloud=Mathf.Lerp(h.cloud,1.55f,g);h.haze=Mathf.Lerp(h.haze,2.1f,g);h.wind=Mathf.Lerp(h.wind,.42f,g);h.fog=Mathf.Lerp(h.fog,1/1500f,rain);h.low=Mathf.Lerp(h.low,1/120f,rain);h.wet=Mathf.Lerp(h.wet,1,Mathf.Clamp01(rain*1.6f));h.puddle=Mathf.Lerp(h.puddle,1,Mathf.Clamp01(rain*1.3f-.3f));h.rain=rain;
  h.fog=Mathf.Lerp(h.fog,1/125f,fog);h.low=Mathf.Lerp(h.low,1/48f,fog);h.mist=Mathf.Lerp(h.mist,.8f,fog);h.cloud=Mathf.Lerp(h.cloud,1.6f,fog);h.wet=Mathf.Max(h.wet,fog*.35f);h.wind=Mathf.Lerp(h.wind,.06f,fog);return h.Set();
 }
 public Hour Set(){
  sun=At((time-13.05f)*15*Mathf.Deg2Rad,Tilt);moon=At((time-.9f)*15*Mathf.Deg2Rad,-9*Mathf.Deg2Rad);up=Mathf.Asin(sun.y)*Mathf.Rad2Deg;
  dark=1-Ease(-5.5f,3.2f,up);day=Ease(1,16,up);moonlight=Ease(-5,-9,up)*Ease(-.02f,.14f,moon.y);night=up<-8.5f;light=up>-.9f?sun:moon.y>.06f&&up<-5?moon:new Vector3(sun.x,Mathf.Max(.12f,sun.y),sun.z).normalized;
  var t=Through(sun.y,haze);key=Vector3.Scale(t,new Vector3(1,.985f,.955f))*Strength;disc=t*Strength*520;if(up<=-.9f)key=new Vector3(.62f,.78f,1.08f)*.062f*moonlight;
  // the surfaces of the browser edition read the time of day from the colour of the sun
  float g=up>16?2.61f:up>4?Mathf.Lerp(1.39f,2.61f,(up-4)/12):up>-1?Mathf.Lerp(.9f,1.39f,(up+1)/5):.15f;old=up>4?new Vector4(Mathf.Lerp(3.95f,3.06f,Mathf.Clamp01((up-4)/12)),g,Mathf.Lerp(.48f,2.03f,Mathf.Clamp01((up-4)/12)),0):up>-9?new Vector4(.113f,.148f,.209f,1):new Vector4(.04f,.05f,.09f,0);return this;
 }
 /// <summary>Strength of the light outside of the air for the calculation of the sky.</summary>
 public float Outside=>night?.062f*Mathf.PI*Mathf.Max(.25f,moonlight):Strength*Mathf.PI;
 /// <summary>Share of the blue hour.</summary>
 public float Blue=>night?0:Ease(2,-4,up);
 /// <summary>How far the eye opens in the dark.</summary>
 public float Open=>Mathf.Lerp(Mathf.Lerp(2.2f,1.6f,Ease(3,24,up)),5.4f,dark*dark);
 /// <summary>Brightness that the eye wants to see.</summary>
 public float Want=>Mathf.Lerp(Mathf.Lerp(.125f,.100f,dark),.235f,Ease(3,26,up));
 public Vector3 Shine=>night?moon.y>.02f?moon:new Vector3(0,.3f,.95f):sun;
}
