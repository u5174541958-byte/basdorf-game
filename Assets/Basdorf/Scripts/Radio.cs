using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Text.RegularExpressions;
using UnityEngine;
using UnityEngine.Networking;

/// <summary>Car radio. Every station is on the air all the time in its own shuffled order, listened to or not: whoever tunes in lands in the middle of the program.
/// Stations of the game: Resources/Radio/stations.txt and a folder for each, then the pieces in Resources/Music. Stations of the user: folders in Music/BASDORF.</summary>
public sealed class Radio : MonoBehaviour {
 public sealed class Item {public string title,file;public AudioClip clip;public bool own;public float length;}
 public sealed class Station {public string id,name,tag;public Texture logo;public bool own;public readonly List<Item> items=new List<Item>(),queue=new List<Item>();public double pos;public Item Now=>queue.Count>0?queue[0]:null;}      // the first of the queue is on the air
 public readonly List<Station> stations=new List<Station>();public int at=-1;public bool on=true;public float volume=.6f,sign;public string note="",car="";public readonly float[] bars=new float[24];
 readonly AudioSource[] s=new AudioSource[2];readonly float[] gain=new float[2];readonly Item[] has=new Item[2];int cur;AudioSource fx,voice;float duck=1;AudioLowPassFilter muffle;AudioClip hiss,tick;readonly float[] spectrum=new float[512];
 float level,cut=22000,rise=1,wait,young;bool quick,sleeping;Item fetching;readonly System.Random rnd=new System.Random();
 public static string Folder=>Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.MyMusic),"BASDORF");
 static readonly string[] Pieces={"Ночная трасса","Туман над полем","Последний поезд","Мокрый асфальт"};
 public Station Q=>at>=0&&at<stations.Count?stations[at]:null;public Item Now=>Q?.Now;public float Place=>(float)(Q?.pos??0);public float Length=>Now?.length??0;public bool Playing=>on&&s[cur].isPlaying;
 void Awake(){
  for(int i=0;i<3;i++){var a=gameObject.AddComponent<AudioSource>();a.playOnAwake=false;a.loop=false;a.spatialBlend=0;a.ignoreListenerPause=true;a.priority=i;if(i<2){a.volume=0;s[i]=a;}else fx=a;}{var g0=new GameObject("voice");g0.transform.SetParent(transform);voice=g0.AddComponent<AudioSource>();voice.playOnAwake=false;voice.spatialBlend=0;voice.priority=0;}muffle=gameObject.AddComponent<AudioLowPassFilter>();muffle.cutoffFrequency=22000;hiss=Hiss();tick=Click();volume=PlayerPrefs.GetFloat("bf.music",.6f);
  var list=Resources.Load<TextAsset>("Radio/stations");if(list)foreach(var l in list.text.Split('\n')){var q=l.Trim().Split(';');if(q.Length<3||q[0]=="")continue;var n=new Station{id=q[0],name=q[1],tag=q[2],logo=Resources.Load<Texture2D>("Radio/"+q[0]+"/logo")};foreach(var c in Resources.LoadAll<AudioClip>("Radio/"+q[0]))n.items.Add(new Item{title=Title(c.name),file=c.name,clip=c,length=c.length});if(n.items.Count>0)stations.Add(n);}
  var b=new Station{id="BASDORF",name="Радио BASDORF",tag="Музыка, написанная для игры"};foreach(var c in Resources.LoadAll<AudioClip>("Music")){int i=int.TryParse(c.name,out int k)?k-1:-1;b.items.Add(new Item{title=i>=0&&i<Pieces.Length?Pieces[i]:c.name,file=c.name,clip=c,length=c.length});}if(b.items.Count>0)stations.Add(b);
  Look();at=stations.Count>0?0:-1;
 }
 /// <summary>A show with a date in its file name gets a readable name.</summary>
 static string Title(string f){var m=Regex.Match(f,@"(\d{4})-(\d\d)-(\d\d)[_ ]+#?(\d+)$");if(m.Success)return "Выпуск #"+m.Groups[4].Value+" · "+m.Groups[3].Value+"."+m.Groups[2].Value+"."+m.Groups[1].Value;return f.Replace('_',' ');}
 /// <summary>Looks for the files of the user again. Returns how many there are.</summary>
 public int Look(){
  string keep=Q?.id;int n=0;
  void Folder2(string d,string id,string name){
   var st=stations.Find(q=>string.Equals(q.id,id,StringComparison.OrdinalIgnoreCase));var old=st!=null?st.items.FindAll(i=>i.own):new List<Item>();var files=new List<string>();
   foreach(var f in Directory.GetFiles(d)){var e=Path.GetExtension(f).ToLowerInvariant();if(e==".mp3"||e==".ogg"||e==".wav")files.Add(f);}n+=files.Count;if(files.Count==0&&st==null)return;
   if(st==null){st=new Station{id=id,name=name,tag="Моя станция",own=true};foreach(var p in new[]{"logo.png","logo.jpg","cover.jpg","cover.png"}){var f=Path.Combine(d,p);if(!File.Exists(f))continue;var t=new Texture2D(2,2,TextureFormat.RGBA32,true);if(t.LoadImage(File.ReadAllBytes(f)))st.logo=t;break;}stations.Add(st);}
   foreach(var i in old)if(!files.Contains(i.file)){st.items.Remove(i);st.queue.Remove(i);}foreach(var f in files)if(!old.Exists(i=>i.file==f)){var i=new Item{title=Title(Path.GetFileNameWithoutExtension(f)),file=f,own=true};st.items.Add(i);if(st.queue.Count>0)st.queue.Insert(rnd.Next(1,st.queue.Count+1),i);}if(st.items.Count==0)stations.Remove(st);
  }
  try{if(Directory.Exists(Folder)){foreach(var d in Directory.GetDirectories(Folder))Folder2(d,Path.GetFileName(d),Path.GetFileName(d));Folder2(Folder,"*","Мои файлы");}}catch(Exception x){note="Папка с музыкой не читается: "+x.Message;}
  foreach(var q in stations)if(q.queue.Count==0)Air(q);if(keep!=null)at=Mathf.Max(0,stations.FindIndex(q=>q.id==keep));return n;
 }
 public void OpenFolder(){try{Directory.CreateDirectory(Folder);Application.OpenURL("file:///"+Folder.Replace('\\','/'));}catch(Exception x){note=x.Message;}}

 // ---- program: every round each piece once, in a new order, never the same twice in a row
 void Fill(Station q){var l=new List<Item>(q.items);for(int i=l.Count-1;i>0;i--){int k=rnd.Next(i+1);var t=l[i];l[i]=l[k];l[k]=t;}if(q.queue.Count>0&&l.Count>1&&l[0]==q.queue[q.queue.Count-1]){int k=rnd.Next(1,l.Count);l[0]=l[k];l[k]=q.queue[q.queue.Count-1];}q.queue.AddRange(l);}
 void Air(Station q){q.queue.Clear();if(q.items.Count==0)return;Fill(q);var last=PlayerPrefs.GetString("bf.air."+q.id,"");if(q.items.Count>1&&q.queue[0].file==last){int k=rnd.Next(1,q.queue.Count);var t=q.queue[0];q.queue[0]=q.queue[k];q.queue[k]=t;}Save("bf.air."+q.id,q.Now.file);q.pos=Math.Max(0,q.Now.length-90)*rnd.NextDouble();}       // not the one of the last time, and somewhere in the middle
 /// <summary>What fits right now: names of clips in Resources/Voice that start with host_.</summary>
 public Func<List<string>> mood;string lastTalk="";
 void Talk(Station q){if(q.id!="BASDORF"||mood==null)return;var l=mood();l.RemoveAll(n=>n==lastTalk);if(l.Count==0)return;var k=l[rnd.Next(l.Count)];var c=Resources.Load<AudioClip>("Voice/host_"+k);if(!c)return;lastTalk=k;q.queue.Insert(0,new Item{title="Ведущая Ирина",file="talk",clip=c,length=c.length});}
 /// <summary>The navigation speaks, the music steps back. false: there is no voice.</summary>
 public bool Say(string clip){var c=Resources.Load<AudioClip>("Voice/nav_"+clip);if(!c)return false;voice.clip=c;voice.Play();return true;}
 public bool Speaking=>voice.isPlaying;
 void Forward(Station q){if(q.queue.Count<2)Fill(q);bool talk=q.queue[0].file=="talk";q.queue.RemoveAt(0);if(!talk)Talk(q);q.pos=0;Save("bf.air."+q.id,q.Now.file);}
 static float Over(Item i)=>i.length>60?2.5f:.3f;
 void Pass(Station q,double d){if(q.Now==null||q.Now.length<=0)return;q.pos+=d;if(q.pos>=q.Now.length-Over(q.Now))Forward(q);}

 /// <summary>false: a check runs, nothing is written down.</summary>
 public bool keep=true;void Save(string k,string v){if(keep)PlayerPrefs.SetString(k,v);}

 // ---- knobs
 public void Tune(int i){if(stations.Count==0)return;i=(i%stations.Count+stations.Count)%stations.Count;bool same=i==at&&on;at=i;on=true;sign=4.5f;note="";if(!same)Crackle();Keep();}
 public void Turn(int d=1)=>Tune(on?at+d:at);
 public void Toggle(){if(stations.Count==0)return;if(on){on=false;sign=2;fx.PlayOneShot(tick,.5f);Keep();}else Tune(at);}
 public void Off(){if(on)Toggle();}
 /// <summary>Another piece of the same station.</summary>
 public void Skip(){var q=Q;if(q==null)return;Forward(q);if(q.Now.length>600)q.pos=q.Now.length*rnd.NextDouble()*.8;on=true;sign=4.5f;Crackle();Keep();}
 public void SetVolume(float v){volume=Mathf.Clamp01(v);if(keep)PlayerPrefs.SetFloat("bf.music",volume);}
 public void Tick()=>fx.PlayOneShot(tick,.35f);AudioClip beep;
 AudioClip gong;
 /// <summary>The navigation has something to say.</summary>
 public void Chime(){if(!gong){var d=new float[30000];for(int i=0;i<d.Length;i++){float t=i/44100f;d[i]=(Mathf.Sin(t*880*6.2832f)*Mathf.Exp(-t*7)+(t>.16f?Mathf.Sin((t-.16f)*1174.7f*6.2832f)*Mathf.Exp(-(t-.16f)*6):0))*.22f*Mathf.Min(1,t*200);}gong=Make("gong",d);}fx.PlayOneShot(gong,.6f);}
 AudioClip swish;
 /// <summary>The blade of the wiper.</summary>
 public void Swish(float v=.16f){if(!swish){var d=new float[15000];var r=new System.Random(8);float a=0,b=0;for(int i=0;i<d.Length;i++){float t=i/(float)d.Length,x=(float)(r.NextDouble()*2-1);a+=(x-a)*.16f;b+=(a-b)*.03f;d[i]=(a-b)*Mathf.Sin(t*Mathf.PI)*1.6f+(t>.93f?Mathf.Sin(i*.045f)*(1-t)*5:0);}swish=Make("swish",d);}fx.PlayOneShot(swish,v);}
 /// <summary>Parking aid.</summary>
 public void Beep(float v=.5f){if(!beep){var d=new float[3600];for(int i=0;i<d.Length;i++)d[i]=Mathf.Sin(i*.1710f)*Mathf.Min(1,Mathf.Min(i,d.Length-i)/160f)*.35f;beep=Make("beep",d);}fx.PlayOneShot(beep,v);}
 void Crackle(){quick=true;rise=3.4f;wait=.13f;fx.PlayOneShot(hiss,.55f);}
 void Keep(){if(car!="")Save("bf.radio."+car,on?Q.id:"-"+Q.id);}
 void Enter(string id){car=id;var v=PlayerPrefs.GetString("bf.radio."+id,"");bool off=v.StartsWith("-");if(off)v=v.Substring(1);int i=stations.FindIndex(q=>q.id==v);bool other=i>=0&&i!=at;if(i>=0)at=i;on=!off;if(on)sign=4.5f;if(other){quick=true;rise=2;}}

 // ---- once per picture
 /// <summary>run: the game is not paused; id: the car somebody sits in, null outside; near: how loud it arrives, 0 to 1; clear: what the walls let through, hertz.</summary>
 public void Feed(bool run,string id,float near,float clear,float master,float dt){
  if(id!=null&&id!=car)Enter(id);sign=Mathf.Max(0,sign-dt);var q=Q;bool hear=run&&on&&near>.002f&&q!=null;cut=Mathf.Lerp(cut,clear,1-Mathf.Exp(-dt*7));muffle.cutoffFrequency=cut;level=Mathf.MoveTowards(level,hear?near:0,dt*(hear?2.5f:5));fx.volume=volume*master*Mathf.Max(near,.3f);voice.volume=Mathf.Clamp01(.35f+volume)*master*(near>.5f?1:0);duck=Mathf.MoveTowards(duck,voice.isPlaying?.30f:1,dt*(voice.isPlaying?4:1.6f));
  if(run)foreach(var o in stations)if(o!=q||!hear||sleeping||has[cur]!=q.Now)Pass(o,dt);
  if(hear){
   var it=q.Now;wait-=dt;if(sleeping){sleeping=false;if(has[cur]==it&&s[cur].clip){s[cur].UnPause();if(!s[cur].isPlaying)s[cur].Play();s[cur].time=(float)Math.Min(q.pos,it.length-.5);young=0;}}
   if(it!=has[cur]){
    if(quick){gain[cur]=0;}if(!it.clip){if(fetching!=it){fetching=it;StartCoroutine(Fetch(it,q));}}
    else if(wait<=0){cur=1-cur;Drop(cur);has[cur]=it;var a=s[cur];a.clip=it.clip;a.volume=0;gain[cur]=0;a.Play();if(q.pos>.05)a.time=(float)Math.Min(q.pos,Math.Max(0,it.length-.5));young=0;if(!quick)rise=it.length>60?.45f:3;quick=false;}
   }else{
    var a=s[cur];young+=dt;if(a.isPlaying){float t=a.time;if(young<.6f&&Math.Abs(t-q.pos)>2){if(young>.25f){a.time=(float)q.pos;young=0;}}else q.pos=t;if(q.pos>=it.length-Over(it))Forward(q);}else if(young>.5f){if(q.pos>=it.length-3)Forward(q);else{a.Play();a.time=(float)Math.Min(q.pos,it.length-.5);young=0;}}
   }
  }else if(level<=0&&!sleeping){sleeping=true;foreach(var a in s)if(a.isPlaying)a.Pause();}
  for(int i=0;i<2;i++){bool mine=i==cur&&(q==null||has[i]==q.Now||!quick);gain[i]=Mathf.MoveTowards(gain[i],mine?1:0,dt*(mine?rise:Mathf.Max(rise,.4f)));s[i].volume=Mathf.Sqrt(gain[i])*level*volume*master*duck;if(i!=cur&&gain[i]<=0&&has[i]!=null&&!sleeping)Drop(i);}
  if(hear&&s[cur].isPlaying){s[cur].GetSpectrumData(spectrum,0,FFTWindow.BlackmanHarris);for(int i=0;i<bars.Length;i++){int lo=Mathf.Clamp((int)Mathf.Pow(2,i*8.6f/bars.Length),1,510),hi=Mathf.Clamp((int)Mathf.Pow(2,(i+1)*8.6f/bars.Length),lo+1,511);float m=0;for(int k=lo;k<hi;k++)m=Mathf.Max(m,spectrum[k]);float v=Mathf.Clamp01(Mathf.Pow(m/Mathf.Max(.02f,s[cur].volume)*(1+i*.35f),.45f)*.95f);bars[i]=v>bars[i]?Mathf.Lerp(bars[i],v,.6f):Mathf.Max(v,bars[i]-dt*1.9f);}}else for(int i=0;i<bars.Length;i++)bars[i]=Mathf.Max(0,bars[i]-dt*1.5f);
 }
 void Drop(int i){s[i].Stop();s[i].clip=null;var h=has[i];has[i]=null;if(h!=null&&h.own&&h.clip&&has[1-i]!=h){Destroy(h.clip);h.clip=null;}}
 IEnumerator Fetch(Item t,Station q){
  var e=Path.GetExtension(t.file).ToLowerInvariant();using(var w=UnityWebRequestMultimedia.GetAudioClip(new Uri(t.file).AbsoluteUri,e==".mp3"?AudioType.MPEG:e==".ogg"?AudioType.OGGVORBIS:AudioType.WAV)){
   ((DownloadHandlerAudioClip)w.downloadHandler).streamAudio=true;yield return w.SendWebRequest();AudioClip c=w.result==UnityWebRequest.Result.Success?DownloadHandlerAudioClip.GetContent(w):null;if(!c||c.length<=0){note="Файл не читается: "+t.title;q.items.Remove(t);if(q.Now==t&&q.items.Count>0)Forward(q);q.queue.Remove(t);}
   else{t.clip=c;bool fresh=t.length<=0;t.length=c.length;if(fresh&&q.Now==t&&q.pos<=0&&c.length>600)q.pos=c.length*rnd.NextDouble()*.8;}
  }if(fetching==t)fetching=null;
 }
 /// <summary>How loud the music is right now, for the check.</summary>
 public float Loud(){var d=new float[1024];s[cur].GetOutputData(d,0);double e=0;foreach(var v in d)e+=v*v;return (float)Math.Sqrt(e/d.Length);}

 // ---- small sounds
 static AudioClip Make(string n,float[] d){var c=AudioClip.Create(n,d.Length,1,44100,false);c.SetData(d,0);return c;}
 /// <summary>What is heard between two stations.</summary>
 static AudioClip Hiss(){var d=new float[18500];var r=new System.Random(5);float lo=0,hi=0;double ph=0;for(int i=0;i<d.Length;i++){float t=i/(float)d.Length,x=(float)(r.NextDouble()*2-1);lo+=(x-lo)*.42f;hi+=(lo-hi)*.05f;ph+=(700+2900*t*t+260*Math.Sin(t*31))*2*Math.PI/44100;d[i]=((lo-hi)*.62f+(float)Math.Sin(ph)*.05f*(1-t))*Mathf.Min(1,t*18)*Mathf.Pow(1-t,.7f)*(.75f+.25f*Mathf.Sin(t*57));}return Make("hiss",d);}
 static AudioClip Click(){var d=new float[700];for(int i=0;i<d.Length;i++)d[i]=Mathf.Sin(i*.31f)*Mathf.Exp(-i*.011f)*.5f;return Make("tick",d);}
}
