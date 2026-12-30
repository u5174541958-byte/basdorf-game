using UnityEngine;

/// <summary>Root of the built city. Holds what the game needs at run time: the zones with their rasters and the parts of the map.</summary>
public sealed class BasdorfMap : MonoBehaviour {
 /// <summary>One zone of 1228.8 x 1228.8 m; index (0,0) has its middle in the origin.</summary>
 [System.Serializable] public sealed class Zone {
  public Vector2Int index;
  public Texture2D picture,ground;             // map, north up; colours of the ground from the air
  public TextAsset surface;                    // 2048 x 2048 bytes, row 0 north: low nibble kind (7 = built over), high nibble 0.1 m steps to the next paving
  public TextAsset heights;                    // 1025 x 1025: ushort (metres + 30) * 1000, then sbyte street distance * 40, then byte kerb mm
  [System.NonSerialized] public byte[] kinds,relief;
 }
 [System.Serializable] public struct Name {public string text;public Vector2 at;public float turn;}
 public Zone[] zones=new Zone[0];public Name[] streets=new Name[0];public PartStreamer streamer;
 public Rect[] limits=new Rect[0];             // where one can go
 public Transform player,car,carBody,hips,chest;
 public Transform[] legs=new Transform[2],shins=new Transform[2],arms=new Transform[2],forearms=new Transform[2];   // left, right
 public Transform[] axles=new Transform[4];    // front left, rear left, front right, rear right
 public Vector3 playerStart,carStart;          // y holds the heading in degrees
 public Light sun;
 public string version;

 public const float E=WorldData.E;
 Zone last;
 /// <summary>Zone at a place; x and z become numbers from its middle.</summary>
 Zone At(ref float x,ref float z){
  int a=Mathf.FloorToInt((x+E)/(2*E)),b=Mathf.FloorToInt((z+E)/(2*E));
  if(last==null||last.index.x!=a||last.index.y!=b){Zone best=null;foreach(var q in zones)if(q.index.x==a&&q.index.y==b)best=q;if(best==null)foreach(var q in zones)if(best==null||(q.index-new Vector2Int(a,b)).sqrMagnitude<(best.index-new Vector2Int(a,b)).sqrMagnitude)best=q;last=best;}
  if(last!=null){x-=last.index.x*2*E;z-=last.index.y*2*E;}return last;
 }
 public Zone ZoneAt(float x,float z)=>At(ref x,ref z);
 public Vector4 Middle(Zone q)=>new Vector4(q.index.x*2*E,0,q.index.y*2*E,0);
 /// <summary>Inside the union of playable rectangles; negative margins do not create phantom edges at shared seams.</summary>
 public bool Inside(float x,float z,float margin){
  if(float.IsNaN(x)||float.IsNaN(z)||float.IsNaN(margin)||float.IsInfinity(x)||float.IsInfinity(z)||float.IsInfinity(margin))return false;
  foreach(var r in limits)if(x>=r.xMin-margin&&x<=r.xMax+margin&&z>=r.yMin-margin&&z<=r.yMax+margin)return true;
  if(margin>=0||limits.Length==0)return false;
  // The footprint may straddle a seam without being wholly inside any one rectangle. Check the union:
  // partition the footprint into X slabs at rectangle edges, and check full coverage of its Z interval in each slab.
  float left=x+margin,right=x-margin,bottom=z+margin,top=z-margin;
  if(!(left<right&&bottom<top))return false;
  while(left<right){
   float next=right;foreach(var r in limits){if(r.xMin>left&&r.xMin<next)next=r.xMin;if(r.xMax>left&&r.xMax<next)next=r.xMax;}
   float covered=bottom;
   while(covered<top){
    float reach=covered;
    foreach(var r in limits)if(r.xMin<=left&&r.xMax>=next&&r.yMin<=covered&&r.yMax>reach)reach=r.yMax;
    if(reach<=covered)return false;covered=reach;
   }
   left=next;
  }
  return true;
 }
 /// <summary>0 grass, 1 asphalt, 2 setts, 3 pavers, 4 loose ground, 5 forest floor.</summary>
 public int Kind(float x,float z,out float edge){
  edge=0;var q=At(ref x,ref z);if(q==null)return 0;if(q.kinds==null)q.kinds=q.surface!=null?q.surface.bytes:new byte[0];var kinds=q.kinds;
  int j=(int)((x+E)/.6f),i=(int)((E-z)/.6f);if(kinds.Length<2048*2048||i<0||j<0||i>2047||j>2047)return 0;
  byte b=kinds[i*2048+j];edge=(b>>4)*.1f;return b&15;
 }
 byte[] Relief(ref float x,ref float z){var q=At(ref x,ref z);if(q==null)return new byte[0];return q.relief??(q.relief=q.heights!=null?q.heights.bytes:new byte[0]);}
 /// <summary>Terrain height without a physics query, same triangles as the ground mesh.</summary>
 public float Terrain(float x,float z){
  var relief=Relief(ref x,ref z);const int g=WorldData.Grid;if(relief.Length<g*g*4)return 0;
  float u=Mathf.Clamp((x+E)/WorldData.Step,0,g-1.001f),v=Mathf.Clamp((E-z)/WorldData.Step,0,g-1.001f);int i=(int)u,j=(int)v,o=j*g+i;float f=u-i,h=v-j;bool even=((i+j)&1)==0;
  float Mix(float a,float b,float c,float d){
   if(even)return f>h?a+(b-a)*f+(d-b)*h:a+(d-c)*f+(c-a)*h;
   return f+h<1?a+(b-a)*f+(c-a)*h:d+(c-d)*(1-f)+(b-d)*(1-h);
  }
  float H(int k)=>relief[k*2]|relief[k*2+1]<<8;float S(int k)=>(sbyte)relief[g*g*2+k];float K(int k)=>relief[g*g*3+k];
  float y=Mix(H(o),H(o+1),H(o+g),H(o+g+1))/1000f-30;
  return Mix(S(o),S(o+1),S(o+g),S(o+g+1))<0?y-Mix(K(o),K(o+1),K(o+g),K(o+g+1))/1000f:y;
 }
 /// <summary>Metres to the edge of the nearest carriageway, negative on it, limited to 3 m.</summary>
 public float StreetDistance(float x,float z){
  var relief=Relief(ref x,ref z);const int g=WorldData.Grid;if(relief.Length<g*g*4)return 3;
  int i=Mathf.Clamp(Mathf.RoundToInt((x+E)/WorldData.Step),0,g-1),j=Mathf.Clamp(Mathf.RoundToInt((E-z)/WorldData.Step),0,g-1);return (sbyte)relief[g*g*2+j*g+i]/40f;
 }
 /// <summary>Highest solid ground under a point. The scenery layer holds terrain, buildings and furniture.</summary>
 public static float Height(float x,float z,float from,out Vector3 normal){
  if(Physics.Raycast(new Vector3(x,from,z),Vector3.down,out var hit,140,1<<Layer,QueryTriggerInteraction.Ignore)){normal=hit.normal;return hit.point.y;}
  normal=Vector3.up;return 0;
 }
 public const int Layer=8;
}
