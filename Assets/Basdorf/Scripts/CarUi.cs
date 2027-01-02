using System;
using System.Collections.Generic;
using UnityEngine;

/// <summary>
/// What is seen of the car on the screen of the player: the round gauge in the corner and the panel (Tab): a few large keys with their names, a key that is on is filled with colour, everything rare waits behind "Ещё".
/// Mouse, the numbers 1 to 8, arrows and Enter or the cross of the gamepad; WASD goes on driving. Tab held down: point at a key and let go.
/// </summary>
public sealed class CarUi : IDisposable {
 sealed class Tile {public string id,name,state;public bool on,dull;public Color c=Mint,paint;public int icon;public float w=Size,h=Tall1,x,y;public Action press;public Action<int> side;}
 readonly App a;readonly Ink ink;public bool open,wide;public int row;public int at;public float show;float drawn=-9,gaugeAt=-9,rpm,moved,rest,tall,broad,lastT;Vector2 mouse;bool hovered;Color hole=C(0x141b1e);
 public RenderTexture strip,gauge;readonly List<Tile> dock=new List<Tile>(),more=new List<Tile>();readonly Dictionary<string,float> glow=new Dictionary<string,float>(),warm=new Dictionary<string,float>();const float Size=112,Tall1=104,Gap=8,High=380,Low=30;
 static Color C(uint v,float k=1)=>Ink.Hex(v,k);
 static readonly Color White=C(0xf4f7f6),Soft=C(0xa9b5b4),Dim=C(0x66726f),Mint=C(0x73e9c5),Amber=C(0xffb84d),Red=C(0xff5a52),Blue=C(0x7fc0ff),Dark=C(0x07110f);
 public CarUi(App a,Ink ink){this.a=a;this.ink=ink;}
 Game G=>a.game;Machine M=>a.game.mech;Radio R=>a.radio;
 /// <summary>Height of everything above the lower edge of the screen, in units of a 1080 picture.</summary>
 public float Height=>Low+Tall1+26+tall*(more.Count>4?150:78);
 public void Toggle(){if(open)Close();else Open();}
 public void Open(int r=0){open=true;row=0;at=0;moved=-1;rest=0;wide=false;Build();}
 public void Close(){open=wide=false;row=0;}
 /// <summary>Tab was held and is let go: takes what the mouse points at.</summary>
 public void LetGo(){if(!open)return;var t=Chosen;if(hovered&&t!=null&&t.id!="more")t.press();if(!wide||hovered)Close();}
 Tile Chosen{get{var l=row==0?dock:more;return at>=0&&at<l.Count?l[at]:null;}}

 // ---- the keys
 void Key(List<Tile> l,string id,int icon,string name,string state,bool on,Color c,Action press,float w=Size,float h=Tall1,bool dull=false)=>l.Add(new Tile{id=id,icon=icon,name=name,state=state,on=on,c=c,press=press,w=w,h=h,dull=dull});
 void Build(){
  dock.Clear();more.Clear();var g=G;var m=M;bool two=m.make.two;
  if(!g.driving){
   for(int i=0;i<g.own.Count;i++){int k=i;var o=g.own[i];double d=i==g.now?g.Dist:Math.Sqrt((g.p.x-o.c.x)*(g.p.x-o.c.x)+(g.p.z-o.c.z)*(g.p.z-o.c.z));Key(dock,"call"+i,12,o.mech.make.name,d<4?o.mech.make.two?"Рядом: встать":"Рядом: сесть за руль":"Позвать сюда, "+Route.Far(d),d<4,Mint,()=>a.Call(k),286,76);}
   return;
  }
  Key(dock,"engine",0,two?"Питание":"Двигатель",m.On?"Работает":m.power==Machine.Power.Crank?"Запуск…":two?"Включить":"Завести",m.On,Mint,()=>m.Key());
  Key(dock,"light",m.HighOn?2:1,"Свет",m.HighOn?"Дальний":m.lamps==Machine.Lamps.Auto?"Авто":m.lamps==Machine.Lamps.Off?"Выключен":m.lamps==Machine.Lamps.Park?"Габариты":"Ближний",m.LowOn,m.HighOn?Blue:Mint,Light);
  Key(dock,"hazard",5,"Аварийка",m.blink==2?"Мигает":"Выключена",m.blink==2,Red,()=>m.Blink(2));
  if(m.make.hinge!=null)Key(dock,"doors",20,"Двери",g.c.open?"Открыты":"Закрыты",g.c.open,Amber,()=>g.Doors());
  if(two)Key(dock,"mode",8,"Режим",m.mode==0?"ECO 15":m.mode==1?"DRIVE 25":"SPORT 30",m.mode==2,Red,()=>m.Mode(1));else Key(dock,"mode",8,"Режим",m.sport?"Sport":"Обычный",m.sport,Red,()=>m.sport=!m.sport);
  if(g.rig.screen!=null)Key(dock,"screen",10,"Экран",m.On?"Открыть":"Спит",a.touch,Mint,()=>{Close();a.Touch(true);},Size,Tall1,!m.On);
  if(R.Q!=null){Key(dock,"music",17,m.On?R.Q.name:"Радио",!m.On?"Включится с двигателем":R.on?(R.Q.Now!=null?R.Q.Now.title:"играет"):"Выключено",false,Mint,()=>{if(m.On)R.Toggle();},two?250:292,Tall1,!m.On);dock[dock.Count-1].side=d=>{if(m.On)R.Turn(d);};}
  if(a.AtFuelPump)Key(dock,"fuel",24,"Заправить",a.FuelStatus,false,Amber,a.Refuel,146);
  Key(dock,"more",wide?23:22,"Ещё","",false,Mint,()=>{wide=!wide;row=0;},76);
  // what is needed now and then
  const float h=62;void X(string id,int icon,string name,string state,bool on,Color c,Action press)=>Key(more,id,icon,name,state,on,c,press,0,h);
  if(m.dents.Count>0)X("dents",21,"Починить кузов","Вмятин: "+m.dents.Count,true,Amber,()=>m.dents.Clear());
  if(!two){X("fog",3,"Противотуманные",m.FogOn?"Включены":"Выключены",m.FogOn,Mint,()=>{m.fog=!m.FogOn;if(m.fog&&!m.ParkOn)m.lamps=Machine.Lamps.Low;});X("cabin",7,"Свет в салоне",m.cabin?"Включён":"Выключен",m.cabin,Amber,()=>m.cabin=!m.cabin);X("wipers",18,"Дворники",Machine.Wipers[m.wipers],m.wiping,Mint,()=>m.wipers=(m.wipers+1)%4);}
  if(!two&&!m.make.simple)X("box",9,"Коробка",m.auto?"Автомат":"Ручная: R и Z",!m.auto,Mint,()=>m.auto=!m.auto);
  if(!two){X("paint",19,"Цвет кузова",Machine.Paints[m.paint].name,false,Mint,()=>a.Paint(g.now,m.paint+1));more[more.Count-1].paint=m.paint>0?C(Machine.Paints[m.paint].c):new Color(0,0,0,0);}
  X("view",11,"Вид",new[]{"Сзади","Сзади, дальше","Сзади, ближе","Из глаз водителя","На водителя"}[Mathf.Clamp(g.view,0,4)],false,Mint,()=>g.NextView());if(g.own.Count>1)X("swap",12,"Пересесть",g.own[(g.now+1)%g.own.Count].mech.make.name,false,Mint,()=>a.Swap());
 }
 /// <summary>One key for the light: by itself, low, high, off.</summary>
 void Light(){var m=M;if(m.high&&m.LowOn){m.high=false;m.lamps=Machine.Lamps.Off;}else if(m.lamps==Machine.Lamps.Low){if(m.make.two)m.lamps=Machine.Lamps.Off;else m.high=true;}else if(m.lamps==Machine.Lamps.Off)m.lamps=Machine.Lamps.Auto;else{m.lamps=Machine.Lamps.Low;m.high=false;}}

 // ---- once per picture
 float Scale=>Mathf.Clamp(Screen.height/1080f,.66f,3)*Mathf.Min(1,(Screen.width/Mathf.Clamp(Screen.height/1080f,.66f,3)-40)/1180f);
 Rect Place(float s){float h=High*s;return new Rect(0,Screen.height-h,Screen.width,h);}
 void Lay(float W){
  float all=-Gap;foreach(var t in dock)all+=t.w+Gap;broad=all;float x=(W-all)/2,y=High-Low-(dock.Count>0?dock[0].h:Tall1);foreach(var t in dock){t.x=x;t.y=y;x+=t.w+Gap;}
  int n=more.Count,rows=(n+3)/4;for(int i=0;i<n;i++){var t=more[i];int r=i/4,c=i%4;t.w=(all-3*Gap)/4;t.x=(W-all)/2+c*(t.w+Gap);t.y=y-26-(rows-r)*(t.h+Gap)+Gap;}
 }
 public bool Under(Vector2 m){if(!open)return false;float s=Scale,W=Screen.width/s;var p=new Vector2(m.x,m.y-Place(s).y)/s;return p.x>(W-broad)/2-16&&p.x<(W+broad)/2+16&&p.y>High-Height;}
 Tile Find(Vector2 p,out int r,out int i){for(r=0;r<(wide?2:1);r++){var l=r==0?dock:more;for(i=0;i<l.Count;i++){var t=l[i];if(p.x>=t.x-Gap/2&&p.x<t.x+t.w+Gap/2&&p.y>=t.y-Gap/2&&p.y<t.y+t.h+Gap/2)return t;}}r=i=-1;return null;}
 /// <summary>m: the mouse, y down. true: the click was for the panel.</summary>
 public bool Feed(Vector2 m,bool click,Controls c,float dt){
  show=Mathf.MoveTowards(show,open?1:0,dt*7);tall=Mathf.Lerp(tall,wide?1:0,1-Mathf.Exp(-dt*18));if(!open)return false;Build();float s=Scale,W=Screen.width/s;Lay(W);var p=new Vector2(m.x,m.y-Place(s).y)/s;if(moved<0){mouse=m;moved=0;}if((m-mouse).sqrMagnitude>9){mouse=m;moved=1;rest=0;}
  var hit=Find(p,out int hr,out int hi);hovered=moved>0&&hit!=null;if(hovered){row=hr;at=hi;}var l=row==0?dock:more;at=Mathf.Clamp(at,0,Mathf.Max(0,l.Count-1));int step=0;if(c.Hit(Controls.Act.NavR))step++;if(c.Hit(Controls.Act.NavL))step--;bool up=c.Hit(Controls.Act.NavU),dn=c.Hit(Controls.Act.NavD);
  if(step!=0||up||dn){moved=0;rest=0;if(step!=0&&l.Count>0)at=(at+step+l.Count)%l.Count;if(up&&more.Count>0){if(row==0){wide=true;int col=Mathf.Clamp((int)((dock[at].x+dock[at].w/2-dock[0].x)/Mathf.Max(1,broad)*4),0,3),rows=(more.Count+3)/4;row=1;at=Mathf.Min(more.Count-1,(rows-1)*4+col);}else if(at>=4)at-=4;}if(dn&&row==1){if(at+4<more.Count)at+=4;else{float mx=more[at].x+more[at].w/2;row=0;at=0;for(int i=1;i<dock.Count;i++)if(Mathf.Abs(dock[i].x+dock[i].w/2-mx)<Mathf.Abs(dock[at].x+dock[at].w/2-mx))at=i;}}}
  bool used=Under(m)&&click;Tile go=null;if(c.Hit(Controls.Act.Ok))go=Chosen;if(click&&hit!=null){row=hr;at=hi;go=hit;if(hit.side!=null){float u=p.x-hit.x-hit.w;if(u>-88&&p.y>hit.y+18&&p.y<hit.y+hit.h-18){hit.side(u>-46?1:-1);R.Tick();go=null;rest=0;}}}
  if(Input.anyKeyDown)for(int i=0;i<9;i++)if(Input.GetKeyDown(KeyCode.Alpha1+i)||Input.GetKeyDown(KeyCode.Keypad1+i)){if(i<dock.Count){row=0;at=i;go=dock[i];moved=0;}}
  if(go!=null){rest=0;if(!go.dull||go.id=="screen")R.Tick();warm[go.id]=1.6f;go.press();if(open){Build();Lay(W);}}rest+=dt;if(rest>16)Close();return used;
 }
 static RenderTexture Make(ref RenderTexture t,int w,int h,string n){if(t&&t.width==w&&t.height==h)return t;if(t){t.Release();UnityEngine.Object.Destroy(t);}t=new RenderTexture(w,h,0,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB){name=n,hideFlags=HideFlags.HideAndDontSave,filterMode=FilterMode.Bilinear,wrapMode=TextureWrapMode.Clamp,antiAliasing=4};t.Create();return t;}
 /// <summary>In OnGUI.</summary>
 public void Draw(float time){
  if(Event.current.type!=EventType.Repaint)return;float s=Mathf.Clamp(Screen.height/1080f,.66f,3);
  if(G.driving&&!a.flying&&G.view!=3&&!open){int k=Mathf.RoundToInt(256*s);var r=new Rect(Screen.width-k-14*s,Screen.height-k-14*s,k,k);if(!gauge||gauge.width!=k||time-gaugeAt>.022f||time<gaugeAt){gaugeAt=time;Make(ref gauge,k,k,"gauge");Gauge(s);}ink.Over(r,gauge);}
  if(show<=.01f)return;s=Scale;var q=Place(s);int w=Mathf.RoundToInt(q.width),h=Mathf.RoundToInt(q.height);if(!strip||strip.width!=w||strip.height!=h||Time.unscaledTime-drawn>.014f){drawn=Time.unscaledTime;Make(ref strip,w,h,"switches");Strip(s);}float e=show*show*(3-2*show);ink.Over(new Rect(q.x,q.y+(1-e)*46*s,q.width,q.height),strip,e);
 }
 // everything below in units of a 1080 picture, k turns them into pixels
 float k=1;int Px(float v)=>Mathf.RoundToInt(v*k);
 void Word(string t,float x,float y,float size,Color c,int align=-1,bool strong=false,float max=1e9f)=>ink.Text(t,x*k,y*k,Px(size),c,align,strong,max*k);
 void Plate(float x,float y,float w,float h,float r,float e){for(int i=4;i>0;i--)ink.Round((x-i*3)*k,(y-i*3+4)*k,(w+i*6)*k,(h+i*6)*k,(r+i*3)*k,C(0x000000,.055f*e));ink.Round((x-1)*k,(y-1)*k,(w+2)*k,(h+2)*k,(r+1)*k,C(0xffffff,.13f*e));ink.Round(x*k,y*k,w*k,h*k,r*k,C(0x0d1215,.90f*e));}
 static float Ease(Dictionary<string,float> d,string id,float to,float f){d.TryGetValue(id,out float v);return d[id]=Mathf.Lerp(v,to,f);}
 void Strip(float s){
  k=s;float W=(shot>0?shot:Screen.width)/s,now=Time.unscaledTime,dt=shot>0?1:Mathf.Clamp(now-lastT,0,.1f),f=1-Mathf.Exp(-dt*16);lastT=now;if(dock.Count==0)Build();Lay(W);ink.Begin(strip);ink.Clear();if(dock.Count==0){ink.End();return;}float x0=(W-broad)/2;
  if(tall>.02f&&more.Count>0){int rows=(more.Count+3)/4;float y=more[0].y,dy=(1-tall)*26;Plate(x0-12,y-12+dy,broad+24,rows*(62+Gap)-Gap+24,30,tall);for(int i=0;i<more.Count;i++)Wide(more[i],row==1&&i==at&&open,f,dy,tall);}
  Plate(x0-12,dock[0].y-12,broad+24,dock[0].h+24,dock[0].h<90?36:34,1);for(int i=0;i<dock.Count;i++){var t=dock[i];bool sel=row==0&&i==at&&open;if(t.h<90)Wide(t,sel,f,0,1);else if(t.id=="music")Music(t,sel,f);else Large(t,sel,f,i);}ink.End();
 }
 /// <summary>Ground of a key. Returns how far it is switched on.</summary>
 float Base(Tile t,bool sel,float f,float dy,float e,out float h){float g=Ease(glow,t.id,t.on?1:0,f);h=Ease(warm,t.id,sel?1:0,f);float b=Mathf.Clamp01(h)*.0f,r=t.h>90?24:20;ink.Round((t.x-b)*k,(t.y+dy-b)*k,(t.w+2*b)*k,(t.h+2*b)*k,r*k,C(0xffffff,(.065f+.085f*Mathf.Clamp(h,0,1.6f))*e));if(g>.01f)ink.Round(t.x*k,(t.y+dy)*k,t.w*k,t.h*k,r*k,new Color(t.c.r,t.c.g,t.c.b,(.92f+.08f*Mathf.Min(1,h))*g*e));hole=Color.Lerp(C(0x1d2528),t.c,g);return g;}
 void Large(Tile t,bool sel,float f,int i){
  float g=Base(t,sel,f,0,1,out float h),cx=t.x+t.w/2;var c=Color.Lerp(t.dull?Dim:White,Dark,g);float beat=t.id=="engine"&&M.power==Machine.Power.Crank?.55f+.45f*Mathf.Sin(Time.unscaledTime*14):t.id=="hazard"&&t.on&&!M.lit?.45f:1;var ic=c;ic.a*=beat;bool bare=t.state=="";Icon(t.icon,cx,t.y+(bare?42:38),.66f+.04f*Mathf.Min(1,h),ic);Word(t.name,cx,t.y+(bare?78:72),16,c,0,true,t.w-10);if(!bare)Word(t.state,cx,t.y+90,13.5f,g>.5f?C(0x07110f,.78f):Soft,0,false,t.w-12);if(i<9)Word((i+1).ToString(),t.x+15,t.y+15,11,g>.5f?C(0x07110f,.5f):C(0xffffff,.30f),0,true);
 }
 void Wide(Tile t,bool sel,float f,float dy,float e){
  float g=Base(t,sel,f,dy,e,out _),y=t.y+dy+t.h/2;var c=Color.Lerp(White,Dark,g);c.a=e;if(t.id=="paint"){ink.Disc((t.x+36)*k,y*k,17*k,C(0xffffff,.25f*e));if(t.paint.a>0){var q=t.paint;q.a=e;ink.Disc((t.x+36)*k,y*k,15*k,q);}else{ink.Disc((t.x+36)*k,y*k,15*k,C(0x20282b,e));Icon(19,t.x+36,y-1,.42f,c);}}else Icon(t.icon,t.x+36,y,.54f,c);
  Word(t.name,t.x+68,y-10,16,c,-1,true,t.w-80);var s=g>.5f?C(0x07110f,.78f):Soft;s.a*=e;Word(t.state,t.x+68,y+12,14,s,-1,false,t.w-80);
 }
 void Music(Tile t,bool sel,float f){
  Base(t,sel,f,0,1,out _);float y=t.y+t.h/2;bool live=M.On&&R.on;var logo=R.Q?.logo;ink.Disc((t.x+46)*k,y*k,33*k,C(0xffffff,.10f));if(logo)ink.Medal(logo,(t.x+46)*k,y*k,31*k,live?Color.white:new Color(1,1,1,.38f));else Icon(17,t.x+46,y-1,.62f,live?Mint:Dim);
  float w=t.w-92-92;Word(t.name,t.x+90,y-22,18,t.dull?Soft:White,-1,true,w);Word(t.state.Split('·')[0].Trim(),t.x+90,y+2,13.5f,Soft,-1,false,w);for(int i=0;i<14;i++){float v=live?R.bars[i*24/14]:0,b=Mathf.Max(3,v*17);ink.Round((t.x+90+i*7)*k,(y+32-b)*k,4*k,b*k,2*k,live?C(0x73e9c5,.45f+.55f*v):C(0xffffff,.14f));}
  for(int d=-1;d<=1;d+=2){float m=t.x+t.w-(d<0?66:26);ink.Disc(m*k,y*k,18*k,C(0xffffff,t.dull?.05f:.12f));var c=t.dull?Dim:White;ink.Tri((m-d*6)*k,(y-8)*k,(m-d*6)*k,(y+8)*k,(m+d*5)*k,y*k,c);ink.Rect((m+(d>0?5:-7))*k,(y-8)*k,2.4f*k,16*k,c);}
 }
 void Bulb(float x,float y,float q,Color c){ink.Ring(x*k,y*k,0,13*q*k,0,180,c);ink.Rect((x-5*q)*k,(y-13*q)*k,6*q*k,26*q*k,c);}
 /// <summary>Signs as a driver knows them; x, y the middle, about 50 units wide.</summary>
 void Icon(int i,float x,float y,float q,Color c){
  void L(float ax,float ay,float bx,float by,float w=3.4f)=>ink.Line((x+ax*q)*k,(y+ay*q)*k,(x+bx*q)*k,(y+by*q)*k,w*q*k,c);void T(float ax,float ay,float bx,float by,float cx,float cy)=>ink.Tri((x+ax*q)*k,(y+ay*q)*k,(x+bx*q)*k,(y+by*q)*k,(x+cx*q)*k,(y+cy*q)*k,c);
  switch(i){
   case 24:L(-15,18,-15,-17);L(-15,-17,4,-17);L(4,-17,4,18);L(-21,18,10,18);L(-14,-4,3,-4);L(4,9,13,9);L(13,9,17,5);L(17,5,17,-8);L(17,-8,12,-14);break;
   case 22:for(int j=-1;j<=1;j++)ink.Disc((x+j*15*q)*k,y*k,5*q*k,c);break;
   case 23:L(-15,-6,0,9,5);L(0,9,15,-6,5);break;
   case 0:ink.Ring(x*k,(y+1*q)*k,16*q*k,20.5f*q*k,32,328,c);L(0,-21,0,-4,4.4f);break;
   case 1:Bulb(x+5,y,q,c);for(int j=0;j<4;j++)L(-5,-12+j*8,-22,-7+j*8,3);break;
   case 2:Bulb(x+5,y,q,c);for(int j=0;j<4;j++)L(-5,-12+j*8,-23,-12+j*8,3);break;
   case 3:Bulb(x+7,y,q,c);for(int j=0;j<3;j++)L(-3,-9+j*9,-23,-5+j*9,3);for(int j=0;j<6;j++)L(-14+(j%2==0?-2:2),-17+j*6,-14+(j%2==0?2:-2),-11+j*6,2.6f);break;
   case 4:T(-22,0,-2,-17,-2,17);ink.Rect((x-3*q)*k,(y-7*q)*k,23*q*k,14*q*k,c);break;
   case 6:T(22,0,2,-17,2,17);ink.Rect((x-20*q)*k,(y-7*q)*k,23*q*k,14*q*k,c);break;
   case 5:L(0,-20,22,17);L(22,17,-22,17);L(-22,17,0,-20);L(0,-8,11,10.5f,2.8f);L(11,10.5f,-11,10.5f,2.8f);L(-11,10.5f,0,-8,2.8f);break;
   case 7:ink.Ring(x*k,(y-6*q)*k,0,15*q*k,90,270,c);ink.Rect((x-18*q)*k,(y-9*q)*k,36*q*k,4*q*k,c);for(int j=-2;j<=2;j++)L(j*8,13,j*12,23,3);break;
   case 8:ink.Ring(x*k,(y+5*q)*k,18*q*k,22*q*k,-125,125,c);L(0,5,12,-9,4);ink.Disc(x*k,(y+5*q)*k,4.5f*q*k,c);for(int j=-2;j<=2;j++){float w=j*48*Mathf.Deg2Rad;L(Mathf.Sin(w)*13,5-Mathf.Cos(w)*13,Mathf.Sin(w)*17,5-Mathf.Cos(w)*17,2.4f);}break;
   case 10:ink.Round((x-24*q)*k,(y-17*q)*k,48*q*k,34*q*k,6*q*k,c);ink.Round((x-20.5f*q)*k,(y-13.5f*q)*k,41*q*k,27*q*k,4*q*k,hole);ink.Rect((x-16*q)*k,(y-9*q)*k,11*q*k,18*q*k,c);L(1,-7,15,-7,3);L(1,1,11,1,3);break;
   case 11:for(int d=-1;d<=1;d+=2)for(int j=0;j<8;j++){float u=-24+j*6,v=-24+(j+1)*6;L(u,d*12*(1-u*u/576),v,d*12*(1-v*v/576),3);}ink.Disc(x*k,y*k,6.5f*q*k,c);break;
   case 12:ink.Round((x-25*q)*k,(y-2*q)*k,50*q*k,12*q*k,5*q*k,c);T(-17,-1,17,-1,-8,-14);T(-8,-14,17,-1,6,-14);ink.Disc((x-14*q)*k,(y+10*q)*k,7*q*k,hole);ink.Disc((x+14*q)*k,(y+10*q)*k,7*q*k,hole);ink.Disc((x-14*q)*k,(y+10*q)*k,5*q*k,c);ink.Disc((x+14*q)*k,(y+10*q)*k,5*q*k,c);break;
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
 /// <summary>For the check: the panel (r 1: with everything) and the gauge as pictures.</summary>
 public void Shot(int r){shot=1920;Open();wide=r==1;tall=r;row=r;at=r==0?1:2;Make(ref strip,1920,380,"switches");Strip(1);shot=0;Close();tall=0;Make(ref gauge,512,512,"gauge");rpm=(float)M.rpm;Gauge(2);gaugeAt=-9;}float shot;
 public void Dispose(){foreach(var t in new[]{strip,gauge})if(t){t.Release();UnityEngine.Object.Destroy(t);}}
}
