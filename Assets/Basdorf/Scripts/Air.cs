using System;
using UnityEngine;
using UnityEngine.Experimental.Rendering;
using UnityEngine.Rendering;

/// <summary>Sky, clouds, light of the sky and mist. Everything here is calculated on the graphics card (Air.compute, Fog.compute).</summary>
public sealed class Air : IDisposable {
 readonly ComputeShader air,fog;readonly int kTrans,kMulti,kView,kCube,kNine,kNoise,kFine,kClouds,kShade,kFill,kAdd;
 readonly RenderTexture trans,multi,heap,fine,shade,cubeRaw;public readonly RenderTexture view,cube;readonly ComputeBuffer nine;readonly CommandBuffer own=new CommandBuffer{name="BASDORF sky"};RenderTexture cloudNew;readonly RenderTexture[] cloud=new RenderTexture[2],mist=new RenderTexture[3];
 bool fresh=true;int tick,turn,mistTurn,age;Vector2 drift;bool mistOld;int gw,gh,gd;
 static int Id(string s)=>Shader.PropertyToID(s);
 static readonly int iMap=Id("oMap"),iVol=Id("oVol"),iCube=Id("oCube"),iNine=Id("oNine"),iTrans=Id("tTrans"),iMulti=Id("tMulti"),iViewT=Id("tView"),iHeap=Id("tHeap"),iFine=Id("tFine"),iSkyCube=Id("tSkyCube"),iSunP=Id("_Sun"),iAirP=Id("_Air"),iCloudP=Id("_Cloud"),iWind=Id("_Wind"),iCamC=Id("_CamC"),iRF=Id("_RF"),iRR=Id("_RR"),iRU=Id("_RU"),iKey=Id("_Key"),iTop=Id("_Top"),iLow=Id("_Low"),iGround=Id("_Ground"),
  iFog=Id("oFog"),iFogOld=Id("tFogOld"),iFogNew=Id("tFogNew"),iGrid=Id("_Grid"),iMist=Id("_Mist"),iNew=Id("tCloudNew"),iLast=Id("tCloudLast"),iCloudSize=Id("_BfCloudSize");
 static ComputeShader Get(string n){var c=Resources.Load<ComputeShader>("Shaders/"+n);if(!c)throw new Exception("Вычисления "+n+" не найдены");return c;}
 static RenderTexture Map(int w,int h,GraphicsFormat f,string n,int depth=1,TextureDimension dim=TextureDimension.Tex2D,bool mips=false){var t=new RenderTexture(new RenderTextureDescriptor(w,h){graphicsFormat=f,depthStencilFormat=GraphicsFormat.None,msaaSamples=1,dimension=dim,volumeDepth=depth,enableRandomWrite=true,useMipMap=mips,autoGenerateMips=false}){name="BASDORF "+n,hideFlags=HideFlags.HideAndDontSave,filterMode=mips?FilterMode.Trilinear:FilterMode.Bilinear,wrapMode=dim==TextureDimension.Tex3D&&n!="mist"?TextureWrapMode.Repeat:TextureWrapMode.Clamp};t.Create();return t;}
 const GraphicsFormat Half4=GraphicsFormat.R16G16B16A16_SFloat;
 public Air(){
  air=Get("Air");fog=Get("Fog");kTrans=air.FindKernel("Trans");kMulti=air.FindKernel("Multi");kView=air.FindKernel("View");kCube=air.FindKernel("Cube");kNine=air.FindKernel("Nine");kNoise=air.FindKernel("Noise");kFine=air.FindKernel("NoiseFine");kClouds=air.FindKernel("Clouds");kShade=air.FindKernel("Shade");kFill=fog.FindKernel("Fill");kAdd=fog.FindKernel("Add");
  trans=Map(256,64,Half4,"air");multi=Map(32,32,Half4,"scattered");view=Map(384,216,Half4,"sky");view.wrapModeU=TextureWrapMode.Repeat;cubeRaw=Map(128,128,Half4,"sky cube raw",6,TextureDimension.Tex2DArray);cube=new RenderTexture(128,128,0,Half4){dimension=TextureDimension.Cube,useMipMap=true,autoGenerateMips=false,name="BASDORF sky cube",hideFlags=HideFlags.HideAndDontSave,filterMode=FilterMode.Trilinear};cube.Create();
  heap=Map(128,128,GraphicsFormat.R8G8B8A8_UNorm,"heaps",128,TextureDimension.Tex3D,true);fine=Map(32,32,GraphicsFormat.R8G8B8A8_UNorm,"fine heaps",32,TextureDimension.Tex3D);shade=Map(256,256,GraphicsFormat.R16_SFloat,"cloud shade");shade.wrapMode=TextureWrapMode.Repeat;nine=new ComputeBuffer(9,16);
  var c=new CommandBuffer{name="BASDORF noise"};c.SetComputeTextureParam(air,kNoise,iVol,heap);c.DispatchCompute(air,kNoise,32,32,32);c.GenerateMips(heap);c.SetComputeTextureParam(air,kFine,iVol,fine);c.DispatchCompute(air,kFine,8,8,8);Graphics.ExecuteCommandBuffer(c);c.Release();
 }
 static Vector4 V(Vector3 v,float w=0)=>new Vector4(v.x,v.y,v.z,w);
 public void Change(){fresh=true;mistOld=false;age=0;}
 /// <summary>The time goes on or the weather changes: new sky, the means over time stay.</summary>
 public void Go(){fresh=true;}
 void Common(CommandBuffer c,Hour h,int k){
  var mid=h.night?new Vector3(.010f,.014f,.024f):Vector3.zero;c.SetComputeVectorParam(air,iSunP,V(h.Shine,h.Outside));c.SetComputeVectorParam(air,iAirP,new Vector4(h.haze,.16f,h.Blue,.08f));c.SetComputeVectorParam(air,iCloudP,new Vector4(h.cloud,1150,2150,.021f));
  c.SetComputeVectorParam(air,iKey,V(h.key.sqrMagnitude>0?h.key:mid));c.SetComputeTextureParam(air,k,iHeap,heap);c.SetComputeTextureParam(air,k,iFine,fine);
 }
 /// <summary>Sky, surroundings and the nine numbers of the sky light; with clouds that drift, now and then again.</summary>
 public void Sky(Hour h,bool clouds,float dt){
  drift+=new Vector2(9.5f,3.2f)*(dt*(.4f+h.wind*2.2f));if(!fresh&&tick++%24!=0)return;var t=air;var c=own;c.Clear();     // carried out at once and not with the picture: a picture of a window that is hidden is never drawn
  if(fresh){c.SetComputeVectorParam(t,iSunP,V(h.Shine,h.Outside));c.SetComputeVectorParam(t,iAirP,new Vector4(h.haze,.16f,h.Blue,.08f));c.SetComputeTextureParam(t,kTrans,iMap,trans);c.DispatchCompute(t,kTrans,32,8,1);c.SetComputeTextureParam(t,kMulti,iTrans,trans);c.SetComputeTextureParam(t,kMulti,iMap,multi);c.DispatchCompute(t,kMulti,4,4,1);
   c.SetComputeTextureParam(t,kView,iTrans,trans);c.SetComputeTextureParam(t,kView,iMulti,multi);c.SetComputeTextureParam(t,kView,iMap,view);c.DispatchCompute(t,kView,48,27,1);}
  Common(c,h,kCube);if(!clouds)c.SetComputeVectorParam(t,iCloudP,new Vector4(0,1150,2150,.021f));c.SetComputeVectorParam(t,iWind,new Vector4(drift.x,drift.y,0,0));c.SetComputeVectorParam(t,iTop,V(Top(h)));c.SetComputeVectorParam(t,iLow,V(Low(h)));c.SetComputeVectorParam(t,iGround,V(Low(h)));
  c.SetComputeTextureParam(t,kCube,iViewT,view);c.SetComputeTextureParam(t,kCube,iCube,cubeRaw);c.DispatchCompute(t,kCube,16,16,6);for(int i=0;i<6;i++)c.CopyTexture(cubeRaw,i,0,cube,i,0);c.GenerateMips(cube);c.SetComputeTextureParam(t,kNine,iSkyCube,cube);c.SetComputeBufferParam(t,kNine,iNine,nine);c.DispatchCompute(t,kNine,1,1,1);
  if(clouds){Common(c,h,kShade);c.SetComputeVectorParam(t,iSunP,V(h.light,1));c.SetComputeVectorParam(t,iWind,new Vector4(drift.x,drift.y,0,0));c.SetComputeTextureParam(t,kShade,iMap,shade);c.DispatchCompute(t,kShade,32,32,1);}
  fresh=false;c.SetGlobalTexture("tSkyView",view);c.SetGlobalTexture("tE",cube);c.SetGlobalBuffer("_BfSH",nine);c.SetGlobalTexture("tCloudShade",shade);Graphics.ExecuteCommandBuffer(c);
 }
 /// <summary>Rough brightness of the sky above and of the ground below, for the clouds and for the lower half of the surroundings.</summary>
 static Vector3 Top(Hour h)=>h.night?new Vector3(.005f,.008f,.015f)*(1+h.moonlight):Vector3.Lerp(new Vector3(.05f,.075f,.13f),new Vector3(.34f,.47f,.68f),Mathf.Clamp01(h.up/38))*Mathf.Clamp01(.25f+(h.up+8)/12);
 static Vector3 Low(Hour h)=>Vector3.Scale(h.key*Mathf.Max(0,h.light.y)+Top(h)*1.1f,new Vector3(.125f,.130f,.088f));
 /// <summary>Haze in the distance: colour without and towards the sun.</summary>
 public static Vector3 Haze(Hour h)=>Top(h)*.95f+Vector3.Scale(h.key,Vector3.one*.06f)+(h.dark>.6f?new Vector3(.011f,.0085f,.006f)*h.dark:Vector3.zero);
 static readonly uint[] No={0};
 /// <summary>Clouds of this picture, a sixteenth of the pixels; the mean over time makes them smooth.</summary>
 public RenderTexture Clouds(CommandBuffer c,Hour h,int w,int hh,Vector3 eye,Vector4 f,Vector4 r,Vector4 u,int number,Material near,Action<CommandBuffer,Material,int,RenderTexture> full){
  int a=(w+3)/4,b=(hh+3)/4,A=(w+1)/2,B=(hh+1)/2;if(!cloudNew||cloudNew.width!=a||cloudNew.height!=b){Free(ref cloudNew);cloudNew=Map(a,b,Half4,"clouds");for(int i=0;i<2;i++){Free(ref cloud[i]);cloud[i]=Map(A,B,Half4,"clouds "+i);}age=0;}
  Common(c,h,kClouds);c.SetComputeVectorParam(air,iSunP,V(h.night?h.Shine:h.sun.y>.02f?h.sun:h.light,1));c.SetComputeVectorParam(air,iWind,new Vector4(drift.x,drift.y,number,0));c.SetComputeVectorParam(air,iCamC,V(eye));c.SetComputeVectorParam(air,iRF,f);c.SetComputeVectorParam(air,iRR,r);c.SetComputeVectorParam(air,iRU,u);c.SetComputeVectorParam(air,iTop,V(Top(h)));c.SetComputeVectorParam(air,iLow,V(Low(h)));
  c.SetComputeTextureParam(air,kClouds,iMap,cloudNew);c.DispatchCompute(air,kClouds,(a+7)/8,(b+7)/8,1);turn^=1;c.SetGlobalTexture(iNew,cloudNew);c.SetGlobalTexture(iLast,cloud[turn^1]);c.SetGlobalVector(iCloudSize,new Vector4(A,B,1f/A,1f/B));full(c,near,5,cloud[turn]);age++;return cloud[turn];
 }
 /// <summary>Light in the air between the camera and about 250 m away.</summary>
 public void Mist(CommandBuffer c,Hour h,int w,int hh,bool last){
  int a=160,b=Mathf.Clamp(Mathf.RoundToInt(160f*hh/w),48,160),d=64;if(!mist[0]||gw!=a||gh!=b){for(int i=0;i<3;i++){Free(ref mist[i]);mist[i]=Map(a,b,Half4,"mist",d,TextureDimension.Tex3D);}gw=a;gh=b;gd=d;mistOld=false;}
  int n=mistTurn^1;c.SetComputeVectorParam(fog,iGrid,new Vector4(a,b,d,mistOld&&last?1:0));c.SetComputeVectorParam(fog,iMist,new Vector4(h.mist,.30f,0,0));c.SetComputeTextureParam(fog,kFill,iFogOld,mist[mistTurn]);c.SetComputeTextureParam(fog,kFill,iFog,mist[n]);c.DispatchCompute(fog,kFill,(a+7)/8,(b+7)/8,d);
  c.SetComputeTextureParam(fog,kAdd,iFogNew,mist[n]);c.SetComputeTextureParam(fog,kAdd,iFog,mist[2]);c.DispatchCompute(fog,kAdd,(a+7)/8,(b+7)/8,1);mistTurn=n;mistOld=true;c.SetGlobalTexture("tFog",mist[2]);
 }
 static void Free(ref RenderTexture t){if(t){t.Release();UnityEngine.Object.Destroy(t);}t=null;}
 public void Dispose(){nine.Release();own.Release();foreach(var t in new[]{trans,multi,view,cubeRaw,cube,heap,fine,shade,cloudNew,cloud[0],cloud[1],mist[0],mist[1],mist[2]})if(t){t.Release();UnityEngine.Object.Destroy(t);}}
}
