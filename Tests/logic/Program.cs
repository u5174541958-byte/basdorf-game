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
  float step=0;long tri=0;var rim=new Dictionary<(int,int),float>();var expectedGrid=new HashSet<(int,int)>();
  foreach(var p in parts){
   for(int a=0;a<=16;a++)for(int b=0;b<=16;b++)expectedGrid.Add((p.index.x*16+a,p.index.y*16+b));
   var ground=p.far.GetComponentsInChildren<MeshFilter>().First(f=>f.sharedMesh.name.StartsWith("Far ground"));var m=ground.sharedMesh;for(int i=0;i<17*17;i++){
    var v=ground.transform.position+m.v[i];var key=((int)MathF.Round(v.x*10),(int)MathF.Round(v.z*10));if(rim.TryGetValue(key,out float y))step=Mathf.Max(step,Mathf.Abs(y-v.y));else rim[key]=v.y;
   }
   foreach(var f in p.far.GetComponentsInChildren<MeshFilter>())foreach(var t in f.sharedMesh.t)tri+=t.Length/3;
  }
  Check(step<.002f&&rim.Count==expectedGrid.Count,$"light ground is closed: {rim.Count} points, largest step {step*1000:F1} mm");Check(tri<1500000*zones,$"light version of all parts: {tri:N0} triangles");
  Check(parts.All(p=>!p.far.activeSelf),"light versions are off in the editor");
  // fine and light ground meet within the depth of the apron
  float gap=0;foreach(var e in rim)gap=Mathf.Max(gap,Mathf.Abs(map.Terrain(e.Key.Item1/10f,e.Key.Item2/10f)-e.Value));Check(gap<.14f,$"light ground against the fine one at its points: {gap*100:F1} cm, a kerb at most");
  // walk over the whole map
  Application.isPlaying=true;var s=map.streamer;var known=UnityEngine.SceneManagement.SceneManager.Loaded;int wait=0,holds=0;
  for(int q=0;q<4;q++){
   Basdorf.Quality=q;float x=-480,z=-480;int most=0;
   for(int step2=0;step2<9000;step2++){
    int leg=step2/900;float to=step2%900/900f;float minX=map.limits.Min(r=>r.xMin)+20,maxX=map.limits.Max(r=>r.xMax)-20,minZ=map.limits.Min(r=>r.yMin)+20,maxZ=map.limits.Max(r=>r.yMax)-20;
    if(leg%2==0){x=leg%4==0?minX+(maxX-minX)*to:maxX-(maxX-minX)*to;}else z=minZ+(maxZ-minZ)*(leg/2+to)/5f;
    if(!map.Inside(x,z,0))continue;
    Time.unscaledTime+=.05f;UnityEngine.SceneManagement.SceneManager.Step++;bool there=s.Ready(x,z,12);s.Tick(x,z,!there);if(!there)holds++;if(step2>200)most=Math.Max(most,known.Count);
    if(step2>200&&step2%97==0){
     foreach(var p in parts){if(p.work==null&&p.near!=known.Contains(System.IO.Path.GetFileNameWithoutExtension(p.scene)))wait++;if(p.far.activeSelf==p.near)wait++;}
    }
   }
   Console.WriteLine($"  level {q}: at most {most} of {parts.Count} parts loaded");Check(q>1||most<parts.Count,"level "+q+" gives far parts back");
  }
  Check(holds<120,$"the ground is there before the player: {holds} of 36000 steps had to wait");Check(wait==0,"light and full versions never show together: "+wait);Check(s.problem.Length==0,"no missing scene");
  Application.isPlaying=false;Basdorf.Quality=1;foreach(var p in parts){p.far.SetActive(false);}
 }
 static void BoundariesAndStreaming(){
  // Minimal synthetic map: a seam between two rectangles is not an exterior wall.
  var map=new GameObject("synthetic map").AddComponent<BasdorfMap>();
  map.limits=new[]{new Rect(-100,-100,100,200),new Rect(0,-100,100,200)};
  Check(map.Inside(0,0,-2),"a shared edge remains playable with a 2 m safety margin");
  Check(!map.Inside(99,0,-2),"exterior margin keeps the player inside");
  map.limits=new[]{new Rect(-100,-100,100,100),new Rect(0,-100,100,100),new Rect(-100,0,100,100)};
  Check(!map.Inside(-1,-1,-2),"missing diagonal of L-shaped world remains outside");
  map.gameObject.Kill();
  // A diagonal scene intersects a player's safety disk even if the five axial points miss it.
  var stream=new GameObject("synthetic streamer").AddComponent<PartStreamer>();
  for(int x=0;x<2;x++)for(int z=0;z<2;z++){
   string name="regression_"+x+"_"+z;
   stream.parts.Add(new PartStreamer.Part{index=new Vector2Int(x,z),scene=name+".unity",far=new GameObject(name+" far")});
   if(x!=1||z!=1)UnityEngine.SceneManagement.SceneManager.Loaded.Add(name);
  }
  Application.isPlaying=true;
  float corner=PartStreamer.Size-1;
  Check(!stream.Ready(corner,corner,3),"unloaded diagonal scene blocks unsafe traversal");
  // Construct a fresh streamer to reinitialize from the now-loaded scene set.
  UnityEngine.SceneManagement.SceneManager.Loaded.Add("regression_1_1");
  var loaded=new GameObject("synthetic all-loaded streamer").AddComponent<PartStreamer>();loaded.parts.AddRange(stream.parts);
  Check(loaded.Ready(corner,corner,3),"all four loaded scenes allow traversal at a corner");
  UnityEngine.SceneManagement.SceneManager.Loaded.Clear();
  foreach(var part in stream.parts)part.far.Kill();
  stream.gameObject.Kill();loaded.gameObject.Kill();Application.isPlaying=false;
 }
 static int Main(){
  BoundariesAndStreaming();
  var w=WorldData.Load(System.IO.File.ReadAllBytes("Assets/Data/Zones/0_0/world.bytes"));
  Console.WriteLine($"{w.items.Count} objects, {w.cells.Count} cells, {w.models.Count} models");
  // ground mesh and height function agree
  float worst=0;int n=0,above=0;foreach(var c in w.cells){var m=w.GroundMesh(c);if(!m)continue;for(int i=0;i<m.v.Count;i+=7){var p=m.v[i];if(Mathf.Abs(p.x)>600||Mathf.Abs(p.z)>600||Mathf.Abs(w.StreetDistance(p.x,p.z))<.9f)continue;float d=Mathf.Abs(w.Height(p.x,p.z)-p.y);n++;if(d>.06f)above++;worst=Mathf.Max(worst,d);}}
  Check(above<n*.002f,$"terrain mesh and height raster agree: {n} points, {above} differ by more than 6 cm, largest {worst:F2} m");
  var time=System.Diagnostics.Stopwatch.StartNew();CityBuilder.Build();Console.WriteLine($"city built in {time.Elapsed.TotalSeconds:F0} s");time.Restart();
  var map=UnityEngine.Object.FindFirstObjectByType<BasdorfMap>();Check(map,"map object in the scene");
  Check(map.player&&map.car&&map.carBody&&map.hips&&map.chest&&map.legs.Concat(map.shins).Concat(map.arms).Concat(map.forearms).Concat(map.axles).All(t=>t),"pedestrian and car are complete");
  Check(map.zones.All(z=>z.picture&&z.ground&&z.surface&&z.heights&&z.surface.bytes.Length==2048*2048&&z.heights.bytes.Length==1025*1025*4),"map picture, surface and height rasters of "+map.zones.Length+" zone(s)");Check(map.streets.Length>30&&map.limits.Length>0,"street names "+map.streets.Length+" and playable limits");
  if(map.zones.Length==4&&map.zones.Any(z=>z.index==new Vector2Int(1,1))){
   Check(map.Inside(900,900,-2)&&map.Inside(500,500,-2),"east and central seams are inside the four-zone world");
   Check(!map.Inside(1501,1501,0),"outside the 2 km square is not playable");
  }
  var infos=GameObject.All.Where(g=>!g.dead).Select(g=>g.GetComponent<MapObject>()).Where(i=>i!=null).ToArray();var kinds=infos.GroupBy(i=>i.kind).OrderByDescending(g=>g.Count()).Select(g=>g.Key+" "+g.Count());Console.WriteLine(string.Join(", ",kinds));
  Check(infos.Length>10000,"objects: "+infos.Length);
  var roadAdjusted=infos.Where(i=>i.source.Contains("technical 2.0.2 road clearance adjusted")).ToArray();
  Check(roadAdjusted.Length==9&&roadAdjusted.All(i=>i.GetComponent<LODGroup>()&&i.GetComponentsInChildren<Collider>().Length>0),"all nine corrected roadside objects remain visible and solid");
  long tri=0;foreach(var i in infos)foreach(var r in (i.GetComponent<LODGroup>() is LODGroup g && g.lodCount>0?g.GetLODs()[0].renderers:i.GetComponentsInChildren<MeshRenderer>()))foreach(var t in r.GetComponent<MeshFilter>().sharedMesh.t)tri+=t.Length/3;Console.WriteLine($"triangles at full detail: {tri:N0}, assets {UnityEditor.AssetDatabase.Files.Count}, game objects {GameObject.All.Count(g=>!g.dead):N0}");
  var missingBuildingColliders=infos.Where(i=>(i.kind=="building"||i.kind=="structure")&&map.Inside(i.transform.position.x,i.transform.position.z,0)&&i.GetComponentsInChildren<Collider>().Length==0&&i.GetComponentsInChildren<MeshRenderer>().Any(r=>r.bounds.size.y>=1)).ToArray();
  Check(missingBuildingColliders.Length==0,"playable buildings >=1 m with colliders; missing "+missingBuildingColliders.Length+" "+string.Join(", ",missingBuildingColliders.Take(5).Select(i=>i.gameObject.name)));
  int posts=infos.Count(i=>i.kind=="tree"&&i.GetComponent<CapsuleCollider>()!=null),lamps=infos.Count(i=>i.kind=="lamp"&&i.GetComponent<CapsuleCollider>()!=null),cars=infos.Count(i=>i.kind=="car"&&i.GetComponent<BoxCollider>()!=null);
  Check(lamps==infos.Count(i=>i.kind=="lamp"),$"every lamp has its own collider: {lamps}");Check(cars>=infos.Count(i=>i.kind=="car")*.97f,$"parked cars with their own collider: {cars} of {infos.Count(i=>i.kind=="car")}");
  var missingTreeColliders=infos.Where(i=>i.kind=="tree"&&map.Inside(i.transform.position.x,i.transform.position.z,0)&&i.GetComponentsInChildren<MeshRenderer>().Any(r=>r.bounds.size.y>4)&&i.GetComponent<CapsuleCollider>()==null).ToArray();
  Check(missingTreeColliders.Length==0,$"tall playable trees with trunk collider: {posts}; missing {missingTreeColliders.Length}");
  var tall=infos.Where(i=>i.kind=="tree").Select(i=>i.GetComponent<CapsuleCollider>()).Where(c=>c!=null).Select(c=>c.bounds.size).ToList();if(tall.Count>0)Console.WriteLine($"trunk colliders: radius {tall.Min(s=>s.x)/2:F2}-{tall.Max(s=>s.x)/2:F2} m, height {tall.Min(s=>s.y):F1}-{tall.Max(s=>s.y):F1} m");else Check(false,"tree trunk colliders exist");
  // Crossing geometry: 4 paint triangles are visible but excluded from physics, and stay close to the terrain.
  var crossing=infos.Single(i=>i.gameObject.name=="OSM landmark_north_crossing_-1_5");
  var markingMesh=crossing.GetComponent<MeshFilter>().sharedMesh;var crossingSolid=crossing.GetComponent<MeshCollider>().sharedMesh;
  Check(markingMesh.t[0].Length-crossingSolid.t[0].Length==12,"crossing paint has no physical bump; railway equipment remains solid");
  var paintVertices=markingMesh.t[0].Skip(markingMesh.t[0].Length-12).Select(i=>crossing.transform.position+markingMesh.v[i]).ToArray();
  Check(paintVertices.All(v=>Mathf.Abs(v.y-map.Terrain(v.x,v.z))<.055f),"all four crossing paint triangles are grounded within 5.5 cm");
  Check(MapAudit.SquareAt(1398,1142,-500,1500)=="75-14"&&MapAudit.SquareAt(655,-243,-500,1500)=="46-69","audit grid distinguishes east and north zones");
  // Verify that the ownership correction did not delete the detached physical hedge edges.
  var detachedHedges=GameObject.All.Where(g=>!g.dead&&g.name.StartsWith("Technical 2.0.2 – hedge collision ")).Select(g=>g.GetComponent<MeshCollider>()).ToArray();
  Check(detachedHedges.Length==3&&detachedHedges.All(c=>c!=null)&&detachedHedges.Sum(c=>c.sharedMesh.t[0].Length)==50*36,"48 original hedge edges preserved as 50 physical pieces in three streaming tiles");
  var notice=infos.Single(i=>i.gameObject.name=="Schaukasten Hotel").GetComponent<MeshCollider>();
  Check(notice!=null&&notice.sharedMesh.t[0].Length==3*36,"notice-board panel, badge and support all have separate physical boxes");
  var islandSpruce=infos.Single(i=>i.kind=="tree"&&Mathf.Abs(i.transform.position.x+163.4f)<.01f&&Mathf.Abs(i.transform.position.z-241f)<.01f);
  Check(islandSpruce.GetComponent<CapsuleCollider>()!=null&&islandSpruce.GetComponent<CapsuleCollider>().bounds.max.y>4.0f,"measured island spruce trunk is owned by the tree, not the kerb");
  Parts(w,map,infos);
  // moving an object moves its physics
  var one=infos.First(i=>i.kind=="building"&&i.GetComponent<MeshCollider>()!=null);var before=one.GetComponent<MeshCollider>().bounds.center;one.transform.position+=new Vector3(5,0,0);var after=one.GetComponent<MeshCollider>().bounds.center;Check(Mathf.Abs(after.x-before.x-5)<.01f,"collider follows a moved house");one.transform.position-=new Vector3(5,0,0);
  time.Restart();var found=MapAudit.Run();Console.WriteLine($"audit took {time.Elapsed.TotalSeconds:F0} s");MapAudit.Save("Audit");foreach(var g in found.GroupBy(f=>f.kind).OrderByDescending(g=>g.Count()))Console.WriteLine($"  {g.Key}: {g.Count()}   e.g. "+string.Join(" | ",g.Take(4).Select(f=>$"{f.name} ({f.at.x:F1};{f.at.y:F1};{f.at.z:F1}) {f.detail}")));
  Check(!found.Any(f=>f.kind=="на проезжей части"),"nothing on the carriageway");Check(!found.Any(f=>f.kind=="LOD"||f.kind=="материал"||f.kind=="масштаб"),"LOD groups, materials, scales");Check(found.Count(f=>f.kind=="висит в воздухе")==0,"nothing hangs in the air");
  Check(found.Count==0,"all audit categories clear (not only road and hanging objects): "+found.Count+" remaining");
  // the tool must find defects that are put in on purpose
  var hang=infos.First(i=>i.kind=="sign"&&Mathf.Abs(i.transform.position.x)<400&&Mathf.Abs(i.transform.position.z)<400);hang.transform.position+=new Vector3(0,9,0);var house=infos.Where(i=>i.kind=="building").Skip(40).First(i=>Mathf.Abs(i.transform.position.x)<400&&Mathf.Abs(i.transform.position.z)<400&&i.GetComponent<MeshCollider>()!=null&&i.GetComponentsInChildren<MeshRenderer>().Any(r=>r.bounds.size.y>3));
  foreach(var c in house.gameObject.parts.OfType<Collider>().ToList())house.gameObject.parts.Remove(c);var lamp=infos.First(i=>i.kind=="lamp");lamp.transform.position=new Vector3(144.62f,map.Terrain(144.62f,-188.38f),-188.38f);
  var again=MapAudit.Run();Check(again.Any(f=>f.kind=="висит в воздухе"&&f.go==hang.gameObject),"finds a sign lifted by 9 m");Check(again.Any(f=>f.kind=="нет коллайдера"&&f.go==house.gameObject),"finds a house without collider");Check(again.Any(f=>f.kind=="на проезжей части"),"finds a lamp put on Prenzlauer Strasse at 144.62/-188.38");
  Console.WriteLine(bad==0?"RESULT: PASS":"RESULT: "+bad+" FAILED");return bad==0?0:1;
 }
}
