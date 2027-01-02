using System;
using System.Collections.Generic;
using UnityEngine;

/// <summary>
/// On-board unit of the old car as in the eighties: a small green tube that draws only lines, hard keys, a radio with a lit scale and a needle, two knobs that turn. The box itself is a model (tools/unity/car/vintage.py),
/// here is what shines in it: the tube in the upper left corner of the picture, below it the scale. Places on the front plate are in millimetres from its middle, up is positive, as in the script.
/// </summary>
public sealed partial class Media {
 const float TW=1040,TH=720,SY=780,SW=1280,SH=164;
 /// <summary>Keys: map, trip, goal, closer, further, clear, then six for the stations. x, y, width, height.</summary>
 public static readonly (float x,float y,float w,float h)[] Keys80={(-121,69,42,34),(-121,27,42,34),(-121,-15,42,34),(121,69,42,34),(121,27,42,34),(121,-15,42,34),(-80,-82,28,16),(-48,-82,28,16),(-16,-82,28,16),(16,-82,28,16),(48,-82,28,16),(80,-82,28,16)};
 /// <summary>How far a key is pushed in, 0 to 1, and how far the knobs are turned (volume, tuning) in radians.</summary>
 public readonly float[] push=new float[12];public float knobL,knobR;readonly float[] want=new float[12];
 float needle=88,zoom80=230,lastX,tube80=-1;int goal80=-1;bool turning;static readonly Color Ph=C(0x86ffb0),PhD=C(0x2f8a55),PhL=C(0xd9ffe6);
 static string Num(double v,string f="0.0")=>v.ToString(f,System.Globalization.CultureInfo.InvariantCulture).Replace('.',',');
 static float Mhz(Radio.Station q)=>q.id=="ZoomerClub"?101.4f:q.id=="BASDORF"?96.7f:88.5f+Mathf.Abs(q.id.GetHashCode()%190)*.1f;

 // ---- letters made of strokes: a picture tube that only knows lines. 4 wide, 6 high, points as pairs of digits, | lifts the beam
 static readonly Dictionary<char,string> Strokes=Font80();
 static Dictionary<char,string> Font80(){
  var d=new Dictionary<char,string>();void S(string t){foreach(var l in t.Split('\n')){var q=l.Trim();if(q.Length<2)continue;d[q[0]]=q.Substring(1).Trim();}}
  S(@"0 00 40 46 06 00
1 11 20 26|16 36
2 00 40 43 03 06 46
3 00 40 46 06|13 43
4 00 03 43|40 46
5 40 00 03 43 46 06
6 40 00 06 46 43 03
7 00 40 42 16
8 00 40 46 06 00|03 43
9 43 03 00 40 46 06
А 06 02 20 42 46|04 44
Б 40 00 06 46 43 03
В 00 06 36 45 44 33 03|33 42 41 30 00
Г 06 00 40
Д 06 05 45 46|15 11 20 30 35
Е 40 00 06 46|03 33
Ж 20 26|00 23 40|06 23 46
З 01 10 30 41 42 33 13|33 44 45 36 16 05
И 00 06 40 46
Й 01 06 41 46|10 30
К 00 06|40 03 46
Л 06 15 10 40 46
М 06 00 23 40 46
Н 00 06|40 46|03 43
О 00 40 46 06 00
П 06 00 40 46
Р 06 00 40 43 03
С 40 00 06 46
Т 00 40|20 26
У 00 03 43|40 46 06
Ф 01 41 44 04 01|20 26
Х 00 46|40 06
Ц 00 05 45 46|40 45
Ч 00 03 43|40 46
Ш 00 06 46 40|20 26
Щ 00 05 45 46|20 25|40 45
Ъ 00 10 16 46 43 13
Ы 00 06 26 23 03|40 46
Ь 00 06 46 43 03
Э 00 40 46 06|13 43
Ю 00 06|03 13|10 40 46 16 10
Я 46 40 00 03 43|13 06
D 00 06 36 45 41 30 00
F 06 00 40|03 33
G 40 00 06 46 43 23
I 20 26|10 30|16 36
J 40 46 06 04
L 00 06 46
N 06 00 46 40
Q 00 40 46 06 00|24 46
R 06 00 40 43 03|13 46
S 40 00 03 43 46 06
U 00 06 46 40
V 00 26 40
W 00 06 23 46 40
Y 00 23 40|23 26
Z 00 40 06 46
. 25 26
, 25 16
: 21 22|24 25
- 13 33
+ 13 33|22 24
/ 06 40
% 06 40|00 10 11 01 00|35 45 46 36 35
° 10 30 32 12 10
> 00 43 06
< 40 03 46
( 30 11 15 36
) 10 31 35 16
# 11 15|31 35|02 42|04 44
= 02 42|04 44
· 23 24
* 00 46|40 06|20 26");
  foreach(var (a,b) in new[]{('A','А'),('B','В'),('C','С'),('E','Е'),('H','Н'),('K','К'),('M','М'),('O','О'),('P','Р'),('T','Т'),('X','Х'),('Ё','Е'),('–','-')})d[a]=d[b];return d;
 }
 static string Plain(string s)=>s.ToUpperInvariant().Replace("ẞ","SS").Replace("ß","SS").Replace("Ä","AE").Replace("Ö","OE").Replace("Ü","UE");
 static float Long(string s,float size)=>s.Length==0?0:(s.Length*6-2)*size/6;
 /// <summary>A line on the tube: a soft glow and a bright core, cut off at the edge of the picture.</summary>
 void Beam(float ax,float ay,float bx,float by,float w,Color c){
  float t0=0,t1=1,dx=bx-ax,dy=by-ay;bool Cut(float p0,float q0){if(p0==0)return q0>=0;float r=q0/p0;if(p0<0){if(r>t1)return false;if(r>t0)t0=r;}else{if(r<t0)return false;if(r<t1)t1=r;}return true;}
  if(!Cut(-dx,ax-6)||!Cut(dx,TW-6-ax)||!Cut(-dy,ay-6)||!Cut(dy,TH-6-ay))return;float x0=ax+dx*t0,y0=ay+dy*t0,x1=ax+dx*t1,y1=ay+dy*t1;ink.Line(x0,y0,x1,y1,w*3.4f,new Color(c.r,c.g,c.b,c.a*.15f));ink.Line(x0,y0,x1,y1,w,c);
 }
 void Say80(string s,float x,float y,float size,Color c,int align=-1,float w=3.4f,float turn=0){
  s=Plain(s);float k=size/6,l=Long(s,size),o=align<0?0:align==0?-l/2:-l,C0=Mathf.Cos(turn),S0=Mathf.Sin(turn);Vector2 P(float a,float b)=>new Vector2(x+a*C0-b*S0,y+a*S0+b*C0);
  foreach(char ch in s){if(Strokes.TryGetValue(ch,out var g))foreach(var line in g.Split('|')){Vector2 was=default;bool has=false;foreach(var q in line.Split(' ')){if(q.Length<2)continue;var v=P(o+(q[0]-'0')*k,(q[1]-'0'-3)*k);if(has)Beam(was.x,was.y,v.x,v.y,w,c);was=v;has=true;}}o+=6*k;}
 }

 // ---- the whole unit
 void Vintage(){
  float up=(float)M.wake,X=(p.x/W-.5f)*300,Y=(.5f-p.y/H)*200;bool on=up>0;ink.Rect(0,SY-20,W,H-SY+20,Color.black);ink.Rect(TW,0,W-TW,SY,Color.black);if(p.x<0)X=Y=-999;
  // keys
  for(int i=0;i<12;i++){var q=Keys80[i];bool over=Mathf.Abs(X-q.x)<q.w/2+2&&Mathf.Abs(Y-q.y)<q.h/2+2;want[i]=over&&hold?1:i>=6&&on&&R.on&&R.at==i-6?.62f:0;if(tap&&!used&&over){used=true;R.Tick();Key80(i,on);}}
  for(int s=-1;s<=1;s+=2){float dx=X-s*121,dy=Y+66,r=Mathf.Sqrt(dx*dx+dy*dy);if(tap&&!used&&r<23){used=true;if(s<0){if(r<7){if(on)R.Toggle();}else{turning=true;lastX=p.x;R.SetVolume(R.volume+(dx>0?.06f:-.06f));}}else if(on)R.Turn(dx>0?1:-1);R.Tick();}}
  if(turning){if(!hold||p.x<0)turning=false;else{float d=p.x-lastX;if(Mathf.Abs(d)>3){lastX=p.x;R.SetVolume(R.volume+d*.0035f);}}}
  Scale80(on);Tube(up,X,Y);
 }
 /// <summary>Keys and knobs follow with a little weight. Once per picture.</summary>
 void Move80(float dt){for(int i=0;i<12;i++)push[i]=Mathf.MoveTowards(push[i],want[i],dt*(want[i]>push[i]?14:9));knobL=Mathf.Lerp(knobL,Mathf.Lerp(-2.3f,2.3f,R.volume),1-Mathf.Exp(-dt*14));float f=R.Q!=null?Mhz(R.Q):98;if(M.wake>0)needle=Mathf.MoveTowards(needle,f,dt*(4+Mathf.Abs(f-needle)*5));knobR=(needle-98)*.42f;}
 void Key80(int i,bool on){
  if(!on)return;if(i>=6){if(i-6<R.stations.Count)R.Tune(i-6);return;}
  if(i==0)page=0;else if(i==1)page=page==1?2:1;else if(i==2){page=0;goal80=(goal80+1)%Goals.Length;var q=Goals[goal80];a.SetGoal(q.n,q.x,q.z);}else if(i==3)zoom80=Mathf.Max(70,zoom80/1.5f);else if(i==4)zoom80=Mathf.Min(1150,zoom80*1.5f);else if(page==0)a.route.Clear();else M.Reset();
 }

 // ---- radio: printed glass with a lamp behind it
 void Scale80(bool on){
  bool play=on&&R.on;float k=on?play?1:.34f:0;if(k<=0)return;ink.Fade(0,SY,SW,SH,C(0x3a2609,k),C(0x1b1003,k));ink.Fade(0,SY,SW,SH*.5f,C(0xffcf7a,.10f*k),C(0xffcf7a,.20f*k));ink.Fade(0,SY+SH*.5f,SW,SH*.5f,C(0xffcf7a,.20f*k),C(0xffcf7a,.04f*k));
  var c=C(0xffe6b4,k);var d=C(0xc79a55,k);float A(float f)=>Mathf.Lerp(130,1120,(f-87)/22);for(int i=87;i<=109;i++){bool big=i%4==0;ink.Rect(A(i)-1.5f,SY+74,3,big?24:14,big?c:d);if(big)ink.Text(i.ToString(),A(i),SY+44,40,c,0,true);}ink.Rect(A(87),SY+96,A(109)-A(87),2.5f,d);
  ink.Text("УКВ",24,SY+44,32,c,-1,true);ink.Text("МГц",1146,SY+44,26,d,-1,true);ink.Text("СВ",24,SY+130,28,d,-1,true);ink.Text("кГц",1146,SY+130,24,d,-1,true);foreach(var (v,x) in new[]{("530",150),("600",268),("700",398),("850",542),("1000",676),("1200",812),("1400",942),("1600",1076)})ink.Text(v,x,SY+130,26,d,0,true);
  bool there=play&&R.Q!=null&&Mathf.Abs(needle-Mhz(R.Q))<.06f;ink.Disc(1240,SY+44,11,there?C(0xff4a2a):C(0x3a120a,k));if(there)ink.Disc(1240,SY+44,20,C(0xff4a2a,.22f));float n=A(needle);ink.Rect(n-9,SY+4,18,SH-8,C(0xff3a1e,.16f*k));ink.Rect(n-3,SY+4,6,SH-8,C(0xff4226,k));
 }

 // ---- tube
 void Tube(float up,float X,float Y){
  float off80=(float)M.asleep;
  if(up<=0){ink.Rect(0,0,TW,TH,C(0x000000,tube80>0?.6f:1));if(tube80>0&&off80<.5f){float q=off80/.16f;if(q<1)ink.Rect(40,TH/2-TH*.5f*(1-q)*(1-q)-2,TW-80,TH*(1-q)*(1-q)+4,C(0x9dffc0,.35f+.5f*q));else{float w=Mathf.Lerp(TW*.45f,3,Mathf.Clamp01((off80-.16f)/.10f));ink.Rect(TW/2-w,TH/2-2.5f,2*w,5,C(0xd9ffe6,Mathf.Clamp01((.5f-off80)*4)));}}else tube80=0;return;}
  tube80=1;ink.Rect(0,0,TW,TH,C(0x000000,.42f));if(up<.45f)return;if(up<.95f){float q=(up-.45f)/.5f,h=TH*q*q*q;ink.Rect(40*(1-q),TH/2-h/2-2,TW-80*(1-q),h+4,C(0x86ffb0,.75f*(1-q)+.04f));return;}
  float warm=Mathf.Clamp01((up-.95f)/1.6f);ink.Rect(0,0,TW,TH,C(0x0b2414,.20f*warm));
  if(up<4.1f)Hello(up-.95f);else if(page==0)Map80(X,Y);else if(page==2)Engine80();else{page=1;Trip80();}
  // a soft band runs down the picture, rows of the tube
  float b=Mathf.Repeat(clock*.16f,1.3f)*TH-120;if(b<TH){float t0=Mathf.Max(0,b),t1=Mathf.Min(TH,b+110);if(t1>t0)ink.Fade(0,t0,TW,t1-t0,C(0x86ffb0,0),C(0x86ffb0,.030f));}for(float y=0;y<TH;y+=6)ink.Rect(0,y,TW,2.4f,C(0x000000,.26f));
 }
 void Hello(float t){string[] l={"BASDORF ELEKTRONIK","БОРТОВОЙ КОМПЬЮТЕР 1986","ПАМЯТЬ 64 КБ ....... ОК","КАССЕТА С КАРТОЙ ... ОК","СЧАСТЛИВОГО ПУТИ"};int n=(int)(t*46);for(int i=0;i<l.Length;i++){if(n<=0)return;var s=n<l[i].Length?l[i].Substring(0,n):l[i];Say80(s,90,150+i*96,i==0?52:40,i==0?PhL:Ph,-1,i==0?5:3.8f);if(n<l[i].Length+3&&(int)(clock*8)%2==0)ink.Rect(96+Long(s,i==0?52:40)+12,130+i*96,22,40,Ph);n-=l[i].Length;}}
 void Foot80(){ink.Rect(0,TH-92,TW,92,C(0x000000,.55f));Beam(54,TH-94,TW-54,TH-94,2.4f,PhD);Say80(R.on&&R.Q!=null?Num(Mhz(R.Q))+" "+R.Q.name:"РАДИО ВЫКЛ",62,TH-58,32,Ph,-1,3.4f);Say80(a.ClockText,TW-62,TH-58,36,PhL,1,3.8f);}
 static readonly List<Vector2[]> lines80=new List<Vector2[]>();static readonly List<float> wide80=new List<float>();static readonly List<Vector2[]> rails80=new List<Vector2[]>();
 /// <summary>The cassette with the map: middle lines of the streets and the railway, as few points as possible.</summary>
 static void Cassette(){
  if(lines80.Count>0)return;var w=Pak.RawFloats("life.way");var q=Pak.RawFloats("life.place");Vector2[] Thin(List<Vector2> l,float e){var keep=new bool[l.Count];keep[0]=keep[l.Count-1]=true;var s=new Stack<(int,int)>();s.Push((0,l.Count-1));while(s.Count>0){var (i,j)=s.Pop();float best=e;int at=-1;var d=(l[j]-l[i]).normalized;for(int k=i+1;k<j;k++){var v=l[k]-l[i];float o=d==Vector2.zero?v.magnitude:Mathf.Abs(v.x*d.y-v.y*d.x);if(o>best){best=o;at=k;}}if(at>0){keep[at]=true;s.Push((i,at));s.Push((at,j));}}var r=new List<Vector2>();for(int i=0;i<l.Count;i++)if(keep[i])r.Add(l[i]);return r.ToArray();}
  for(int i=0;i+9<w.Length;i+=10){if(w[i+2]>.5f||w[i+1]<2)continue;int f=(int)w[i],n=(int)w[i+1];var l=new List<Vector2>();for(int k=f;k<f+n;k++)l.Add(new Vector2(q[k*2],q[k*2+1]));lines80.Add(Thin(l,.7f));wide80.Add(w[i+3]);}
  var t=Pak.RawFloats("life.track");var c=Pak.RawInts("life.trackn");for(int i=0,o=0;i<c.Length;o+=c[i],i++){var l=new List<Vector2>();for(int k=0;k<c[i];k++)l.Add(new Vector2(t[(o+k)*3],t[(o+k)*3+2]));rails80.Add(Thin(l,1));}
 }
 void Map80(float X,float Y){
  Cassette();const float cx=TW/2,cy=440;float k=TH*.5f/zoom80,yaw=(float)G.c.yaw,sn=Mathf.Sin(yaw),cs=Mathf.Cos(yaw);float gx=(float)G.c.x,gz=(float)G.c.z;Vector2 S(float x,float z){float dx=x-gx,dz=z-gz;return new Vector2(cx+(dx*cs-dz*sn)*k,cy-(dx*sn+dz*cs)*k);}
  float far=(TW*.62f)/k;far*=far;void Draw(Vector2[] l,float w,Color c){Vector2 was=default;bool near0=false;for(int i=0;i<l.Length;i++){float dx=l[i].x-gx,dz=l[i].y-gz;bool near1=dx*dx+dz*dz<far*1.6f+2500||i>0&&((l[i]+l[i-1])*.5f-new Vector2(gx,gz)).sqrMagnitude<far*1.6f+2500;var v=S(l[i].x,l[i].y);if(i>0&&(near0||near1))Beam(was.x,was.y,v.x,v.y,w,c);was=v;near0=near1;}}
  for(int i=0;i<lines80.Count;i++)Draw(lines80[i],wide80[i]>10?3.4f:2.4f,wide80[i]>10?Ph:wide80[i]>7.5f?C(0x59c983):PhD);
  foreach(var l in rails80)for(int i=1;i<l.Length;i++){Vector2 a0=l[i-1],b0=l[i],d=b0-a0;float n=d.magnitude;d/=Mathf.Max(.01f,n);float step=Mathf.Max(16,34/k);for(float u=0;u<n;u+=step){var q=a0+d*u;if((q-new Vector2(gx,gz)).sqrMagnitude>far*1.3f)continue;var s0=S(q.x,q.y);var s1=S(q.x+d.x*step*.5f,q.y+d.y*step*.5f);Beam(s0.x,s0.y,s1.x,s1.y,5,C(0x2f8a55,.75f));}}
  // the way, then names of the streets
  var W0=a.route.way;if(a.route.goal!=null&&W0.Count>0){Vector2 was=default;bool has=false;for(int i=a.route.progress;i<W0.Count;i++){var v=S((float)W0[i][0],(float)W0[i][1]);if(has&&(v-was).sqrMagnitude<90&&i<W0.Count-1)continue;if(has)Beam(was.x,was.y,v.x,v.y,8,PhL);was=v;has=true;}}
  if(zoom80<560){int n=0;spots80.Clear();foreach(var q in a.maps.Names80(gx,gz,zoom80*1.25f)){var v=S(q.x,q.z);float t=q.turn*Mathf.Deg2Rad-yaw;t=Mathf.Repeat(t+Mathf.PI/2,Mathf.PI)-Mathf.PI/2;float l=Long(Plain(q.n),25)/2+14;if(v.x<l*.6f+40||v.x>TW-l*.6f-40||v.y<120||v.y>TH-130)continue;bool free=true;foreach(var o in spots80)if((o-v).sqrMagnitude<(l+70)*(l+70)*.55f){free=false;break;}if(!free)continue;spots80.Add(v);float nx=Mathf.Sin(t)*26,ny=-Mathf.Cos(t)*26;Say80(q.n,v.x+nx,v.y+ny,25,C(0xa9ffc6),0,2.8f,t);if(++n>6)break;}}
  // goal: a star that blinks, or an arrow at the edge towards it
  if(a.route.goal!=null){var v=S((float)a.route.goal[0],(float)a.route.goal[1]);bool seen=v.x>60&&v.x<TW-60&&v.y>110&&v.y<TH-120;if(seen){if((int)(clock*2.5f)%2==0){for(int i=0;i<4;i++){float w=i*Mathf.PI/4,r=i%2==0?24:16;Beam(v.x-Mathf.Cos(w)*r,v.y-Mathf.Sin(w)*r,v.x+Mathf.Cos(w)*r,v.y+Mathf.Sin(w)*r,4,PhL);}}}else{var d=(v-new Vector2(cx,cy)).normalized;var e=new Vector2(cx+d.x*Mathf.Min((TW/2-86)/Mathf.Max(.01f,Mathf.Abs(d.x)),300/Mathf.Max(.01f,Mathf.Abs(d.y))),cy+d.y*Mathf.Min((TW/2-86)/Mathf.Max(.01f,Mathf.Abs(d.x)),(d.y<0?300:150)/Mathf.Max(.01f,Mathf.Abs(d.y))));var s=new Vector2(-d.y,d.x);Beam(e.x+d.x*26,e.y+d.y*26,e.x+s.x*17,e.y+s.y*17,4,PhL);Beam(e.x+s.x*17,e.y+s.y*17,e.x-s.x*17,e.y-s.y*17,4,PhL);Beam(e.x-s.x*17,e.y-s.y*17,e.x+d.x*26,e.y+d.y*26,4,PhL);}}
  // the car
  ink.Tri(cx,cy-30,cx-19,cy+22,cx+19,cy+22,Color.black);Beam(cx,cy-30,cx-19,cy+22,4.4f,PhL);Beam(cx-19,cy+22,cx,cy+11,4.4f,PhL);Beam(cx,cy+11,cx+19,cy+22,4.4f,PhL);Beam(cx+19,cy+22,cx,cy-30,4.4f,PhL);
  // head line, north, scale
  ink.Rect(0,0,TW,84,C(0x000000,.55f));bool has1=a.route.goal!=null;string h=has1?a.route.name+"  "+Route.Far(a.route.remaining):"КАРТА";Say80(h,62,50,34,PhL,-1,3.8f);if(has1&&a.route.status!="")Say80(a.route.status,62,104,26,Ph,-1,3);
  float ox=TW-104,oy=132,N=-yaw;ink.Ring(ox,oy,32,34.5f,0,360,PhD);float ns=Mathf.Sin(N),nc=Mathf.Cos(N);Beam(ox-ns*20,oy+nc*20,ox+ns*24,oy-nc*24,3.4f,Ph);Beam(ox+ns*24,oy-nc*24,ox+ns*8+nc*9,oy-nc*8+ns*9,3.4f,Ph);Beam(ox+ns*24,oy-nc*24,ox+ns*8-nc*9,oy-nc*8-ns*9,3.4f,Ph);Say80("N",ox+ns*50,oy-nc*50,20,Ph,0,2.8f);
  float m=zoom80<110?50:zoom80<260?100:zoom80<560?250:500,l1=m*k;Beam(TW-62-l1,46,TW-62,46,3.2f,Ph);Beam(TW-62-l1,36,TW-62-l1,56,3.2f,Ph);Beam(TW-62,36,TW-62,56,3.2f,Ph);Say80((int)m+" М",TW-78-l1,46,26,Ph,1,3);Foot80();
  if(tap&&!used&&Mathf.Abs(X)<88&&Mathf.Abs(Y-27)<61){used=true;float u=(X+88)/176*TW,v=(88-Y)/122*TH;if(v>84&&v<TH-94){float r=(u-cx)/k,f=(cy-v)/k;float x=gx+r*cs+f*sn,z=gz-r*sn+f*cs;if(G.Inside(x,z,1)){a.SetGoal("МЕТКА",x,z);R.Tick();}}}
 }
 readonly List<Vector2> spots80=new List<Vector2>();
 void Row80(int i,string n,string v,float bar=-1){float y=178+i*78;Say80(n,70,y,31,Ph,-1,3.3f);Say80(v,TW-70,y,37,PhL,1,4);if(bar>=0){Beam(70,y+31,TW-70,y+31,2,C(0x1d5c38));Beam(70,y+31,70+(TW-140)*Mathf.Clamp01(bar),y+31,6,Ph);}}
 void Head80(string s){Say80(s,TW/2,66,40,PhL,0,4.4f);Beam(70,104,TW-70,104,2.6f,PhD);}
 void Trip80(){
  Head80("ПУТЕВОЙ КОМПЬЮТЕР");var s=TimeSpan.FromSeconds(M.tripTime);Row80(0,"ПРОЕХАЛИ",Num(M.trip)+" КМ");Row80(1,"В ПУТИ",(int)s.TotalHours+":"+s.Minutes.ToString("00")+":"+s.Seconds.ToString("00"));Row80(2,"СРЕДНЯЯ",Num(M.Mean,"0")+" КМ/Ч");Row80(3,"РАСХОД",M.Use>0?Num(M.Use)+" Л/100":"- -");Row80(4,"БЕНЗИН",Num(M.fuel,"0")+" Л  "+Num(M.Range,"0")+" КМ",(float)(M.fuel/M.make.tank));Foot80();
 }
 void Engine80(){Head80("ДВИГАТЕЛЬ");Row80(0,"ОБОРОТЫ",Num(M.rpm/10,"0")+"0",(float)(M.rpm/M.make.red));Row80(1,"МАСЛО",Num(M.oil,"0")+"°C  "+Num(M.Oil)+" БАР",(float)(M.Oil/5));Row80(2,"ВОДА",Num(M.water,"0")+"°C",(float)((M.water-20)/110));Row80(3,"СЕТЬ",Num(M.volts)+" В",(float)((M.volts-9)/7));Row80(4,"ПРОБЕГ",Num(M.km,"0")+" КМ");Foot80();}
}
