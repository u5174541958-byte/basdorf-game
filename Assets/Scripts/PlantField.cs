using System.Collections.Generic;
using UnityEngine;
using UnityEngine.Rendering;

/// <summary>
/// Shrubs, hedges, railway sleepers and near grass, drawn with GPU instancing in 51.2 m cells.
/// All instances of a cell change their level of detail together.
/// </summary>
public sealed class PlantField : MonoBehaviour {
 [System.Serializable] public sealed class Kind {public string name;public Mesh[] lods;public float[] distances;public Material material;public bool shadows;public int first,count;}
 public List<Kind> kinds=new List<Kind>();
 public TextAsset instances;                   // 11 floats each: position, heading, scale, linear tint, 0; sorted by cell
 public Mesh[] grass;public Material grassMaterial;

 const int Batch=400;
 sealed class Group {public Kind kind;public Bounds bounds;public Matrix4x4[] matrices;public Vector4[] tints;public MaterialPropertyBlock block;}
 readonly List<Group> groups=new List<Group>();
 static readonly int Tint=Shader.PropertyToID("_Tint"),GrassRange=Shader.PropertyToID("_BfGrassRange");
 readonly Plane[] planes=new Plane[6];

 void Start(){
  if(!instances)return;
  var raw=instances.bytes;var f=new float[raw.Length/4];System.Buffer.BlockCopy(raw,0,f,0,f.Length*4);
  foreach(var k in kinds){
   int i=k.first,end=k.first+k.count;
   while(i<end){
    int cell=CellOf(f,i),j=i;while(j<end&&j-i<Batch&&CellOf(f,j)==cell)j++;
    int n=j-i;var g=new Group{kind=k,matrices=new Matrix4x4[n],tints=new Vector4[n],block=new MaterialPropertyBlock()};
    for(int q=0;q<n;q++){
     int o=(i+q)*11;var p=new Vector3(f[o],f[o+1],f[o+2]);var s=new Vector3(f[o+4],f[o+5],f[o+6]);
     g.matrices[q]=Matrix4x4.TRS(p,Quaternion.Euler(0,f[o+3]*Mathf.Rad2Deg,0),s);g.tints[q]=new Vector4(f[o+7],f[o+8],f[o+9],0);
     var b=new Bounds(p+Vector3.up*s.y,new Vector3(3*s.x+1,3*s.y+1,3*s.z+1));if(q==0)g.bounds=b;else g.bounds.Encapsulate(b);
    }
    g.block.SetVectorArray(Tint,g.tints);groups.Add(g);i=j;
   }
  }
 }
 static int CellOf(float[] f,int i)=>Mathf.Clamp((int)((f[i*11]+WorldData.E)/WorldData.CellSize),0,23)*24+Mathf.Clamp((int)((f[i*11+2]+WorldData.E)/WorldData.CellSize),0,23);

 void LateUpdate(){
  var cam=Camera.main;if(!cam)return;
  GeometryUtility.CalculateFrustumPlanes(cam,planes);var eye=cam.transform.position;float bias=Mathf.Max(.4f,QualitySettings.lodBias);
  float shadow=QualitySettings.shadowDistance;
  foreach(var g in groups){
   float d=Mathf.Sqrt(g.bounds.SqrDistance(eye));var k=g.kind;
   if(d>k.distances[k.distances.Length-1]*bias)continue;
   bool seen=GeometryUtility.TestPlanesAABB(planes,g.bounds),near=k.shadows&&d<shadow;
   if(!seen&&!near)continue;
   int l=0;while(l<k.lods.Length-1&&d>k.distances[l]*bias)l++;
   var r=new RenderParams(k.material){worldBounds=g.bounds,matProps=g.block,receiveShadows=true,layer=gameObject.layer,
    shadowCastingMode=!near?ShadowCastingMode.Off:seen?ShadowCastingMode.On:ShadowCastingMode.ShadowsOnly};
   Graphics.RenderMeshInstanced(r,k.lods[l],0,g.matrices,g.matrices.Length);
  }
  Grass(eye);
 }

 // ---- grass blades around the camera, rebuilt when the camera enters another 3.6 m tile
 const float Tile=3.6f;
 Vector2Int tile=new Vector2Int(int.MinValue,0);int level=-1;
 readonly List<Matrix4x4>[] blades={new List<Matrix4x4>(),new List<Matrix4x4>(),new List<Matrix4x4>()};
 readonly Matrix4x4[] part=new Matrix4x4[Batch];
 void Grass(Vector3 eye){
  int q=Basdorf.Quality;float range=q==0?0:q==1?14:q==2?24:32;
  if(range<=0||!grassMaterial||grass==null||grass.Length<3)return;
  var now=new Vector2Int(Mathf.FloorToInt(eye.x/Tile),Mathf.FloorToInt(eye.z/Tile));
  if(now!=tile||q!=level){tile=now;level=q;Seed(eye,range,q==1?14:q==2?16:24);}
  Shader.SetGlobalFloat(GrassRange,range);
  for(int i=0;i<3;i++)for(int s=0;s<blades[i].Count;s+=Batch){
   int n=Mathf.Min(Batch,blades[i].Count-s);blades[i].CopyTo(s,part,0,n);
   var r=new RenderParams(grassMaterial){worldBounds=new Bounds(eye,Vector3.one*(range*2+8)),receiveShadows=true,shadowCastingMode=ShadowCastingMode.Off,layer=gameObject.layer};
   Graphics.RenderMeshInstanced(r,grass[i],0,part,n);
  }
 }
 void Seed(Vector3 eye,float range,float density){
  foreach(var b in blades)b.Clear();
  var map=GetComponentInParent<BasdorfMap>();if(!map)return;
  int w=Mathf.CeilToInt(range/Tile)+1;
  for(int i=tile.x-w;i<=tile.x+w;i++)for(int j=tile.y-w;j<=tile.y+w;j++){
   float d=Vector2.Distance(new Vector2((i+.5f)*Tile,(j+.5f)*Tile),new Vector2(eye.x,eye.z));if(d>range+Tile)continue;
   float share=Mathf.Clamp(1.25f-d/range,.22f,1);uint s=unchecked((uint)(i*73856093^j*19349663));
   float Next(){s=unchecked(s*1664525u+1013904223u);return s/4294967296f;}
   for(int k=0,n=Mathf.RoundToInt(Tile*Tile*density*share);k<n;k++){
    float x=(i+Next())*Tile,z=(j+Next())*Tile,a=Next(),b=Next(),c=Next();int kind=map.Kind(x,z,out float edge);
    if(kind!=0&&kind!=5||kind==5&&a>.16f||edge<.06f)continue;
    float wild=Mathf.Clamp01((Mathf.Sin(x*.071f+1.3f)*Mathf.Cos(z*.063f)+.6f*Mathf.Sin(x*.23f+z*.19f)-.55f)*1.6f);
    float h=(.045f+.05f*b+wild*(.07f+.18f*c))*(edge<.2f?1.25f:1)*(kind==5?1.7f:1),width=(.17f+.12f*c)*(1+wild*.9f)*(share<.6f?1.5f:1);
    int t=wild>.35f&&c>.93f?2:b>.5f?1:0;
    blades[t].Add(Matrix4x4.TRS(new Vector3(x,map.Terrain(x,z),z),Quaternion.Euler(0,a*360,0),new Vector3(width,h*1.25f,width)));
   }
  }
 }
}
