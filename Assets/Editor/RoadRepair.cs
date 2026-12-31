using System;
using System.Collections.Generic;
using UnityEditor;
using UnityEngine;

/// <summary>Scoped BASDORF 2.0.2 road-clearance corrections, derived from the BDW1 road-distance and terrain rasters.
/// Raw survey inputs remain unchanged. The source identifiers AND source positions are checked before moving any object.</summary>
internal static class RoadRepair {
 struct Move {
  public readonly float x,z,dx,dz;
  public Move(float x,float z,float dx,float dz){this.x=x;this.z=z;this.dx=dx;this.dz=dz;}
 }
 static readonly Dictionary<string,Move> fences=new Dictionary<string,Move>{
  {"Zaun EL 105.2",new Move(-47.44f,107.77f,.40f,.20f)},
  {"Zaun 78 459",new Move(79.85f,453.40f,.75f,.29f)},
  // Adjacent sections of one barrier receive the same horizontal correction.
  {"Holzbarriere W 244.6",new Move(152.72f,323.40f,.70f,-2.30f)},
  {"Holzbarriere W 212.6",new Move(182.09f,332.17f,.70f,-2.30f)},
  {"Holzbarriere W 188.8",new Move(212.80f,341.61f,.70f,-2.30f)},
  {"Holzbarriere W 9",new Move(367.21f,386.00f,.24f,-.87f)},
  {"Holzbarriere X 9",new Move(442.28f,407.31f,.25f,-.86f)},
  {"Holzbarriere X 17",new Move(444.25f,414.79f,-.25f,.86f)}
 };
 static void Guard(Vector3 at,Move m){
  if(Mathf.Abs(at.x-m.x)>.05f||Mathf.Abs(at.z-m.z)>.05f)
   throw new InvalidOperationException("Technical roadside patch: source coordinates changed; review the survey before applying it.");
  int Part(float a)=>Mathf.Clamp(Mathf.FloorToInt((a+WorldData.E)/WorldData.PartSize),0,WorldData.Parts-1);
  if(Part(at.x)!=Part(at.x+m.dx)||Part(at.z)!=Part(at.z+m.dz))
   throw new InvalidOperationException("Technical roadside patch would cross a streaming partition.");
 }
 static float Delta(WorldData w,float x,float z,Move m)=>w.Height(x+m.dx,z+m.dz)-w.Height(x,z);
 static void Mark(GameObject g){
  var info=g.GetComponent<MapObject>();info.source+="; technical 2.0.2 road clearance adjusted from map raster (position inferred)";
  info.verified=false;
 }
 internal static void Fence(WorldData w,Vector2Int zone,WorldData.Item item,GameObject g){
  if(zone.x!=0||zone.y!=0||item.kind!="fence"||!fences.TryGetValue(item.name,out Move m))return;
  var at=g.transform.localPosition;Guard(at,m);
  float dy=Delta(w,at.x,at.z,m);
  // Each object owns its generated mesh assets. Adjust every near/far render mesh and every collider
  // with the same height field, preserving the original clearance above terrain at each vertex.
  var adjusted=new HashSet<Mesh>();
  void Warp(Mesh mesh){
   if(!mesh||!adjusted.Add(mesh))return;
   var vertices=new List<Vector3>();mesh.GetVertices(vertices);
   var normals=new List<Vector3>();mesh.GetNormals(normals);
   const float e=.1f;
   for(int i=0;i<vertices.Count;i++){
    var v=vertices[i];float x=at.x+v.x,z=at.z+v.z;
    v.y+=Delta(w,x,z,m)-dy;vertices[i]=v;
    if(normals.Count==vertices.Count){
     var n=normals[i];float fx=(Delta(w,x+e,z,m)-Delta(w,x-e,z,m))/(2*e),fz=(Delta(w,x,z+e,m)-Delta(w,x,z-e,m))/(2*e);
     normals[i]=new Vector3(n.x-n.y*fx,n.y,n.z-n.y*fz).normalized;
    }
   }
   mesh.SetVertices(vertices);if(normals.Count==vertices.Count)mesh.SetNormals(normals);
   mesh.RecalculateBounds();EditorUtility.SetDirty(mesh);
  }
  foreach(var r in g.GetComponentsInChildren<MeshFilter>())Warp(r.sharedMesh);
  foreach(var c in g.GetComponentsInChildren<MeshCollider>()){
   var mesh=c.sharedMesh;Warp(mesh);c.sharedMesh=null;c.sharedMesh=mesh;
  }
  // Existing measured posts (not present on the eight initial repairs) retain the same footing if added later.
  foreach(var c in g.GetComponentsInChildren<CapsuleCollider>()){
   var p=c.center;p.y+=Delta(w,at.x+p.x,at.z+p.z,m)-dy;c.center=p;
  }
  g.transform.localPosition=at+new Vector3(m.dx,dy,m.dz);
  var lod=g.GetComponent<LODGroup>();if(lod)lod.RecalculateBounds();
  Mark(g);
 }
 internal static void Lamp(WorldData w,Vector2Int zone,WorldData.Model model,int instance,GameObject g){
  // Instance #16468 in zone 1_0, not every lamp of this model. Offset in zone-local coordinates.
  if(zone.x!=1||zone.y!=0||model.name!="lamp_grey"||instance!=16468)return;
  var m=new Move(-305.2459f,-356.4465f,-.4f,0);var at=g.transform.localPosition;Guard(at,m);
  g.transform.localPosition=at+new Vector3(m.dx,Delta(w,at.x,at.z,m),m.dz);
  Mark(g);
 }
}
