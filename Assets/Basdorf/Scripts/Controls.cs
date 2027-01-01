using System;
using System.Runtime.InteropServices;
using UnityEngine;

/// <summary>Keyboard, mouse and gamepad. Wishes go to Game.wish, single commands are asked for with Hit().</summary>
public sealed class Controls {
 public enum Act {Use,Bring,Lights,View,Jump,Map,Pause,Hour,Weather,Fly,Fps,Screen,Picture,Goals,Count}
 public float sens=1,zoom=1;public bool flip,follow=true,locked;readonly bool[] hit=new bool[(int)Act.Count];
 double lx,ly,soft=60;bool padRun;uint padWas;float padBack;public bool pad;
 [StructLayout(LayoutKind.Sequential)] struct Pad {public uint packet;public ushort buttons;public byte lt,rt;public short lx,ly,rx,ry;}
#if UNITY_STANDALONE_WIN || UNITY_EDITOR_WIN
 [DllImport("xinput1_4.dll",EntryPoint="XInputGetState")] static extern uint GetPad(uint i,out Pad s);
#else
 static uint GetPad(uint i,out Pad s){s=default;return 1;}
#endif
 bool noPad;int padIndex;
 public void Load(){sens=PlayerPrefs.GetFloat("bf.sens",1);zoom=PlayerPrefs.GetFloat("bf.zoom",1);flip=PlayerPrefs.GetInt("bf.flip",0)==1;follow=PlayerPrefs.GetInt("bf.follow",1)==1;}
 public void Save(){PlayerPrefs.SetFloat("bf.sens",sens);PlayerPrefs.SetFloat("bf.zoom",zoom);PlayerPrefs.SetInt("bf.flip",flip?1:0);PlayerPrefs.SetInt("bf.follow",follow?1:0);PlayerPrefs.Save();}
 public bool Hit(Act a){bool h=hit[(int)a];hit[(int)a]=false;return h;}
 void Key(KeyCode k,Act a){if(Input.GetKeyDown(k))hit[(int)a]=true;}
 static float Axis(KeyCode a,KeyCode b,KeyCode c,KeyCode d)=>(Input.GetKey(b)||Input.GetKey(d)?1:0)-(Input.GetKey(a)||Input.GetKey(c)?1:0);
 static bool Alt=>Input.GetKey(KeyCode.LeftAlt)||Input.GetKey(KeyCode.RightAlt)||Input.GetKey(KeyCode.LeftControl)&&!Input.GetKey(KeyCode.Space)||Input.GetKey(KeyCode.LeftWindows);
 Vector2 Stick(short x,short y,float power){float a=x/32767f,b=y/32767f,l=Mathf.Sqrt(a*a+b*b);if(l<.16f)return Vector2.zero;float m=Mathf.Pow(Mathf.Min(1,(l-.16f)/.8f),power);return new Vector2(a/l*m,b/l*m);}
 /// <summary>Once per picture. play: the game runs and takes movement; fly: free camera.</summary>
 public void Poll(Game g,float dt,bool play,bool fly){
  Array.Clear(hit,0,hit.Length);if(!Alt){Key(KeyCode.F,Act.Use);Key(KeyCode.R,Act.Bring);Key(KeyCode.L,Act.Lights);Key(KeyCode.G,Act.Weather);Key(KeyCode.C,Act.View);Key(KeyCode.Space,Act.Jump);Key(KeyCode.M,Act.Map);Key(KeyCode.N,Act.Hour);Key(KeyCode.I,Act.Goals);}Key(KeyCode.Escape,Act.Pause);Key(KeyCode.F2,Act.Fly);Key(KeyCode.F3,Act.Fps);Key(KeyCode.F11,Act.Screen);Key(KeyCode.F12,Act.Picture);
  var w=g.wish;float x=Axis(KeyCode.A,KeyCode.D,KeyCode.LeftArrow,KeyCode.RightArrow),y=Axis(KeyCode.S,KeyCode.W,KeyCode.DownArrow,KeyCode.UpArrow);bool run=Input.GetKey(KeyCode.LeftShift)||Input.GetKey(KeyCode.RightShift),hand=Input.GetKey(KeyCode.Space)&&g.driving;double gas=0,brake=0;
  if(play&&(Input.GetKey(KeyCode.Q)||Input.GetKey(KeyCode.E))&&!fly){soft=30;lx+=((Input.GetKey(KeyCode.E)?1:0)-(Input.GetKey(KeyCode.Q)?1:0))*1.9*dt*sens;g.idle=0;}
  // gamepad (XInput)
  pad=false;if(!noPad&&(padBack-=dt)<=0){
   try{uint r=GetPad((uint)padIndex,out var p);if(r!=0){padIndex=(padIndex+1)&3;padBack=padIndex==0?1.5f:0;padRun=false;padWas=0;}
    else{
     pad=true;uint b=p.buttons,n=b&~padWas;padWas=b;var l=Stick(p.lx,p.ly,1.5f);var q=Stick(p.rx,p.ry,1.5f);if(l!=Vector2.zero){x=l.x;if(!g.driving)y=l.y;}if(q!=Vector2.zero&&play){soft=45;lx+=q.x*2.9*dt*sens;ly-=q.y*1.9*dt*sens*(flip?-1:1);g.idle=0;}
     if((n&0x10)!=0)hit[(int)Act.Pause]=true;if((n&0x20)!=0)hit[(int)Act.Map]=true;if((n&0x40)!=0)padRun=!padRun;if(l.magnitude<.1f)padRun=false;run|=padRun;if((n&0x100)!=0)hit[(int)Act.Lights]=true;if((n&0x4000)!=0)hit[(int)Act.Use]=true;if((n&0x8000)!=0)hit[(int)Act.View]=true;if((n&0x1000)!=0)hit[(int)Act.Jump]=true;
     if(g.driving){gas=p.rt>20?(p.rt-20)/235.0:0;brake=p.lt>20?(p.lt-20)/235.0:0;hand|=(b&0x1200)!=0;}
    }
   }catch(Exception){noPad=true;}
  }
  if(!play||fly||Alt){w.x=w.y=w.gas=w.brake=0;w.run=w.hand=false;}else{w.x=x;w.y=y;w.gas=gas;w.brake=brake;w.run=run;w.hand=hand;}
  if(play){
   if(locked||Input.GetMouseButton(0)||Input.GetMouseButton(1)){double mx=Input.GetAxisRaw("Mouse X")*20,my=Input.GetAxisRaw("Mouse Y")*20;if(mx!=0||my!=0){soft=60;const double k=.13*Math.PI/180;lx+=Math.Max(-400,Math.Min(400,mx))*k*sens;ly-=Math.Max(-400,Math.Min(400,my))*k*.8*sens*(flip?-1:1);g.idle=0;}}
   float s=Input.mouseScrollDelta.y;if(s!=0&&!fly&&g.view<3)zoom=Mathf.Clamp(zoom*Mathf.Pow(1.116f,-s),.55f,1.9f);
   if(lx!=0||ly!=0){double a=1-Math.Exp(-dt*soft),u=lx*a,v=ly*a;lx-=u;ly-=v;if(Math.Abs(lx)+Math.Abs(ly)<2e-5)lx=ly=0;g.TurnBy(u,v);}
  }else lx=ly=0;
  g.zoom=zoom;g.follow=follow;
 }
 public void Lock(bool on){if(locked==on&&Cursor.visible!=on)return;locked=on;Cursor.lockState=on?CursorLockMode.Locked:CursorLockMode.None;Cursor.visible=!on;}
}
