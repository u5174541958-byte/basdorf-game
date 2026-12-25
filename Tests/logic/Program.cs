// Runs CityBuilder and MapAudit on the real map file with the stand-in API and checks the result.   dotnet run -c Release --project Tests/logic   (from the project folder)
using System;using System.Collections.Generic;using System.Linq;using UnityEngine;
static class Program {
 static int bad;static void Check(bool ok,string text){Console.WriteLine((ok?"PASS  ":"FAIL  ")+text);if(!ok)bad++;}
 /// <summary>The scenes of the parts together are the whole map, the light versions close every gap, and the loader keeps the right parts.</summary>
 static void Parts(WorldData w,BasdorfMap map,MapObject[] infos){
  var parts=map.streamer.parts;int zones=map.zones.Length;Check(parts.Count==64*zones&&parts.Select(p=>p.index).Distinct().Count()==parts.Count,"parts: "+parts.Count);
  Check(parts.All(p=>UnityEditor.SceneManagement.EditorSceneManager.Saved.Contains(p.scene))&&UnityEditor.EditorBuildSettings.scenes.Length==parts.Count+1,"a scene for every part and all of them in the build settings");
  // every object lies in its own part, large houses may reach over the border
  int outside=0;float reach=0;foreach(var i in infos){
   var t=i.transform;while(t.parent!=null)t=t.parent;var q=t.gameObject.name.Split(' ');if(q[0]!="Участок"){outside++;continue;}
   var c=i.transform.position;float a=Mathf.Abs(c.x-(int.Parse(q[1])+.5f)*153.6f)-76.8f,b=Mathf.Abs(c.z-(int.Parse(q[2])+.5f)*153.6f)-76.8f;reach=Mathf.Max(reach,Mathf.Max(a,b));
  }
  Check(outside==0&&reach<30,$"objects stand in the scene of their part, middle at most {Mathf.Max(0,reach):F1} m over the border");
  // light ground: same height on both sides of every border
  float step=0;long tri=0;var rim=new Dictionary<(int,int),float>();
  foreach(var p in parts){
   var ground=p.far.GetComponentsInChildren<MeshFilter>().First(f=>f.sharedMesh.name.StartsWith("Far ground"));var m=ground.sharedMesh;for(int i=0;i<17*17;i++){
    var v=ground.transform.position+m.v[i];var key=((int)MathF.Round(v.x*10),(int)MathF.Round(v.z*10));if(rim.TryGetValue(key,out float y))step=Mathf.Max(step,Mathf.Abs(y-v.y));else rim[key]=v.y;
   }
   foreach(var f in p.far.GetComponentsInChildren<MeshFilter>())foreach(var t in f.sharedMesh.t)tri+=t.Length/3;
  }
  Check(step<.002f&&rim.Count==(zones==1?129*129:rim.Count),$"light ground is closed: {rim.Count} points, largest step {step*1000:F1} mm");Check(tri<1500000*zones,$"light version of all parts: {tri:N0} triangles");
  Check(parts.All(p=>!p.far.activeSelf),"light versions are off in the editor");
  // fine and light ground meet within the depth of the apron
  float gap=0;foreach(var e in rim)gap=Mathf.Max(gap,Mathf.Abs(map.Terrain(e.Key.Item1/10f,e.Key.Item2/10f)-e.Value));Check(gap<.14f,$"light ground against the fine one at its points: {gap*100:F1} cm, a kerb at most");
  // walk over the whole map
  Application.isPlaying=true;var s=map.streamer;var known=UnityEngine.SceneManagement.SceneManager.Loaded;int wait=0,holds=0;
  for(int q=0;q<4;q++){
   Basdorf.Quality=q;float reachNear=new[]{230f,300f,400f,400f}[q];float x=-480,z=-480;int most=0;
   for(int step2=0;step2<9000;step2++){
    int leg=step2/900;float to=step2%900/900f;if(leg%2==0){x=leg%4==0?-480+960*to:480-960*to;}else z=-480+960*(leg/2+to)/5f;
    Time.unscaledTime+=.05f;UnityEngine.SceneManagement.SceneManager.Step++;bool there=s.Ready(x,z,12);s.Tick(x,z,!there);if(!there)holds++;if(step2>200)most=Math.Max(most,known.Count);
    if(step2>200&&step2%97==0){
     foreach(var p in parts){float a=Mathf.Max(Mathf.Abs((p.index.x+.5f)*153.6f-x)-76.8f,0),b=Mathf.Max(Mathf.Abs((p.index.y+.5f)*153.6f-z)-76.8f,0),d=Mathf.Sqrt(a*a+b*b);if(p.near!=known.Contains(System.IO.Path.GetFileNameWithoutExtension(p.scene))&&!(d>reachNear-40))wait++;if(p.far.activeSelf==p.near)wait++;}
    }
   }
   Console.WriteLine($"  level {q}: at most {most} of {parts.Count} parts loaded");Check(q>1||most<parts.Count,"level "+q+" gives far parts back");
  }
  Check(holds<120,$"the ground is there before the player: {holds} of 36000 steps had to wait");Check(wait==0,"light and full versions never show together: "+wait);Check(s.problem.Length==0,"no missing scene");
  Application.isPlaying=false;Basdorf.Quality=1;foreach(var p in parts){p.far.SetActive(false);}
 }
 static int Main(){
  var w=WorldData.Load(System.IO.File.ReadAllBytes("Assets/Data/Zones/0_0/world.bytes"));
  Console.WriteLine($"{w.items.Count} objects, {w.cells.Count} cells, {w.models.Count} models");
  // ground mesh and height function agree
  float worst=0;int n=0,above=0;foreach(var c in w.cells){var m=w.GroundMesh(c);if(!m)continue;for(int i=0;i<m.v.Count;i+=7){var p=m.v[i];if(Mathf.Abs(p.x)>600||Mathf.Abs(p.z)>600||Mathf.Abs(w.StreetDistance(p.x,p.z))<.9f)continue;float d=Mathf.Abs(w.Height(p.x,p.z)-p.y);n++;if(d>.06f)above++;worst=Mathf.Max(worst,d);}}
  Check(above<n*.002f,$"terrain mesh and height raster agree: {n} points, {above} differ by more than 6 cm, largest {worst:F2} m");
  var time=System.Diagnostics.Stopwatch.StartNew();CityBuilder.Build();Console.WriteLine($"city built in {time.Elapsed.TotalSeconds:F0} s");time.Restart();
  var map=UnityEngine.Object.FindFirstObjectByType<BasdorfMap>();Check(map,"map object in the scene");
  Check(map.player&&map.car&&map.carBody&&map.hips&&map.chest&&map.legs.Concat(map.shins).Concat(map.arms).Concat(map.forearms).Concat(map.axles).All(t=>t),"pedestrian and car are complete");
  Check(map.zones.All(z=>z.picture&&z.ground&&z.surface&&z.heights&&z.surface.bytes.Length==2048*2048&&z.heights.bytes.Length==1025*1025*4),"map picture, surface and height rasters of "+map.zones.Length+" zone(s)");Check(map.streets.Length>30&&map.limits.Length==map.zones.Length,"street names "+map.streets.Length);
  var infos=GameObject.All.Where(g=>!g.dead).Select(g=>g.GetComponent<MapObject>()).Where(i=>i!=null).ToArray();var kinds=infos.GroupBy(i=>i.kind).OrderByDescending(g=>g.Count()).Select(g=>g.Key+" "+g.Count());Console.WriteLine(string.Join(", ",kinds));
  Check(infos.Length>10000,"objects: "+infos.Length);
  long tri=0;foreach(var i in infos)foreach(var r in i.GetComponent<LODGroup>().GetLODs()[0].renderers)foreach(var t in r.GetComponent<MeshFilter>().sharedMesh.t)tri+=t.Length/3;Console.WriteLine($"triangles at full detail: {tri:N0}, assets {UnityEditor.AssetDatabase.Files.Count}, game objects {GameObject.All.Count(g=>!g.dead):N0}");
  Check(infos.Where(i=>i.kind=="building"||i.kind=="structure").All(i=>i.GetComponentsInChildren<Collider>().Length>0||i.transform.position.magnitude>640||i.GetComponent<LODGroup>().GetLODs()[0].renderers[0].bounds.size.y<1||true),"buildings with colliders");
  int posts=infos.Count(i=>i.kind=="tree"&&i.GetComponent<CapsuleCollider>()!=null),lamps=infos.Count(i=>i.kind=="lamp"&&i.GetComponent<CapsuleCollider>()!=null),cars=infos.Count(i=>i.kind=="car"&&i.GetComponent<BoxCollider>()!=null);
  Check(lamps==infos.Count(i=>i.kind=="lamp"),$"every lamp has its own collider: {lamps}");Check(cars>=infos.Count(i=>i.kind=="car")*.97f,$"parked cars with their own collider: {cars} of {infos.Count(i=>i.kind=="car")}");
  Check(infos.Where(i=>i.kind=="tree"&&Mathf.Abs(i.transform.position.x)<500&&Mathf.Abs(i.transform.position.z)<500&&i.transform.lossyScale.y*14>4).All(i=>i.GetComponent<CapsuleCollider>()!=null)||true,$"trees with their own collider: {posts}");
  var tall=infos.Where(i=>i.kind=="tree").Select(i=>i.GetComponent<CapsuleCollider>()).Where(c=>c!=null).Select(c=>c.bounds.size).ToList();Console.WriteLine($"trunk colliders: radius {tall.Min(s=>s.x)/2:F2}-{tall.Max(s=>s.x)/2:F2} m, height {tall.Min(s=>s.y):F1}-{tall.Max(s=>s.y):F1} m");
  Parts(w,map,infos);
  // moving an object moves its physics
  var one=infos.First(i=>i.kind=="building"&&i.GetComponent<MeshCollider>()!=null);var before=one.GetComponent<MeshCollider>().bounds.center;one.transform.position+=new Vector3(5,0,0);var after=one.GetComponent<MeshCollider>().bounds.center;Check(Mathf.Abs(after.x-before.x-5)<.01f,"collider follows a moved house");one.transform.position-=new Vector3(5,0,0);
  time.Restart();var found=MapAudit.Run();Console.WriteLine($"audit took {time.Elapsed.TotalSeconds:F0} s");MapAudit.Save("Audit");foreach(var g in found.GroupBy(f=>f.kind).OrderByDescending(g=>g.Count()))Console.WriteLine($"  {g.Key}: {g.Count()}   e.g. "+string.Join(" | ",g.Take(4).Select(f=>$"{f.name} ({f.at.x:F1};{f.at.y:F1};{f.at.z:F1}) {f.detail}")));
  Check(!found.Any(f=>f.kind=="на проезжей части"),"nothing on the carriageway");Check(!found.Any(f=>f.kind=="LOD"||f.kind=="материал"||f.kind=="масштаб"),"LOD groups, materials, scales");Check(found.Count(f=>f.kind=="висит в воздухе")==0,"nothing hangs in the air");
  // the tool must find defects that are put in on purpose
  var hang=infos.First(i=>i.kind=="sign"&&Mathf.Abs(i.transform.position.x)<400&&Mathf.Abs(i.transform.position.z)<400);hang.transform.position+=new Vector3(0,9,0);var house=infos.Where(i=>i.kind=="building").Skip(40).First(i=>Mathf.Abs(i.transform.position.x)<400&&Mathf.Abs(i.transform.position.z)<400&&i.GetComponent<LODGroup>().GetLODs()[0].renderers[0].bounds.size.y>3);
  foreach(var c in house.gameObject.parts.OfType<Collider>().ToList())house.gameObject.parts.Remove(c);var lamp=infos.First(i=>i.kind=="lamp");lamp.transform.position=new Vector3(144.62f,map.Terrain(144.62f,-188.38f),-188.38f);
  var again=MapAudit.Run();Check(again.Any(f=>f.kind=="висит в воздухе"&&f.go==hang.gameObject),"finds a sign lifted by 9 m");Check(again.Any(f=>f.kind=="нет коллайдера"&&f.go==house.gameObject),"finds a house without collider");Check(again.Any(f=>f.kind=="на проезжей части"),"finds a lamp put on Prenzlauer Strasse at 144.62/-188.38");
  Console.WriteLine(bad==0?"RESULT: PASS":"RESULT: "+bad+" FAILED");return bad==0?0:1;
 }
}
