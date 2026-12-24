using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.IO.Compression;
using System.Text;
using UnityEngine;

/// <summary>
/// Reads Assets/Data/world.bytes, the same measured map that the browser version uses.
/// Units are metres, x east, y up, z north; y = height above sea level minus 62 m.
/// Four triangle classes per object: 0 body, 1 fine trim, 2 surface decals (windows, paint), 3 cut-outs (fences, lettering).
/// </summary>
public sealed class WorldData {
 public const float E=614.4f,CellSize=51.2f,Step=1.2f;
 public const int Cells=24,Grid=1025;

 public sealed class Model {
  public string name;public int[] start,count;public float[] dist;
  public float radius,height,width;public int first,number;public bool leaf,tree;
 }
 public sealed class Item {
  public string name,kind,source;public bool verified;public int cell;
  public readonly int[] start=new int[4],count=new int[4];
  public Vector3 center;public int seg,segN,cyl,cylN,box,boxN;public float far,near;
 }
 public sealed class Cell {
  public int firstVertex;public float x,z;public readonly int[] start=new int[4],count=new int[4];
  public int groundStart,groundCount;
 }
 public struct Instance {public Vector3 position;public float yaw;public Vector3 scale;public Color tint;}

 public readonly List<Model> models=new List<Model>();
 public readonly List<Item> items=new List<Item>();
 public readonly List<Cell> cells=new List<Cell>();
 public Vector3 playerStart,carStart;

 short[] sp,su,gp,mp,mu;sbyte[] sn,gn,mn,hf;byte[] sc,mc,hk;uint[] si,gi,mi;ushort[] hg;
 public float[] id,segments,cylinders,boxes;

 public static WorldData Load(byte[] file){
  if(file==null||file.Length<20)throw new InvalidDataException("world.bytes is missing");
  if(file[0]==0x1f&&file[1]==0x8b){
   using(var input=new MemoryStream(file))using(var zip=new GZipStream(input,CompressionMode.Decompress))using(var output=new MemoryStream(file.Length*3)){
    zip.CopyTo(output);file=output.ToArray();
   }
  }
  if(Encoding.ASCII.GetString(file,0,4)!="BDW1")throw new InvalidDataException("world.bytes has an unknown format");
  var w=new WorldData();w.Read(file);return w;
 }

 void Read(byte[] raw){
  int n=BitConverter.ToInt32(raw,4),start=(8+n+3)&~3;
  var root=(Dictionary<string,object>)Json.Parse(Encoding.UTF8.GetString(raw,8,n));
  var arrays=(Dictionary<string,object>)root["a"];
  T[] Take<T>(string key,int size){
   object entry;if(!arrays.TryGetValue(key,out entry))return new T[0];
   var e=(List<object>)entry;int count=I(e[1]);var a=new T[count];Buffer.BlockCopy(raw,start+I(e[0]),a,0,count*size);return a;
  }
  sp=Take<short>("sp",2);sn=Take<sbyte>("sn",1);su=Take<short>("su",2);sc=Take<byte>("sc",1);si=Take<uint>("si",4);
  gp=Take<short>("gp",2);gn=Take<sbyte>("gn",1);gi=Take<uint>("gi",4);
  mp=Take<short>("mp",2);mn=Take<sbyte>("mn",1);mu=Take<short>("mu",2);mc=Take<byte>("mc",1);mi=Take<uint>("mi",4);
  hg=Take<ushort>("hg",2);hf=Take<sbyte>("hf",1);hk=Take<byte>("hk",1);
  id=Take<float>("id",4);segments=Take<float>("cs",4);cylinders=Take<float>("cc",4);boxes=Take<float>("cb",4);

  foreach(List<object> c in (List<object>)root["cells"]){
   var cell=new Cell{firstVertex=I(c[0]),x=F(c[1]),z=F(c[2])};var r=(List<object>)c[4];
   for(int k=0;k<4;k++){var q=(List<object>)r[k];cell.start[k]=I(q[0]);cell.count[k]=I(q[1]);}
   var g=(List<object>)c[5];cell.groundStart=I(g[0]);cell.groundCount=I(g[1]);cells.Add(cell);
  }
  foreach(Dictionary<string,object> m in (List<object>)root["models"]){
   var model=new Model{name=(string)m["name"],radius=F(m["r"]),height=F(m["h"]),width=F(m["w"]),first=I(m["o"]),number=I(m["n"]),leaf=m.ContainsKey("leaf"),tree=m.ContainsKey("tree")};
   var lod=(List<object>)m["lod"];model.start=new int[lod.Count];model.count=new int[lod.Count];
   for(int k=0;k<lod.Count;k++){var q=(List<object>)lod[k];model.start[k]=I(q[0]);model.count[k]=I(q[1]);}
   var d=(List<object>)m["dist"];model.dist=new float[d.Count];for(int k=0;k<d.Count;k++)model.dist[k]=F(d[k]);
   models.Add(model);
  }
  foreach(List<object> o in (List<object>)root["objs"]){
   var item=new Item{name=(string)o[0],kind=(string)o[1],source=(string)o[2],verified=I(o[3])!=0,cell=I(o[4])};
   var center=(List<object>)o[6];item.center=new Vector3(F(center[0]),F(center[1]),F(center[2]));
   item.seg=I(o[7]);item.segN=I(o[8]);item.cyl=I(o[9]);item.cylN=I(o[10]);item.box=I(o[11]);item.boxN=I(o[12]);item.far=F(o[13]);item.near=F(o[14]);
   if(item.cell>=0)foreach(List<object> range in (List<object>)o[5]){
    int first=I(range[0]),count=I(range[1]);var c=cells[item.cell];
    for(int k=0;k<4;k++)if(count>0&&first>=c.start[k]&&first<c.start[k]+c.count[k]){item.start[k]=first;item.count[k]=count;break;}
   }
   items.Add(item);
  }
  var s=(List<object>)root["start"];playerStart=new Vector3(F(s[0]),F(s[2]),F(s[1]));
  s=(List<object>)root["car"];carStart=new Vector3(F(s[0]),F(s[2]),F(s[1]));
 }

 static int I(object o)=>o is bool b?(b?1:0):(int)Math.Round((double)o);
 static float F(object o)=>(float)(double)o;

 // ---- meshes
 sealed class Builder {
  readonly Dictionary<int,int> map=new Dictionary<int,int>();
  public readonly List<Vector3> v=new List<Vector3>(),n=new List<Vector3>();
  public readonly List<Vector2> uv=new List<Vector2>(),kind=new List<Vector2>();
  public readonly List<Color32> c=new List<Color32>();public readonly List<List<int>> parts=new List<List<int>>();
  public bool Seen(int key,out int index)=>map.TryGetValue(key,out index);
  public void Set(int key,int index)=>map[key]=index;
  public List<int> Part(){var t=new List<int>();parts.Add(t);return t;}
  public Mesh Finish(string name){
   if(v.Count==0)return null;
   var m=new Mesh{name=name,indexFormat=v.Count>65000?UnityEngine.Rendering.IndexFormat.UInt32:UnityEngine.Rendering.IndexFormat.UInt16};
   m.SetVertices(v);m.SetNormals(n);m.SetUVs(0,uv);m.SetUVs(1,kind);if(c.Count==v.Count)m.SetColors(c);
   m.subMeshCount=parts.Count;for(int i=0;i<parts.Count;i++)m.SetTriangles(parts[i],i,false);
   m.RecalculateBounds();return m;
  }
 }

 /// <summary>
 /// Mesh of one object around its pivot with up to three parts: solid (classes 0 and, near the camera, 1), decals (2), cut-outs (3).
 /// used tells which of the parts exist, in the order of the submeshes.
 /// </summary>
 public Mesh ObjectMesh(Item o,Vector3 pivot,bool fine,List<int> used){
  used.Clear();if(o.cell<0)return null;
  var b=new Builder();var c=cells[o.cell];
  void Add(List<int> t,int k){
   for(int i=o.start[k],end=o.start[k]+o.count[k];i<end;i++){
    int key=(int)si[i]+c.firstVertex,at;
    if(!b.Seen(key,out at)){
     at=b.v.Count;b.Set(key,at);
     b.v.Add(new Vector3(sp[key*3]/200f+c.x,sp[key*3+1]/200f,sp[key*3+2]/200f+c.z)-pivot);
     b.n.Add(new Vector3(sn[key*4],sn[key*4+1],sn[key*4+2]).normalized);
     b.uv.Add(new Vector2(su[key*2]/32767f,su[key*2+1]/32767f));b.kind.Add(new Vector2((byte)sn[key*4+3],0));
     b.c.Add(new Color32(sc[key*4],sc[key*4+1],sc[key*4+2],sc[key*4+3]));
    }
    t.Add(at);
   }
  }
  if(o.count[0]>0||fine&&o.count[1]>0){var t=b.Part();Add(t,0);if(fine)Add(t,1);used.Add(0);}
  if(o.count[2]>0){Add(b.Part(),2);used.Add(1);}
  if(o.count[3]>0){Add(b.Part(),3);used.Add(2);}
  return b.Finish(o.name);
 }

 public Mesh ModelMesh(Model m,int lod){
  var b=new Builder();var t=b.Part();
  for(int i=m.start[lod],end=m.start[lod]+m.count[lod];i<end;i++){
   int key=(int)mi[i],at;
   if(!b.Seen(key,out at)){
    at=b.v.Count;b.Set(key,at);
    b.v.Add(new Vector3(mp[key*3],mp[key*3+1],mp[key*3+2])/200f);
    b.n.Add(new Vector3(mn[key*4],mn[key*4+1],mn[key*4+2]).normalized);
    b.uv.Add(new Vector2(mu[key*2]/32767f,mu[key*2+1]/32767f));b.kind.Add(new Vector2((byte)mn[key*4+3],0));
    b.c.Add(new Color32(mc[key*4],mc[key*4+1],mc[key*4+2],mc[key*4+3]));
   }
   t.Add(at);
  }
  return b.Finish(m.name+" LOD"+lod);
 }

 /// <summary>Terrain, carriageways and kerbs of one 51.2 m cell in world coordinates.</summary>
 public Mesh GroundMesh(Cell c){
  var b=new Builder();var t=b.Part();
  for(int i=c.groundStart,end=c.groundStart+c.groundCount;i<end;i++){
   int key=(int)gi[i],at;
   if(!b.Seen(key,out at)){
    at=b.v.Count;b.Set(key,at);
    b.v.Add(new Vector3(gp[key*3]/50f,gp[key*3+1]/500f,gp[key*3+2]/50f));
    b.n.Add(new Vector3(gn[key*4],gn[key*4+1],gn[key*4+2]).normalized);
    b.uv.Add(new Vector2((gp[key*3]/50f+E)/(2*E),(gp[key*3+2]/50f+E)/(2*E)));b.kind.Add(new Vector2(gn[key*4+3],0));
   }
   t.Add(at);
  }
  return b.Finish("Ground");
 }

 public Instance InstanceAt(int index){
  int k=index*11;
  return new Instance{position=new Vector3(id[k],id[k+1],id[k+2]),yaw=id[k+3],scale=new Vector3(id[k+4],id[k+5],id[k+6]),tint=new Color(id[k+7],id[k+8],id[k+9],1)};
 }

 /// <summary>Solid of an object: every wall piece, post and box with its real lower and upper edge, around the pivot.</summary>
 public Mesh SolidMesh(Item o,Vector3 pivot,bool posts){
  var v=new List<Vector3>();var t=new List<int>();
  void Prism(Vector2[] p,float y0,float y1){
   int f=v.Count,n=p.Length;float area=0;for(int i=0;i<n;i++){var a=p[i];var b=p[(i+1)%n];area+=a.x*b.y-b.x*a.y;}
   for(int i=0;i<n;i++){v.Add(new Vector3(p[i].x,y0,p[i].y)-pivot);v.Add(new Vector3(p[i].x,y1,p[i].y)-pivot);}
   void Tri(int a,int b,int c){t.Add(f+a);if(area>0){t.Add(f+b);t.Add(f+c);}else{t.Add(f+c);t.Add(f+b);}}
   for(int i=0;i<n;i++){int a=i*2,b=(i+1)%n*2;Tri(a,a+1,b);Tri(b,a+1,b+1);}
   for(int i=1;i<n-1;i++){Tri(1,(i+1)*2+1,i*2+1);Tri(0,i*2,(i+1)*2);}
  }
  for(int i=0;i<o.segN;i++){
   int k=(o.seg+i)*6;var a=new Vector2(segments[k],segments[k+1]);var b=new Vector2(segments[k+2],segments[k+3]);var d=b-a;if(d.sqrMagnitude<1e-5f)continue;
   var n=new Vector2(-d.y,d.x).normalized*.05f;Prism(new[]{a-n,b-n,b+n,a+n},segments[k+4],segments[k+5]);
  }
  if(posts)for(int i=0;i<o.cylN;i++){
   int k=(o.cyl+i)*5;var c=new Vector2(cylinders[k],cylinders[k+1]);var p=new Vector2[8];
   for(int j=0;j<8;j++)p[j]=c+new Vector2(Mathf.Cos(j*Mathf.PI/4),Mathf.Sin(j*Mathf.PI/4))*cylinders[k+2];Prism(p,cylinders[k+3],cylinders[k+4]);
  }
  for(int i=0;i<o.boxN;i++){
   int k=(o.box+i)*7;float a=boxes[k+3];var x=new Vector2(Mathf.Cos(a),-Mathf.Sin(a))*boxes[k+4]/2;var z=new Vector2(Mathf.Sin(a),Mathf.Cos(a))*boxes[k+6]/2;var c=new Vector2(boxes[k],boxes[k+2]);
   Prism(new[]{c-x-z,c+x-z,c+x+z,c-x+z},boxes[k+1]-boxes[k+5]/2,boxes[k+1]+boxes[k+5]/2);
  }
  if(t.Count==0)return null;
  var m=new Mesh{name=o.name+" solid",indexFormat=v.Count>65000?UnityEngine.Rendering.IndexFormat.UInt32:UnityEngine.Rendering.IndexFormat.UInt16};
  m.SetVertices(v);m.SetTriangles(t,0);m.RecalculateBounds();return m;
 }

 /// <summary>Terrain rasters for BasdorfMap: heights (2 bytes), street distance (1), kerb (1).</summary>
 public byte[] HeightBytes(){
  const int n=Grid*Grid;var o=new byte[n*4];Buffer.BlockCopy(hg,0,o,0,n*2);Buffer.BlockCopy(hf,0,o,n*2,n);Buffer.BlockCopy(hk,0,o,n*3,n);return o;
 }
 /// <summary>Instances of some models as raw floats, 11 each, in the order of the list.</summary>
 public byte[] InstanceBytes(List<Model> list){
  int n=0;foreach(var m in list)n+=m.number;var o=new byte[n*44];int at=0;
  foreach(var m in list){Buffer.BlockCopy(id,m.first*44,o,at,m.number*44);at+=m.number*44;}return o;
 }

 /// <summary>Height of the drawn ground, same triangles as the terrain mesh; the carriageway lies lower by the kerb.</summary>
 public float Height(float x,float z){
  float u=Mathf.Clamp((x+E)/Step,0,Grid-1.001f),v=Mathf.Clamp((E-z)/Step,0,Grid-1.001f);int i=(int)u,j=(int)v;float f=u-i,g=v-j;int o=j*Grid+i;
  float Q(Func<int,float> at){
   float a=at(o),b=at(o+1),c=at(o+Grid),d=at(o+Grid+1);
   if(((i+j)&1)==0)return f>g?a+(b-a)*f+(d-b)*g:a+(d-c)*f+(c-a)*g;
   return f+g<1?a+(b-a)*f+(c-a)*g:d+(c-d)*(1-f)+(b-d)*(1-g);
  }
  float y=Q(k=>hg[k])/1000f-30;return Q(k=>hf[k])<0?y-Q(k=>hk[k])/1000f:y;
 }
 /// <summary>Distance to the edge of the nearest carriageway in metres, negative on the carriageway (limited to 3 m).</summary>
 public float StreetDistance(float x,float z){
  int i=Mathf.Clamp(Mathf.RoundToInt((x+E)/Step),0,Grid-1),j=Mathf.Clamp(Mathf.RoundToInt((E-z)/Step),0,Grid-1);return hf[j*Grid+i]/40f;
 }

 // ---- small JSON reader (objects, arrays, strings, numbers, literals)
 static class Json {
  public static object Parse(string s){int p=0;return Value(s,ref p);}
  static void Space(string s,ref int p){while(p<s.Length&&char.IsWhiteSpace(s[p]))p++;}
  static object Value(string s,ref int p){
   Space(s,ref p);char c=s[p];
   if(c=='{'){
    var d=new Dictionary<string,object>();p++;Space(s,ref p);if(s[p]=='}'){p++;return d;}
    for(;;){Space(s,ref p);var k=Text(s,ref p);Space(s,ref p);p++;d[k]=Value(s,ref p);Space(s,ref p);if(s[p++]=='}')return d;}
   }
   if(c=='['){
    var l=new List<object>();p++;Space(s,ref p);if(s[p]==']'){p++;return l;}
    for(;;){l.Add(Value(s,ref p));Space(s,ref p);if(s[p++]==']')return l;}
   }
   if(c=='"')return Text(s,ref p);
   if(c=='t'){p+=4;return true;}if(c=='f'){p+=5;return false;}if(c=='n'){p+=4;return null;}
   int q=p;while(p<s.Length&&"+-0123456789.eE".IndexOf(s[p])>=0)p++;
   return double.Parse(s.Substring(q,p-q),CultureInfo.InvariantCulture);
  }
  static string Text(string s,ref int p){
   var b=new StringBuilder();p++;
   while(s[p]!='"'){
    char c=s[p++];
    if(c!='\\'){b.Append(c);continue;}
    c=s[p++];
    if(c=='u'){b.Append((char)int.Parse(s.Substring(p,4),NumberStyles.HexNumber,CultureInfo.InvariantCulture));p+=4;}
    else b.Append(c=='n'?'\n':c=='t'?'\t':c=='r'?'\r':c=='b'?'\b':c=='f'?'\f':c);
   }
   p++;return b.ToString();
  }
 }
}
