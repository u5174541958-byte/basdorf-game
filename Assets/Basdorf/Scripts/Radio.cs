using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using UnityEngine;
using UnityEngine.Networking;

/// <summary>Music in the car: the pieces that come with the game (Resources/Music) and whatever lies in the folder BASDORF of the music of the user (mp3, ogg, wav).</summary>
public sealed class Radio : MonoBehaviour {
 public sealed class Track {public string title,by,file;public AudioClip clip;public bool own;public float length;}
 public readonly List<Track> tracks=new List<Track>();public int now=-1;public bool on;public float volume=.6f;public string note="";
 AudioSource a;AudioLowPassFilter muffle;float level,cut=22000;int wait;public readonly float[] bars=new float[24];readonly float[] spectrum=new float[512];bool loading;
 public static string Folder=>Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.MyMusic),"BASDORF");
 static readonly string[] Own={"Ночная трасса","Туман над полем","Последний поезд","Мокрый асфальт"};
 void Awake(){
  a=gameObject.AddComponent<AudioSource>();a.playOnAwake=false;a.loop=false;a.spatialBlend=0;a.volume=0;a.ignoreListenerPause=true;muffle=gameObject.AddComponent<AudioLowPassFilter>();muffle.cutoffFrequency=22000;
  volume=PlayerPrefs.GetFloat("bf.music",.6f);foreach(var c in Resources.LoadAll<AudioClip>("Music")){int i=int.TryParse(c.name,out int k)?k-1:-1;tracks.Add(new Track{title=i>=0&&i<Own.Length?Own[i]:c.name,by="Радио BASDORF",clip=c,length=c.length,file=c.name});}tracks.Sort((x,y)=>string.CompareOrdinal(x.file,y.file));Look();now=tracks.Count>0?Mathf.Clamp(PlayerPrefs.GetInt("bf.track",0),0,tracks.Count-1):-1;
 }
 /// <summary>Looks for the files of the user again.</summary>
 public void Look(){
  string keep=Now?.file;tracks.RemoveAll(t=>t.own);try{var d=Folder;if(Directory.Exists(d))foreach(var f in Directory.GetFiles(d)){var e=Path.GetExtension(f).ToLowerInvariant();if(e!=".mp3"&&e!=".ogg"&&e!=".wav")continue;var n=Path.GetFileNameWithoutExtension(f);int i=n.IndexOf(" - ",StringComparison.Ordinal);tracks.Add(new Track{title=i>0?n.Substring(i+3):n,by=i>0?n.Substring(0,i):"Мои файлы",file=f,own=true});}}catch(Exception x){note="Папка с музыкой не читается: "+x.Message;}
  if(keep!=null){int k=tracks.FindIndex(t=>t.file==keep);now=k>=0?k:Mathf.Min(now,tracks.Count-1);}
 }
 public Track Now=>now>=0&&now<tracks.Count?tracks[now]:null;public float Place=>a&&a.clip?a.time:0;public float Length=>Now!=null?Now.length:0;public bool Playing=>on&&a.isPlaying;
 public void OpenFolder(){try{Directory.CreateDirectory(Folder);Application.OpenURL("file:///"+Folder.Replace('\\','/'));}catch(Exception x){note=x.Message;}}
 public void Toggle(){if(tracks.Count==0)return;on=!on;if(on&&a.clip==null)Play(now<0?0:now);else if(on)a.UnPause();}
 public void Play(int i){if(tracks.Count==0)return;now=(i%tracks.Count+tracks.Count)%tracks.Count;on=true;PlayerPrefs.SetInt("bf.track",now);note="";StopAllCoroutines();loading=false;var t=tracks[now];if(t.clip){Begin(t);return;}a.Stop();a.clip=null;StartCoroutine(Fetch(t));}
 public void Next(int d=1)=>Play(now+d);
 public void Seek(float k){if(a.clip)a.time=Mathf.Clamp(k,0,.999f)*a.clip.length;}
 public void SetVolume(float v){volume=Mathf.Clamp01(v);PlayerPrefs.SetFloat("bf.music",volume);}
 void Begin(Track t){a.clip=t.clip;t.length=t.clip.length;a.time=0;a.Play();wait=8;}
 IEnumerator Fetch(Track t){
  loading=true;var e=Path.GetExtension(t.file).ToLowerInvariant();using(var q=UnityWebRequestMultimedia.GetAudioClip(new Uri(t.file).AbsoluteUri,e==".mp3"?AudioType.MPEG:e==".ogg"?AudioType.OGGVORBIS:AudioType.WAV)){
   ((DownloadHandlerAudioClip)q.downloadHandler).streamAudio=true;yield return q.SendWebRequest();if(q.result!=UnityWebRequest.Result.Success){note="Файл не читается: "+t.title;loading=false;yield break;}
   var c=DownloadHandlerAudioClip.GetContent(q);if(!c||c.length<=0){note="Файл не читается: "+t.title;loading=false;yield break;}t.clip=c;if(Now==t)Begin(t);
  }loading=false;
 }
 /// <summary>Once per picture. live: somebody sits in the car and the game runs; inside: seen from the seat.</summary>
 public void Feed(bool live,bool inside,float master,float dt){
  bool play=live&&on;level=Mathf.MoveTowards(level,play?1:0,dt*(play?2.5f:4));a.volume=level*volume*master*(inside?1:.55f);cut=Mathf.Lerp(cut,inside?22000:1500,1-Mathf.Exp(-dt*6));muffle.cutoffFrequency=cut;
  if(!play&&level<=0&&a.isPlaying)a.Pause();else if(play&&a.clip&&!a.isPlaying&&!loading){if(wait>0){wait--;a.UnPause();}else if(a.time<=.01f||a.time>=a.clip.length-.15f)Next();else a.UnPause();}
  if(play&&a.isPlaying){wait=8;a.GetSpectrumData(spectrum,0,FFTWindow.BlackmanHarris);for(int i=0;i<bars.Length;i++){int lo=Mathf.Clamp((int)Mathf.Pow(2,i*8.6f/bars.Length),1,510),hi=Mathf.Clamp((int)Mathf.Pow(2,(i+1)*8.6f/bars.Length),lo+1,511);float m=0;for(int k=lo;k<hi;k++)m=Mathf.Max(m,spectrum[k]);float v=Mathf.Clamp01(Mathf.Pow(m/Mathf.Max(.02f,a.volume)*(1+i*.35f),.45f)*.95f);bars[i]=v>bars[i]?Mathf.Lerp(bars[i],v,.6f):Mathf.Max(v,bars[i]-dt*1.9f);}}else for(int i=0;i<bars.Length;i++)bars[i]=Mathf.Max(0,bars[i]-dt*1.5f);
 }
}
