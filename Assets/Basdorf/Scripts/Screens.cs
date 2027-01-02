using System;
using UnityEngine;

/// <summary>What only one of the cars has on its screen. Mercedes: a unit of the year 2000 with hard keys around an amber display, radio and map, nothing else. Porsche: climate, cameras, assistants.</summary>
public sealed partial class Media {
 // ---- Mercedes
 const int OldW=430,OldH=276;static readonly Color Lit=C(0xffc569),Glim=C(0xab7d3c),Coal=C(0x130b04);
 static string Num(double v,string f="0.0")=>v.ToString(f,System.Globalization.CultureInfo.InvariantCulture).Replace('.',',');
 static string Wave(Radio.Station q)=>Num(q.id=="ZoomerClub"?101.4:q.id=="BASDORF"?96.7:88.1+Mathf.Abs(q.id.GetHashCode()%195)*.1);
 bool Hard(float x,float y,float w,float h,string t,bool on=false,int size=25,int sign=0){
  bool o=In(x,y,w,h)&&hold;float d=o?2:0;ink.Round(x-2,y-2,w+4,h+6,11,C(0x040405));ink.Round(x,y+d,w,h,9,o?C(0x1b1e20):C(0x2a2e31));ink.Round(x+3,y+3+d,w-6,h*.45f,7,C(0xffffff,.04f));var c=on?Lit:M.ParkOn?C(0xe3aa5c):C(0xc4cccf);
  if(sign==0)ink.Text(t,x+w/2,y+h/2+d,size,c,0,true,w-12);else for(int i=0;i<2;i++){float m=x+w/2+(i*22-11)*sign;ink.Tri(m-9*sign,y+h/2-14+d,m-9*sign,y+h/2+14+d,m+11*sign,y+h/2+d,c);}if(on)ink.Round(x+w/2-13,y+h-9+d,26,3,1.5f,Lit);return Tap(x-4,y-4,w+8,h+8);
 }
 void Old(RenderTexture m){
  if(page>1)page=0;ink.Fade(0,0,W,H,C(0x25282a),C(0x0f1112));float x=196,y=34,w=888,h=H-150;float k=(h-3*14)/4;
  if(Hard(24,y,148,k,"РАДИО",page==0))page=0;if(Hard(24,y+k+14,148,k,"КАРТА",page==1)){page=1;a.maps.boardFree=false;}
  if(Hard(24,y+2*(k+14),148,k,page==0?"ГРОМЧЕ":"+",false,page==0?22:44)){if(page==0)R.SetVolume(R.volume+.1f);else a.maps.boardRange=Mathf.Max(50,a.maps.boardRange/1.5f);}
  if(Hard(24,y+3*(k+14),148,k,page==0?"ТИШЕ":"–",false,page==0?22:44)){if(page==0)R.SetVolume(R.volume-.1f);else a.maps.boardRange=Mathf.Min(1400,a.maps.boardRange*1.5f);}
  if(Hard(1108,y,148,k,"",false,25,1))R.Turn(1);if(Hard(1108,y+k+14,148,k,"",false,25,-1))R.Turn(-1);if(Hard(1108,y+2*(k+14),148,k,R.on?"ВЫКЛ":"ВКЛ"))R.Toggle();if(Hard(1108,y+3*(k+14),148,k,"СБРОС",false,22))a.route.Clear();
  for(int i=0;i<6;i++){float b=(w-60)/6;if(Hard(x+i*(b+12),H-88,b,64,(i+1).ToString(),R.on&&R.at==i)&&i<R.stations.Count)R.Tune(i);}
  ink.Round(x-9,y-9,w+18,h+18,11,C(0x020202));ink.Rect(x,y,w,h,Coal);if(page==0)OldRadio(x,y,w,h);else OldMap(m,x,y,w,h);for(float u=y;u<y+h;u+=4)ink.Rect(x,u,w,1.5f,C(0x000000,.28f));ink.Fade(x,y,w,h*.45f,C(0xffffff,.05f),C(0xffffff,0));
 }
 void OldRadio(float x,float y,float w,float h){
  ink.Text("FM",x+28,y+38,34,Lit,-1,true);float u=x+110;foreach(var s in new[]{"ST","RDS","TP"}){float b=ink.Width(s,20,true)+20;ink.Round(u,y+22,b,32,4,R.on?Glim:C(0x3a250c));ink.Text(s,u+b/2,y+38,20,R.on?Coal:Glim,0,true);u+=b+10;}ink.Text(a.ClockText,x+w-28,y+38,36,Lit,1,true);ink.Text(Degrees()+"°C",x+w-150,y+38,26,Glim,1,true);ink.Rect(x+24,y+68,w-48,2,Glim);var q=R.Q;
  if(!R.on||q==null){ink.Text("РАДИО ВЫКЛ",x+w/2,y+h/2,66,Glim,0,true);return;}
  string f=Wave(q);float fw=ink.Width(f,148,true);ink.Text(f,x+w/2-46,y+164,148,Lit,0,true);ink.Text("МГц",x+w/2-34+fw/2,y+198,38,Lit,-1,true);ink.Text(q.name.ToUpperInvariant(),x+w/2,y+272,50,Lit,0,true,w-90);
  string t=(q.Now!=null?q.Now.title:"")+"   ···   "+q.tag+"   ···   ";int n=(int)(clock*3.5f)%t.Length;ink.Text((t+t+t).Substring(n,Mathf.Min(38,t.Length*2)),x+40,y+328,29,Glim,-1,true,w-80);
  for(int r=0;r<2;r++){float v=0;for(int i=0;i<8;i++)v+=R.bars[r*9+i]/8;int on=Mathf.RoundToInt(Mathf.Clamp01(v*1.15f)*30);for(int i=0;i<30;i++)ink.Rect(x+40+i*(w-80)/30,y+h-206+r*24,(w-80)/30-5,16,i<on?i>24?C(0xff5a2a):Lit:C(0x2c1b08));}
  float c=(w-48)/6;for(int i=0;i<6;i++){bool on=R.at==i;float z=x+24+i*c;if(i>=R.stations.Count){ink.Text((i+1)+"  – –",z+c/2,y+h-52,24,C(0x4a3010),0,true);continue;}if(on)ink.Round(z+4,y+h-86,c-8,68,5,Lit);ink.Text((i+1)+"  "+Wave(R.stations[i]),z+c/2,y+h-52,27,on?Coal:Lit,0,true);}
  ink.Rect(x+24,y+h-100,w-48,2,Glim);ink.Text("ГРОМК "+Mathf.RoundToInt(R.volume*40),x+w-40,y+96,22,Glim,1,true);
 }
 void OldMap(RenderTexture m,float x,float y,float w,float h){
  if(m)ink.Image(m,x,y,w,h,0,0,1,1,C(0xffb45c));ink.Rect(x,y,w,h,C(0x2a1500,.16f));ink.Rect(x,y,w,58,C(0x130b04,.88f));bool goal=a.route.goal!=null;ink.Text(goal?"ЦЕЛЬ  "+Route.Far(a.route.remaining):"КАРТА",x+26,y+30,32,Lit,-1,true);ink.Text(a.ClockText,x+w-26,y+30,34,Lit,1,true);
  ink.Rect(x,y+h-50,w,50,C(0x130b04,.88f));ink.Text(goal?a.route.status:"Нажми на карту, чтобы поставить цель",x+26,y+h-25,24,Glim,-1,true,w-260);ink.Text("FM "+(R.on&&R.Q!=null?Wave(R.Q):"– –"),x+w-26,y+h-25,26,Lit,1,true);
  if(tap&&!used&&In(x,y+58,w,h-108)){used=true;if(a.maps.OnBoard(new Vector2((p.x-x)*OldW/w,(p.y-y)*OldH/h),OldW,OldH,.8f,out var g))a.SetGoal("Метка на карте",g.x,g.y);}
 }

 // ---- Porsche: climate
 bool Knob(float x,float y,string t){bool o=In(x,y,58,58);ink.Disc(x+29,y+29,29,o&&hold?Over:Plate);ink.Round(x+17,y+26.5f,24,5,2.5f,White);if(t=="+")ink.Round(x+26.5f,y+17,5,24,2.5f,White);return Tap(x-6,y-6,70,70);}
 int Steps(float x,float y,float w,float h,string n,int v,Color c){ink.Round(x,y,w,h,18,v>0?C(0x1a2a2c):Plate);ink.Text(n,x+20,y+h/2-12,20,v>0?White:Soft,-1,v>0,w-40);for(int i=0;i<3;i++)ink.Round(x+20+i*((w-40)/3),y+h-22,(w-40)/3-6,6,3,i<v?c:C(0x2b3a40));return Tap(x,y,w,h)?(v+1)%4:v;}
 bool Cell(float x,float y,float w,float h,string n,bool on,Color c){ink.Round(x,y,w,h,18,on?C(0x1a2a2c):Plate);ink.Text(n,x+w/2,y+h/2-3,20,on?c:Soft,0,on,w-16);if(on)ink.Round(x+w/2-14,y+h-11,28,4,2,c);return Tap(x,y,w,h);}
 void Climate(){
  float x=168,y=88,g=14,w=(W-x-18-2*g)/3,h=H-y-90;
  for(int d=0;d<2;d++){
   float u=x+d*2*(w+g);ink.Round(u,y,w,h,24,Panel);ink.Text(d==0?"Водитель":"Пассажир",u+w/2,y+30,20,Soft,0);float t=d==0?M.tempL:M.tempR;if(Knob(u+18,y+64,"-"))t-=.5f;if(Knob(u+w-76,y+64,"+"))t+=.5f;t=Mathf.Clamp(t,16,28);ink.Text(Num(t)+"°",u+w/2,y+94,52,White,0,true);if(d==0){M.tempL=t;if(M.sync)M.tempR=t;}else{if(t!=M.tempR)M.sync=false;M.tempR=t;}
   ink.Round(u+24,y+142,w-48,6,3,Plate);float q=(t-16)/12;ink.Round(u+24,y+142,Mathf.Max(6,(w-48)*q),6,3,Color.Lerp(Blue,Red,q));float s=(h-172-g)/2;int a0=Steps(u+18,y+164,w-36,s,"Подогрев сиденья",d==0?M.seatL:M.seatR,Red),b0=Steps(u+18,y+164+s+g,w-36,s,"Обдув сиденья",d==0?M.coolL:M.coolR,Blue);
   if(d==0){if(a0!=M.seatL&&a0>0)b0=0;if(b0!=M.coolL&&b0>0)a0=0;M.seatL=a0;M.coolL=b0;}else{if(a0!=M.seatR&&a0>0)b0=0;if(b0!=M.coolR&&b0>0)a0=0;M.seatR=a0;M.coolR=b0;}
  }
  float m=x+w+g,cx=m+w/2;ink.Round(m,y,w,h,24,Panel);ink.Text("Вентилятор",cx,y+30,20,Soft,0);if(Knob(m+18,y+64,"-"))M.fan=Mathf.Max(0,M.fan-1);if(Knob(m+w-76,y+64,"+"))M.fan=Mathf.Min(7,M.fan+1);ink.Text(M.fan==0?"Выкл":M.fan.ToString(),cx,y+94,M.fan==0?34:52,White,0,true);for(int i=0;i<7;i++)ink.Round(m+24+i*((w-48)/7),y+142,(w-48)/7-5,6,3,i<M.fan?Mint:Plate);
  float e=(w-36-g)/2,r=(h-172-3*g)/4;int z=0;void Put(string n,ref bool v,Color c){if(Cell(m+18+z%2*(e+g),y+164+z/2*(r+g),e,r,n,v,c))v=!v;z++;}
  Put("A/C",ref M.air,Blue);Put("SYNC",ref M.sync,Mint);Put("Рецирк.",ref M.inner,Mint);Put("Лобовое",ref M.glassF,Amber);Put("Заднее",ref M.glassR,Amber);if(Cell(m+18+e+g,y+164+2*(r+g),e,r,"Максимум",M.fan==7,Blue))M.fan=M.fan==7?2:7;M.hands=Steps(m+18,y+164+3*(r+g),w-36,r,"Подогрев руля",M.hands,Red);
 }

 // ---- Porsche: cameras around the car
 /// <summary>The pictures of the cameras are needed right now.</summary>
 public bool Camera=>page==6&&!off&&G.driving&&!M.make.simple&&!M.make.two&&!a.flying&&(G.view==3||a.touch||always);public bool always;
 int before=-1;float beepAt,gapAt=-9,least=9;readonly float[] gap=new float[14];bool warn=true,auto=true;
 /// <summary>The sensors: 0-4 in front, 5-9 behind, 10-11 left, 12-13 right. Place and direction in the car.</summary>
 void Sensor(int i,out Vector2 at,out Vector2 to){var k=M.make;if(i<10){int j=i%5-2;float a0=j*19*Mathf.Deg2Rad,s=i<5?1:-1;at=new Vector2(j*.38f,(float)(i<5?k.nose:k.tail)-Mathf.Abs(j)*.07f*s);to=new Vector2(Mathf.Sin(a0),Mathf.Cos(a0)*s);}else{float s=i<12?-1:1;at=new Vector2(s*(float)k.Wide/2,i%2==0?.9f:-.9f);to=new Vector2(s,0);}}
 void Watch(){
  if(M.make.two)return;if(M.reverse>0){if(page!=6&&before<0&&auto){before=page;page=6;a.camSide=0;}}else if(before>=0&&G.c.v>2.5){page=before;before=-1;}bool slow=M.reverse>0||page==6&&Math.Abs(G.c.v)<4;if(!slow&&page!=6){least=9;return;}
  if(clock-gapAt>.07f||clock<gapAt){gapAt=clock;least=9;float s=Mathf.Sin((float)G.c.yaw),c=Mathf.Cos((float)G.c.yaw);for(int i=0;i<gap.Length;i++){Sensor(i,out var o,out var t);gap[i]=9;for(float d=.15f;d<1.9f;d+=.1f){var q=o+t*d;double X=G.c.x+c*q.x+s*q.y,Z=G.c.z-s*q.x+c*q.y;if(G.S.Hit(X,Z,.12,G.c.y+.28,G.c.y+1.25)){gap[i]=d;break;}}least=Mathf.Min(least,i<10?gap[i]:gap[i]+.25f);}}
  if(warn&&slow&&(M.reverse>0||Math.Abs(G.c.v)>.08)&&least<1.6f){float every=least<.4f?.10f:Mathf.Lerp(.16f,.75f,(least-.4f)/1.2f);if(clock-beepAt>every||clock<beepAt){beepAt=clock;R.Beep();}}
 }
 Color Near(float d)=>d<.55f?Red:d<1.05f?Amber:Mint;
 void Around(){
  float x=166,y=80,h=H-y-14,w=h*.75f;var T=a.camT;ink.Rect(x,y,w,h,C(0x030506));if(T!=null)ink.Image(T[0],x,y,w,h,0,0,1,1,Color.white);float px=h/(2*5.3f*Mathf.Tan(37*Mathf.Deg2Rad));Vector2 S(Vector2 v)=>new Vector2(x+w/2+v.x*px,y+h/2-v.y*px);
  for(int i=0;i<gap.Length;i++){if(gap[i]>1.8f)continue;Sensor(i,out var o,out var t);var q=o+t*(gap[i]+.06f);var n=new Vector2(-t.y,t.x)*(i<10?.17f+gap[i]*.15f:.5f);var s0=S(q-n);var s1=S(q+n);ink.Line(s0.x,s0.y,s1.x,s1.y,9,Near(gap[i]));}
  float x1=x+w+14,w1=W-x1-16,h1=w1*.625f;ink.Rect(x1,y,w1,h1,C(0x030506));bool flip=a.camSide==0;if(T!=null)ink.Image(T[1],x1,y,w1,h1,flip?1:0,0,flip?-1:1,1,Color.white);if(a.camSide<2)Guide(x1,y,w1,h1,flip);
  float b=(w1-36)/4,y2=y+h1+12,bh=Mathf.Min(54,(H-y2-26)/2);string[] N={"Сзади","Спереди","Слева","Справа"};for(int i=0;i<4;i++)if(Button(x1+i*(b+12),y2,b,bh,N[i],a.camSide==i,21)){a.camSide=i;before=-1;}
  float y3=y2+bh+10;ink.Round(x1,y3,w1,bh,16,Panel);ink.Text(least<1.9f?"До препятствия "+Num(least)+" м":"Вокруг свободно",x1+20,y3+bh/2,22,least<1.9f?Near(least):Soft,-1,true,w1-40);ink.Text(Num(Math.Abs(G.c.v)*3.6,"0")+" км/ч",x1+w1-20,y3+bh/2,22,White,1,true);
 }
 /// <summary>Lines on the road: where the car will go with the steering wheel as it is.</summary>
 void Guide(float x,float y,float w,float h,bool back){
  G.Lens(back?1:2,out var o,out var d,out double fov);double ty=Math.Tan(fov/2),asp=w/h;double rx=d.z,rz=-d.x,rl=Math.Sqrt(rx*rx+rz*rz);rx/=rl;rz/=rl;V3 X=new V3(rx,0,rz),Y=new V3(d.y*rz,d.z*rx-d.x*rz,-d.y*rx);
  bool P0(double a0,double b0,out Vector2 q){var v=new V3(a0,0,b0)-o;double zc=v.Dot(d);q=default;if(zc<.12)return false;double u=v.Dot(X)/(zc*ty*asp),t=v.Dot(Y)/(zc*ty);q=new Vector2(x+(float)((back?-u:u)*.5+.5)*w,y+(float)(.5-.5*t)*h);return q.x>x&&q.x<x+w&&q.y>y&&q.y<y+h;}
  var k=M.make;double bend=Math.Tan(G.c.st)/k.L,half=k.Wide/2+.06,from=back?k.Rear-k.tail:k.nose-k.Rear;void At(double u,int side,out double a0,out double b0){double f=bend*u,cx=Math.Abs(bend)<1e-4?0:(1-Math.Cos(f))/bend,cz=Math.Abs(bend)<1e-4?u:Math.Sin(f)/bend;double s=back?-1:1;a0=cx+Math.Cos(f)*half*side;b0=k.Rear+s*cz-s*Math.Sin(f)*half*side;}
  Color Tone(double u)=>u<.7?Red:u<1.7?Amber:Mint;for(int side=-1;side<=1;side+=2){bool had=false;Vector2 last0=default;for(double u=.25;u<4.6;u+=.12){At(from+u,side,out double a0,out double b0);if(P0(a0,b0,out var q)){if(had)ink.Line(last0.x,last0.y,q.x,q.y,5,Tone(u));last0=q;had=true;}else had=false;}}
  foreach(double u in new[]{.7,1.7,3.2}){At(from+u,-1,out double a0,out double b0);At(from+u,1,out double a1,out double b1);if(P0(a0,b0,out var q0)&&P0(a1,b1,out var q1)){var e=(q1-q0)*.16f;ink.Line(q0.x,q0.y,q0.x+e.x,q0.y+e.y,5,Tone(u-.1));ink.Line(q1.x,q1.y,q1.x-e.x,q1.y-e.y,5,Tone(u-.1));}}
 }

 // ---- Porsche: assistants
 void Help(){
  float x=168,y=88,g=14,w=(W-x-18-g)*.60f,h=H-y-90,r=(h-3*g)/4;double v=Math.Abs(G.c.v)*3.6;
  ink.Round(x,y,w,r,22,M.cruise>0?C(0x1a2a2c):Panel);ink.Text("Круиз-контроль",x+22,y+r/2-15,19,Soft);ink.Text(M.cruise>0?Num(M.cruise*3.6,"0")+" км/ч":"Выключен",x+22,y+r/2+15,26,M.cruise>0?Mint:White,-1,true);float b=(w-240)/3-10;if(Button(x+230,y+r/2-29,b,58,"– 5",false,24)&&M.cruise>0)M.cruise=Math.Max(4,M.cruise-5/3.6);if(Button(x+230+b+10,y+r/2-29,b,58,M.cruise>0?"Выкл":"Задать",M.cruise<=0&&v>15,22)){if(M.cruise>0)M.cruise=0;else if(v>15){M.cruise=G.c.v;Tell("Держу "+Num(v,"0")+" км/ч, тормоз выключает");}else Tell("Сначала разгонись: нужно больше 15 км/ч");}if(Button(x+230+2*(b+10),y+r/2-29,b,58,"+ 5",false,24)&&M.cruise>0)M.cruise+=5/3.6;
  y+=r+g;ink.Round(x,y,w,r,22,M.limit>0?C(0x1a2a2c):Panel);ink.Text("Ограничитель",x+22,y+r/2-15,19,Soft);ink.Text(M.limit>0?Num(M.limit*3.6,"0")+" км/ч":"Выключен",x+22,y+r/2+15,26,M.limit>0?Mint:White,-1,true);int[] L={30,50,70,100};float c=(w-240)/4-10;for(int i=0;i<4;i++){bool on=Math.Abs(M.limit*3.6-L[i])<1;if(Button(x+230+i*(c+10),y+r/2-29,c,58,L[i].ToString(),on,23))M.limit=on?0:L[i]/3.6;}
  y+=r+g;float e=(w-g)/2;if(Cell(x,y,e,r,"Парктроник со звуком",warn,Mint))warn=!warn;if(Cell(x+e+g,y,e,r,"Камера на заднем ходу",auto,Mint))auto=!auto;y+=r+g;if(Cell(x,y,e,r,"Камеры 360°",false,Mint)){page=6;before=-1;}if(Cell(x+e+g,y,e,r,"Свет: авто",M.lamps==Machine.Lamps.Auto,Mint))M.lamps=M.lamps==Machine.Lamps.Auto?Machine.Lamps.Off:Machine.Lamps.Auto;
  // tyres
  float tx=x+w+g,tw=W-tx-18,ty=88;ink.Round(tx,ty,tw,h,22,Panel);ink.Text("Давление в шинах, бар",tx+tw/2,ty+30,20,Soft,0);Plan(tx+tw/2,ty+h/2+10,Mathf.Min(.86f,(h-130)/470f),false);double warm=Math.Min(.22,M.trip*.03+v*.0008);double[] q={2.34,2.33,3.06,3.08};for(int i=0;i<4;i++)ink.Text(Num(q[i]+warm,"0.00"),i%2==0?tx+18:tx+tw-18,ty+h/2+(i<2?-96:110),27,White,i%2==0?-1:1,true);
 }
}
