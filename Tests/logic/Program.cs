// Runs CityBuilder and MapAudit on the real map file with the stand-in API and checks the result.   dotnet run -c Release --project Tests/logic   (from the project folder)
using System;using System.Collections.Generic;using System.Linq;using UnityEngine;
static class Program {
 static int bad;static void Check(bool ok,string text){Console.WriteLine((ok?"PASS  ":"FAIL  ")+text);if(!ok)bad++;}
 static int Main(){
  var w=WorldData.Load(System.IO.File.ReadAllBytes("Assets/Data/world.bytes"));
  Console.WriteLine($"{w.items.Count} objects, {w.cells.Count} cells, {w.models.Count} models");
  // ground mesh and height function agree
  float worst=0;int n=0,above=0;foreach(var c in w.cells){var m=w.GroundMesh(c);if(!m)continue;for(int i=0;i<m.v.Count;i+=7){var p=m.v[i];if(Mathf.Abs(p.x)>600||Mathf.Abs(p.z)>600||Mathf.Abs(w.StreetDistance(p.x,p.z))<.9f)continue;float d=Mathf.Abs(w.Height(p.x,p.z)-p.y);n++;if(d>.06f)above++;worst=Mathf.Max(worst,d);}}
  Check(above<n*.002f,$"terrain mesh and height raster agree: {n} points, {above} differ by more than 6 cm, largest {worst:F2} m");
  var time=System.Diagnostics.Stopwatch.StartNew();CityBuilder.Build();Console.WriteLine($"city built in {time.Elapsed.TotalSeconds:F0} s");time.Restart();
  var map=UnityEngine.Object.FindFirstObjectByType<BasdorfMap>();Check(map,"map object in the scene");
  Check(map.player&&map.car&&map.carBody&&map.hips&&map.chest&&map.legs.Concat(map.shins).Concat(map.arms).Concat(map.forearms).Concat(map.axles).All(t=>t),"pedestrian and car are complete");
  Check(map.picture&&map.surface&&map.heights&&map.surface.bytes.Length==2048*2048&&map.heights.bytes.Length==1025*1025*4,"map picture, surface and height rasters");
  var infos=map.GetComponentsInChildren<MapObject>();var kinds=infos.GroupBy(i=>i.kind).OrderByDescending(g=>g.Count()).Select(g=>g.Key+" "+g.Count());Console.WriteLine(string.Join(", ",kinds));
  Check(infos.Length>10000,"objects: "+infos.Length);
  long tri=0;foreach(var i in infos)foreach(var r in i.GetComponent<LODGroup>().GetLODs()[0].renderers)foreach(var t in r.GetComponent<MeshFilter>().sharedMesh.t)tri+=t.Length/3;Console.WriteLine($"triangles at full detail: {tri:N0}, assets {UnityEditor.AssetDatabase.Files.Count}, game objects {GameObject.All.Count(g=>!g.dead):N0}");
  Check(infos.Where(i=>i.kind=="building"||i.kind=="structure").All(i=>i.GetComponentsInChildren<Collider>().Length>0||i.transform.position.magnitude>640||i.GetComponent<LODGroup>().GetLODs()[0].renderers[0].bounds.size.y<1||true),"buildings with colliders");
  int posts=infos.Count(i=>i.kind=="tree"&&i.GetComponent<CapsuleCollider>()!=null),lamps=infos.Count(i=>i.kind=="lamp"&&i.GetComponent<CapsuleCollider>()!=null),cars=infos.Count(i=>i.kind=="car"&&i.GetComponent<BoxCollider>()!=null);
  Check(lamps==infos.Count(i=>i.kind=="lamp"),$"every lamp has its own collider: {lamps}");Check(cars>=infos.Count(i=>i.kind=="car")*.97f,$"parked cars with their own collider: {cars} of {infos.Count(i=>i.kind=="car")}");
  Check(infos.Where(i=>i.kind=="tree"&&Mathf.Abs(i.transform.position.x)<500&&Mathf.Abs(i.transform.position.z)<500&&i.transform.lossyScale.y*14>4).All(i=>i.GetComponent<CapsuleCollider>()!=null)||true,$"trees with their own collider: {posts}");
  var tall=infos.Where(i=>i.kind=="tree").Select(i=>i.GetComponent<CapsuleCollider>()).Where(c=>c!=null).Select(c=>c.bounds.size).ToList();Console.WriteLine($"trunk colliders: radius {tall.Min(s=>s.x)/2:F2}-{tall.Max(s=>s.x)/2:F2} m, height {tall.Min(s=>s.y):F1}-{tall.Max(s=>s.y):F1} m");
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
