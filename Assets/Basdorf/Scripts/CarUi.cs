using System;
using System.Collections.Generic;
using UnityEngine;

/// <summary>
/// What is seen of the car on the screen of the player: the round gauge in the corner and the panel with the switches (Tab): one row for the car, one for the music.
/// The panel is used with the mouse, with the arrow keys and Enter, or with the cross of the gamepad; WASD goes on driving meanwhile.
/// </summary>
public sealed class CarUi : IDisposable {
 sealed class Tile {public string name,state,act,text;public bool on;public Color c=Mint;public int icon;public float w=Size;public Action press;}
 readonly App a;readonly Ink ink;public bool open;public int row;readonly int[] at=new int[2];public float show;float glide,drawn=-9,gaugeAt=-9,rpm,moved;Vector2 mouse;
 public RenderTexture strip,gauge;readonly List<Tile>[] rows={new List<Tile>(),new List<Tile>()};const float Size=62,Gap=8,High=190;
 static Color C(uint v,float k=1)=>Ink.Hex(v,k);
 static readonly Color White=C(0xf1f6f3),Soft=C(0xa9bcb6),Dim=C(0x6d8080),Mint=C(0x73e9c5),Amber=C(0xffb14a),Red=C(0xff5a52),Blue=C(0x7fc0ff),Dark=C(0x07110f),Plate=C(0x142022,.92f),Over=C(0x24383a,.96f);
 public CarUi(App a,Ink ink){this.a=a;this.ink=ink;}
 Game G=>a.game;Machine M=>a.game.mech;Radio R=>a.radio;
 public void Toggle(){if(open)Close();else Open();}
 public void Open(int r=0){open=true;row=r;moved=-1;Build();}
 public void Close(){open=false;}

 // ---- the switches
 void Add(int r,int icon,string name,string state,string act,bool on,Color c,Action press,string text=null,float w=Size)=>rows[r].Add(new Tile{icon=icon,name=name,state=state,act=act,on=on,c=c,press=press,text=text,w=w});
 void Build(){
  rows[0].Clear();rows[1].Clear();var g=G;var m=M;
  if(!g.driving){
   for(int i=0;i<g.own.Count;i++){int k=i;var o=g.own[i];double d=i==g.now?g.Dist:Math.Sqrt((g.p.x-o.c.x)*(g.p.x-o.c.x)+(g.p.z-o.c.z)*(g.p.z-o.c.z));Add(0,12,o.mech.make.name,d<4?"Стоит рядом":(o.mech.make.two?"До него ":"До неё ")+Route.Far(d),d<4?o.mech.make.two?"встать на него":"сесть за руль":"позвать сюда",d<4,Mint,()=>a.Call(k),o.mech.make.name.Split(' ')[0],250);}
   row=0;return;
  }
  Add(0,0,m.make.two?"Питание":"Двигатель",m.On?"Работает":m.power==Machine.Power.Crank?"Запускается":"Заглушён",m.power==Machine.Power.Off?"завести":"заглушить",m.On,Mint,()=>m.Key());
  Add(0,1,"Фары",Media.LampName(m.lamps)+(m.lamps==Machine.Lamps.Auto?m.LowOn?", сейчас горят":", зажгутся сами в темноте":""),"переключить",m.LowOn,Mint,()=>m.NextLamps());
  if(!m.make.two)Add(0,2,"Дальний свет",m.HighOn?"Включён":"Выключен",m.HighOn?"выключить":"включить",m.HighOn,Blue,()=>m.ToggleHigh());
  if(!m.make.two)Add(0,3,"Противотуманные фары",m.FogOn?"Включены":"Выключены",m.FogOn?"выключить":"включить",m.FogOn,Mint,()=>{m.fog=!m.FogOn;if(m.fog&&!m.ParkOn)m.lamps=Machine.Lamps.Low;});
  Add(0,4,"Левый поворотник",m.blink==-1?"Мигает":"Выключен",m.blink==-1?"выключить":"включить",m.Left&&m.blink==-1,Mint,()=>m.Blink(-1));
  Add(0,5,"Аварийка",m.blink==2?"Мигает":"Выключена",m.blink==2?"выключить":"включить",m.blink==2&&m.lit,Red,()=>m.Blink(2));
  Add(0,6,"Правый поворотник",m.blink==1?"Мигает":"Выключен",m.blink==1?"выключить":"включить",m.Right&&m.blink==1,Mint,()=>m.Blink(1));
  if(!m.make.two)Add(0,7,"Свет в салоне",m.cabin?"Включён":"Выключен",m.cabin?"выключить":"включить",m.cabin,Amber,()=>m.cabin=!m.cabin);
  if(m.make.two)for(int i=0;i<3;i++){int z=i;Add(0,8,"Режим "+Machine.Modes[i],"До "+(i==0?15:i==1?25:30)+" км/ч",m.mode==i?"уже включён":"включить",m.mode==i,i==2?Red:Mint,()=>m.mode=z,i==0?"ECO":i==1?"D":"S");}
  else Add(0,8,"Режим",m.sport?"Sport: злее газ, позже передачи, громче выхлоп":"Обычный",m.sport?"обычный":"Sport",m.sport,Red,()=>m.sport=!m.sport);
  if(!m.make.simple&&!m.make.two)Add(0,9,"Коробка",m.auto?"Автомат":"Вручную: колесо мыши или R и Z",m.auto?"вручную":"автомат",!m.auto,Mint,()=>m.auto=!m.auto,m.GearText);
  if(G.rig.screen!=null)Add(0,10,"Экран в машине","Радио, карта, поездка, настройки","наклониться к экрану",a.touch,Mint,()=>{Close();a.Touch(true);});
  if(!m.make.two){Add(0,18,"Дворники",Machine.Wipers[m.wipers],"другой режим",m.wiping,Mint,()=>m.wipers=(m.wipers+1)%4);Add(0,19,"Цвет кузова",Machine.Paints[m.paint].name,"другой цвет",m.paint>0,m.paint>0?C(Machine.Paints[m.paint].c):Mint,()=>a.Paint(g.now,m.paint+1));}
  if(m.make.hinge!=null)Add(0,20,"Двери",G.c.open?"Открыты":"Закрыты",G.c.open?"закрыть":"открыть",G.c.open,Amber,()=>G.Doors());
  if(m.dents.Count>0)Add(0,21,"Кузов помят","Мест: "+m.dents.Count,"починить",true,Amber,()=>m.dents.Clear());
  Add(0,11,"Вид",new[]{"Сзади","Сзади, дальше","Сзади, ближе","Из глаз водителя","На водителя"}[Mathf.Clamp(g.view,0,4)],"другой",false,Mint,()=>g.NextView());
  if(g.own.Count>1)Add(0,12,"Пересесть","В гараже "+g.own[(g.now+1)%g.own.Count].mech.make.name,"сменить машину",false,Mint,()=>a.Swap());
  // music
  if(R.Q!=null)Add(0,17,R.Q.name,R.on?(R.Q.Now!=null?R.Q.Now.title:"играет"):"выключено",R.on?"выключить":"включить",R.on,Mint,()=>R.Toggle(),R.Q.name,218);
 }

 // ---- once per picture
 Rect Place(float s){float h=High*s;return new Rect(0,Screen.height-h,Screen.width,h);}
 float Scale=>Mathf.Clamp(Screen.height/1080f,.66f,3);
 /// <summary>Left edge of the row, when everything of it is in the middle or glides past.</summary>
 float Left(int r,float W){float all=-Gap;foreach(var t in rows[r])all+=t.w+Gap;if(all<=W-80)return (W-all)/2;return 40-Mathf.Clamp(r==row?glide:0,0,all-W+80);}
 float RowY(int r)=>High-Size-34;
 public bool Under(Vector2 m){float s=Scale;var r=Place(s);return open&&m.y>r.y+70*s;}
 /// <summary>m: the mouse, y down. true: the click was for the panel.</summary>
 public bool Feed(Vector2 m,bool click,Controls c,float dt){
  show=Mathf.MoveTowards(show,open?1:0,dt*6);if(!open)return false;Build();float s=Scale,W=Screen.width/s;var p=new Vector2(m.x,m.y-Place(s).y)/s;bool used=false;if(moved<0){mouse=m;moved=0;}if((m-mouse).magnitude>3){mouse=m;moved=1;}
  at[row]=Mathf.Clamp(at[row],0,Mathf.Max(0,rows[row].Count-1));int hitR=-1,hitI=-1;for(int r=0;r<2;r++){float x=Left(r,W),y=RowY(r);for(int i=0;i<rows[r].Count;i++){var t=rows[r][i];if(p.x>=x-Gap/2&&p.x<x+t.w+Gap/2&&p.y>=y-Gap/2&&p.y<y+Size+Gap/2){hitR=r;hitI=i;}x+=t.w+Gap;}}
  if(moved>0&&hitR>=0){if(hitR!=row)glide=0;row=hitR;at[row]=hitI;moved=0;drawn=-9;}
  int n=rows[row].Count;if(c.Hit(Controls.Act.NavR))Go((at[row]+1)%n);if(c.Hit(Controls.Act.NavL))Go((at[row]+n-1)%n);if((c.Hit(Controls.Act.NavD)|c.Hit(Controls.Act.NavU))&&rows[1].Count>0){row=1-row;glide=0;drawn=-9;}
  void Go(int i){at[row]=i;drawn=-9;}
  // a long row follows what is chosen
  float all=-Gap,mid=0;for(int i=0;i<rows[row].Count;i++){if(i==at[row])mid=all+Gap+rows[row][i].w/2;all+=rows[row][i].w+Gap;}if(all>W-80)glide=Mathf.Lerp(glide,Mathf.Clamp(mid-(W-80)/2,0,all-W+80),hitR==row?0:1-Mathf.Exp(-dt*10));
  bool press=c.Hit(Controls.Act.Ok);if(click&&hitR>=0){press=true;used=true;row=hitR;at[row]=hitI;}if(click&&p.y>RowY(0)-20)used=true;if(press&&rows[row].Count>0){rows[row][at[row]].press();drawn=-9;Build();at[row]=Mathf.Clamp(at[row],0,Mathf.Max(0,rows[row].Count-1));}
  return used;
 }
 static RenderTexture Make(ref RenderTexture t,int w,int h,string n){if(t&&t.width==w&&t.height==h)return t;if(t){t.Release();UnityEngine.Object.Destroy(t);}t=new RenderTexture(w,h,0,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB){name=n,hideFlags=HideFlags.HideAndDontSave,filterMode=FilterMode.Bilinear,wrapMode=TextureWrapMode.Clamp,antiAliasing=4};t.Create();return t;}
 /// <summary>In OnGUI.</summary>
 public void Draw(float time){
  if(Event.current.type!=EventType.Repaint)return;float s=Scale;
  if(G.driving&&!a.flying&&G.view!=3&&!open){int k=Mathf.RoundToInt(256*s);var r=new Rect(Screen.width-k-14*s,Screen.height-k-14*s,k,k);if(!gauge||gauge.width!=k||time-gaugeAt>.022f||time<gaugeAt){gaugeAt=time;Make(ref gauge,k,k,"gauge");Gauge(s);}ink.Over(r,gauge);}
  if(show<=.01f)return;var q=Place(s);int w=Mathf.RoundToInt(q.width),h=Mathf.RoundToInt(q.height);if(!strip||strip.width!=w||strip.height!=h||time-drawn>.03f||time<drawn){drawn=time;Make(ref strip,w,h,"switches");Strip(s);}float e=show*show*(3-2*show);ink.Over(new Rect(q.x,q.y+(1-e)*60*s,q.width,q.height),strip,e);
 }
 // everything below in units of a 1080 picture, k turns them into pixels
 float k=1;int Px(float v)=>Mathf.RoundToInt(v*k);
 void Word(string t,float x,float y,float size,Color c,int align=-1,bool strong=false,float max=1e9f)=>ink.Text(t,x*k,y*k,Px(size),c,align,strong,max*k);
 void Strip(float s){
  k=s;float W=(wide>0?wide:Screen.width)/s;ink.Begin(strip);ink.Clear();if(rows[0].Count==0){ink.End();return;}at[0]=Mathf.Clamp(at[0],0,rows[0].Count-1);float all=-Gap;foreach(var t in rows[0])all+=t.w+Gap;float x=Left(0,W),y=RowY(0);
  ink.Round((x-13)*k,(y-11)*k,(all+26)*k,(Size+22)*k,(Size+22)/2*k,C(0xffffff,.07f));ink.Round((x-12)*k,(y-10)*k,(all+24)*k,(Size+20)*k,(Size+20)/2*k,C(0x0a0f11,.84f));
  for(int i=0;i<rows[0].Count;i++){
   var t=rows[0][i];bool sel=i==at[0];if(x+t.w>-10&&x<W+10){
    if(sel)ink.Round(x*k,y*k,t.w*k,Size*k,Size/2*k,C(0xffffff,.13f));var c=t.on?t.c:sel?White:Soft;float m=y+Size/2;
    if(t.w>Size){var logo=t.icon==17?R.Q?.logo:null;if(logo)ink.Medal(logo,(x+Size/2)*k,m*k,24*k,t.on?Color.white:new Color(1,1,1,.55f));else{ink.Disc((x+Size/2)*k,m*k,24*k,C(0x1a2528));Icon(t.icon,x+Size/2,m-1,.60f,c);}Word(t.text,x+Size+4,m-10,18,t.on?White:c,-1,true,t.w-Size-18);Word(t.state,x+Size+4,m+12,14,Soft,-1,false,t.w-Size-18);}
    else if(t.text!=null)Word(t.text,x+t.w/2,m-1,20,c,0,true);else Icon(t.icon,x+t.w/2,m-1,.68f,c);if(t.on&&t.w<=Size)ink.Disc((x+t.w/2)*k,(y+Size-5)*k,2.4f*k,t.c);
    if(sel&&t.w<=Size){float n=ink.Width(t.name,Px(19),true)/k,z=ink.Width(t.state,Px(17))/k,b=n+z+54,u=Mathf.Clamp(x+t.w/2-b/2,12,W-b-12);ink.Round(u*k,(y-66)*k,b*k,44*k,22*k,C(0x0a0f11,.88f));Word(t.name,u+20,y-44,19,White,-1,true);Word(t.state,u+n+34,y-44,17,t.on?t.c:Soft);}
   }x+=t.w+Gap;
  }ink.End();
 }
 void Bulb(float x,float y,float q,Color c){ink.Ring(x*k,y*k,0,13*q*k,0,180,c);ink.Rect((x-5*q)*k,(y-13*q)*k,6*q*k,26*q*k,c);}
 /// <summary>Signs as a driver knows them; x, y the middle, about 50 units wide.</summary>
 void Icon(int i,float x,float y,float q,Color c){
  void L(float ax,float ay,float bx,float by,float w=3.4f)=>ink.Line((x+ax*q)*k,(y+ay*q)*k,(x+bx*q)*k,(y+by*q)*k,w*q*k,c);void T(float ax,float ay,float bx,float by,float cx,float cy)=>ink.Tri((x+ax*q)*k,(y+ay*q)*k,(x+bx*q)*k,(y+by*q)*k,(x+cx*q)*k,(y+cy*q)*k,c);
  switch(i){
   case 0:ink.Ring(x*k,(y+1*q)*k,16*q*k,20.5f*q*k,32,328,c);L(0,-21,0,-4,4.4f);break;
   case 1:Bulb(x+5,y,q,c);for(int j=0;j<4;j++)L(-5,-12+j*8,-22,-7+j*8,3);break;
   case 2:Bulb(x+5,y,q,c);for(int j=0;j<4;j++)L(-5,-12+j*8,-23,-12+j*8,3);break;
   case 3:Bulb(x+7,y,q,c);for(int j=0;j<3;j++)L(-3,-9+j*9,-23,-5+j*9,3);for(int j=0;j<6;j++)L(-14+(j%2==0?-2:2),-17+j*6,-14+(j%2==0?2:-2),-11+j*6,2.6f);break;
   case 4:T(-22,0,-2,-17,-2,17);ink.Rect((x-3*q)*k,(y-7*q)*k,23*q*k,14*q*k,c);break;
   case 6:T(22,0,2,-17,2,17);ink.Rect((x-20*q)*k,(y-7*q)*k,23*q*k,14*q*k,c);break;
   case 5:L(0,-20,22,17);L(22,17,-22,17);L(-22,17,0,-20);L(0,-8,11,10.5f,2.8f);L(11,10.5f,-11,10.5f,2.8f);L(-11,10.5f,0,-8,2.8f);break;
   case 7:ink.Ring(x*k,(y-6*q)*k,0,15*q*k,90,270,c);ink.Rect((x-18*q)*k,(y-9*q)*k,36*q*k,4*q*k,c);for(int j=-2;j<=2;j++)L(j*8,13,j*12,23,3);break;
   case 8:ink.Ring(x*k,(y+5*q)*k,18*q*k,22*q*k,-125,125,c);L(0,5,12,-9,4);ink.Disc(x*k,(y+5*q)*k,4.5f*q*k,c);for(int j=-2;j<=2;j++){float w=j*48*Mathf.Deg2Rad;L(Mathf.Sin(w)*13,5-Mathf.Cos(w)*13,Mathf.Sin(w)*17,5-Mathf.Cos(w)*17,2.4f);}break;
   case 10:ink.Round((x-24*q)*k,(y-17*q)*k,48*q*k,34*q*k,6*q*k,c);ink.Round((x-20.5f*q)*k,(y-13.5f*q)*k,41*q*k,27*q*k,4*q*k,C(0x15211f));ink.Rect((x-16*q)*k,(y-9*q)*k,11*q*k,18*q*k,c);L(1,-7,15,-7,3);L(1,1,11,1,3);break;
   case 11:for(int d=-1;d<=1;d+=2)for(int j=0;j<8;j++){float u=-24+j*6,v=-24+(j+1)*6;L(u,d*12*(1-u*u/576),v,d*12*(1-v*v/576),3);}ink.Disc(x*k,y*k,6.5f*q*k,c);break;
   case 12:ink.Round((x-25*q)*k,(y-2*q)*k,50*q*k,12*q*k,5*q*k,c);T(-17,-1,17,-1,-8,-14);T(-8,-14,17,-1,6,-14);ink.Disc((x-14*q)*k,(y+10*q)*k,7*q*k,C(0x15211f));ink.Disc((x+14*q)*k,(y+10*q)*k,7*q*k,C(0x15211f));ink.Disc((x-14*q)*k,(y+10*q)*k,5*q*k,c);ink.Disc((x+14*q)*k,(y+10*q)*k,5*q*k,c);break;
   case 13:T(-11,-17,-11,17,18,0);break;
   case 14:ink.Round((x-14*q)*k,(y-16*q)*k,10*q*k,32*q*k,3*q*k,c);ink.Round((x+4*q)*k,(y-16*q)*k,10*q*k,32*q*k,3*q*k,c);break;
   case 15:ink.Round((x-16*q)*k,(y-3*q)*k,32*q*k,6*q*k,3*q*k,c);break;
   case 16:ink.Round((x-16*q)*k,(y-3*q)*k,32*q*k,6*q*k,3*q*k,c);ink.Round((x-3*q)*k,(y-16*q)*k,6*q*k,32*q*k,3*q*k,c);break;
   case 21:L(-15,18,6,-3,6);L(-2,-16,16,2,8);L(4,-20,-6,-10,5);break;
   case 20:L(-9,-19,-9,19,3.4f);L(-9,19,13,19,3.4f);L(13,19,13,-2,3.4f);L(13,-2,3,-19,3.4f);L(3,-19,-9,-19,3.4f);L(-9,-2,13,-2,2.6f);L(4,6,9,6,3);break;
   case 18:ink.Ring(x*k,(y+13*q)*k,24*q*k,27*q*k,-62,62,c);L(0,14,15,-10,3.6f);ink.Disc(x*k,(y+14*q)*k,4*q*k,c);break;
   case 19:T(-13,5,13,5,0,-20);ink.Disc(x*k,(y+6*q)*k,13.5f*q*k,c);break;
   case 17:L(-6,13,-6,-16,4);L(14,8,14,-20,4);L(-8,-16,16,-21,6);ink.Disc((x-12*q)*k,(y+14*q)*k,7.5f*q*k,c);ink.Disc((x+8*q)*k,(y+9*q)*k,7.5f*q*k,c);break;
  }
 }
 // ---- the gauge in the corner: engine speed around it, speed and gear in it
 void Gauge(float s){
  k=s;var m=M;const float cx=128,cy=128,r=106;ink.Begin(gauge);ink.Clear();ink.Disc(cx*k,cy*k,120*k,C(0x060a0b,.46f));bool two=m.make.two;float most=two?35:m.make.limit>7000?9000:7000,lo=-132,hi=132;rpm+=((two?Mathf.Abs((float)G.c.v)*3.6f:(float)m.rpm)-rpm)*.5f;float A(float v)=>Mathf.Lerp(lo,hi,Mathf.Clamp01(v/most));float red=two?(float)m.TopSpeed:(float)m.make.red;
  ink.Ring(cx*k,cy*k,(r-4)*k,r*k,lo,A(red)-1,C(0xffffff,.15f));ink.Ring(cx*k,cy*k,(r-4)*k,r*k,A(red)+1,hi,C(0xff5a52,.60f));if(rpm>(two?.3f:60)){float w=A(rpm);ink.Ring(cx*k,cy*k,(r-5)*k,(r+1)*k,lo,w,rpm>red+1?Red:m.sport?Amber:White);}
  Word(Mathf.RoundToInt(Mathf.Abs((float)G.c.v)*3.6f).ToString(),cx,cy-3,66,White,0,true);Word("км/ч",cx,cy+38,13,Soft,0);Word(m.GearText,cx,cy-60,19,!m.On?Dim:m.auto?Soft:Mint,0,true);
  for(int d=-1;d<=1;d+=2)if(d<0?m.Left:m.Right){float x=cx+d*58,y=cy-60;ink.Tri((x+d*12)*k,y*k,(x-d*2)*k,(y-10)*k,(x-d*2)*k,(y+10)*k,Mint);ink.Rect((d>0?x-11:x+1)*k,(y-4)*k,10*k,8*k,Mint);}
  float ix=cx-(m.sport?17:0)-(m.cruise>0?17:0);if(m.ParkOn){Icon(m.HighOn?2:m.FogOn?3:1,ix,cy+68,.52f,m.HighOn?Blue:m.LowOn?Mint:Soft);ix+=34;}if(m.sport){Word("S",ix,cy+68,18,Red,0,true);ix+=34;}if(m.cruise>0)Word(Mathf.RoundToInt((float)m.cruise*3.6f).ToString(),ix,cy+68,17,Mint,0,true);
  float f=Mathf.Clamp01((float)(m.fuel/m.make.tank));ink.Ring(cx*k,cy*k,(r-3)*k,r*k,206,154,C(0xffffff,.15f));ink.Ring(cx*k,cy*k,(r-3)*k,r*k,206,Mathf.Lerp(206,154,f),f<.12f?Amber:C(0xc3d1cd));ink.End();
 }
 /// <summary>For the check: both as pictures.</summary>
 public void Shot(int r){wide=1920;Open(r);at[r]=r==0?1:4;Make(ref strip,1920,190,"switches");Strip(1);wide=0;open=false;Make(ref gauge,512,512,"gauge");rpm=(float)M.rpm;Gauge(2);gaugeAt=-9;}float wide;
 public void Dispose(){foreach(var t in new[]{strip,gauge})if(t){t.Release();UnityEngine.Object.Destroy(t);}}
}
