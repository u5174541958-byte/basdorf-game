using System;
using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Text;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;

/// <summary>
/// Automatic inspection of the open city scene, by squares of 25 x 25 m: hanging parts, faces in one plane, doubled faces,
/// missing or oversized colliders, things on the carriageway, broken LOD groups, missing materials.
/// Works on the real GameObjects, so it also finds what was moved or added by hand.
/// </summary>
public sealed class MapAudit : EditorWindow {
 public struct Finding {public string kind,name,detail;public Vector3 at;public GameObject go;public int weight;
  public string Square;}
 static readonly string[] Places={"144.62;-188.38;светофор посреди Prenzlauer Straße","260.255;-357.817;мерцание на парковке REWE","227.115;-347.425;мерцание на парковке REWE",
  "-211.74;125.81;навес","-230.93;33.20;навес","-308.53;58.49;навес","454.88;243.66;навес"};
 // Audit indexes use the full playable extent rather than clipping east/north zones to the old 40×40 grid.
 static float gridX,gridZ;static int gridCount;
 static void InitGrid(Rect[] limits){
  if(limits.Length==0){gridX=gridZ=0;gridCount=0;return;}
  gridX=limits[0].xMin;gridZ=limits[0].yMax;
  foreach(var r in limits){gridX=Mathf.Min(gridX,r.xMin);gridZ=Mathf.Max(gridZ,r.yMax);}
  var cells=new HashSet<Vector2Int>();
  foreach(var r in limits){
   int a=Mathf.FloorToInt((r.xMin-gridX)/25),b=Mathf.CeilToInt((r.xMax-gridX)/25);
   int c=Mathf.FloorToInt((gridZ-r.yMax)/25),d=Mathf.CeilToInt((gridZ-r.yMin)/25);
   for(int x=a;x<b;x++)for(int z=c;z<d;z++)cells.Add(new Vector2Int(x,z));
  }
  gridCount=cells.Count;
 }
 internal static string SquareAt(float x,float z,float minX,float maxZ)=>$"{Mathf.FloorToInt((x-minX)/25):00}-{Mathf.FloorToInt((maxZ-z)/25):00}";
 static List<Finding> found=new List<Finding>();static string summary="";
 Vector2 scroll;string filter="";

 [MenuItem("BASDORF/3. Проверить карту",priority=3)] static void Window(){GetWindow<MapAudit>("Проверка карты").minSize=new Vector2(560,320);}
 void OnGUI(){
  using(new EditorGUILayout.HorizontalScope()){
   if(GUILayout.Button("Запустить проверку",GUILayout.Height(28))){Run();Save("Audit");}
   if(GUILayout.Button("Открыть отчёт",GUILayout.Height(28))&&File.Exists("Audit/audit.md"))EditorUtility.OpenWithDefaultApp("Audit/audit.md");
  }
  EditorGUILayout.HelpBox(summary.Length>0?summary:"Проверяется открытая сцена. Отчёт сохраняется в папку Audit рядом с Assets.",MessageType.Info);
  filter=EditorGUILayout.TextField("Фильтр",filter);scroll=EditorGUILayout.BeginScrollView(scroll);int shown=0;
  foreach(var f in found){
   if(filter.Length>0&&f.kind.IndexOf(filter,StringComparison.OrdinalIgnoreCase)<0&&f.name.IndexOf(filter,StringComparison.OrdinalIgnoreCase)<0)continue;
   if(++shown>400)break;
   using(new EditorGUILayout.HorizontalScope()){
    GUILayout.Label($"{f.kind}   {f.name}   ({f.at.x:F1}; {f.at.y:F1}; {f.at.z:F1})   {f.detail}");
    if(GUILayout.Button("Показать",GUILayout.Width(80))){Selection.activeGameObject=f.go;if(SceneView.lastActiveSceneView)SceneView.lastActiveSceneView.LookAt(f.at,Quaternion.Euler(20,30,0),6);}
   }
  }
  EditorGUILayout.EndScrollView();
 }

 /// <summary>For -executeMethod: opens the scene, checks it, writes Audit/audit.md and audit.csv; exit code 1 when something important was found.</summary>
 public static void Batch(){
  if(!File.Exists(CityBuilder.ScenePath))CityBuilder.Build();
  CityBuilder.OpenAll();Run();Save("Audit");int bad=0;foreach(var f in found)if(f.weight>1)bad++;
  Debug.Log(summary);if(Application.isBatchMode)EditorApplication.Exit(bad>0?1:0);
 }

 // ---- geometry of the scene
 sealed class Part {public int first,count,owner;public bool ground;public List<int> next=new List<int>();}
 static Vector3[] tri,normal,low,high;static int[] owner,partOf;static byte[] sheet;static uint[] look;static readonly List<GameObject> objects=new List<GameObject>();static readonly List<Part> parts=new List<Part>();static BasdorfMap map;
 static void Add(string kind,GameObject go,Vector3 at,string detail,int weight=2){
  if(!map.Inside(at.x,at.z,-5))return;found.Add(new Finding{Square=SquareAt(at.x,at.z,gridX,gridZ),kind=kind,go=go,name=go?go.name:"",at=at,detail=detail,weight=weight});
 }

 /// <summary>Objects of all open scenes: the main scene holds the map, the scenes of the parts hold the houses.</summary>
 static MapObject[] All()=>UnityEngine.Object.FindObjectsByType<MapObject>(FindObjectsSortMode.None);
 public static List<Finding> Run(){
  found=new List<Finding>();objects.Clear();parts.Clear();map=UnityEngine.Object.FindFirstObjectByType<BasdorfMap>();
  if(!map){summary="В открытой сцене нет карты. Сначала BASDORF → Построить карту.";return found;}
  if(All().Length==0){summary="Открыта только главная сцена. Меню BASDORF → Открыть сцену открывает её вместе со всеми участками карты.";return found;}
  InitGrid(map.limits);
  var clock=System.Diagnostics.Stopwatch.StartNew();
  try{
   Step("Собираем геометрию",.05f);Collect();
   Step("Двойные грани",.25f);Doubles();
   Step("Грани в одной плоскости",.35f);Coplanar();
   Step("Висящие части",.55f);Hanging();
   Step("Коллайдеры",.8f);Colliders();
   Step("Дороги, LOD, материалы",.9f);Objects();
   foreach(var p in Places){var q=p.Split(';');Reported(float.Parse(q[0],CultureInfo.InvariantCulture),float.Parse(q[1],CultureInfo.InvariantCulture),q[2]);}
  }finally{EditorUtility.ClearProgressBar();}
  var n=new SortedDictionary<string,int>();var squares=new HashSet<string>();foreach(var f in found){n.TryGetValue(f.kind,out int k);n[f.kind]=k+1;squares.Add(f.Square);}
  var text=new StringBuilder($"Проверено объектов: {objects.Count}, треугольников: {owner.Length}, квадратов 25×25 м в игровой области: {gridCount}, время {clock.Elapsed.TotalSeconds:F0} с. Замечаний: {found.Count} в {squares.Count} квадратах.");
  foreach(var e in n)text.Append($"\n{e.Key}: {e.Value}");summary=text.ToString();return found;
 }
 static void Step(string text,float share){if(!Application.isBatchMode)EditorUtility.DisplayProgressBar("Проверка карты",text,share);else Debug.Log($"{DateTime.Now:HH:mm:ss} {text}");}

 // solid faces and trim of every MapObject except plants; decals lie in front of their wall on purpose
 static void Collect(){
  var t=new List<Vector3>();var o=new List<int>();var k=new List<byte>();var v=new List<Vector3>();var ix=new List<int>();var looks=new List<uint>();var kinds=new List<Vector2>();var colours=new List<Color32>();
  foreach(var info in All()){
   if(info.kind=="tree")continue;
   int id=objects.Count;objects.Add(info.gameObject);var group=info.GetComponent<LODGroup>();
   IEnumerable<Renderer> list=group?(IEnumerable<Renderer>)group.GetLODs()[0].renderers:info.GetComponentsInChildren<MeshRenderer>();
   foreach(var r in list){
    var f=r?r.GetComponent<MeshFilter>():null;if(!f||!f.sharedMesh)continue;var m=f.sharedMesh;m.GetVertices(v);m.GetUVs(1,kinds);m.GetColors(colours);var to=f.transform.localToWorldMatrix;for(int i=0;i<v.Count;i++)v[i]=to.MultiplyPoint3x4(v[i]);
    for(int s=0;s<m.subMeshCount;s++){
     var material=s<r.sharedMaterials.Length?r.sharedMaterials[s]:null;byte kind=(byte)(material&&material.name=="Decals"?1:material&&material.name=="Cutouts"?2:0);
     m.GetTriangles(ix,s);for(int i=0;i<ix.Count;i+=3){t.Add(v[ix[i]]);t.Add(v[ix[i+1]]);t.Add(v[ix[i+2]]);o.Add(id);k.Add(kind);
       int c=ix[i];looks.Add(c<kinds.Count&&c<colours.Count?(uint)(kinds[c].x+.5f)<<24|(uint)colours[c].r<<16|(uint)colours[c].g<<8|colours[c].b:0);}
    }
   }
  }
  tri=t.ToArray();owner=o.ToArray();sheet=k.ToArray();look=looks.ToArray();partOf=new int[owner.Length];
  int n=owner.Length;normal=new Vector3[n];low=new Vector3[n];high=new Vector3[n];
  for(int i=0;i<n;i++){Vector3 a=tri[i*3],b=tri[i*3+1],c=tri[i*3+2];normal[i]=Vector3.Cross(b-a,c-a).normalized;low[i]=Vector3.Min(a,Vector3.Min(b,c));high[i]=Vector3.Max(a,Vector3.Max(b,c));}
  // connected parts: triangles of one object that share a corner
  int first=0;while(first<owner.Length){int end=first;while(end<owner.Length&&owner[end]==owner[first])end++;Split(first,end);first=end;}
 }
 static void Split(int first,int end){
  int n=end-first;var up=new int[n];for(int i=0;i<n;i++)up[i]=i;
  int Root(int a){while(up[a]!=a){up[a]=up[up[a]];a=up[a];}return a;}
  var at=new Dictionary<Vector3Int,int>();
  for(int i=0;i<n;i++)for(int c=0;c<3;c++){
   var key=Vector3Int.RoundToInt(tri[(first+i)*3+c]*250);if(at.TryGetValue(key,out int j)){int a=Root(i),b=Root(j);if(a!=b)up[a]=b;}else at[key]=i;
  }
  var id=new Dictionary<int,int>();
  for(int i=0;i<n;i++){int r=Root(i);if(!id.TryGetValue(r,out int p)){p=id[r]=parts.Count;parts.Add(new Part{first=first+i,owner=owner[first]});}partOf[first+i]=p;parts[p].count++;}
 }
 // not a<<32|b: .NET would hash all neighbouring pairs to the same few values
 static long Key(int a,int b)=>a*2147483659L+b;
 static Vector3 Middle(int t)=>(tri[t*3]+tri[t*3+1]+tri[t*3+2])/3;

 static void Doubles(){
  var seen=new HashSet<(Vector3Int,Vector3Int,Vector3Int,int)>();var count=new Dictionary<int,(int n,Vector3 at)>();
  for(int t=0;t<owner.Length;t++){
   var a=Vector3Int.RoundToInt(tri[t*3]*400);var b=Vector3Int.RoundToInt(tri[t*3+1]*400);var c=Vector3Int.RoundToInt(tri[t*3+2]*400);if(a==b||b==c||a==c)continue;
   while(Less(b,a)||Less(c,a)){var q=a;a=b;b=c;c=q;}                                   // same corners in the same turning direction
   if(!seen.Add((a,b,c,sheet[t]))){count.TryGetValue(owner[t],out var e);count[owner[t]]=(e.n+1,Middle(t));}
  }
  foreach(var e in count)Add("двойные грани",objects[e.Key],e.Value.at,e.Value.n+" треугольников");
 }
 static bool Less(Vector3Int a,Vector3Int b)=>a.x!=b.x?a.x<b.x:a.y!=b.y?a.y<b.y:a.z<b.z;

 /// <summary>Finds triangles near a point: small ones in cells of 0.4 m, large ones in cells of 1.6 m, so that bicycles and lettering stay fast.</summary>
 sealed class Grid {
  const float Large=1.6f,Small=.4f;
  public readonly Dictionary<Vector3Int,List<int>> large=new Dictionary<Vector3Int,List<int>>(),small=new Dictionary<Vector3Int,List<int>>();public readonly List<int> little=new List<int>();
  public Grid(Func<int,bool> take,float margin){
   for(int t=0;t<owner.Length;t++){
    if(normal[t]==Vector3.zero||!take(t))continue;var e=high[t]-low[t];
    if(Mathf.Max(e.x,Mathf.Max(e.y,e.z))<.8f){little.Add(t);Put(small,t,Small,margin);}else Put(large,t,Large,margin);
   }
  }
  static void Put(Dictionary<Vector3Int,List<int>> h,int t,float cell,float margin){
   var n=normal[t];float d=Vector3.Dot(n,tri[t*3]),reach=(Mathf.Abs(n.x)+Mathf.Abs(n.y)+Mathf.Abs(n.z))*cell*.5f+margin;var m=new Vector3(margin,margin,margin);
   var lo=Vector3Int.FloorToInt((low[t]-m)/cell);var hi=Vector3Int.FloorToInt((high[t]+m)/cell);
   for(int x=lo.x;x<=hi.x;x++)for(int y=lo.y;y<=hi.y;y++)for(int z=lo.z;z<=hi.z;z++){
    if(Mathf.Abs(Vector3.Dot(n,new Vector3(x+.5f,y+.5f,z+.5f)*cell)-d)>reach)continue;var key=new Vector3Int(x,y,z);if(!h.TryGetValue(key,out var l))h[key]=l=new List<int>();l.Add(t);
   }
  }
  public List<int> LargeAt(Vector3 v)=>large.TryGetValue(Vector3Int.FloorToInt(v/Large),out var l)?l:null;
  public List<int> SmallAt(Vector3 v)=>small.TryGetValue(Vector3Int.FloorToInt(v/Small),out var l)?l:null;
  public static Vector3Int LargeCell(Vector3 v)=>Vector3Int.FloorToInt(v/Large);
 }
 /// <summary>Overlapping faces that look the same way and lie less than 8 mm apart flicker.</summary>
 static void Coplanar(){
  var g=new Grid(t=>sheet[t]==0,.005f);var seen=new HashSet<long>();var sum=new Dictionary<(int,int),(int n,float area,Vector3 at)>();
  void Pair(int p,int q){
   Vector3 n=normal[p],o=tri[p*3];if(Vector3.Dot(n,normal[q])<.9994f||Mathf.Abs(Vector3.Dot(n,tri[q*3]-o))>.008f)return;
   Vector3 a=low[p],b=high[p],c=low[q],d=high[q];if(c.x>b.x||d.x<a.x||c.y>b.y+.008f||d.y<a.y-.008f||c.z>b.z||d.z<a.z)return;
   if(Mathf.Abs(Vector3.Dot(n,tri[q*3+1]-o))>.008f||Mathf.Abs(Vector3.Dot(n,tri[q*3+2]-o))>.008f)return;
   int e=Mathf.Min(p,q),f=Mathf.Max(p,q);if(!seen.Add(Key(e,f)))return;float area=Overlap(e,f,normal[e]);if(area<.012f)return;if(owner[e]==owner[f]&&look[e]==look[f])return;     // same paint on the same thing: nothing to see
   var key=(owner[e],owner[f]);sum.TryGetValue(key,out var r);sum[key]=(r.n+1,r.area+area,Middle(e));
  }
  foreach(var h in new[]{g.large,g.small})foreach(var l in h.Values)for(int i=0;i<l.Count;i++)for(int j=i+1;j<l.Count;j++)Pair(l[i],l[j]);
  foreach(int t in g.little){
   var lo=Grid.LargeCell(low[t]);var hi=Grid.LargeCell(high[t]);
   for(int x=lo.x;x<=hi.x;x++)for(int y=lo.y;y<=hi.y;y++)for(int z=lo.z;z<=hi.z;z++)if(g.large.TryGetValue(new Vector3Int(x,y,z),out var l))foreach(int q in l)Pair(t,q);
  }
  foreach(var e in sum)Add("мерцание",objects[e.Key.Item1],e.Value.at,$"{e.Value.n} пар граней в одной плоскости, {e.Value.area:F2} м², с «{objects[e.Key.Item2].name}»",e.Value.area>.3f?3:2);
 }
 static float Overlap(int a,int b,Vector3 n){
  Vector3 u=Vector3.Cross(n,Mathf.Abs(n.y)<.9f?Vector3.up:Vector3.right).normalized,w=Vector3.Cross(n,u),o=tri[a*3];Vector2 P(Vector3 v)=>new Vector2(Vector3.Dot(v-o,u),Vector3.Dot(v-o,w));
  var p=new List<Vector2>{P(tri[a*3]),P(tri[a*3+1]),P(tri[a*3+2])};var c=new[]{P(tri[b*3]),P(tri[b*3+1]),P(tri[b*3+2])};if(Side(c[0],c[1],c[2])<0){var q=c[1];c[1]=c[2];c[2]=q;}
  for(int e=0;e<3&&p.Count>0;e++){
   Vector2 s=c[e],t=c[(e+1)%3];var r=new List<Vector2>();
   for(int i=0;i<p.Count;i++){Vector2 x=p[i],y=p[(i+1)%p.Count];float dx=Side(s,t,x),dy=Side(s,t,y);if(dx>=0)r.Add(x);if(dx>=0!=dy>=0)r.Add(x+(y-x)*(dx/(dx-dy)));}p=r;
  }
  float area=0;for(int i=0;i<p.Count;i++){Vector2 x=p[i],y=p[(i+1)%p.Count];area+=x.x*y.y-y.x*x.y;}return Mathf.Abs(area)*.5f;
 }
 static float Side(Vector2 a,Vector2 b,Vector2 p)=>(b.x-a.x)*(p.y-a.y)-(b.y-a.y)*(p.x-a.x);

 /// <summary>A part is carried when it reaches the ground or comes within 12 cm of a part that is carried.</summary>
 static void Hanging(){
  const float gap=.12f;
  for(int t=0;t<owner.Length;t++)if(!parts[partOf[t]].ground)for(int c=0;c<3;c++){var v=tri[t*3+c];if(v.y<map.Terrain(v.x,v.z)+gap){parts[partOf[t]].ground=true;break;}}
  var loose=new Grid(t=>!parts[partOf[t]].ground,gap);var all=new Grid(t=>true,gap);var links=new HashSet<long>();var probe=new Vector3[7];
  for(int t=0;t<owner.Length;t++){
   int p=partOf[t];Vector3 a=tri[t*3],b=tri[t*3+1],c=tri[t*3+2],e=high[t]-low[t];int probes=Mathf.Max(e.x,Mathf.Max(e.y,e.z))<.2f?3:7;
   probe[0]=a;probe[1]=b;probe[2]=c;probe[3]=(a+b)*.5f;probe[4]=(b+c)*.5f;probe[5]=(c+a)*.5f;probe[6]=(a+b+c)/3;
   for(int k=0;k<probes;k++){var h=parts[p].ground?loose:all;Touch(p,probe[k],h.SmallAt(probe[k]),links,gap);Touch(p,probe[k],h.LargeAt(probe[k]),links,gap);}
  }
  Crossing(all,links,gap);
  var sum=new Dictionary<int,(int n,Vector3 at)>();foreach(var p in parts)if(!p.ground){sum.TryGetValue(p.owner,out var e);sum[p.owner]=(e.n+1,Middle(p.first));}
  foreach(var e in sum)Add("висит в воздухе",objects[e.Key],e.Value.at,$"{e.Value.n} частей без опоры, {e.Value.at.y-map.Terrain(e.Value.at.x,e.Value.at.z):F2} м над землёй",3);
 }
 /// <summary>Second look at what still hangs: edges in steps of 15 cm, both ways. Finds faces that pass through each other, such as a chimney in a roof.</summary>
 static void Crossing(Grid all,HashSet<long> links,float gap){
  var cells=new HashSet<Vector3Int>();var m=new Vector3(gap,gap,gap);
  for(int t=0;t<owner.Length;t++)if(!parts[partOf[t]].ground)foreach(var k in Cells(low[t]-m,high[t]+m))cells.Add(k);
  if(cells.Count==0)return;
  var hanging=new HashSet<int>();for(int t=0;t<owner.Length;t++)if(!parts[partOf[t]].ground)hanging.Add(partOf[t]);
  var left=new Grid(t=>hanging.Contains(partOf[t]),gap);
  for(int t=0;t<owner.Length;t++){
   int p=partOf[t];bool near=false;foreach(var k in Cells(low[t],high[t]))if(cells.Contains(k)){near=true;break;}if(!near)continue;
   var h=hanging.Contains(p)?all:left;
   for(int c=0;c<3;c++){
    Vector3 a=tri[t*3+c],d=tri[t*3+(c+1)%3]-a;int n=Mathf.Clamp(Mathf.CeilToInt(d.magnitude/.15f),1,400);
    for(int i=0;i<=n;i++){var v=a+d*((float)i/n);Touch(p,v,h.SmallAt(v),links,gap);Touch(p,v,h.LargeAt(v),links,gap);}
   }
  }
 }
 static IEnumerable<Vector3Int> Cells(Vector3 a,Vector3 b){
  var lo=Grid.LargeCell(a);var hi=Grid.LargeCell(b);for(int x=lo.x;x<=hi.x;x++)for(int y=lo.y;y<=hi.y;y++)for(int z=lo.z;z<=hi.z;z++)yield return new Vector3Int(x,y,z);
 }
 static void Touch(int p,Vector3 v,List<int> near,HashSet<long> links,float gap){
  if(near==null)return;
  foreach(int q in near){
   int o=partOf[q];if(o==p||parts[o].ground&&parts[p].ground)continue;Vector3 a=low[q],b=high[q];
   if(a.x>v.x+gap||b.x<v.x-gap||a.y>v.y+gap||b.y<v.y-gap||a.z>v.z+gap||b.z<v.z-gap)continue;
   long key=Key(Mathf.Min(p,o),Mathf.Max(p,o));if(links.Contains(key)||Distance(v,tri[q*3],tri[q*3+1],tri[q*3+2])>gap*gap)continue;
   links.Add(key);parts[p].next.Add(o);parts[o].next.Add(p);if(parts[p].ground||parts[o].ground)Carry(parts[p].ground?o:p);
  }
 }
 static void Carry(int p){
  var todo=new Stack<int>();parts[p].ground=true;todo.Push(p);
  while(todo.Count>0)foreach(int o in parts[todo.Pop()].next)if(!parts[o].ground){parts[o].ground=true;todo.Push(o);}
 }
 // squared distance of a point to a triangle
 static float Distance(Vector3 p,Vector3 a,Vector3 b,Vector3 c){
  Vector3 ab=b-a,ac=c-a,ap=p-a;float d1=Vector3.Dot(ab,ap),d2=Vector3.Dot(ac,ap);if(d1<=0&&d2<=0)return ap.sqrMagnitude;
  Vector3 bp=p-b;float d3=Vector3.Dot(ab,bp),d4=Vector3.Dot(ac,bp);if(d3>=0&&d4<=d3)return bp.sqrMagnitude;
  float vc=d1*d4-d3*d2;if(vc<=0&&d1>=0&&d3<=0)return (p-(a+ab*(d1/(d1-d3)))).sqrMagnitude;
  Vector3 cp=p-c;float d5=Vector3.Dot(ab,cp),d6=Vector3.Dot(ac,cp);if(d6>=0&&d5<=d6)return cp.sqrMagnitude;
  float vb=d5*d2-d1*d6;if(vb<=0&&d2>=0&&d6<=0)return (p-(a+ac*(d2/(d2-d6)))).sqrMagnitude;
  float va=d3*d6-d5*d4;if(va<=0&&d4-d3>=0&&d5-d6>=0)return (p-(b+(c-b)*((d4-d3)/(d4-d3+d5-d6)))).sqrMagnitude;
  float q=1/(va+vb+vc);return (p-(a+ab*(vb*q)+ac*(vc*q))).sqrMagnitude;
 }

 static Bounds Around(GameObject g){
  bool any=false;var b=new Bounds(g.transform.position,Vector3.zero);var l=g.GetComponent<LODGroup>();IEnumerable<Renderer> list=l&&l.lodCount>0?(IEnumerable<Renderer>)l.GetLODs()[0].renderers:g.GetComponentsInChildren<MeshRenderer>();
  foreach(var r in list)if(r){if(any)b.Encapsulate(r.bounds);else{b=r.bounds;any=true;}}return b;
 }
 static void Colliders(){
  var solid=new HashSet<string>{"building","structure","furniture","signal","lamp","car","train"};
  foreach(var info in All()){
   var g=info.gameObject;var b=Around(g);var list=g.GetComponentsInChildren<Collider>();float ground=map.Terrain(b.center.x,b.center.z);
   if(list.Length==0){if(solid.Contains(info.kind)&&b.max.y>ground+.55f&&b.min.y<ground+1.6f&&Mathf.Max(b.size.x,b.size.z)>.12f)Add("нет коллайдера",g,b.center,$"{info.kind}, {b.size.x:F1}×{b.size.y:F1}×{b.size.z:F1} м");continue;}
   foreach(var c in list){
    var q=c.bounds;float top=q.max.y-b.max.y,side=Mathf.Max(b.min.x-q.min.x,q.max.x-b.max.x,Mathf.Max(b.min.z-q.min.z,q.max.z-b.max.z));
    // a shed closes the slot to the next wall when it is narrower than a person (finish.py, slots), and one closed pocket: nobody can walk there
    if(top>.35f||side>(g.name.StartsWith("Schuppen")?.85f:.45f))Add("коллайдер больше модели",g,q.center,$"{c.GetType().Name}: выше на {Mathf.Max(0,top):F2} м, шире на {Mathf.Max(0,side):F2} м");
   }
  }
 }
 static void Objects(){
  var infos=All();var road=new Dictionary<int,Vector3>();
  for(int t=0;t<owner.Length;t++){
   string kind=objects[owner[t]].GetComponent<MapObject>().kind;if(kind=="marking"||kind=="rail"||kind=="train"||kind=="car"||kind=="cars"||road.ContainsKey(owner[t]))continue;
   var p=Middle(t);float y=p.y-map.Terrain(p.x,p.z);if(y>.3f&&y<2.1f&&map.StreetDistance(p.x,p.z)<-.4f)road[owner[t]]=p;   // name plates hang higher and do no harm
  }
  foreach(var e in road)Add("на проезжей части",objects[e.Key],e.Value,"высота "+(e.Value.y-map.Terrain(e.Value.x,e.Value.z)).ToString("F2")+" м",3);
  foreach(var info in infos){
   var g=info.gameObject;var p=g.transform.position;var lod=g.GetComponent<LODGroup>();var all=g.GetComponentsInChildren<MeshRenderer>();
   if(info.kind=="tree"&&map.StreetDistance(p.x,p.z)<-.3f)Add("на проезжей части",g,p,"дерево",3);
   if(all.Length>0&&!lod)Add("LOD",g,p,"нет LOD Group");
   if(lod){
    var inside=new HashSet<Renderer>();foreach(var l in lod.GetLODs())foreach(var r in l.renderers){if(!r)Add("LOD",g,p,"пустая ссылка в LOD Group");else inside.Add(r);}
    foreach(var r in all)if(!inside.Contains(r))Add("LOD",g,p,"часть «"+r.name+"» не входит в LOD Group и исчезает отдельно");
   }
   foreach(var r in all){foreach(var m in r.sharedMaterials)if(!m||!m.shader||!m.shader.isSupported||m.shader.name=="Hidden/InternalErrorShader"){Add("материал",g,p,"нет материала или шейдер не работает");break;}}
   var s=g.transform.lossyScale;if(s.x<=0||s.y<=0||s.z<=0||Mathf.Max(s.x,s.y,s.z)>4)Add("масштаб",g,p,s.ToString("F2"));
   var b=Around(g);if(all.Length>0&&info.kind!="marking"&&b.max.y<map.Terrain(b.center.x,b.center.z)-.02f)Add("под землёй",g,b.center,$"верх на {map.Terrain(b.center.x,b.center.z)-b.max.y:F2} м ниже земли");
  }
 }
 static void Reported(float x,float z,string what){
  float y=map.Terrain(x,z);foreach(var c in Physics.OverlapCapsule(new Vector3(x,y+.7f,z),new Vector3(x,y+2.2f,z),.3f,1<<BasdorfMap.Layer)){
   if(what.StartsWith("светофор"))Add("на проезжей части",c.gameObject,new Vector3(x,y,z),"место из отчёта тестировщика: "+what,3);
  }
 }

 public static void Save(string folder){
  Directory.CreateDirectory(folder);var c=CultureInfo.InvariantCulture;var csv=new StringBuilder("square;x;y;z;kind;object;detail;weight\n");
  found.Sort((a,b)=>b.weight!=a.weight?b.weight.CompareTo(a.weight):string.CompareOrdinal(a.Square,b.Square));
  foreach(var f in found)csv.AppendLine(string.Format(c,"{0};{1:F2};{2:F2};{3:F2};{4};{5};{6};{7}",f.Square,f.at.x,f.at.y,f.at.z,f.kind,f.name.Replace(';',','),f.detail.Replace(';',','),f.weight));
  File.WriteAllText(folder+"/audit.csv",csv.ToString(),new UTF8Encoding(true));
  var md=new StringBuilder("# Проверка карты\n\n"+DateTime.Now.ToString("yyyy-MM-dd HH:mm")+", Unity "+Application.unityVersion+"\n\n"+summary.Replace("\n","  \n")+"\n\n| Квадрат | Место X / Y / Z | Вид | Объект | Подробности |\n|---|---|---|---|---|\n");
  foreach(var f in found)md.AppendLine(string.Format(c,"| {0} | {1:F1} / {2:F1} / {3:F1} | {4} | {5} | {6} |",f.Square,f.at.x,f.at.y,f.at.z,f.kind,f.name,f.detail));
  File.WriteAllText(folder+"/audit.md",md.ToString(),new UTF8Encoding(false));
 }

 /// <summary>Pictures of fixed places for comparison before and after a change; needs a graphics card.</summary>
 [MenuItem("BASDORF/Снять контрольные виды",priority=30)]
 public static void Pictures(){
  map=UnityEngine.Object.FindFirstObjectByType<BasdorfMap>();if(!map)return;Directory.CreateDirectory("Audit/views");
  var go=new GameObject("Audit camera");var cam=go.AddComponent<Camera>();cam.fieldOfView=62;cam.farClipPlane=1300;cam.nearClipPlane=.12f;cam.allowHDR=false;var rt=new RenderTexture(1280,720,24,RenderTextureFormat.ARGB32,RenderTextureReadWrite.sRGB){antiAliasing=4};var t=new Texture2D(1280,720,TextureFormat.RGB24,false);
  try{
   cam.targetTexture=rt;int n=0;
   foreach(var line in File.ReadAllLines("Assets/Editor/views.csv")){
    var q=line.Split(';');if(q.Length<5||!float.TryParse(q[1],NumberStyles.Float,CultureInfo.InvariantCulture,out float x))continue;float F(int i)=>float.Parse(q[i],CultureInfo.InvariantCulture);
    go.transform.SetPositionAndRotation(new Vector3(x,map.Terrain(x,F(2))+1.7f,F(2)),Quaternion.Euler(F(4),F(3),0));cam.Render();RenderTexture.active=rt;t.ReadPixels(new Rect(0,0,1280,720),0,0);t.Apply();File.WriteAllBytes("Audit/views/"+q[0]+".png",t.EncodeToPNG());n++;
   }
   Debug.Log($"BASDORF: {n} pictures in Audit/views");
  }finally{RenderTexture.active=null;cam.targetTexture=null;rt.Release();DestroyImmediate(go);DestroyImmediate(t);DestroyImmediate(rt);}
 }
}
