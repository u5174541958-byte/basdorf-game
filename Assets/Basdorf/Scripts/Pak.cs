using System;
using System.Collections.Generic;
using System.IO;
using System.IO.Compression;
using System.Text;

/// <summary>Reads the data packs (*.bpk in StreamingAssets/basdorf). A pack is a list of named blocks, most of them compressed. All methods may be called from any thread.</summary>
public static class Pak {
 public sealed class Entry {public string file;public int raw,packed,codec,a,b,c,d;public long at;}
 static readonly Dictionary<string,Entry> all=new Dictionary<string,Entry>(StringComparer.Ordinal);
 public static int Count=>all.Count;
 /// <summary>Takes the table of contents of every pack in a folder.</summary>
 public static void Open(string folder){
  lock(all){
   all.Clear();
   var files=Directory.GetFiles(folder,"*.bpk");Array.Sort(files,StringComparer.Ordinal);      // a later file replaces blocks of an earlier one
   foreach(var f in files)using(var s=new FileStream(f,FileMode.Open,FileAccess.Read,FileShare.Read))using(var r=new BinaryReader(s)){
    if(Encoding.ASCII.GetString(r.ReadBytes(4))!="BPK1")throw new InvalidDataException(f+": no data pack");
    r.ReadInt32();int n=r.ReadInt32();
    for(int i=0;i<n;i++){
     var name=Encoding.ASCII.GetString(r.ReadBytes(24)).TrimEnd('\0');
     var e=new Entry{file=f,raw=(int)r.ReadUInt32(),packed=(int)r.ReadUInt32(),at=r.ReadInt64(),codec=(int)r.ReadUInt32(),a=r.ReadInt32(),b=r.ReadInt32(),c=r.ReadInt32(),d=r.ReadInt32()};all[name]=e;
    }
   }
  }
 }
 public static bool Has(string name)=>all.ContainsKey(name);
 public static Entry Find(string name)=>all.TryGetValue(name,out var e)?e:throw new InvalidDataException("Block "+name+" is missing in the map data");
 public static byte[] Read(string name)=>Read(Find(name));
 public static byte[] Read(Entry e){
  var p=new byte[e.packed];using(var s=new FileStream(e.file,FileMode.Open,FileAccess.Read,FileShare.Read,65536)){s.Position=e.at;Fill(s,p);}
  if(e.codec==0)return p;
  var o=new byte[e.raw];using(var z=new DeflateStream(new MemoryStream(p),CompressionMode.Decompress))Fill(z,o);return o;
 }
 static void Fill(Stream s,byte[] b){int n=0;while(n<b.Length){int k=s.Read(b,n,b.Length-n);if(k<=0)throw new EndOfStreamException("The map data ends too early");n+=k;}}
 public static string Text(string name)=>Encoding.UTF8.GetString(Read(name));
 // ---- numbers whose bytes are stored plane by plane
 public static float[] Floats(string name){var b=Read(name);int n=b.Length/4;var t=new byte[b.Length];for(int i=0;i<n;i++){t[i*4]=b[i];t[i*4+1]=b[n+i];t[i*4+2]=b[2*n+i];t[i*4+3]=b[3*n+i];}var o=new float[n];Buffer.BlockCopy(t,0,o,0,t.Length);return o;}
 public static int[] PlaneInts(string name){var b=Read(name);int n=b.Length/4;var o=new int[n];for(int i=0;i<n;i++)o[i]=b[i]|b[n+i]<<8|b[2*n+i]<<16|b[3*n+i]<<24;return o;}
 public static ushort[] PlaneShorts(string name){var b=Read(name);int n=b.Length/2;var o=new ushort[n];for(int i=0;i<n;i++)o[i]=(ushort)(b[i]|b[n+i]<<8);return o;}
 // ---- plain numbers
 public static float[] RawFloats(string name){var b=Read(name);var o=new float[b.Length/4];Buffer.BlockCopy(b,0,o,0,o.Length*4);return o;}
 public static int[] RawInts(string name){var b=Read(name);var o=new int[b.Length/4];Buffer.BlockCopy(b,0,o,0,o.Length*4);return o;}
 public static short[] RawShorts(string name){var b=Read(name);var o=new short[b.Length/2];Buffer.BlockCopy(b,0,o,0,o.Length*2);return o;}
 // ---- meshes: differences to the previous vertex, highest index so far minus index
 static void D16(byte[] s,ref int o,int n,short[] d){int a=0;for(int i=0;i<n;i++){int z=s[o+i]|s[o+n+i]<<8;a+=(z>>1)^-(z&1);d[i]=(short)a;}o+=2*n;}
 static void D8(byte[] s,ref int o,int n,byte[] d){int a=0;for(int i=0;i<n;i++){a+=s[o+i];d[i]=(byte)a;}o+=n;}
 /// <summary>Town geometry: place in steps of 5 mm, normal, material number, texture position, colour.</summary>
 public static Corner[] Town(string name){
  var e=Find(name);var s=Read(e);int n=e.a,o=0;var v=new Corner[n];var t=new short[n];var b=new byte[n];const float k=.005f;
  D16(s,ref o,n,t);for(int i=0;i<n;i++)v[i].x=t[i]*k;D16(s,ref o,n,t);for(int i=0;i<n;i++)v[i].y=t[i]*k;D16(s,ref o,n,t);for(int i=0;i<n;i++)v[i].z=t[i]*k;
  for(int q=0;q<3;q++){D8(s,ref o,n,b);int h=8*q;for(int i=0;i<n;i++)v[i].n|=(uint)(b[i]^128)<<h;}D8(s,ref o,n,b);for(int i=0;i<n;i++)v[i].n|=(uint)b[i]<<24;
  D16(s,ref o,n,t);for(int i=0;i<n;i++)v[i].u=t[i];D16(s,ref o,n,t);for(int i=0;i<n;i++)v[i].v=t[i];
  for(int q=0;q<4;q++){D8(s,ref o,n,b);int h=8*q;for(int i=0;i<n;i++)v[i].c|=(uint)b[i]<<h;}
  return v;
 }
 /// <summary>Ground: 2 cm in the plane, 2 mm in height; the number is the kind of kerb.</summary>
 public static Corner[] Ground(string name){
  var e=Find(name);var s=Read(e);int n=e.a,o=0;var v=new Corner[n];var t=new short[n];var b=new byte[n];
  D16(s,ref o,n,t);for(int i=0;i<n;i++)v[i].x=t[i]*.02f;D16(s,ref o,n,t);for(int i=0;i<n;i++)v[i].y=t[i]*.002f;D16(s,ref o,n,t);for(int i=0;i<n;i++)v[i].z=t[i]*.02f;
  for(int q=0;q<3;q++){D8(s,ref o,n,b);int h=8*q;for(int i=0;i<n;i++)v[i].n|=(uint)(b[i]^128)<<h;}D8(s,ref o,n,b);for(int i=0;i<n;i++)v[i].n|=(uint)b[i]<<24;
  return v;
 }
 public static int[] Indices(string name){var b=Read(name);int n=b.Length/4,h=0;var o=new int[n];for(int i=0;i<n;i++){int d=b[i]|b[n+i]<<8|b[2*n+i]<<16|b[3*n+i]<<24;o[i]=h-d;if(d==0)h++;}return o;}
 /// <summary>Byte pictures predicted from their left, upper and upper left neighbour.</summary>
 public static void Grid(byte[] s,int from,int w,int h,byte[] d,int to,int step){
  for(int y=0;y<h;y++)for(int x=0;x<w;x++){int p=to+(y*w+x)*step,l=x>0?d[p-step]:0,u=y>0?d[p-w*step]:0,q=x>0&&y>0?d[p-(w+1)*step]:0;d[p]=(byte)(s[from+y*w+x]+l+u-q);}
 }
}
/// <summary>One vertex of the town, 24 bytes: Position Float32x3, Normal UNorm8x4 (normal + 128, number), Color UNorm8x4, TexCoord0 SNorm16x2.</summary>
[System.Runtime.InteropServices.StructLayout(System.Runtime.InteropServices.LayoutKind.Sequential)]
public struct Corner {public float x,y,z;public uint n,c;public short u,v;}
