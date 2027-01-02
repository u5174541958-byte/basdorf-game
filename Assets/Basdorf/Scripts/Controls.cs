using System;
using System.Runtime.InteropServices;
using UnityEngine;

/// <summary>Keyboard, mouse and gamepad. Wishes go to Game.wish, single commands are asked for with Hit().</summary>
public sealed class Controls {
 public enum Act {Use,Bring,Lights,View,Jump,Map,Pause,Hour,Weather,Fly,Fps,Screen,Picture,Goals,Engine,High,Left,Right,Hazard,Panel,Touch,Track,Up,Down,NavL,NavR,NavU,NavD,Ok,Back,Count}
 public float sens=1,zoom=1;public bool flip,follow=true,locked;readonly bool[] hit=new bool[(int)Act.Count];
 double lx,ly,soft=60;bool padRun;uint padWas;float padBack;public bool pad;
 [StructLayout(LayoutKind.Sequential)] struct Pad {public uint packet;public ushort buttons;public byte lt,rt;public short lx,ly,rx,ry;}
#if UNITY_STANDALONE_WIN || UNITY_EDITOR_WIN
 [DllImport("xinput1_4.dll",EntryPoint="XInputGetState")] static extern uint GetPad(uint i,out Pad s);
#else
 static uint GetPad(uint i,out Pad s){s=default;return 1;}
#endif
 bool noPad;int padIndex;float padHold;
 /// <summary>The cursor is free while somebody sits in the car: panel (the strip with the switches is open) or the touch screen. WASD goes on driving, the arrows belong to the panel.</summary>
 public bool radio,wheel;public Vector2 pull;public float roll;       // radio: its key is held; wheel: the mouse chooses a station
 public bool panel,touch;public bool Free=>panel||touch;
 public void Load(){sens=PlayerPrefs.GetFloat("bf.sens",1);zoom=PlayerPrefs.GetFloat("bf.zoom",1);flip=PlayerPrefs.GetInt("bf.flip",0)==1;follow=PlayerPrefs.GetInt("bf.follow",1)==1;}
 public void Save(){PlayerPrefs.SetFloat("bf.sens",sens);PlayerPrefs.SetFloat("bf.zoom",zoom);PlayerPrefs.SetInt("bf.flip",flip?1:0);PlayerPrefs.SetInt("bf.follow",follow?1:0);PlayerPrefs.Save();}
 public bool Hit(Act a){bool h=hit[(int)a];hit[(int)a]=false;return h;}
 /// <summary>For the check: as if the key had been pressed.</summary>
 public void Force(Act a){hit[(int)a]=true;}
 void Key(KeyCode k,Act a){if(Input.GetKeyDown(k))hit[(int)a]=true;}
 static float Axis(KeyCode a,KeyCode b,KeyCode c,KeyCode d)=>(Input.GetKey(b)||Input.GetKey(d)?1:0)-(Input.GetKey(a)||Input.GetKey(c)?1:0);
 static bool Alt=>Input.GetKey(KeyCode.LeftAlt)||Input.GetKey(KeyCode.RightAlt)||Input.GetKey(KeyCode.LeftControl)&&!Input.GetKey(KeyCode.Space)||Input.GetKey(KeyCode.LeftWindows);
 Vector2 Stick(short x,short y,float power){float a=x/32767f,b=y/32767f,l=Mathf.Sqrt(a*a+b*b);if(l<.16f)return Vector2.zero;float m=Mathf.Pow(Mathf.Min(1,(l-.16f)/.8f),power);return new Vector2(a/l*m,b/l*m);}
 /// <summary>Once per picture. play: the game runs and takes movement; fly: free camera.</summary>
 public void Poll(Game g,float dt,bool play,bool fly){
  Array.Clear(hit,0,hit.Length);if(!Alt){Key(KeyCode.F,Act.Use);Key(KeyCode.R,g.driving?Act.Up:Act.Bring);Key(KeyCode.L,Act.Lights);Key(KeyCode.G,Act.Weather);Key(KeyCode.C,Act.View);Key(KeyCode.Space,Act.Jump);Key(KeyCode.M,Act.Map);Key(KeyCode.N,Act.Hour);Key(KeyCode.I,Act.Goals);Key(KeyCode.Tab,Act.Panel);if(g.driving){Key(KeyCode.T,Act.Engine);Key(KeyCode.K,Act.High);Key(KeyCode.Q,Act.Left);Key(KeyCode.E,Act.Right);Key(KeyCode.X,Act.Hazard);Key(KeyCode.V,Act.Touch);Key(KeyCode.Z,Act.Down);Key(KeyCode.PageUp,Act.Up);Key(KeyCode.PageDown,Act.Down);}}
  radio=!Alt&&Input.GetKey(KeyCode.B);if(panel){Key(KeyCode.LeftArrow,Act.NavL);Key(KeyCode.RightArrow,Act.NavR);Key(KeyCode.UpArrow,Act.NavU);Key(KeyCode.DownArrow,Act.NavD);Key(KeyCode.Return,Act.Ok);Key(KeyCode.KeypadEnter,Act.Ok);}Key(KeyCode.Escape,Act.Pause);Key(KeyCode.F2,Act.Fly);Key(KeyCode.F3,Act.Fps);Key(KeyCode.F11,Act.Screen);Key(KeyCode.F12,Act.Picture);
  var w=g.wish;const KeyCode none=KeyCode.None;float x=panel?Axis(KeyCode.A,KeyCode.D,none,none):Axis(KeyCode.A,KeyCode.D,KeyCode.LeftArrow,KeyCode.RightArrow),y=panel?Axis(KeyCode.S,KeyCode.W,none,none):Axis(KeyCode.S,KeyCode.W,KeyCode.DownArrow,KeyCode.UpArrow);bool horn=play&&!fly&&g.driving&&!Alt&&Input.GetKey(KeyCode.H);bool run=Input.GetKey(KeyCode.LeftShift)||Input.GetKey(KeyCode.RightShift),hand=Input.GetKey(KeyCode.Space)&&g.driving;double gas=0,brake=0;
  if(play&&!g.driving&&(Input.GetKey(KeyCode.Q)||Input.GetKey(KeyCode.E))&&!fly){soft=30;lx+=((Input.GetKey(KeyCode.E)?1:0)-(Input.GetKey(KeyCode.Q)?1:0))*1.9*dt*sens;g.idle=0;}
  // gamepad (XInput)
  pad=false;if(!noPad&&(padBack-=dt)<=0){
   try{uint r=GetPad((uint)padIndex,out var p);if(r!=0){padIndex=(padIndex+1)&3;padBack=padIndex==0?1.5f:0;padRun=false;padWas=0;}
    else{
     pad=true;uint b=p.buttons,n=b&~padWas;padWas=b;var l=Stick(p.lx,p.ly,1.5f);var q=Stick(p.rx,p.ry,1.5f);if(l!=Vector2.zero){x=l.x;if(!g.driving)y=l.y;}if(wheel){if(q.magnitude>.3f)pull=q;}else if(q!=Vector2.zero&&play){soft=45;lx+=q.x*2.9*dt*sens;ly-=q.y*1.9*dt*sens*(flip?-1:1);g.idle=0;}
     void On(uint bit,Act a){if((n&bit)!=0)hit[(int)a]=true;}On(0x10,Act.Pause);On(0x20,Act.Map);if((n&0x40)!=0&&!g.driving)padRun=!padRun;if(l.magnitude<.1f)padRun=false;run|=padRun;On(0x4000,Act.Use);On(0x8000,Act.View);
     if(panel){On(0x4,Act.NavL);On(0x8,Act.NavR);On(0x1,Act.NavU);On(0x2,Act.NavD);On(0x1000,Act.Ok);On(0x2000,Act.Back);padHold=-1;}
     else{On(0x100,Act.Lights);On(0x1000,Act.Jump);if(g.driving){On(0x8,Act.Right);On(0x1,Act.High);radio|=(b&0x2)!=0;On(0x80,Act.Touch);On(0x2000,Act.Down);
      if((b&0x4)!=0){if((n&0x4)!=0)padHold=0;if(padHold>=0&&(padHold+=dt)>.32f){hit[(int)Act.Panel]=true;padHold=-1;}}else if(padHold>=0){if(padHold>0)hit[(int)Act.Left]=true;padHold=-1;}}else On(0x4,Act.Panel);}       // cross to the left: short the indicator, long the panel
     if(g.driving){gas=p.rt>20?(p.rt-20)/235.0:0;brake=p.lt>20?(p.lt-20)/235.0:0;hand|=(b&0x200)!=0||(b&0x1000)!=0&&!panel;horn|=(b&0x40)!=0;}
    }
   }catch(Exception){noPad=true;}
  }
  g.mech.horn=horn;if(!play||fly||Alt){w.x=w.y=w.gas=w.brake=0;w.run=w.hand=false;}else{w.x=x;w.y=y;w.gas=gas;w.brake=brake;w.run=run;w.hand=hand;}
  if(play){
   if(wheel){pull=Vector2.ClampMagnitude(pull+new Vector2(Input.GetAxisRaw("Mouse X"),Input.GetAxisRaw("Mouse Y"))*.11f,1);roll+=Input.mouseScrollDelta.y;}else if(locked||!Free&&Input.GetMouseButton(0)||Input.GetMouseButton(1)){double mx=Input.GetAxisRaw("Mouse X")*20,my=Input.GetAxisRaw("Mouse Y")*20;if(mx!=0||my!=0){soft=60;const double k=.13*Math.PI/180;lx+=Math.Max(-400,Math.Min(400,mx))*k*sens;ly-=Math.Max(-400,Math.Min(400,my))*k*.8*sens*(flip?-1:1);g.idle=0;}}
   float s=wheel?0:Input.mouseScrollDelta.y;if(s!=0&&!fly&&!Free&&g.driving&&g.mech.Manual)hit[(int)(s>0?Act.Up:Act.Down)]=true;else if(s!=0&&!fly&&!Free&&g.view<3)zoom=Mathf.Clamp(zoom*Mathf.Pow(1.116f,-s),.55f,1.9f);
   if(lx!=0||ly!=0){double a=1-Math.Exp(-dt*soft),u=lx*a,v=ly*a;lx-=u;ly-=v;if(Math.Abs(lx)+Math.Abs(ly)<2e-5)lx=ly=0;g.TurnBy(u,v);}
  }else lx=ly=0;
  g.zoom=zoom;g.follow=follow;
 }
 public void Lock(bool on){if(locked==on&&Cursor.visible!=on)return;locked=on;Cursor.lockState=on?CursorLockMode.Locked:CursorLockMode.None;Cursor.visible=!on;}
}
