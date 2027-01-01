using System;
using UnityEngine;
using UnityEngine.Rendering;

/// <summary>Sales floors of REWE and dm: shelves, tills, store rooms, sliding doors that open for the player, emergency doors.</summary>
public sealed class Shops : IDisposable {
 [System.Runtime.InteropServices.StructLayout(System.Runtime.InteropServices.LayoutKind.Sequential)] struct Face {public Vector3 p,n;public Vector4 q;public Vector3 a;}
 static readonly VertexAttributeDescriptor[] Layout={new VertexAttributeDescriptor(VertexAttribute.Position,VertexAttributeFormat.Float32,3),new VertexAttributeDescriptor(VertexAttribute.Normal,VertexAttributeFormat.Float32,3),new VertexAttributeDescriptor(VertexAttribute.TexCoord0,VertexAttributeFormat.Float32,4),new VertexAttributeDescriptor(VertexAttribute.TexCoord1,VertexAttributeFormat.Float32,3)};
 sealed class Hall {public Mesh mesh;public Material solid,glass;public double[][] doors;public double door,open;public readonly double[] fire=new double[3];public bool dm;}
 readonly Hall rewe,dm;static readonly int iOpen=Shader.PropertyToID("uOpen"),iFire=Shader.PropertyToID("uFire");
 public Shops(Material rs,Material rg,Material ds,Material dg,Textures t){
  foreach(var m in new[]{rs,rg})foreach(var k in new[]{"products","food","labels","shade","forecourt"})m.SetTexture(k,t["rewe."+k]);
  foreach(var m in new[]{ds,dg})foreach(var k in new[]{"products","labels","shade"})m.SetTexture(k,t["dm."+k]);
  rewe=new Hall{mesh=Load("rewe"),solid=rs,glass=rg,doors=ShopPlan.ReweDoors,door=-1.32};dm=new Hall{mesh=Load("dm"),solid=ds,glass=dg,doors=ShopPlan.DmDoors,door=-6.55,dm=true};
 }
 static Mesh Load(string name){
  var f=Pak.Floats(name+".v");var r=Pak.RawInts(name+".r");int n=f.Length/13;var v=new Face[n];
  for(int i=0;i<n;i++)v[i]=new Face{p=new Vector3(f[i],f[n+i],f[2*n+i]),n=new Vector3(f[3*n+i],f[4*n+i],f[5*n+i]),a=new Vector3(f[6*n+i],f[7*n+i],f[8*n+i]),q=new Vector4(f[9*n+i],f[10*n+i],f[11*n+i],f[12*n+i])};
  var ix=new int[n/4*6];for(int i=0,k=0;k<n;k+=4){ix[i++]=k;ix[i++]=k+1;ix[i++]=k+2;ix[i++]=k;ix[i++]=k+2;ix[i++]=k+3;}
  int hall=r[0],solid=r[1],all=r[2],stock=r[3]>0?r[3]:r[0];return World.Make(name,v,Layout,ix,new[]{0,stock,stock,hall-stock,hall,solid-hall,solid,all-solid});       // shelves and walls, goods, shop front, glass
 }
 static void Move(Hall h,double a,double b,float dt){
  bool near=Math.Abs(a-h.door)<2.57&&b>-3.1&&b<(h.dm?5.66:8.4);h.open=near?Math.Min(1,h.open+dt*2.85):Math.Max(0,h.open-dt*1.56);if(Math.Abs(a-h.door)<1.42&&b>-.34&&b<(h.dm?3.12:5.68))h.open=1;
  for(int i=0;i<3;i++){double x=h.doors[i][0]-a,z=h.doors[i][1]-b,d=Math.Sqrt(x*x+z*z);h.fire[i]=d<1.73?1:d<3.3?Math.Min(1,h.fire[i]+4*dt):Math.Max(0,h.fire[i]-1.73*dt);}
  float S(double t)=>(float)(t*t*(3-2*t));foreach(var m in new[]{h.solid,h.glass}){m.SetFloat(iOpen,S(h.open));m.SetVector(iFire,new Vector4(S(h.fire[0]),S(h.fire[1]),S(h.fire[2]),0));}
 }
 /// <summary>p: the walker, or the camera when nobody walks. Doors open for him. pass 0: everything solid, 1: panes.</summary>
 public void Draw(CommandBuffer cmd,Vector3 eye,Vector3 p,float dt,int pass){
  ShopPlan.ReweLocal(eye.x,eye.z,out var u,out var v);bool inside=u>=-85&&u<=83&&v>=-99&&v<=84&&eye.y<=42;
  if(inside||u>=-137&&u<=110&&v>=-110&&v<=114&&eye.y<=72){if(pass==0){ShopPlan.ReweLocal(p.x,p.z,out var a,out var b);Move(rewe,a,b,dt);}Put(cmd,rewe,inside,true,pass);}
  ShopPlan.DmLocal(eye.x,eye.z,out u,out v);inside=u>=-88&&u<=49&&v>=-70&&v<=86&&eye.y<=42;
  if(inside||Math.Abs(u)<=180&&Math.Abs(v)<=180&&eye.y<=100){if(pass==0){ShopPlan.DmLocal(p.x,p.z,out var a,out var b);Move(dm,a,b,dt);}Put(cmd,dm,inside,u>-32&&u<33&&v>-20&&v<55&&eye.y<14,pass);}
 }
 static void Put(CommandBuffer cmd,Hall h,bool inside,bool goods,int pass){
  void D(int s,Material m){if(h.mesh.GetSubMesh(s).indexCount>0)cmd.DrawMesh(h.mesh,Matrix4x4.identity,m,s,pass);}
  if(pass==1){if(inside)D(3,h.glass);return;}if(inside){D(0,h.solid);if(goods)D(1,h.solid);}D(2,h.solid);
 }
 public void Dispose(){foreach(var h in new[]{rewe,dm}){UnityEngine.Object.Destroy(h.mesh);UnityEngine.Object.Destroy(h.solid);UnityEngine.Object.Destroy(h.glass);}}
}
