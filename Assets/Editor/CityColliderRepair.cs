using System;
using System.Collections.Generic;
using System.IO;
using UnityEngine;

/// <summary>Source-specific collider ownership repairs. No visual geometry or BDW1 bytes changed.
/// Run on the original 0_0 zone before generating both near and far scenes.</summary>
public static partial class CityBuilder {
 static void RepairColliderOwnership(){
  if(zone.x!=0||zone.y!=0)return;
  WorldData.Item RequireItem(string name){
   var item=w.items.Find(o=>o.name==name);
   if(item==null)throw new InvalidDataException("Technical 2.0.2 collider repair: missing source object "+name);
   return item;
  }
  void Expect(bool ok,string name){if(!ok)throw new InvalidDataException("Technical 2.0.2 collider repair: changed source ranges for "+name);}
  var sand=RequireItem("Streugutkiste Bahnsteig");var platform=RequireItem("Bahnsteig Basdorf -191 293");
  var island=RequireItem("Verkehrsinsel Bahnhof");var cafe=RequireItem("Cafetisch 43 417");
  var rack=RequireItem("Fahrradstaender 51 398");var hedges=RequireItem("Hecken an der Ladenzeile");
  var board=RequireItem("Schaukasten Hotel");
  Expect(sand.box==1739&&sand.boxN==2&&platform.box==1726&&platform.boxN==6,sand.name);
  Expect(island.cyl==590&&island.cylN==1,island.name);
  Expect(cafe.seg==18249&&cafe.segN==4,cafe.name);
  Expect(rack.seg==18237&&rack.segN==8,rack.name);
  Expect(hedges.seg==18257&&hedges.segN==56,hedges.name);
  Expect(board.boxN==0&&board.segN==0&&board.cylN==0,board.name);

  // The second box of the sand bin belongs to the platform fill next to it.
  // Transfer ownership without altering the bin, cap the fill to the rendered deck.
  var boxData=new List<float>(w.boxes);
  int platformStart=boxData.Count/7;
  for(int j=0;j<platform.boxN*7;j++)boxData.Add(w.boxes[platform.box*7+j]);
  int extra=(sand.box+1)*7;
  float bottom=w.boxes[extra+1]-w.boxes[extra+5]*.5f,top=1.302f;
  Expect(Mathf.Abs(w.boxes[extra]+187.025f)<.01f&&Mathf.Abs(w.boxes[extra+2]-300.15f)<.01f&&bottom<top,sand.name);
  for(int j=0;j<7;j++)boxData.Add(j==1?(bottom+top)*.5f:j==5?top-bottom:w.boxes[extra+j]);
  platform.box=platformStart;platform.boxN++;sand.boxN=1;

  // This spruce already exists as a separate instanced tree at the island.
  // Give its pole to the normal trunk matcher instead of to the low kerb.
  var poleAt=w.InstanceAt(6701).position;
  Expect(Mathf.Abs(poleAt.x-w.cylinders[590*5])<.01f&&Mathf.Abs(poleAt.z-w.cylinders[590*5+1])<.01f,island.name);
  w.items.Add(new WorldData.Item{name="Verkehrsinsel Bahnhof – spruce trunk",kind="trees",source=island.source,verified=island.verified,cell=-1,center=poleAt,cyl=island.cyl,cylN=1});
  island.cylN=0;

  // 48 hedge-wall edges belong to separately instanced plants rather than to
  // nearby furniture or the two boulder meshes. Retain every physical edge.
  // Split long edges where they cross a streaming tile so each scene owns its physical portion.
  var segmentData=new List<float>(w.segments);
  var byPart=new Dictionary<Vector2Int,List<float>>();
  int sourceEdges=0;
  void KeepEdge(int index){
   sourceEdges++;
   int k=index*7;float x=w.segments[k],z=w.segments[k+1],xx=w.segments[k+2],zz=w.segments[k+3],y0=w.segments[k+4],a=w.segments[k+5],b=w.segments[k+6];
   var cuts=new List<float>{0,1};
   for(int i=1;i<WorldData.Parts;i++){
    float line=-WorldData.E+i*WorldData.PartSize;
    if(Mathf.Abs(xx-x)>.0001f){float t=(line-x)/(xx-x);if(t>.0001f&&t<.9999f)cuts.Add(t);}
    if(Mathf.Abs(zz-z)>.0001f){float t=(line-z)/(zz-z);if(t>.0001f&&t<.9999f)cuts.Add(t);}
   }
   cuts.Sort();
   for(int i=1;i<cuts.Count;i++){
    float u=cuts[i-1],v=cuts[i];if(v-u<.00001f)continue;
    float p=(u+v)*.5f;var tile=PartAt(new Vector3(x+(xx-x)*p,0,z+(zz-z)*p));
    if(!byPart.TryGetValue(tile,out var edges))byPart.Add(tile,edges=new List<float>());
    edges.AddRange(new[]{x+(xx-x)*u,z+(zz-z)*u,x+(xx-x)*v,z+(zz-z)*v,y0,a+(b-a)*u,a+(b-a)*v});
   }
  }
  for(int i=0;i<4;i++)KeepEdge(cafe.seg+i);cafe.segN=0;
  for(int i=4;i<8;i++)KeepEdge(rack.seg+i);rack.segN=4;
  for(int i=0;i<40;i++)KeepEdge(hedges.seg+i);hedges.seg+=40;hedges.segN=16;
  int chunks=0;
  foreach(var pair in byPart){
   var center=WorldData.PartCenter(pair.Key);
   w.items.Add(new WorldData.Item{name="Technical 2.0.2 – hedge collision "+pair.Key,kind="trees",source=hedges.source,verified=hedges.verified,cell=-1,center=center,seg=segmentData.Count/7,segN=pair.Value.Count/7});
   chunks+=pair.Value.Count/7;segmentData.AddRange(pair.Value);
  }
  w.segments=segmentData.ToArray();

  // Original generator kita11.py gives the notice board and support dimensions.
  // Use three individual boxes, not one invisible filled envelope.
  board.box=boxData.Count/7;board.boxN=3;
  const float y=2.71f,ang=-28f*Mathf.Deg2Rad;
  boxData.AddRange(new[]{211.75f,y+1.55f,142.95f,ang,.62f,.86f,.10f});
  boxData.AddRange(new[]{212.05f,y+1.55f,143.13f,ang,.10f,.86f,.12f});
  boxData.AddRange(new[]{211.75f,y+.6f,142.95f,0f,.06f,1.2f,.06f});
  w.boxes=boxData.ToArray();
  Debug.Log("BASDORF Technical 2.0.2: transferred "+sourceEdges+" hedge edges ("+chunks+" tile-local pieces), 1 platform box and 1 tree pole; restored 3 notice-board boxes.");
 }

 /// <summary>A pole collider should not extend above the actual LOD0 lamp geometry.
 /// Keep its underground end and horizontal cross-section.</summary>
 static void FitLampPost(GameObject go,WorldData.Model model){
  if(!model.name.StartsWith("lamp"))return;
  var lod=go.GetComponent<LODGroup>();
  var post=go.GetComponent<CapsuleCollider>();
  if(!lod||!post||lod.lodCount==0)return;
  var mesh=lod.GetLODs()[0].renderers[0].GetComponent<MeshFilter>().sharedMesh;
  if(!mesh)return;
  float lower=post.center.y-post.height*.5f,upper=post.center.y+post.height*.5f;
  float target=mesh.bounds.max.y;
  if(upper<=target+.035f||target-lower<2*post.radius)return;
  post.height=target-lower;
  var center=post.center;center.y=(lower+target)*.5f;post.center=center;
 }
}
