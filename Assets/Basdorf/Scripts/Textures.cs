using System;
using System.Collections.Generic;
using System.Threading.Tasks;
using UnityEngine;

/// <summary>Pictures of materials, signs, shop shelves and leaves. Unpacked in the background, uploaded in small steps.</summary>
public sealed class Textures : IDisposable {
 static readonly (string name,int n)[] List={("tA",20),("tN",20),("tX",8),("tCar",16),("tFront",8),("tStreet",21),("tAvatar",0),("tDetail",0),("tG",0),("tTrail",0),("tRoad",0),("tQ",0),("tLeafA",16),("tLeafB",16),("tBarkA",7),("tBarkB",7),("tGroundA",17),("tGroundB",17),("tPave",0),("tRoofA",4),("tRoofB",4),
  ("rewe.products",0),("rewe.food",0),("rewe.labels",0),("rewe.shade",0),("rewe.forecourt",0),("dm.products",0),("dm.labels",0),("dm.shade",0),("map",0)};
 readonly Dictionary<string,Texture> by=new Dictionary<string,Texture>();
 public Texture this[string name]=>by[name];public Texture2D Map=>(Texture2D)by["map"];
 sealed class Job {public string name;public int layer,count;public Pak.Entry e;public Task<byte[]> data;}
 readonly List<Job> jobs=new List<Job>();int next,done;
 public float Progress=>jobs.Count==0?0:(float)done/jobs.Count;
 public Textures(){foreach(var (name,n) in List)for(int i=0;i<Math.Max(1,n);i++)jobs.Add(new Job{name=name,layer=i,count=n,e=Pak.Find(name+"."+i)});}
 static TextureFormat Format(int f,out bool srgb){srgb=f==1||f==3;switch(f){case 0:case 1:return TextureFormat.RGBA32;case 2:case 3:return TextureFormat.BC7;case 4:return TextureFormat.BC5;case 7:return TextureFormat.R8;}throw new Exception("Формат картинки "+f);}
 static int Size(int f,int w,int h)=>f==2||f==3||f==4?(w+3)/4*((h+3)/4)*16:f==7?w*h:w*h*4;
 static T Set<T>(T t,Pak.Entry e,string name) where T:Texture{int d=e.d;t.name=name;t.hideFlags=HideFlags.HideAndDontSave;t.wrapMode=(d>>8&255)!=0?TextureWrapMode.Repeat:TextureWrapMode.Clamp;t.filterMode=e.c>1?FilterMode.Trilinear:FilterMode.Bilinear;t.anisoLevel=Math.Max(1,d>>16);return t;}
 /// <summary>Goes on loading; true when everything is there.</summary>
 public bool Load(float ms){
  float end=Time.realtimeSinceStartup+ms/1000;
  while(done<jobs.Count&&Time.realtimeSinceStartup<end){
   while(next<jobs.Count&&next-done<8){var n=jobs[next++];n.data=Task.Run(()=>Pak.Read(n.e));}
   var j=jobs[done];if(!j.data.IsCompleted)return false;var b=j.data.Result;var e=j.e;int f=e.d&255;var tf=Format(f,out bool srgb);
   if(!SystemInfo.SupportsTextureFormat(tf))throw new Exception("Видеокарта не понимает сжатые картинки "+tf);
   if(j.count>0){
    if(!by.TryGetValue(j.name,out var t))by[j.name]=t=Set(new Texture2DArray(e.a,e.b,j.count,tf,e.c,!srgb),e,j.name);var A=(Texture2DArray)t;
    for(int l=0,o=0;l<e.c;l++){int w=Math.Max(1,e.a>>l),h=Math.Max(1,e.b>>l);A.SetPixelData(b,l,j.layer,o);o+=Size(f,w,h);}
    if(j.layer==j.count-1)A.Apply(false,true);
   }else{var t=Set(new Texture2D(e.a,e.b,tf,e.c,!srgb),e,j.name);t.LoadRawTextureData(b);t.Apply(false,true);by[j.name]=t;}
   j.data=null;done++;
  }
  if(done<jobs.Count)return false;
  if(!by.ContainsKey("tCity")){var e=Pak.Find("city");var v=Pak.Floats("city");var b=new byte[v.Length*4];Buffer.BlockCopy(v,0,b,0,b.Length);var t=new Texture2D(e.a,e.b,TextureFormat.RGBAFloat,1,true){name="tCity",hideFlags=HideFlags.HideAndDontSave,filterMode=FilterMode.Point,wrapMode=TextureWrapMode.Clamp};t.LoadRawTextureData(b);t.Apply(false,true);by["tCity"]=t;}
  return true;
 }
 public void Bind(){foreach(var (k,t) in by)if(k[0]=='t')Shader.SetGlobalTexture(k,t);}
 public void Dispose(){foreach(var t in by.Values)if(t)UnityEngine.Object.Destroy(t);by.Clear();}
}
