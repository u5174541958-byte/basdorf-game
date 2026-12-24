using UnityEngine;

/// <summary>Colour of one car or tree. Keeps the shared material, so equal models are still drawn in one instanced batch.</summary>
[ExecuteAlways,DisallowMultipleComponent]
public sealed class Paint : MonoBehaviour {
 [Tooltip("Linear colour; w = 2 marks the player's car (its lamps can be switched).")] public Vector4 tint=new Vector4(1,1,1,0);
 static readonly int Tint=Shader.PropertyToID("_Tint");static MaterialPropertyBlock block;
 void OnEnable(){Apply();}
 void OnValidate(){Apply();}
 public void Apply(){
  if(block==null)block=new MaterialPropertyBlock();
  foreach(var r in GetComponentsInChildren<MeshRenderer>(true)){r.GetPropertyBlock(block);block.SetVector(Tint,tint);r.SetPropertyBlock(block);}
 }
}
