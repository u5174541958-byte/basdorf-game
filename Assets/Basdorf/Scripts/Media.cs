using System;
using System.Collections.Generic;
using UnityEngine;

/// <summary>
/// The touch screen of the car: music, map, trip, car, settings. Everything is drawn and asked in one go, a finger is the mouse. Own design in the colours of the game.
/// </summary>
public sealed partial class Media : IDisposable {
 readonly App a;readonly Ink ink;public RenderTexture t;int W=1280,H=720;public int page;public float light=.85f;public bool off;
 Vector2 p=new Vector2(-1,-1),last;bool tap,hold,held,used;float clock,shown=-9,scroll,scrollTo,drag;int grab;string say="";float sayT;
 struct Ring0 {public float x,y,t;}readonly List<Ring0> rings=new List<Ring0>();readonly List<Vector2> trace=new List<Vector2>();float traceT;
 static Color C(uint v,float k=1)=>Ink.Hex(v,k);
 static readonly Color Back=C(0x080c0e),Panel=C(0x12191d),Plate=C(0x1b252a),Over=C(0x26343a),Line=C(0x2b3a40),White=C(0xf1f6f3),Soft=C(0x93a6a6),Dim=C(0x5c6e70),Mint=C(0x73e9c5),Amber=C(0xffb14a),Red=C(0xff5a52),Blue=C(0x6fb9ff),Dark=C(0x07110f);
 public Media(App a,Ink ink){this.a=a;this.ink=ink;}
 Game G=>a.game;Machine M=>a.game.mech;Radio R=>a.radio;

 // ---- the finger
 /// <summary>u, v: place on the screen, 0..1 from the upper left corner, negative: not there.</summary>
 public void Point(float u,float v,bool press,bool down){p=u<0?new Vector2(-1,-1):new Vector2(u*W,v*H);if(press&&p.x>=0){tap=true;if(off){off=false;tap=false;}rings.Add(new Ring0{x=p.x,y=p.y,t=clock});}hold=down&&p.x>=0;if(!hold)grab=0;if(tap||hold!=held)shown=-9;held=hold;}
 bool In(float x,float y,float w,float h)=>p.x>=x&&p.y>=y&&p.x<x+w&&p.y<y+h;
 bool Tap(float x,float y,float w,float h){if(!tap||used||!In(x,y,w,h))return false;used=true;return true;}
 void Tell(string s){say=s;sayT=clock;}
 bool Button(float x,float y,float w,float h,string s,bool on=false,int size=26,Color? ink0=null){bool o=In(x,y,w,h);ink.Round(x,y,w,h,16,on?Mint:o&&hold?Over:Plate);ink.Text(s,x+w/2,y+h/2,size,ink0??(on?Dark:White),0,on,w-24);return Tap(x,y,w,h);}
 float Slide(int id,float x,float y,float w,float v,Color c){float k=Mathf.Clamp01(v);ink.Round(x,y-5,w,10,5,Plate);ink.Round(x,y-5,Mathf.Max(10,w*k),10,5,c);ink.Disc(x+w*k,y,grab==id?19:15,White);if(tap&&!used&&In(x-24,y-34,w+48,68)){used=true;grab=id;}if(grab==id&&hold)k=Mathf.Clamp01((p.x-x)/w);return k;}

 // ---- drawing
 /// <summary>Once per picture; paints only when something changed or a little time is over.</summary>
 public void Draw(float time,float w,float h,bool near){
  clock=time;int hh=Mathf.Clamp(Mathf.RoundToInt(1280*h/Mathf.Max(.01f,w)/8)*8,560,960);if(t==null||t.height!=hh){H=hh;if(t){t.Release();UnityEngine.Object.Destroy(t);}t=new RenderTexture(W,H,0,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB){name="touch screen",hideFlags=HideFlags.HideAndDontSave,filterMode=FilterMode.Trilinear,wrapMode=TextureWrapMode.Clamp,antiAliasing=4,useMipMap=true,autoGenerateMips=false,anisoLevel=8};t.Create();shown=-9;}
  Trace();if(clock-shown<(near?hold?.02f:.05f:.25f)&&clock>=shown)return;shown=clock;RenderTexture m=null;bool live=G.driving&&!off;bool old=M.make.simple;if(live&&!old)Watch();if(live&&page==1)m=old?a.maps.DrawBoard(OldW,OldH,.8f):a.maps.DrawBoard(W-150,H-72,2);
  ink.Begin(t,true);if(!live)ink.Rect(0,0,W,H,C(0x020304));
  else{
   used=false;if(old)Old(m);else{ink.Rect(0,0,W,H,Back);switch(page){case 0:Music();break;case 1:Map(m);break;case 2:Trip();break;case 3:Car();break;case 5:Climate();break;case 6:Around();break;case 7:Help();break;default:Setup();break;}Rail();Top();Foot();}
   if(!string.IsNullOrEmpty(say)&&clock-sayT<2.6f){float k=Mathf.Clamp01((2.6f-clock+sayT)*3),sw=ink.Width(say,25)+70;ink.Round((W+150-sw)/2,H-104,sw,62,31,C(0x24333a,k*.97f));ink.Text(say,(W+150)/2f,H-73,25,C(0xf1f6f3,k),0);}
   for(int i=rings.Count-1;i>=0;i--){float k=(clock-rings[i].t)/.4f;if(k<0||k>1){rings.RemoveAt(i);continue;}ink.Ring(rings[i].x,rings[i].y,8+46*k,13+50*k,0,360,C(0xffffff,.45f*(1-k)));}
   if(light<.999f)ink.Rect(0,0,W,H,C(0x000000,1-light));
  }
  ink.End();t.GenerateMips();Shader.SetGlobalTexture("tConsole",t);tap=false;last=p;if(M.make.two)Handlebar();else if(!M.make.simple||c==null)Cluster();
 }
 static readonly string[] Names={"Радио","Карта","Поездка","Машина","Ещё","Климат","Камеры","Помощь"};static readonly int[] Order={0,1,5,6,3,7,2,4};
 void Rail(){
  ink.Rect(0,0,150,H,C(0x0b1013));int n=Order.Length;float h=(H-20f)/n;
  for(int j=0;j<n;j++){int i=Order[j];float y=10+j*h;bool on=page==i;if(on){ink.Round(12,y+4,126,h-8,18,C(0x1a2a2c));ink.Round(0,y+h/2-18,5,36,2.5f,Mint);}var c=on?Mint:Soft;Sign(i,75,y+h/2-12,c);ink.Text(Names[i],75,y+h/2+25,17,on?White:Soft,0,on);if(Tap(0,y,150,h)){page=i;before=-1;scroll=scrollTo=0;a.maps.boardFree=false;}}
 }
 void Sign(int i,float x,float y,Color c){
  if(i==0){ink.Line(x-9,y+14,x-9,y-17,4,c);ink.Line(x+15,y+9,x+15,y-22,4,c);ink.Line(x-11,y-17,x+17,y-22,6,c);ink.Disc(x-16,y+15,8,c);ink.Disc(x+8,y+10,8,c);}
  else if(i==1){ink.Ring(x,y-5,8,17,0,360,c);ink.Tri(x-14,y+3,x+14,y+3,x,y+24,c);}
  else if(i==2){ink.Ring(x,y+6,18,24,-120,120,c);ink.Line(x,y+6,x+11,y-7,5,c);ink.Disc(x,y+6,5,c);}
  else if(i==3){ink.Round(x-25,y-3,50,17,6,c);ink.Round(x-15,y-15,30,18,8,c);ink.Disc(x-14,y+14,7,C(0x0c1215));ink.Disc(x+14,y+14,7,C(0x0c1215));ink.Disc(x-14,y+14,5,c);ink.Disc(x+14,y+14,5,c);}
  else if(i==5){for(int k=0;k<3;k++){float w=k*Mathf.PI/3;ink.Line(x-Mathf.Cos(w)*20,y-Mathf.Sin(w)*20,x+Mathf.Cos(w)*20,y+Mathf.Sin(w)*20,4,c);}ink.Ring(x,y,7,11,0,360,c);}
  else if(i==6){ink.Round(x-22,y-12,44,28,7,c);ink.Round(x-9,y-18,18,10,4,c);ink.Disc(x,y+2,10,C(0x0b1013));ink.Disc(x,y+2,6,c);}
  else if(i==7){ink.Ring(x,y,17,21,0,360,c);ink.Ring(x,y,6,9,0,360,c);ink.Line(x-18,y+2,x-8,y+2,4,c);ink.Line(x+18,y+2,x+8,y+2,4,c);ink.Line(x,y+18,x,y+8,4,c);}
  else for(int k=0;k<3;k++){float u=y-12+k*13;ink.Round(x-22,u-2,44,4,2,c);ink.Disc(x+(k==1?11:-9),u,7,c);}
 }
 void Top(){
  ink.Rect(150,0,W-150,72,C(0x0a1013,page==1?.90f:1));ink.Rect(150,71,W-150,1,Line);ink.Text(page==1&&a.route.goal!=null?Route.Far(a.route.remaining)+" до метки":Names[page],182,36,27,White,-1,true,420);
  ink.Text(a.ClockText,W-34,36,30,White,1,true);ink.Text(Degrees()+"°",W-136,36,26,Soft,1);float x=W-250;if(M.ParkOn)Lamp(ref x,M.HighOn?Blue:Mint,M.HighOn);if(M.blink!=0){bool l=M.Left,r=M.Right;if(M.blink!=-1)Arrow(ref x,1,r?Mint:Line);if(M.blink!=1)Arrow(ref x,-1,l?Mint:Line);}if(M.sport){ink.Round(x-92,20,92,32,9,C(0x3a1f1c));ink.Text("SPORT",x-46,36,18,Red,0,true);x-=108;}
 }
 int Degrees(){float h=a.clockTime,v=17+7*Mathf.Sin((h-9.5f)/24*2*Mathf.PI)-(a.view.hour.rain>.3f?5:0)-(a.view.hour.fog>.3f?4:0);return Mathf.RoundToInt(v);}
 void Lamp(ref float x,Color c,bool far){ink.Ring(x-14,36,0,13,0,180,c);for(int i=0;i<3;i++)ink.Line(x-20,27+i*9,x-38,far?27+i*9:30+i*9,3,c);x-=58;}
 void Arrow(ref float x,int s,Color c){float m=x-16;ink.Tri(m+s*16,36,m-s*2,23,m-s*2,49,c);ink.Rect(s>0?m-14:m+2,31,12,10,c);x-=48;}
 /// <summary>What plays, always at the lower edge, except on the music page.</summary>
 void Foot(){
  if(page==0||page==1||page==6||R.Now==null||!R.on)return;float y=H-76,x=150;ink.Rect(x,y,W-x,76,C(0x0e1518));ink.Rect(x,y,W-x,1,Line);ink.Rect(x,y,(W-x)*(R.Length>0?R.Place/R.Length:0),3,Mint);Bars(x+28,y+54,6,4,34,8);ink.Text(R.Q.name,x+124,y+28,24,White,-1,true,620);ink.Text(R.Now.title,x+124,y+54,18,Soft,-1,false,620);Transport(W-120,y+38,.62f);
 }
 void Bars(float x,float y,float w,float gap,float h,int n){for(int i=0;i<n;i++){float v=R.bars[i*R.bars.Length/n];ink.Round(x+i*(w+gap),y-Mathf.Max(5,v*h),w,Mathf.Max(5,v*h),w/2,C(0x73e9c5,.55f+.45f*v));}}
 void Transport(float x,float y,float k){
  float r=44*k;if(k>.9f){ink.Disc(x,y,r,R.on?Mint:Plate);}var c=k>.9f&&R.on?Dark:White;
  if(R.on){ink.Round(x-13*k,y-17*k,9*k,34*k,3*k,c);ink.Round(x+4*k,y-17*k,9*k,34*k,3*k,c);}else ink.Tri(x-12*k,y-19*k,x-12*k,y+19*k,x+21*k,y,c);
  float s=96*k;for(int d=-1;d<=1;d+=2){float m=x+d*s;ink.Tri(m-d*16*k,y-17*k,m-d*16*k,y+17*k,m+d*10*k,y,White);ink.Round(m+(d>0?10*k:-16*k),y-17*k,6*k,34*k,2,White);if(Tap(m-40*k,y-44*k,80*k,88*k))R.Turn(d);}if(Tap(x-r,y-r,2*r,2*r))R.Toggle();
 }
 static string Time(float s)=>((int)s/60)+":"+((int)s%60).ToString("00");

 // ---- music
 void Music(){
  float x=180,y=100,s=Mathf.Min(330,H-390);var q=R.Q;var n=R.Now;Cover(x,y,s,q);float cx=x+s/2;ink.Text(q!=null?q.name:"Нет станций",cx,y+s+36,29,White,0,true,s+30);ink.Text(n!=null?n.title:"",cx,y+s+70,21,Soft,0,false,s+30);
  ink.Disc(cx-58,y+s+110,6,R.on?C(0xff5c4d):Dim);ink.Text(R.on?"В ЭФИРЕ":"ВЫКЛЮЧЕНО",cx+10,y+s+110,19,R.on?White:Dim,0,true);if(R.on){Bars(x+4,y+s+124,7,5,30,6);Bars(x+s-71,y+s+124,7,5,30,6);}Transport(cx,y+s+186,1);
  float v=Slide(2,x+40,H-36,s-80,R.volume,White);if(grab==2&&hold)R.SetVolume(v);ink.Tri(x+2,H-36,x+14,H-48,x+14,H-24,Soft);ink.Text(Mathf.RoundToInt(R.volume*100).ToString(),x+s,H-36,18,Soft,1);
  // stations
  float lx=x+s+46,lw=W-lx-28,top=92,row=96,view=H-top-18,all=R.stations.Count*row+230;List(lx,top,lw,view,all);int i=0;float ry=top-scroll;
  foreach(var o in R.stations){
   if(ry>top-row&&ry<H){bool on=i==R.at;if(on)ink.Round(lx,ry+4,lw,row-8,18,C(0x1a2a2c));else if(In(lx,ry,lw,row)&&hold&&drag<8)ink.Round(lx,ry+4,lw,row-8,18,Panel);if(o.logo)ink.Medal(o.logo,lx+54,ry+row/2,34,White);else{ink.Disc(lx+54,ry+row/2,34,Plate);ink.Text(o.name.Substring(0,1).ToUpperInvariant(),lx+54,ry+row/2,30,White,0,true);}
    ink.Text(o.name,lx+110,ry+34,26,on?Mint:White,-1,true,lw-220);ink.Text(o.Now!=null?o.Now.title:o.tag,lx+110,ry+65,19,Soft,-1,false,lw-220);if(on&&R.on)Bars(lx+lw-74,ry+64,7,5,34,5);if(Release(lx,Mathf.Max(top,ry),lw,row)){if(on)R.Toggle();else R.Tune(i);}}
   ry+=row;i++;
  }
  if(ry+14<H&&Button(lx,ry+14,lw,58,"Другая запись этой станции",false,21))R.Skip();ink.Text("Свои станции: папка «Музыка», BASDORF",lx+12,ry+104,19,Soft,-1,false,lw-20);if(ry+130<H){if(Button(lx,ry+130,lw/2-8,58,"Открыть папку",false,21)){R.OpenFolder();Tell("Папка открыта на рабочем столе");}if(Button(lx+lw/2+8,ry+130,lw/2-8,58,"Обновить список",false,21))Tell("Своих файлов: "+R.Look());}
  ink.Rect(lx-10,72,lw+38,20,Back);if(R.note!="")Tell(R.note);R.note="";
 }
 // a list that the finger pushes; a row is chosen when the finger leaves it without having pushed
 bool was,released;void List(float x,float y,float w,float h,float all){
  released=was&&!hold&&grab==0;if(tap&&!used&&In(x,y,w,h)){drag=0;was=true;}else if(was&&hold&&last.x>=0){float d=p.y-last.y;drag+=Mathf.Abs(d);if(drag>8)scrollTo-=d;}else if(!hold&&!released)was=false;
  scrollTo=Mathf.Clamp(scrollTo,0,Mathf.Max(0,all-h));scroll=Mathf.Lerp(scroll,scrollTo,.5f);if(Mathf.Abs(scroll-scrollTo)<.5f)scroll=scrollTo;if(all>h){float k=h/all;ink.Round(W-14,y+(h-h*k)*(scroll/(all-h)),5,h*k,2,Line);}
 }
 bool Release(float x,float y,float w,float h){if(!released||drag>8||!(last.x>=x&&last.x<x+w&&last.y>=y&&last.y<y+h))return false;released=was=false;return true;}
 void Cover(float x,float y,float s,Radio.Station n){
  if(n!=null&&n.logo){ink.Round(x-3,y-3,s+6,s+6,6,C(0x26302f));ink.Image(n.logo,x,y,s,s,0,0,1,1,White);return;}int h=n==null?0:Mathf.Abs(n.name.GetHashCode());Color A=Color.HSVToRGB((h%360)/360f,.62f,.52f),B=Color.HSVToRGB((h/360%360)/360f,.70f,.20f);ink.Round(x-3,y-3,s+6,s+6,25,C(0x1b252a));ink.Round(x,y,s,s,22,B);ink.Fade(x+20,y+1,s-40,s*.55f,A,B);
  for(int i=0;i<24;i++){float v=R.bars[i]*.9f+.05f,bw=(s-72)/24,hgt=Mathf.Max(4,v*s*.5f);ink.Round(x+36+i*bw,y+s*.62f-hgt*.62f,bw*.62f,hgt,3,C(0xffffff,.30f+.6f*v));}
 }

 // ---- map
 static readonly (string n,double x,double z)[] Goals={("REWE",232,-347),("Вокзал",-179,314),("Netto",57,420),("dm",263,-400),("Скейт-парк",-125,751),("Переезд",-117.2,800)};
 void Map(RenderTexture m){
  float x=150,y=72,w=W-150,h=H-72;if(m)ink.Image(m,x,y,w,h,0,0,1,1,Color.white);
  float bx=W-92,by=H/2f-96;for(int i=0;i<3;i++){float u=by+i*82;ink.Round(bx,u,66,66,18,C(0x111a1e,.94f));if(i==0){ink.Round(bx+17,u+30,32,6,3,White);ink.Round(bx+30,u+17,6,32,3,White);}else if(i==1)ink.Round(bx+17,u+30,32,6,3,White);else ink.Arrow(bx+33,u+34,17,0,a.maps.boardFree?White:Mint,C(0x111a1e));if(Tap(bx-8,u-6,90,78)){if(i==0)a.maps.boardRange=Mathf.Max(50,a.maps.boardRange/1.5f);else if(i==1)a.maps.boardRange=Mathf.Min(1400,a.maps.boardRange*1.5f);else a.maps.boardFree=false;}}
  if(a.route.goal!=null&&a.route.way.Count>0){ink.Round(x+18,y+18,300,104,22,C(0x0c1519,.95f));bool back0=a.route.status=="Развернись";Turn(x+72,y+70,1,back0?0:a.route.turnBy);ink.Text(back0?"Развернись":a.route.turnBy==0?"Прямо":a.route.turnIn<12?"Сейчас":Route.Far(Math.Round(a.route.turnIn/10)*10),x+128,y+54,34,White,-1,true,180);ink.Text(back0||a.route.turnBy==0?Route.Far(a.route.remaining):Math.Abs(a.route.turnBy)<.95?a.route.turnBy>0?"правее":"левее":a.route.turnBy>0?"направо":"налево",x+128,y+90,22,Soft,-1,false,180);}
  // goals along the lower edge
  float gx=x+18,gy=H-78;ink.Fade(x,H-130,w,130,C(0x080c0e,0),C(0x080c0e,.92f));if(a.route.goal!=null){if(Button(gx,gy,190,58,"Убрать метку",false,21,Red)){a.route.Clear();}gx+=204;ink.Text(a.route.status,gx+10,gy+29,22,White,-1,false,W-gx-120);}
  else foreach(var q in Goals){float bw=ink.Width(q.n,21)+48;if(gx+bw>W-110)break;if(Button(gx,gy,bw,58,q.n,false,21)){a.SetGoal(q.n,q.x,q.z);Tell("Веду: "+q.n);}gx+=bw+12;}
  if(tap&&!used&&In(x,y,w,h)){drag=0;was=true;used=true;}else if(was&&hold&&last.x>=0){var d=p-last;drag+=d.magnitude;if(drag>8)a.maps.DragBoard(d,W-150,H-72,2);}
  else if(was&&!hold){was=false;if(drag<=8&&last.x>=0&&a.maps.OnBoard(last-new Vector2(x,y),W-150,H-72,2,out var g)){a.SetGoal("Метка на карте",g.x,g.y);Tell("Метка поставлена");}}
 }

 /// <summary>Arrow of the navigation.</summary>
 void Turn(float x,float y,float k,double by){
  if(by==0){ink.Line(x,y+30*k,x,y-12*k,9*k,Mint);ink.Tri(x,y-36*k,x-20*k,y-8*k,x+20*k,y-8*k,Mint);return;}float d=by>0?1:-1;bool soft=Math.Abs(by)<.95;if(soft){ink.Line(x-d*8*k,y+30*k,x-d*8*k,y+4*k,9*k,Mint);ink.Line(x-d*8*k,y+4*k,x+d*8*k,y-14*k,9*k,Mint);ink.Tri(x+d*26*k,y-34*k,x-d*6*k,y-24*k,x+d*16*k,y-2*k,Mint);}
  else{ink.Line(x-d*16*k,y+30*k,x-d*16*k,y-10*k,9*k,Mint);ink.Disc(x-d*16*k,y-10*k,4.5f*k,Mint);ink.Line(x-d*16*k,y-10*k,x+d*10*k,y-10*k,9*k,Mint);ink.Tri(x+d*34*k,y-10*k,x+d*8*k,y-30*k,x+d*8*k,y+10*k,Mint);}
 }

 // ---- trip
 void Trace(){if(clock-traceT<.05f&&clock>=traceT)return;traceT=clock;if(!G.driving)return;trace.Add(new Vector2((float)G.c.ay/9.81f,(float)G.c.ax/9.81f));if(trace.Count>60)trace.RemoveAt(0);}
 void Trip(){
  float x=178,y=96,w=(W-x-28-340)/2-10,h=(H-y-100)/3-12;string[] n={"Проехали","В пути","Средняя скорость","Расход на 100 км","Запас хода","Быстрее всего"};var s=TimeSpan.FromSeconds(M.tripTime);string[] v={M.trip.ToString("0.0")+" км",s.Hours>0?s.Hours+" ч "+s.Minutes+" мин":s.Minutes+" мин "+s.Seconds+" с",M.Mean.ToString("0")+" км/ч",M.Use>0?M.Use.ToString("0.0")+" л":"–",M.Range.ToString("0")+" км",M.top.ToString("0")+" км/ч"};
  for(int i=0;i<6;i++){float u=x+i%2*(w+14),q=y+i/2*(h+14);ink.Round(u,q,w,h,18,Panel);ink.Text(n[i],u+22,q+30,20,Soft,-1,false,w-40);ink.Text(v[i],u+22,q+h/2+18,35,White,-1,true,w-40);}
  // acceleration
  float cx=W-190,cy=y+168,r=140;ink.Round(W-354,y,326,H-y-188,18,Panel);ink.Ring(cx,cy,r-2,r,0,360,Line);ink.Ring(cx,cy,r/2-1,r/2+1,0,360,Line);ink.Line(cx-r,cy,cx+r,cy,1.5f,Line);ink.Line(cx,cy-r,cx,cy+r,1.5f,Line);for(int i=0;i<trace.Count;i++){var g=trace[i];float k=(float)i/trace.Count;ink.Disc(cx-g.x/1.2f*r,cy+g.y/1.2f*r,3+k*3,C(0x73e9c5,k*.5f));}
  var z=trace.Count>0?trace[trace.Count-1]:Vector2.zero;ink.Disc(cx-Mathf.Clamp(z.x/1.2f,-1,1)*r,cy+Mathf.Clamp(z.y/1.2f,-1,1)*r,11,Mint);ink.Text("Перегрузка "+z.magnitude.ToString("0.00")+" g",cx,cy+r+36,23,White,0,true);if(Button(W-354,H-174,326,62,"Сбросить",false,23)){M.Reset();Tell("Счётчик сброшен");}
 }

 // ---- car
 void Car(){
  float cx=340,cy=H/2f+6,s=Mathf.Min(1,(H-170)/540f);Plan(cx,cy,s);float x=530,w=(W-x-28-28)/3,h=(H-92-92-5*12)/6,y=88;int i=0;
  bool B(string n,string v,bool on,Color c){float u=x+i%3*(w+14),q=y+i/3*(h+12);i++;ink.Round(u,q,w,h,18,on?C(0x1a2e2b):Panel);if(on)ink.Round(u+18,q+h-7,w-36,3,1.5f,c);ink.Text(n,u+20,q+h/2-15,19,Soft,-1,false,w-30);ink.Text(v,u+20,q+h/2+14,24,on?c:White,-1,true,w-30);return Tap(u,q,w,h);}
  if(B("Двигатель",M.On?"Работает":M.power==Machine.Power.Crank?"Запуск…":"Заглушён",M.On,Mint))M.Key();
  if(B("Режим",M.sport?"Sport":"Обычный",M.sport,Red))M.sport=!M.sport;
  if(M.make.simple)B("Коробка","Автомат",false,Mint);else if(B("Коробка",M.auto?"Автомат":"Вручную",!M.auto,Mint)){M.auto=!M.auto;if(!M.auto)Tell("Передачи: колесо мыши или R и Z");}
  if(B("Фары",LampName(M.lamps),M.LowOn,Mint))M.NextLamps();if(B("Дальний свет",M.HighOn?"Включён":"Выключен",M.HighOn,Blue))M.ToggleHigh();if(B("Противотуманные",M.FogOn?"Включены":"Выключены",M.FogOn,Mint)){M.fog=!M.fog;if(M.fog&&!M.ParkOn)M.lamps=Machine.Lamps.Low;}
  if(B("Поворотник","Левый",M.blink==-1&&M.lit,Mint))M.Blink(-1);if(B("Аварийка",M.blink==2?"Включена":"Выключена",M.blink==2&&M.lit,Red))M.Blink(2);if(B("Поворотник","Правый",M.blink==1&&M.lit,Mint))M.Blink(1);
  if(B("Свет в салоне",M.cabin?"Включён":"Выключен",M.cabin,Amber))M.cabin=!M.cabin;B("Масло",M.oil.ToString("0")+" °C · "+M.Oil.ToString("0.0")+" бар",false,Mint);B("Охлаждение",M.water.ToString("0")+" °C",M.water>105,Red);
  B("Топливо",M.fuel.ToString("0")+" л · "+M.Range.ToString("0")+" км",M.fuel<8,Amber);
  if(B("Выхлоп",M.loud?"Открыт":"Тихий",M.loud,Red))M.loud=!M.loud;if(B("Антикрыло",M.wing?"Поднято":"Само",M.wing,Mint))M.wing=!M.wing;var gl=Machine.Glow[M.glow];if(B("Цвет кузова",Machine.Paints[M.paint].name,M.paint>0,Mint))a.Paint(G.now,M.paint+1);if(B("Дворники",Machine.Wipers[M.wipers],M.wiping,Mint))M.wipers=(M.wipers+1)%4;if(B("Подсветка салона",gl.name,M.glow>0,M.glow>0?C(gl.c):Mint))M.glow=(M.glow+1)%Machine.Glow.Length;
 }
 public static string LampName(Machine.Lamps l)=>l==Machine.Lamps.Auto?"Авто":l==Machine.Lamps.Off?"Выключены":l==Machine.Lamps.Park?"Габариты":"Ближний";
 /// <summary>The car from above with everything that burns right now.</summary>
 void Plan(float x,float y,float s,bool beam=true){
  float w=84*s,l=(M.make.nose-M.make.tail>4.8?226:204)*s;void Glow(float ax,float ay,float bw,float len,Color c,float k){for(int i=0;i<6;i++){float q=(6-i)/6f;ink.Tri(ax-8*s,ay,ax-bw*q,ay-len*q,ax+bw*q,ay-len*q,new Color(c.r,c.g,c.b,k*.22f));ink.Tri(ax-8*s,ay,ax+8*s,ay,ax+bw*q,ay-len*q,new Color(c.r,c.g,c.b,k*.10f));}}
  if(M.LowOn&&beam)for(int d=-1;d<=1;d+=2)Glow(x+d*56*s,y-l+22*s,M.HighOn?40*s:62*s,M.HighOn?190*s:120*s,C(0xdfeeff),.5f);
  ink.Round(x-w-3,y-l-3,2*w+6,2*l+6,66*s,Line);ink.Round(x-w,y-l,2*w,2*l,64*s,C(0x223038));ink.Round(x-w*.74f,y-l*.42f,w*1.48f,l*1.06f,40*s,C(0x0d1417));ink.Round(x-w*.62f,y-l*.20f,w*1.24f,l*.58f,26*s,C(0x223038));
  for(int d=-1;d<=1;d+=2){bool b=d<0?M.Left:M.Right;ink.Round(x+d*56*s-20*s,y-l+14*s,40*s,15*s,7*s,M.LowOn||M.DayOn?White:C(0x3a4b52));ink.Round(x+d*56*s-22*s,y+l-26*s,44*s,13*s,6*s,M.brake>0?Red:M.ParkOn?C(0xa33632):C(0x4a2826));if(b){ink.Round(x+d*w-9*s,y-l+34*s,18*s,26*s,7*s,Amber);ink.Round(x+d*w-9*s,y+l-62*s,18*s,26*s,7*s,Amber);}if(M.reverse>0)ink.Round(x+d*24*s-9*s,y+l-24*s,18*s,9*s,4*s,White);if(M.FogOn)ink.Disc(x+d*40*s,y-l+6*s,6*s,Amber);}
  if(M.cabin)ink.Round(x-w*.50f,y-l*.14f,w,l*.44f,22*s,C(0xffd9a0,.35f));ink.Text(M.make.name,x,y+l+34*s,20,Soft,0,false,330);
 }

 // ---- the rest
 void Setup(){
  float x=184,w=W-x-36,y=128;ink.Text("Яркость экрана",x,y,23,White);float v=Slide(5,x+w*.42f,y,w*.46f,(light-.25f)/.75f,Mint);if(grab==5&&hold)light=.25f+.75f*v;ink.Text(Mathf.RoundToInt(light*100)+" %",x+w,y,21,Soft,1);y+=74;
  ink.Text("Громкость музыки",x,y,23,White);v=Slide(6,x+w*.42f,y,w*.46f,R.volume,Mint);if(grab==6&&hold)R.SetVolume(v);ink.Text(Mathf.RoundToInt(R.volume*100)+" %",x+w,y,21,Soft,1);y+=74;
  ink.Text("Громкость игры",x,y,23,White);v=Slide(7,x+w*.42f,y,w*.46f,a.volume,Mint);if(grab==7&&hold)a.SetVolume(v);ink.Text(Mathf.RoundToInt(a.volume*100)+" %",x+w,y,21,Soft,1);y+=66;
  float b=(w-36)/4;ink.Text("Погода",x,y,20,Soft);for(int i=0;i<4;i++)if(Button(x+i*(b+12),y+24,b,62,Hour.Weather[i],a.weather==i,22))a.SetWeather(i);y+=118;ink.Text("Время суток",x,y,20,Soft);for(int i=0;i<4;i++)if(Button(x+i*(b+12),y+24,b,62,Hour.All[i].name,a.hour==i,22))a.SetHour(i);y+=116;
  if(y+58<H-80&&Button(x,y,w/2-6,58,"Погасить экран",false,22))off=true;
 }
 // ---- round display between the instruments, number of the gear
 public RenderTexture bar;
 /// <summary>Display on the handlebar of the scooter: only the left half of the picture is seen.</summary>
 void Handlebar(){
  if(!bar){bar=new RenderTexture(320,512,0,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB){name="handlebar",hideFlags=HideFlags.HideAndDontSave,filterMode=FilterMode.Trilinear,wrapMode=TextureWrapMode.Clamp,antiAliasing=4,useMipMap=true,autoGenerateMips=false};bar.Create();}
  ink.Begin(bar,true);ink.Rect(0,0,320,512,Color.black);const float x=80;var q=M.mode==0?Mint:M.mode==1?White:Red;
  if(M.On){
   ink.Tri(18,76,42,58,42,94,M.Left?Mint:C(0x1c2a28));ink.Tri(142,76,118,58,118,94,M.Right?Mint:C(0x1c2a28));if(M.LowOn){ink.Ring(x+4,76,0,15,0,180,Mint);for(int i=0;i<3;i++)ink.Line(x-3,66+i*10,x-20,70+i*10,3.5f,Mint);}
   ink.Text(Mathf.RoundToInt(Mathf.Abs((float)G.c.v)*3.6f).ToString(),x,170,118,White,0,true);ink.Text("км/ч",x,240,24,Soft,0);ink.Round(18,268,124,44,14,C(0x14201f));ink.Text(Machine.Modes[M.mode],x,290,27,q,0,true);
   float f=(float)M.fuel;for(int i=0;i<5;i++)ink.Round(27+i*22,340,17,30,4,f>i*.2f+.02f?f<.2f?Red:Mint:C(0x1c2a28));ink.Text(Mathf.RoundToInt(f*100)+" %",x,394,24,White,0,true);ink.Text(M.Range.ToString("0")+" км",x,428,22,Soft,0);
  }
  ink.End();bar.GenerateMips();Shader.SetGlobalTexture("tCluster",bar);
 }
 RenderTexture c;void Cluster(){
  if(!c){c=new RenderTexture(512,256,0,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB){name="instruments",hideFlags=HideFlags.HideAndDontSave,filterMode=FilterMode.Trilinear,wrapMode=TextureWrapMode.Clamp,antiAliasing=4,useMipMap=true,autoGenerateMips=false};c.Create();}
  ink.Begin(c,true);ink.Rect(0,0,512,256,Color.black);if(G.driving){const float x=128;ink.Text(a.ClockText,x,40,24,White,0,true);ink.Text(Degrees()+"°",x,66,17,Soft,0);ink.Rect(44,82,168,2,M.sport?Red:Mint);
   void Row0(float y,string n,string v,Color q){ink.Text(n,30,y,17,Soft);ink.Text(v,226,y,19,q,1,true);}Row0(104,"Масло",M.oil.ToString("0")+"° "+M.Oil.ToString("0.0"),White);Row0(132,"Вода",M.water.ToString("0")+"°",M.water>105?Red:White);Row0(160,"Запас",M.Range.ToString("0")+" км",M.fuel<8?Amber:White);ink.Rect(44,178,168,2,Line);ink.Text(M.trip.ToString("0.0")+" км",x,200,20,White,0,true);ink.Text(M.sport?"SPORT":M.auto?"AUTO":"MANUAL",x,226,15,M.sport?Red:Mint,0,true);}
  string g=!M.On?"P":M.gear<0?"R":M.gear==0?"P":M.gear.ToString();ink.Text(g,288,43,66,White,0,true);ink.End();c.GenerateMips();Shader.SetGlobalTexture("tCluster",c);
 }
 public void Dispose(){if(bar){bar.Release();UnityEngine.Object.Destroy(bar);}if(c){c.Release();UnityEngine.Object.Destroy(c);}if(t){t.Release();UnityEngine.Object.Destroy(t);}}
}
