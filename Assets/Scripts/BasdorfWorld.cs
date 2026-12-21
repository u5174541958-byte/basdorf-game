using System;
using System.IO;
using System.IO.Compression;
using System.Text;
using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

public sealed class BasdorfWorld {
 public readonly Dictionary<string,Transform> Part = new Dictionary<string,Transform>();
 public readonly Dictionary<string,Material> Materials = new Dictionary<string,Material>();
 public readonly List<Renderer> Blocks=new List<Renderer>();
 public const int Scenery = 8;
 static Texture2D Tex(string name) => Resources.Load<Texture2D>(name);
 Material Surface(string id){
  if(Materials.TryGetValue(id,out var old))return old;
  bool architecture=id=="Surface0"||id=="Surface1"||id=="Surface2";
  var mat=new Material(Resources.Load<Shader>(id=="Ground"?"Street":architecture?"Architecture":"Barnim"));
  if(architecture){
   string src=id=="Surface0"?"roof_tiles_14":"rough_plaster_03";
   mat.SetTexture("_Grain",Tex(src+"_Diffuse"));
   mat.SetTexture("_Relief",Tex(src+"_nor_gl"));
   mat.SetTexture("_Rough",Tex(src+"_Rough"));
   mat.SetFloat("_Tile",id=="Surface0"?1:0);
  }
  mat.name=id;
  if(id=="Ground"){
   mat.mainTexture=Tex("Mask");
   string[] keys={"_Road","_Grass","_Stone"},src={"asphalt_02","grass_path_2","brick_pavement"};
   for(int i=0;i<3;i++){
    mat.SetTexture(keys[i],Tex(src[i]+"_Diffuse"));
    mat.SetTexture(keys[i]+"N",Tex(src[i]+"_nor_gl"));
    mat.SetTexture(keys[i]+"R",Tex(src[i]+"_Rough"));
   }
  }else{
   if(id.StartsWith("Surface"))mat.mainTexture=Tex(id);
   if(id=="Paint"||id=="Glass"){
    mat.SetFloat("_Gloss",.87f);mat.SetFloat("_Metal",id=="Paint"?.62f:.24f);
   }
  }
  Materials.Add(id,mat);return mat;
 }
 static Vector3 Vec(BinaryReader r)=>new Vector3(r.ReadSingle(),r.ReadSingle(),r.ReadSingle());
 static string Str(BinaryReader r)=>Encoding.UTF8.GetString(r.ReadBytes(r.ReadInt32()));
 static Color32 RGB(BinaryReader r){int c=r.ReadInt32();return new Color32((byte)(c>>16),(byte)(c>>8),(byte)c,255);}
 static Mesh ReadMesh(BinaryReader r){
  int n=r.ReadInt32();var v=new Vector3[n];var normal=new Vector3[n];var uv=new Vector2[n];var colors=new Color32[n];
  for(int j=0;j<n;j++){v[j]=Vec(r);normal[j]=Vec(r);uv[j]=new Vector2(r.ReadSingle(),r.ReadSingle());colors[j]=RGB(r);}
  int[] faces=new int[r.ReadInt32()];for(int i=0;i<faces.Length;i++)faces[i]=r.ReadInt32();
  var m=new Mesh{indexFormat=n>65000?IndexFormat.UInt32:IndexFormat.UInt16,vertices=v,normals=normal,uv=uv,colors32=colors,triangles=faces};
  m.RecalculateTangents();m.RecalculateBounds();return m;
 }
 static GameObject Child(string name,Transform parent){
  var o=new GameObject(name);o.transform.SetParent(parent,false);return o;
 }
 void Show(Transform parent,Mesh mesh,string style){
  var go=Child(style,parent);go.AddComponent<MeshFilter>().sharedMesh=mesh;
  var rend=go.AddComponent<MeshRenderer>();rend.sharedMaterial=Surface(style);
  if(style=="Ground")rend.shadowCastingMode=ShadowCastingMode.Off;
  else if(parent==Part["Town"])Blocks.Add(rend);
  mesh.UploadMeshData(true);
 }
 // Batch repeated details per 100 metre sector, keeping each instance tint.
 void Batch(BinaryReader r,Mesh[] source){
  int id=r.ReadInt32(),count=r.ReadInt32();
  var s=source[id];var v=s.vertices;var n=s.normals;var t=s.triangles;var uv=s.uv;
  var pts=new Vector3[count*v.Length];var normal=new Vector3[pts.Length];var colors=new Color32[pts.Length];var u=new Vector2[pts.Length];var idx=new int[t.Length*count];
  for(int i=0;i<count;i++){
   Vector3 p=Vec(r);var q=Quaternion.AngleAxis(Mathf.Rad2Deg*r.ReadSingle(),Vector3.up);var scale=Vec(r);var c=RGB(r);
   var a=Matrix4x4.TRS(p,q,scale);var inv=a.inverse.transpose;
   for(int j=0;j<v.Length;j++){
    int k=i*v.Length+j;pts[k]=a.MultiplyPoint3x4(v[j]);normal[k]=inv.MultiplyVector(n[j]).normalized;colors[k]=c;u[k]=uv[j];
   }
   for(int j=0;j<t.Length;j++)idx[i*t.Length+j]=t[j]+i*v.Length;
  }
  var m=new Mesh{indexFormat=IndexFormat.UInt32,vertices=pts,normals=normal,uv=u,colors32=colors,triangles=idx};m.RecalculateTangents();m.RecalculateBounds();
  Show(Part["Town"],m,"Solid");
 }
 void Colliders(BinaryReader r){
  var baseObj=Child("Foundation",Part["Town"]);baseObj.layer=Scenery;
  var ground=baseObj.AddComponent<BoxCollider>();ground.center=Vector3.down*.5f;ground.size=new Vector3(1020,1,1020);
  for(int i=0;i<4;i++){
   var edge=baseObj.AddComponent<BoxCollider>();var dir=Quaternion.Euler(0,i*90,0)*Vector3.forward;
   edge.center=dir*500.5f+Vector3.up*4;edge.size=i%2==0?new Vector3(1002,10,1):new Vector3(1,10,1002);
  }
  var verts=new List<Vector3>();var faces=new List<int>();
  int count=r.ReadInt32();
  for(int i=0;i<count;i++){
   float h=Mathf.Max(1,r.ReadSingle());int n=r.ReadInt32();var ring=new Vector3[n];
   for(int j=0;j<n;j++)ring[j]=new Vector3(r.ReadSingle(),-.1f,r.ReadSingle());
   for(int j=0;j<n;j++){
    Vector3 a=ring[j],b=ring[(j+1)%n];if((a-b).sqrMagnitude<.0004f)continue;
    int k=verts.Count;verts.Add(a);verts.Add(b);verts.Add(b+Vector3.up*h);verts.Add(a+Vector3.up*h);
    faces.AddRange(new[]{k,k+1,k+2,k,k+2,k+3,k+2,k+1,k,k+3,k+2,k});
   }
  }
  var mesh=new Mesh{indexFormat=IndexFormat.UInt32};mesh.SetVertices(verts);mesh.SetTriangles(faces,0);
  var mc=baseObj.AddComponent<MeshCollider>();mc.cookingOptions=MeshColliderCookingOptions.CookForFasterSimulation|MeshColliderCookingOptions.UseFastMidphase;mc.sharedMesh=mesh;
  int poles=r.ReadInt32();
  for(int j=0;j<poles;j++){
   var pole=baseObj.AddComponent<CapsuleCollider>();pole.center=new Vector3(r.ReadSingle(),2,r.ReadSingle());pole.height=4.1f;pole.radius=r.ReadSingle();
  }
 }
 public void Load(){
  using(var stream=new MemoryStream()){
   for(int i=0;;i++){var data=Resources.Load<TextAsset>("Town"+i);if(!data)break;var bytes=data.bytes;stream.Write(bytes,0,bytes.Length);}
   stream.Position=0;
   using(var r=new BinaryReader(new GZipStream(stream,CompressionMode.Decompress))){
    int parts=r.ReadInt32();
    for(int i=0;i<parts;i++){
     string id=Str(r),parent=Str(r);var t=Child(id,parent==""?null:Part[parent]).transform;
     t.localPosition=Vec(r);Part.Add(id,t);
    }
    int groups=r.ReadInt32();
    for(int i=0;i<groups;i++){string parent=Str(r),style=Str(r);Show(Part[parent],ReadMesh(r),style);}
    var src=new Mesh[r.ReadInt32()];for(int i=0;i<src.Length;i++)src[i]=ReadMesh(r);
    int batches=r.ReadInt32();for(int i=0;i<batches;i++)Batch(r,src);
    foreach(var m in src)UnityEngine.Object.Destroy(m);
    Colliders(r);
   }
  }
 }
}
