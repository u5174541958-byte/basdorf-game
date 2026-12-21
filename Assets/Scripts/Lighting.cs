using UnityEngine;
using UnityEngine.Rendering;
public sealed partial class Basdorf {
 Transform tireShade,footShade;
 void DetailLights(){
  var shade=new Material(Resources.Load<Shader>("Contact"));
  var quad=new Mesh{
   vertices=new[]{new Vector3(-.5f,0,-.5f),new Vector3(-.5f,0,.5f),new Vector3(.5f,0,.5f),new Vector3(.5f,0,-.5f)},
   uv=new[]{Vector2.zero,Vector2.up,Vector2.one,Vector2.right},
   triangles=new[]{0,1,2,0,2,3}
  };
  quad.RecalculateBounds();
  for(int i=0;i<2;i++){
   var g=new GameObject("Contact shadow");g.AddComponent<MeshFilter>().sharedMesh=quad;
   var r=g.AddComponent<MeshRenderer>();r.sharedMaterial=shade;r.shadowCastingMode=ShadowCastingMode.Off;r.receiveShadows=false;
   if(i==0){tireShade=g.transform;tireShade.localScale=new Vector3(2.86f,1,6.08f);}
   else {footShade=g.transform;footShade.localScale=new Vector3(1.09f,1,.82f);}
  }
  if(QualitySettings.realtimeReflectionProbes && !Application.isMobilePlatform){
   var probe=new GameObject("Market reflections").AddComponent<ReflectionProbe>();
   probe.transform.position=new Vector3(218,3,-345);
   probe.mode=ReflectionProbeMode.Realtime;probe.refreshMode=ReflectionProbeRefreshMode.OnAwake;
   probe.timeSlicingMode=ReflectionProbeTimeSlicingMode.IndividualFaces;
   probe.size=new Vector3(105,55,110);probe.resolution=128;probe.farClipPlane=105;
   probe.boxProjection=true;probe.renderDynamicObjects=true;
  }
 }
 void UpdateContact(){
  var p=car.position;p.y=.018f;tireShade.SetPositionAndRotation(p,Turn(car.eulerAngles.y));
  footShade.gameObject.SetActive(!driving);
  p=player.position;p.y=.016f;footShade.position=p;
 }
}
