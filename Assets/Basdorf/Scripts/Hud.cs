using System;
using System.Collections.Generic;
using UnityEngine;

/// <summary>Menus and the little that is seen while playing. Immediate mode, no assets but two fonts.</summary>
public sealed class Hud {
 readonly App a;readonly Font normal,bold;float s=1;readonly Dictionary<int,GUIStyle> styles=new Dictionary<int,GUIStyle>();public int page;Vector2 scroll;float alpha=1;Vector2 dragAt;bool dragging;float moved;
 static readonly Color Panel=Ink.Hex(0x0c1617,.86f),Plate=Ink.Hex(0x1d2f2f,.92f),Over=Ink.Hex(0x2b4645,.96f),Strong=Ink.Hex(0x73e9c5),Dark=Ink.Hex(0x0a1413),White=Ink.Hex(0xf1f6f3),Soft=Ink.Hex(0xa9bcb6);
 public Hud(App a,Font normal,Font bold){this.a=a;this.normal=normal;this.bold=bold;}
 GUIStyle Style(int size,bool strong,TextAnchor at,bool wrap){int k=size*64+(strong?32:0)+(wrap?16:0)+(int)at;if(!styles.TryGetValue(k,out var q)){q=new GUIStyle{font=strong?bold:normal,fontSize=size,alignment=at,wordWrap=wrap,clipping=wrap?TextClipping.Clip:TextClipping.Overflow,richText=false};q.normal.textColor=Color.white;styles[k]=q;}return q;}
 void Box(Rect r,Color c,float round=12){if(Event.current.type!=EventType.Repaint)return;c.a*=alpha;GUI.DrawTexture(r,Texture2D.whiteTexture,ScaleMode.StretchToFill,true,0,c,0,round*s);}
 void Text(Rect r,string t,float size,Color c,TextAnchor at=TextAnchor.MiddleLeft,bool strong=false,bool wrap=false){if(Event.current.type!=EventType.Repaint)return;var o=GUI.color;c.a*=alpha;GUI.color=QualitySettings.activeColorSpace==ColorSpace.Linear?c.gamma:c;Style(Mathf.Max(9,Mathf.RoundToInt(size*s)),strong,at,wrap).Draw(r,t,false,false,false,false);GUI.color=o;}
 bool Button(Rect r,string t,bool on=false,float size=19,TextAnchor at=TextAnchor.MiddleCenter){bool over=r.Contains(Event.current.mousePosition)&&GUI.enabled;Box(r,on?Strong:over?Over:Plate,10);Text(at==TextAnchor.MiddleLeft?new Rect(r.x+18*s,r.y,r.width-24*s,r.height):r,t,size,on?Dark:White,at,on);return GUI.Button(r,GUIContent.none,GUIStyle.none);}
 float Slider(Rect r,float v,float lo,float hi){var line=new Rect(r.x,r.center.y-3*s,r.width,6*s);Box(line,Plate,3);float k=Mathf.InverseLerp(lo,hi,v);Box(new Rect(line.x,line.y,line.width*k,line.height),Strong,3);Box(new Rect(line.x+line.width*k-11*s,r.center.y-11*s,22*s,22*s),White,11);int id=GUIUtility.GetControlID(FocusType.Passive);var e=Event.current;if(e.type==EventType.MouseDown&&r.Contains(e.mousePosition)){GUIUtility.hotControl=id;e.Use();}if(GUIUtility.hotControl==id&&(e.type==EventType.MouseDrag||e.type==EventType.Used||e.type==EventType.MouseDown))v=Mathf.Lerp(lo,hi,Mathf.Clamp01((e.mousePosition.x-line.x)/line.width));if(e.rawType==EventType.MouseUp&&GUIUtility.hotControl==id)GUIUtility.hotControl=0;return v;}

 public void Draw(){
  float n=Mathf.Clamp(Screen.height/1080f,.66f,3);if(Mathf.Abs(n-s)>.01f){s=n;styles.Clear();}alpha=1;GUI.depth=0;
  switch(a.state){case App.State.Loading:Loading();break;case App.State.Failed:Failed();break;case App.State.Menu:Menu();break;case App.State.Map:Map();break;case App.State.Play:Play();break;}
  if(a.fpsOn&&a.state!=App.State.Loading){var r=new Rect(Screen.width-190*s,10*s,180*s,26*s);Box(r,Panel,8);Text(r,a.FpsText,15,Soft,TextAnchor.MiddleCenter);}
 }
 void Loading(){
  float W=Screen.width,H=Screen.height;if(!a.veil)Box(new Rect(0,0,W,H),Ink.Hex(0x0b1413),0);else Box(new Rect(0,0,W,H),Ink.Hex(0x0b1413,.80f),0);float x=W*.5f-280*s,y=H*.5f-70*s;
  Text(new Rect(x,y-44*s,560*s,20*s),"БАСДОРФ, БРАНДЕНБУРГ",14,Soft);Text(new Rect(x,y-20*s,560*s,70*s),"BASDORF",62,White,TextAnchor.MiddleLeft,true);Box(new Rect(x,y+66*s,560*s,6*s),Plate,3);Box(new Rect(x,y+66*s,560*s*Mathf.Clamp01(a.progress),6*s),Strong,3);Text(new Rect(x,y+84*s,560*s,28*s),a.message,17,Soft);
 }
 void Failed(){float W=Screen.width,H=Screen.height;Box(new Rect(0,0,W,H),Ink.Hex(0x0b1413),0);Text(new Rect(W*.5f-420*s,H*.5f-180*s,840*s,60*s),"Игра не запустилась",40,White,TextAnchor.MiddleLeft,true);Text(new Rect(W*.5f-420*s,H*.5f-100*s,840*s,240*s),a.message,19,Soft,TextAnchor.UpperLeft,false,true);if(Button(new Rect(W*.5f-420*s,H*.5f+160*s,220*s,52*s),"Выйти"))a.Quit();}

 // ---- while playing
 void Play(){
  var g=a.game;float W=Screen.width,H=Screen.height;
  if(!a.flying||a.maps.mini){float q=226*s;var r=new Rect(18*s,18*s,q,q);Box(new Rect(r.x-4*s,r.y-4*s,q+8*s,q+38*s),Panel,18);if(a.maps.mini&&Event.current.type==EventType.Repaint)GUI.DrawTexture(r,a.maps.mini,ScaleMode.StretchToFill,false,0,Color.white,0,14*s);
   Text(new Rect(r.x,r.yMax,q,32*s),a.route.goal!=null?(a.route.way.Count>0?Route.Far(a.route.remaining)+" · "+a.route.status:a.route.status):"Басдорф · "+(a.flying?"Полёт":g.driving?"Авто":"Пешком"),15,White,TextAnchor.MiddleCenter);}
  a.ui.Draw(a.Clock);a.wave.Draw();
  string t=a.Hint;if(!string.IsNullOrEmpty(t)){float w=Style(Mathf.RoundToInt(19*s),false,TextAnchor.MiddleCenter,false).CalcSize(new GUIContent(t)).x+44*s;var r=new Rect((W-w)/2,a.ui.open?H-(a.ui.Height+64)*s:H-92*s,w,46*s);Box(r,Panel,23);Text(r,t,19,White,TextAnchor.MiddleCenter);}
  if(a.keysLeft>0&&!a.flying&&!a.ui.open&&!a.touch){alpha=Mathf.Clamp01(a.keysLeft/1.5f);string[] k=g.driving&&g.mech.make.two?new[]{"W  S    газ и тормоз","A  D    поворот","R  Z    режим: ECO 15, DRIVE 25, SPORT 30","L    фара","Q  E  X    поворотники, аварийка","H    звонок","B    радио, держать: выбор станции","Tab    меню самоката","C    вид","F    сойти"}:g.driving?new[]{"W  S    газ, тормоз и назад","A  D    поворот","Пробел    ручник","T    двигатель","L  K    ближний, дальний","Q  E  X    поворотники, аварийка","H    сигнал","B    радио, держать: выбор станции","V    экран в машине","Tab    меню машины","C    вид","F    выйти"}:new[]{"W A S D    идти","Shift    бежать","Мышь    смотреть","F    сесть в машину","R    позвать машину","M    карта","Esc    меню"};var r=new Rect(18*s,H-(k.Length*28+34)*s,380*s,(k.Length*28+18)*s);Box(r,Panel,16);for(int i=0;i<k.Length;i++)Text(new Rect(r.x+20*s,r.y+(9+i*28)*s,350*s,28*s),k[i],17,White);alpha=1;}
  if(a.flying){var r=new Rect(W/2-250*s,16*s,500*s,62*s);Box(r,Panel,14);var p=a.fly;Text(new Rect(r.x,r.y+4*s,r.width,28*s),"Свободный полёт · F2 выход · "+a.flySpeed.ToString("0")+" м/с",17,Strong,TextAnchor.MiddleCenter,true);Text(new Rect(r.x,r.y+31*s,r.width,26*s),$"X {p.x:0.0}   Y {p.y:0.0}   Z {p.z:0.0}   ·   WASD, E/Q, Shift, колесо",15,Soft,TextAnchor.MiddleCenter);}
 }

 // ---- menu
 static readonly string[] Pages={"Места","Время суток","Графика","Управление","Об игре"};
 void Menu(){
  float H=Screen.height,x=64*s,w=340*s,y=Mathf.Max(40*s,H*.5f-330*s);Box(new Rect(0,0,w+2*x,H),Ink.Hex(0x0a1312,.74f),0);
  Text(new Rect(x,y,w,20*s),"БАСДОРФ, БРАНДЕНБУРГ",14,Soft);Text(new Rect(x,y+18*s,w,72*s),"BASDORF",62,White,TextAnchor.MiddleLeft,true);y+=112*s;
  if(Button(new Rect(x,y,w,58*s),a.started?"Продолжить":"Начать",true,22))a.Resume();y+=70*s;if(Button(new Rect(x,y,w,50*s),"Карта",false,19,TextAnchor.MiddleLeft))a.OpenMap();y+=60*s;
  for(int i=0;i<Pages.Length;i++){if(Button(new Rect(x,y,w,50*s),Pages[i],page==i+1,19,TextAnchor.MiddleLeft)){page=page==i+1?0:i+1;scroll=Vector2.zero;}y+=60*s;}y+=10*s;if(Button(new Rect(x,y,w,50*s),"Выйти из игры",false,19,TextAnchor.MiddleLeft))a.Quit();y+=64*s;
  Text(new Rect(x,y,w,22*s),"Версия "+Application.version+" · Unity",14,Soft);if(a.note!="")Text(new Rect(x,y+22*s,w,60*s),a.note,15,Strong,TextAnchor.UpperLeft,false,true);
  if(page==0)return;float px=w+2*x+36*s,pw=Mathf.Min(900*s,Screen.width-px-40*s),ph=Mathf.Min(860*s,H-80*s),py=(H-ph)/2;var r=new Rect(px,py,pw,ph);Box(r,Panel,20);Text(new Rect(px+34*s,py+22*s,pw,44*s),Pages[page-1],32,White,TextAnchor.MiddleLeft,true);var b=new Rect(px+34*s,py+84*s,pw-68*s,ph-110*s);
  switch(page){case 1:PageOf(b);break;case 2:HourPage(b);break;case 3:Graphics(b);break;case 4:Keys(b);break;case 5:About(b);break;}
 }
 void PageOf(Rect b){
  int cols=Mathf.Max(2,Mathf.FloorToInt(b.width/(250*s)));float gap=10*s,cw=(b.width-20*s-gap*(cols-1))/cols,h=0;string last=null;int k=0;foreach(var p in Places.All){if(p.group!=last){h+=(last==null?0:56*s)+42*s;last=p.group;k=0;}else if(++k%cols==0)h+=56*s;}h+=60*s;
  scroll=GUI.BeginScrollView(b,scroll,new Rect(0,0,b.width-20*s,h),false,false,GUIStyle.none,GUIStyle.none);float y=0;last=null;k=0;
  foreach(var p in Places.All){if(p.group!=last){if(last!=null)y+=56*s;Text(new Rect(0,y+8*s,b.width,28*s),p.group,16,Soft,TextAnchor.MiddleLeft,true);y+=42*s;last=p.group;k=0;}else if(++k%cols==0)y+=56*s;if(Button(new Rect(k%cols*(cw+gap),y,cw,46*s),p.name,false,17))a.Travel(p);}
  GUI.EndScrollView();Bar(b,h);
 }
 void Bar(Rect b,float h){if(h<=b.height)return;float k=b.height/h;Box(new Rect(b.xMax-5*s,b.y,5*s,b.height),Ink.Hex(0xffffff,.08f),3);Box(new Rect(b.xMax-5*s,b.y+scroll.y*k,5*s,b.height*k),Ink.Hex(0xffffff,.35f),3);}
 void HourPage(Rect b){float y=b.y;string[] t={"Солнце высоко, чёткие тени","Солнце у горизонта, длинные тени","Солнце село, горят окна и фонари","Луна, фонари, вывески и гирлянды"};for(int i=0;i<Hour.All.Length;i++){if(Button(new Rect(b.x,y,b.width,64*s),"",a.hour==i))a.SetHour(i);Text(new Rect(b.x+22*s,y,200*s,64*s),Hour.All[i].name,21,a.hour==i?Dark:White,TextAnchor.MiddleLeft,true);Text(new Rect(b.x+210*s,y,b.width-220*s,64*s),t[i],17,a.hour==i?Dark:Soft);y+=76*s;}y+=6*s;if(Row(b,ref y,"Время идёт само, сутки за 48 минут",a.flows?"Да, сейчас "+a.ClockText:"Нет"))a.SetFlows(!a.flows);y+=6*s;float g=10*s,w=(b.width-3*g)/4;for(int i=0;i<4;i++)if(Button(new Rect(b.x+i*(w+g),y,w,54*s),Hour.Weather[i],a.weather==i,18))a.SetWeather(i);y+=68*s;Text(new Rect(b.x,y,b.width,30*s),"В игре: N время суток, G погода",16,Soft);}
 bool Row(Rect b,ref float y,string name,string value){Text(new Rect(b.x,y,b.width*.5f,46*s),name,18,White);bool r=Button(new Rect(b.x+b.width*.5f,y,b.width*.5f,46*s),value,false,17);y+=58*s;return r;}
 void Graphics(Rect b){
  float y=b.y,g=10*s,w=(b.width-3*g)/4;for(int i=0;i<4;i++)if(Button(new Rect(b.x+i*(w+g),y,w,54*s),Quality.All[i].name,a.quality==i,18))a.SetQuality(i);y+=66*s;string[] t={"Без теней и травы, близкий горизонт. Для слабых видеокарт","Тени рядом, немного травы","Мягкие тени, трава, свет в углах","Дальний горизонт, много травы, самые чёткие тени"};Text(new Rect(b.x,y,b.width,30*s),t[a.quality],16,Soft);y+=48*s;
  Text(new Rect(b.x,y,b.width*.5f,46*s),"Чёткость картинки",18,White);float v=Slider(new Rect(b.x+b.width*.5f,y,b.width*.36f,46*s),a.sharp,.5f,1);Text(new Rect(b.x+b.width*.88f,y,b.width*.12f,46*s),Mathf.RoundToInt(v*100)+" %",17,Soft,TextAnchor.MiddleRight);if(v!=a.sharp)a.SetSharp(Mathf.Round(v*20)/20);y+=58*s;
  if(Row(b,ref y,"Разрешение игры   "+a.view.FrameWidth+" × "+a.view.FrameHeight,Application.isEditor?"Масштаб 100 %":"Весь экран · 100 %"))a.NativeScreen();
  if(Row(b,ref y,"Экран",Screen.fullScreen?"Весь экран":"Окно"))a.ToggleScreen();if(Row(b,ref y,"Вертикальная синхронизация",a.vsync?"Да":"Нет"))a.SetVsync(!a.vsync);if(Row(b,ref y,"Счётчик кадров",a.fpsOn?"Показывать":"Скрыть"))a.SetFps(!a.fpsOn);
  Text(new Rect(b.x,y,b.width*.5f,46*s),"Громкость",18,White);v=Slider(new Rect(b.x+b.width*.5f,y,b.width*.36f,46*s),a.volume,0,1);Text(new Rect(b.x+b.width*.88f,y,b.width*.12f,46*s),Mathf.RoundToInt(v*100)+" %",17,Soft,TextAnchor.MiddleRight);if(v!=a.volume)a.SetVolume(v);y+=70*s;Text(new Rect(b.x,y,b.width,60*s),SystemInfo.graphicsDeviceName+" · "+SystemInfo.graphicsMemorySize+" МБ",15,Soft,TextAnchor.UpperLeft,false,true);
 }
 void Keys(Rect b){
  var c=a.controls;float y=b.y;Text(new Rect(b.x,y,b.width*.5f,46*s),"Скорость камеры",18,White);float v=Slider(new Rect(b.x+b.width*.5f,y,b.width*.36f,46*s),c.sens,.4f,2.4f);Text(new Rect(b.x+b.width*.88f,y,b.width*.12f,46*s),Mathf.RoundToInt(v*100)+" %",17,Soft,TextAnchor.MiddleRight);if(v!=c.sens){c.sens=Mathf.Round(v*20)/20;c.Save();}y+=58*s;
  if(Row(b,ref y,"Мышь вверх-вниз",c.flip?"Наоборот":"Обычно")){c.flip=!c.flip;c.Save();}if(Row(b,ref y,"Помощь камеры в машине",c.follow?"Да":"Нет")){c.follow=!c.follow;c.Save();}y+=8*s;
  string[] k={"W A S D или стрелки","идти, газ, тормоз, поворот","Shift","бежать, в машине газ сразу до упора","Пробел","прыжок, в машине ручник","Мышь","смотреть, колесо ближе и дальше","F","сесть в машину или выйти","R","позвать машину, ещё раз: другую","C","вид: сзади, дальше, ближе, из глаз, на водителя","Tab","меню машины: двигатель, свет, поворотники, музыка","T","завести или заглушить двигатель","L  K","ближний и дальний свет","Q  E  X","левый и правый поворотник, аварийка","H","звуковой сигнал","V","наклониться к экрану в машине и нажимать мышкой","B","следующая станция, держать: колесо радио","R  Z или колесо","передача выше и ниже, если коробка вручную","Q  E пешком","повернуть камеру","N  G","время суток, погода","M","карта, щелчок ставит метку и строит дорогу","F2","свободный полёт","F3  F11  F12","счётчик кадров, весь экран, снимок экрана","Геймпад","стики, курки газ и тормоз, A прыжок или ручник, X сесть, Y вид, LB фары","Крестовина","влево и вправо поворотники, долго влево меню машины, вверх дальний, вниз песня"};
  float h=k.Length/2*32*s;var inner=new Rect(b.x,y,b.width,b.yMax-y);scroll=GUI.BeginScrollView(inner,scroll,new Rect(0,0,b.width-20*s,h),false,false,GUIStyle.none,GUIStyle.none);for(int i=0;i<k.Length;i+=2){Text(new Rect(0,i/2*32*s,210*s,30*s),k[i],16,Strong,TextAnchor.MiddleLeft,true);Text(new Rect(216*s,i/2*32*s,b.width-226*s,30*s),k[i+1],16,White);}GUI.EndScrollView();Bar(inner,h);
 }
 void About(Rect b){var q=Style(Mathf.RoundToInt(16*s),false,TextAnchor.UpperLeft,true);float h=q.CalcHeight(new GUIContent(Credits.Text),b.width-24*s)+20*s;scroll=GUI.BeginScrollView(b,scroll,new Rect(0,0,b.width-20*s,h),false,false,GUIStyle.none,GUIStyle.none);Text(new Rect(0,0,b.width-24*s,h),Credits.Text,16,White,TextAnchor.UpperLeft,false,true);GUI.EndScrollView();Bar(b,h);}

 // ---- large map
 void Map(){
  float W=Screen.width,H=Screen.height;Box(new Rect(0,0,W,H),Ink.Hex(0x0b1413,.94f),0);float top=84*s;Text(new Rect(36*s,16*s,500*s,38*s),"Карта Басдорфа",28,White,TextAnchor.MiddleLeft,true);Text(new Rect(36*s,50*s,700*s,24*s),a.route.goal!=null?(a.route.way.Count>0?"Дорога до метки: "+Route.Far(a.route.remaining):a.route.status):"Щёлкни, чтобы поставить метку. Тяни, чтобы сдвинуть. Колесо меняет масштаб.",15,Soft);
  var r=new Rect(24*s,top,W-48*s,H-top-24*s);int w=Mathf.RoundToInt(r.width),h=Mathf.RoundToInt(r.height);float x=W-24*s;
  bool B(string t,float bw){x-=bw*s;var q=new Rect(x,20*s,bw*s,46*s);x-=10*s;return Button(q,t,false,17);}
  if(B("Закрыть",130)){a.CloseMap();return;}GUI.enabled=a.route.goal!=null;if(B("Убрать метку",170))a.route.Clear();GUI.enabled=true;if(B("Вся карта",140))a.maps.All();if(B("Я",54))a.maps.Center(a.Me);if(B("+",54))a.maps.Zoom(1.6f,new Vector2(w/2f,h/2f),w,h,s);if(B("−",54))a.maps.Zoom(1/1.6f,new Vector2(w/2f,h/2f),w,h,s);
  var e=Event.current;var at=e.mousePosition-r.position;
  if(e.type==EventType.ScrollWheel&&r.Contains(e.mousePosition)){a.maps.Zoom(Mathf.Pow(1.13f,-e.delta.y/1.5f),at,w,h,s);e.Use();}
  else if(e.type==EventType.MouseDown&&r.Contains(e.mousePosition)){dragging=true;moved=0;dragAt=e.mousePosition;e.Use();}else if(e.type==EventType.MouseDrag&&dragging){moved+=e.delta.magnitude;if(moved>4)a.maps.Pan(e.delta,w,h,s);e.Use();}
  else if(e.type==EventType.MouseUp&&dragging){dragging=false;if(moved<5&&a.maps.Place(at,w,h,s,out var p))a.SetGoal("Метка на карте",p.x,p.y);e.Use();}
  if(e.type==EventType.Repaint){a.maps.Big(w,h,s,a.Me,a.flying);GUI.DrawTexture(r,a.maps.big,ScaleMode.StretchToFill,false,0,Color.white,0,14*s);}
 }
}
