using System;
using System.Collections.Generic;
using UnityEngine;

/// <summary>What is seen of the radio: the wheel with the stations (hold B) and the small sign after tuning.</summary>
public sealed class RadioUi {
 readonly App a;readonly Ink ink;public RenderTexture dial,sign;float show,card,held,calm;readonly float[] big=new float[16];public bool open;public int pick;
 static readonly Color White=Ink.Hex(0xf2f6f4),Soft=Ink.Hex(0xa9bab5),Dim=Ink.Hex(0x71837e),Mint=Ink.Hex(0x73e9c5),Red=Ink.Hex(0xff5c4d);
 Radio R=>a.radio;int All=>R.stations.Count+1;
 public RadioUi(App a,Ink ink){this.a=a;this.ink=ink;}
 static RenderTexture Make(int w,int h,string n){var t=new RenderTexture(w,h,0,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB){name=n,hideFlags=HideFlags.HideAndDontSave,antiAliasing=4,filterMode=FilterMode.Bilinear,wrapMode=TextureWrapMode.Clamp};t.Create();return t;}
 /// <summary>Once per picture. may: somebody drives and the game runs. Short press: next station, long: the wheel.</summary>
 public void Feed(bool may,Controls c,float raw){
  if(may&&c.radio){held+=raw;if(!open&&held>.2f){a.Hands();Open();}}else{if(may&&held>0&&!open)R.Turn(1);if(open)Close(may);held=0;}c.wheel=open;
  if(open){var v=c.pull;if(v.magnitude>.34f){int n=Mathf.RoundToInt(Mathf.Repeat(Mathf.Atan2(v.x,v.y)*Mathf.Rad2Deg,360)/360*All)%All;if(n!=pick){pick=n;calm=0;R.Tick();}}if(c.roll!=0){R.SetVolume(R.volume+c.roll*.05f);}calm+=raw;if(calm>.25f)Take();}
  c.roll=0;show=Mathf.MoveTowards(show,open?1:0,raw*(open?8:5));bool up=R.sign>0&&!open&&may;card=Mathf.MoveTowards(card,up?1:0,raw*(up?5:3));for(int i=0;i<big.Length;i++)big[i]=Mathf.Lerp(big[i],open&&i==pick?1:0,1-Mathf.Exp(-raw*16));if(show>0)Wheel();if(card>0)Sign();
 }
 public void Open(){open=true;pick=R.on?R.at:All-1;calm=0;a.controls.pull=Vector2.zero;a.controls.roll=0;R.Tick();}
 void Take(){if(pick==All-1)R.Off();else if(pick!=R.at||!R.on)R.Tune(pick);}
 void Close(bool take){if(take)Take();open=false;if(R.on)R.sign=Mathf.Min(R.sign,2.5f);}
 void Logo(Radio.Station q,float x,float y,float r,float strength){
  if(q.logo){ink.Disc(x,y,r+2,Ink.Hex(0x26302f,strength));ink.Medal(q.logo,x,y,r,new Color(1,1,1,strength));return;}int h=Mathf.Abs(q.name.GetHashCode());var c=Color.HSVToRGB(h%360/360f,.55f,.42f);c.a=strength;ink.Disc(x,y,r,c);string t="";foreach(var w in q.name.Split(' '))if(w!=""&&t.Length<2)t+=char.ToUpperInvariant(w[0]);ink.Text(t,x,y,Mathf.RoundToInt(r*.82f),new Color(1,1,1,strength),0,true);
 }
 public void Wheel(){
  if(!dial)dial=Make(1000,1000,"radio wheel");ink.Begin(dial);ink.Clear();const float o=500,ring=352;ink.Disc(o,o,492,Ink.Hex(0x05090a,.34f));ink.Disc(o,o,470,Ink.Hex(0x070c0d,.46f));ink.Ring(o,o,ring-1,ring+1,0,360,Ink.Hex(0x51635f,.55f));int n=All;
  for(int i=0;i<n;i++){
   float w=i*Mathf.PI*2/n,x=o+Mathf.Sin(w)*ring,y=o-Mathf.Cos(w)*ring,k=big[i],r=Mathf.Lerp(74,98,k);if(k>.01f){for(int g=3;g>0;g--)ink.Disc(x,y,r+8+g*7*k,Ink.Hex(0x73e9c5,.07f*k));ink.Ring(x,y,r+5,r+11,0,360,Ink.Hex(0x73e9c5,k));}
   if(i<n-1)Logo(R.stations[i],x,y,r,.62f+.38f*k);else{ink.Disc(x,y,r,Ink.Hex(0x141d1d,.95f));float e=r*.40f;ink.Ring(x,y,e-3,e+3,38,322,Color.Lerp(Soft,White,k));ink.Rect(x-3,y-e-6,6,e+2,Color.Lerp(Soft,White,k));}
  }
  var v=a.controls.pull;if(v.magnitude>.05f)ink.Disc(o+v.x*206,o-v.y*206,7,Ink.Hex(0x73e9c5,.85f));
  if(pick<n-1){var q=R.stations[pick];bool live=R.on&&R.at==pick;ink.Text(q.name,o,o-62,50,White,0,true,430);ink.Text(q.tag,o,o-14,22,Soft,0,false,400);ink.Disc(o-52,o+32,5,live?Red:Dim);ink.Text("В ЭФИРЕ",o+8,o+32,18,live?White:Dim,0,true);ink.Text(q.Now!=null?q.Now.title:"",o,o+66,23,Mint,0,true,400);if(live)for(int i=0;i<16;i++){float b=Mathf.Max(3,R.bars[i]*34);ink.Round(o-78+i*10,o+122-b,6,b,2,Ink.Hex(0x73e9c5,.5f+.5f*R.bars[i]));}}
  else{ink.Text("Без радио",o,o-20,46,White,0,true,430);ink.Text("Только дорога",o,o+26,22,Soft,0);}
  ink.Text("Громкость "+Mathf.RoundToInt(R.volume*100)+" % · колесо мыши",o,o+156,18,Dim,0);ink.End();
 }
 public void Sign(){
  if(!sign)sign=Make(760,150,"radio sign");ink.Begin(sign);ink.Clear();var q=R.Q;if(!R.on||q==null){ink.Round(230,40,300,70,35,Ink.Hex(0x0a1112,.84f));ink.Text("Радио выключено",380,75,26,Soft,0);ink.End();return;}
  ink.Round(40,12,680,126,63,Ink.Hex(0x0a1112,.84f));Logo(q,103,75,52,1);ink.Text(q.name,176,56,35,White,-1,true,390);ink.Text(q.Now!=null?q.Now.title:"",176,96,23,Soft,-1,false,390);for(int i=0;i<9;i++){float b=Mathf.Max(5,R.bars[i*2]*58);ink.Round(590+i*11,75-b/2,6,b,3,Mint);}ink.End();
 }
 /// <summary>In OnGUI.</summary>
 public void Draw(){
  if(Event.current.type!=EventType.Repaint)return;float H=Screen.height,W=Screen.width;if(card>0&&sign){float k=H/1080f,e=card*card*(3-2*card);ink.Over(new Rect(W/2-380*k,(-130+148*e)*k,760*k,150*k),sign,e);}
  if(show>0&&dial){float e=show*show*(3-2*show),d=H*.84f*(.93f+.07f*e);ink.Over(new Rect((W-d)/2,(H-d)/2,d,d),dial,e);}
 }
}
