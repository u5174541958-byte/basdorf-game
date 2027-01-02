using System;
using System.Collections.Generic;
using UnityEngine;

/// <summary>Map of the town: small one in the corner, large one with M, and the one on the touch screen of the car.</summary>
public sealed class Maps : IDisposable {
 const float X0=-614.4f,Z0=-614.4f,Size=2457.6f;readonly Texture2D picture,southPicture;readonly float[] town,south;readonly Ink ink;readonly Game g;readonly Route route;
 struct Street {public string n;public float x,z,turn;}struct Spot {public string n,letter;public float x,z;public Color c;public bool main;}
 readonly List<Street> streets=new List<Street>();readonly List<Spot> spots=new List<Spot>();readonly float[] limit;
 static readonly HashSet<string> Main=new HashSet<string>{"Prenzlauer Straße","Bahnstraße","Zühlsdorfer Straße","Mühlenbecker Damm","Fontanestraße","Waldheimtrift","Am Dorfanger","Dimitroffstraße"};
 public RenderTexture mini,big;public float range=95,zoom=1;public Vector2 mid;
 public Maps(Textures t,Ink ink,Game g,Route r){
  picture=t.Map;this.ink=ink;this.g=g;route=r;var areas=Pak.RawFloats("limits");town=new[]{areas[0],areas[1],areas[2],areas[3]};limit=(float[])town.Clone();
  for(int i=4;i<areas.Length;i+=4){limit[0]=Math.Min(limit[0],areas[i]);limit[1]=Math.Min(limit[1],areas[i+1]);limit[2]=Math.Max(limit[2],areas[i+2]);limit[3]=Math.Max(limit[3],areas[i+3]);}
  if(Pak.Has("south.map")){
   south=Pak.RawFloats("south.bounds");var e=Pak.Find("south.map");var data=Pak.Read(e);
   southPicture=new Texture2D(e.a,data.Length/(e.a*4),TextureFormat.RGBA32,false,false){name="south map",hideFlags=HideFlags.HideAndDontSave,wrapMode=TextureWrapMode.Clamp};
   southPicture.LoadRawTextureData(data);southPicture.Apply(false,true);
  }
  var c=System.Globalization.CultureInfo.InvariantCulture;
  foreach(var l in Pak.Text("streets").Split('\n')){var q=l.Split(';');if(q.Length>3)streets.Add(new Street{n=q[0],x=float.Parse(q[1],c),z=float.Parse(q[2],c),turn=float.Parse(q[3],c)});}
  void S(string n,float x,float z,string l,uint col,bool main=false)=>spots.Add(new Spot{n=n,x=x,z=z,letter=l,c=Ink.Hex(col),main=main});
  S("REWE",232,-347,"R",0xffd9b2,true);S("Вокзал",-179,314,"B",0xa9d8ff,true);S("Netto",57,420,"N",0xf6dd86,true);S("Sparkasse",93,348,"S",0xd4ddbe,true);S("dm",263,-400,"D",0xd4ddbe,true);S("Netto",-160.6f,631,"N",0xefd34d);S("Скейт-парк",-125,751,"S",0x9fe1d1);S("Переезд",-117.2f,806.6f,"X",0xe4b491);S("Переезд",-200,481,"X",0xe4b491);
  if(Pak.Has("south.esso")){var p=Pak.RawFloats("south.esso");S("Esso",p[0],p[1],"E",0xffd0ac,true);}
  mid=new Vector2((limit[0]+limit[2])/2,(limit[1]+limit[3])/2);
 }
 struct Sight {public float w,h,cx,cz,k,s;public Vector2 At(float x,float z)=>new Vector2(w/2+(x-cx)*k,h/2-(z-cz)*k);}
 void Ground(in Sight v,Color tint){
  ink.Rect(0,0,v.w,v.h,Ink.Hex(0x1a2423));Area(v,picture,town[0],town[1],town[2],town[3],X0,Z0,Size,Size);
  if(southPicture){
   var r=g.limits[g.limits.Length-1];float join=Math.Min(south[3],(float)r[3]);Area(v,picture,(float)r[0],join,(float)r[2],town[1],X0,Z0,Size,Size);
   Area(v,southPicture,(float)r[0],(float)r[1],(float)r[2],join,south[0],south[1],south[2]-south[0],south[3]-south[1]);
  }
  if(tint.a>0)ink.Rect(0,0,v.w,v.h,tint);
 }
 void Area(in Sight v,Texture2D image,float west,float bottom,float east,float top,float x0,float z0,float width,float height){
  float l=Mathf.Max(v.cx-v.w/2/v.k,west),r=Mathf.Min(v.cx+v.w/2/v.k,east),b=Mathf.Max(v.cz-v.h/2/v.k,bottom),t=Mathf.Min(v.cz+v.h/2/v.k,top);
  if(r<=l||t<=b)return;
  var p=v.At(l,t);ink.Image(image,p.x,p.y,(r-l)*v.k,(t-b)*v.k,(l-x0)/width,(b-z0)/height,(r-l)/width,(t-b)/height,Color.white);
 }
 void Way(in Sight v,float w){
  var W=route.way;if(W.Count==0)return;for(int pass=0;pass<2;pass++){var c=pass==0?Ink.Hex(0x183f62):Ink.Hex(0x76c6ff);float k=pass==0?w:w*.5f;Vector2 a=default;bool has=false;for(int i=route.progress;i<W.Count;i++){var b=v.At((float)W[i][0],(float)W[i][1]);if(has){if(Mathf.Max(a.x,b.x)>-20&&Mathf.Min(a.x,b.x)<v.w+20&&Mathf.Max(a.y,b.y)>-20&&Mathf.Min(a.y,b.y)<v.h+20){if((b-a).sqrMagnitude<9&&i<W.Count-1)continue;ink.Line(a.x,a.y,b.x,b.y,k,c);}}a=b;has=true;}}
 }
 // ---- letters and icons: nothing may cover something else
 struct Sign {public Vector2 p,at;public string letter,label;public Color c;}
 readonly List<Sign> signs=new List<Sign>();readonly List<Rect> taken=new List<Rect>();
 static Rect Around(float x,float y,float w,float h)=>new Rect(x-w/2,y-h/2,w,h);
 bool Free(Rect r,int n){for(int i=0;i<n;i++)if(taken[i].Overlaps(r))return false;return true;}
 /// <summary>Takes the place of a word (middle, size, direction) if it is free. A long word is looked at in pieces, so that it may lie at a slant.</summary>
 bool Put(float x,float y,float w,float h,float turn){
  int n=Mathf.Max(1,Mathf.CeilToInt(w/(h*1.5f))),before=taken.Count;float l=w/n,c=Mathf.Cos(turn),s=Mathf.Sin(turn);
  for(int i=0;i<n;i++){float o=(i+.5f)*l-w/2;var r=Around(x+o*c,y+o*s,l*Mathf.Abs(c)+h*Mathf.Abs(s),l*Mathf.Abs(s)+h*Mathf.Abs(c));if(!Free(r,before)){taken.RemoveRange(before,taken.Count-before);return false;}taken.Add(r);}return true;
 }
 void Names(in Sight v,bool small){
  float k=v.k/v.s;if(small&&k<.42f||!small&&k<.23f)return;int shown=0;
  foreach(var q in streets){
   var p=v.At(q.x,q.z);if(p.x<35*v.s||p.x>v.w-35*v.s||p.y<15*v.s||p.y>v.h-15*v.s||small&&(p-new Vector2(v.w/2,v.h/2)).magnitude<25*v.s)continue;if(!small&&k<.52f&&!Main.Contains(q.n))continue;
   int fs=Mathf.RoundToInt((small?10:Mathf.Clamp(10+k,11,15))*v.s);float tw=ink.Width(q.n,fs,true)+8*v.s,turn=!small&&k>=.52f?-q.turn*Mathf.Deg2Rad:0,half=tw/2*Mathf.Abs(Mathf.Cos(turn));if(p.x-half<3||p.x+half>v.w-3||!Put(p.x,p.y,tw,fs*1.35f,turn))continue;
   ink.Text(q.n,p.x,p.y,fs,Ink.Hex(0xf2f1e4),0,true,1e9f,1.6f*v.s,turn);if(small&&++shown>=3)break;
  }
 }
 /// <summary>edge: an icon outside of the picture waits at its rim.</summary>
 void Icon(in Sight v,float x,float z,string letter,Color c,string label,bool edge){
  var p=v.At(x,z);float m=15*v.s;bool off=p.x<m||p.x>v.w-m||p.y<m||p.y>v.h-m;if(off){if(!edge)return;float dx=p.x-v.w/2,dy=p.y-v.h/2,f=Mathf.Min((v.w/2-m)/Mathf.Max(.001f,Mathf.Abs(dx)),(v.h/2-m)/Mathf.Max(.001f,Mathf.Abs(dy)));p=new Vector2(v.w/2+dx*f,v.h/2+dy*f);}
  signs.Add(new Sign{p=p,letter=letter,c=c,label=off?null:label});taken.Add(Around(p.x,p.y,21*v.s,21*v.s));
 }
 const string Player="you";
 /// <summary>Collects the icons, the important ones first, and looks for a free side for each name: above, below, right, left.</summary>
 void Plan(in Sight v,bool small,Vector3 me,bool fly){
  signs.Clear();taken.Clear();taken.Add(new Rect(6*v.s,6*v.s,30*v.s,38*v.s));taken.Add(new Rect(0,v.h-32*v.s,110*v.s,32*v.s));Icon(v,me.x,me.z,Player,Ink.Hex(0xe8eee8),small?null:fly?"Камера":"Ты",true);
  if(route.goal!=null)Icon(v,(float)route.goal[0],(float)route.goal[1],null,Ink.Hex(0xe0b5ff),small?null:"Метка",small);
  float cx=(float)g.c.x,cz=(float)g.c.z,d=Mathf.Sqrt((cx-me.x)*(cx-me.x)+(cz-me.z)*(cz-me.z));if((!g.driving||fly)&&(small?d>10:d*v.k>16*v.s))Icon(v,cx,cz,"C",Ink.Hex(0x8fc7e8),small?null:"Машина",small&&d<600);
  foreach(var q in spots)if(q.main||small||v.k/v.s>.38f)Icon(v,q.x,q.z,q.letter,q.c,small?null:q.n,false);
  int fs=Mathf.RoundToInt(12*v.s);float h=15*v.s;
  for(int i=0;i<signs.Count;i++){
   var q=signs[i];if(q.label==null)continue;float w=ink.Width(q.label,fs,true)+6*v.s;bool found=false;
   for(int k=0;k<4&&!found;k++){int a=q.letter==Player&&k<2?1-k:k;float x=a==2?q.p.x+12*v.s+w/2:a==3?q.p.x-12*v.s-w/2:q.p.x,y=a==0?q.p.y-18*v.s:a==1?q.p.y+19*v.s:q.p.y;if(x-w/2<0||x+w/2>v.w||y-h/2<0||y+h/2>v.h||!Put(x,y,w,h,0))continue;q.at=new Vector2(x,y);found=true;}
   if(!found)q.label=null;signs[i]=q;
  }
 }
 void Things(in Sight v,float turn){
  for(int i=signs.Count-1;i>=0;i--){
   var q=signs[i];var p=q.p;if(q.letter==Player){ink.Disc(p.x,p.y,15*v.s,Ink.Hex(0xa9d8ff,.16f));ink.Arrow(p.x,p.y,11*v.s,turn,Ink.Hex(0xb8e3ff),Ink.Hex(0x14292f));}
   else if(q.letter==null)ink.Diamond(p.x,p.y,8*v.s,q.c,Ink.Hex(0x182523));else{float r=8*v.s;ink.Round(p.x-r-1.4f*v.s,p.y-r-1.4f*v.s,2*r+2.8f*v.s,2*r+2.8f*v.s,5*v.s,Ink.Hex(0x182523));ink.Round(p.x-r,p.y-r,2*r,2*r,4*v.s,q.c);ink.Text(q.letter,p.x,p.y,Mathf.RoundToInt(11*v.s),Ink.Hex(0x192725),0,true);}
  }
  foreach(var q in signs)if(q.label!=null)ink.Text(q.label,q.at.x,q.at.y,Mathf.RoundToInt(12*v.s),q.c,0,true,1e9f,1.6f*v.s);
 }
 void Ruler(in Sight v){float t=60*v.s/v.k;int[] S={10,20,25,50,100,200,250,500,1000};int n=S[0];foreach(int q in S)if(Mathf.Abs(q-t)<Mathf.Abs(n-t))n=q;float s=n*v.k,a=12*v.s,b=v.h-12*v.s;for(int i=0;i<2;i++){var c=i==0?Ink.Hex(0x182523):Ink.Hex(0xd5e0d9);float w=(i==0?4:1.6f)*v.s;ink.Line(a,b,a+s,b,w,c);ink.Line(a,b-4*v.s,a,b,w,c);ink.Line(a+s,b-4*v.s,a+s,b,w,c);}ink.Text(n+" м",a+s/2,b-10*v.s,Mathf.RoundToInt(11*v.s),Ink.Hex(0xe8eee8),0,true,1e9f,1.5f*v.s);}
 void North(in Sight v){float s=v.s;ink.Round(8*s,8*s,26*s,34*s,7*s,Ink.Hex(0x152322,.8f));ink.Text("N",21*s,17*s,Mathf.RoundToInt(12*s),Ink.Hex(0xe8eee8),0,true);ink.Arrow(21*s,31*s,7*s,0,Ink.Hex(0xedf4ed),Ink.Hex(0x152322));}
 static RenderTexture Make(ref RenderTexture t,int w,int h,string n){if(t&&t.width==w&&t.height==h)return t;if(t){t.Release();UnityEngine.Object.Destroy(t);}t=new RenderTexture(w,h,0,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB){name=n,hideFlags=HideFlags.HideAndDontSave,filterMode=FilterMode.Bilinear,wrapMode=TextureWrapMode.Clamp,antiAliasing=4};t.Create();return t;}
 /// <summary>me: place x and z, heading in y.</summary>
 public void Mini(int w,int h,float s,Vector3 me,bool fly){
  float target=fly?150:g.driving?95+Mathf.Min(100,Mathf.Abs((float)g.c.v)*3.2f):85;range+=(target-range)*.1f;var v=new Sight{w=w,h=h,cx=me.x,cz=me.z,k=Mathf.Min(w,h)/2f/range,s=s};Make(ref mini,w,h,"small map");ink.Begin(mini);Plan(v,true,me,fly);Ground(v,default);Way(v,7*s);Names(v,true);Things(v,me.y);Ruler(v);North(v);ink.End();
 }
 // ---- large map
 Sight View(int w,int h,float s){float fit=Mathf.Max(.01f,Mathf.Min((w-40*s)/(limit[2]-limit[0]),(h-40*s)/(limit[3]-limit[1])));return new Sight{w=w,h=h,k=fit*zoom,cx=mid.x,cz=mid.y,s=s};}
 public void Big(int w,int h,float s,Vector3 me,bool fly){
  var v=View(w,h,s);Make(ref big,w,h,"map");ink.Begin(big);Plan(v,false,me,fly);Ground(v,default);
  if(zoom<1.01f)for(int i=0;i<4;i++){var p=v.At(-500+1000*(i>>1),1500-1000*(1-i%2));if(i==0){var a=v.At(500,-500);var b=v.At(500,1500);ink.Line(a.x,a.y,b.x,b.y,s,Ink.Hex(0xe5fffa,.3f));a=v.At(-500,500);b=v.At(1500,500);ink.Line(a.x,a.y,b.x,b.y,s,Ink.Hex(0xe5fffa,.3f));}ink.Round(p.x+6*s,p.y+6*s,25*s,22*s,6*s,Ink.Hex(0x172722,.9f));taken.Add(new Rect(p.x+4*s,p.y+4*s,29*s,26*s));ink.Text(i.ToString(),p.x+18.5f*s,p.y+17*s,Mathf.RoundToInt(14*s),Ink.Hex(0xe8eee8),0,true);}
  Way(v,7*s);Names(v,false);Things(v,me.y);Ruler(v);North(v);ink.End();
 }
 void Keep(){mid.x=Mathf.Clamp(mid.x,limit[0],limit[2]);mid.y=Mathf.Clamp(mid.y,limit[1],limit[3]);}
 public void Zoom(float f,Vector2 at,int w,int h,float s){var v=View(w,h,s);var a=new Vector2(v.cx+(at.x-w/2f)/v.k,v.cz-(at.y-h/2f)/v.k);zoom=Mathf.Clamp(zoom*f,1,14);v=View(w,h,s);mid=new Vector2(a.x-(at.x-w/2f)/v.k,a.y+(at.y-h/2f)/v.k);if(zoom<=1)All();Keep();}
 public void Pan(Vector2 d,int w,int h,float s){if(zoom<=1)return;var v=View(w,h,s);mid+=new Vector2(-d.x/v.k,d.y/v.k);Keep();}
 public void All(){zoom=1;mid=new Vector2((limit[0]+limit[2])/2,(limit[1]+limit[3])/2);}
 public void Center(Vector3 me){mid=new Vector2(me.x,me.z);zoom=Mathf.Max(4,zoom);Keep();}
 public bool Place(Vector2 at,int w,int h,float s,out Vector2 p){var v=View(w,h,s);p=new Vector2(v.cx+(at.x-w/2f)/v.k,v.cz-(at.y-h/2f)/v.k);return g.Inside(p.x,p.y,0);}
 // ---- map on the touch screen of a car
 /// <summary>Names of streets near a place, the nearest first.</summary>
 public List<(string n,float x,float z,float turn)> Names80(float x,float z,float far){var l=new List<(string n,float x,float z,float turn)>();foreach(var q in streets)if((q.x-x)*(q.x-x)+(q.z-z)*(q.z-z)<far*far)l.Add((q.n,q.x,q.z,q.turn));l.Sort((p,q)=>((p.x-x)*(p.x-x)+(p.z-z)*(p.z-z)).CompareTo((q.x-x)*(q.x-x)+(q.z-z)*(q.z-z)));return l;}
 public RenderTexture board;public float boardRange=140;public Vector2 boardAt;public bool boardFree;
 Sight Board(int w,int h,float s)=>new Sight{w=w,h=h,cx=boardFree?boardAt.x:(float)g.c.x,cz=boardFree?boardAt.y:(float)g.c.z,k=Mathf.Min(w,h)/2f/boardRange,s=s};
 public RenderTexture DrawBoard(int w,int h,float s){var v=Board(w,h,s);Make(ref board,w,h,"map of the car");ink.Begin(board);Plan(v,boardRange<420,new Vector3((float)g.c.x,(float)g.c.yaw,(float)g.c.z),false);Ground(v,Ink.Hex(0x06131b,.22f));Way(v,8*s);Names(v,boardRange<420);Things(v,(float)g.c.yaw);Ruler(v);ink.End();return board;}
 public void DragBoard(Vector2 d,int w,int h,float s){var v=Board(w,h,s);if(!boardFree){boardFree=true;boardAt=new Vector2((float)g.c.x,(float)g.c.z);}boardAt+=new Vector2(-d.x/v.k,d.y/v.k);boardAt.x=Mathf.Clamp(boardAt.x,limit[0],limit[2]);boardAt.y=Mathf.Clamp(boardAt.y,limit[1],limit[3]);}
 public bool OnBoard(Vector2 at,int w,int h,float s,out Vector2 p){var v=Board(w,h,s);p=new Vector2(v.cx+(at.x-w/2f)/v.k,v.cz-(at.y-h/2f)/v.k);return g.Inside(p.x,p.y,0);}
 public void Dispose(){if(southPicture)UnityEngine.Object.Destroy(southPicture);foreach(var t in new[]{mini,big,board})if(t){t.Release();UnityEngine.Object.Destroy(t);}}
}
