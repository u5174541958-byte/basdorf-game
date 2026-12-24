using UnityEngine;

/// <summary>Root of the built city. Holds what the game needs at run time.</summary>
public sealed class BasdorfMap : MonoBehaviour {
 public Transform player,car,carBody,hips,chest;
 public Transform[] legs=new Transform[2],shins=new Transform[2],arms=new Transform[2],forearms=new Transform[2];   // left, right
 public Transform[] axles=new Transform[4];    // front left, rear left, front right, rear right
 public Vector3 playerStart,carStart;          // y holds the heading in degrees
 public Texture2D picture;                     // 1228.8 m square, north up
 public Light sun;
 public TextAsset surface;                     // 2048 x 2048 bytes, row 0 north: low nibble kind (7 = built over), high nibble 0.1 m steps to the next paving
 public TextAsset heights;                     // 1025 x 1025: ushort (metres + 30) * 1000, then sbyte street distance * 40, then byte kerb mm
 public string version;

 byte[] kinds,relief;
 public const float E=WorldData.E;
 /// <summary>0 grass, 1 asphalt, 2 setts, 3 pavers, 4 loose ground, 5 forest floor.</summary>
 public int Kind(float x,float z,out float edge){
  edge=0;if(kinds==null)kinds=surface!=null?surface.bytes:new byte[0];
  int j=(int)((x+E)/.6f),i=(int)((E-z)/.6f);if(kinds.Length<2048*2048||i<0||j<0||i>2047||j>2047)return 0;
  byte b=kinds[i*2048+j];edge=(b>>4)*.1f;return b&15;
 }
 /// <summary>Terrain height without a physics query, same triangles as the ground mesh.</summary>
 public float Terrain(float x,float z){
  if(relief==null)relief=heights!=null?heights.bytes:new byte[0];
  const int g=WorldData.Grid;if(relief.Length<g*g*4)return 0;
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
  if(relief==null)Terrain(0,0);const int g=WorldData.Grid;if(relief.Length<g*g*4)return 3;
  int i=Mathf.Clamp(Mathf.RoundToInt((x+E)/WorldData.Step),0,g-1),j=Mathf.Clamp(Mathf.RoundToInt((E-z)/WorldData.Step),0,g-1);return (sbyte)relief[g*g*2+j*g+i]/40f;
 }
 /// <summary>Highest solid ground under a point. The scenery layer holds terrain, buildings and furniture.</summary>
 public static float Height(float x,float z,float from,out Vector3 normal){
  if(Physics.Raycast(new Vector3(x,from,z),Vector3.down,out var hit,140,1<<Layer,QueryTriggerInteraction.Ignore)){normal=hit.normal;return hit.point.y;}
  normal=Vector3.up;return 0;
 }
 public const int Layer=8;
}
