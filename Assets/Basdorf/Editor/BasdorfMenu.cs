using System;
using System.IO;
using UnityEditor;
using UnityEditor.Build;
using UnityEditor.Build.Reporting;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;

/// <summary>Menu BASDORF: play, build, check. Sets the project up when it is opened for the first time.</summary>
[InitializeOnLoad] public static class BasdorfMenu {
 const string Scene="Assets/Basdorf/Basdorf.unity",Game="Builds/Windows/BASDORF.exe",Icon="Assets/Basdorf/Icon.png";
 static BasdorfMenu(){EditorApplication.delayCall+=First;EditorApplication.update+=Listen;SceneView.duringSceneGui+=Note;}
 /// <summary>The scene is empty on purpose: the town is drawn by View.cs while playing.</summary>
 static GUIStyle note;
 static void Note(SceneView v){
  if(Event.current.type!=EventType.Repaint||EditorApplication.isPlaying||EditorSceneManager.GetActiveScene().path!=Scene)return;note??=new GUIStyle(EditorStyles.boldLabel){fontSize=20,alignment=TextAnchor.MiddleCenter,wordWrap=true};note.normal.textColor=Color.white;
  Handles.BeginGUI();var r=new Rect(v.position.width/2-260,v.position.height/2-60,520,90);EditorGUI.DrawRect(r,new Color(.05f,.09f,.09f,.85f));note.Draw(r,"Город появляется во время игры.\nНажми ▶ вверху или меню BASDORF, «Играть».",false,false,false,false);Handles.EndGUI();
 }
 // ---- orders from a file, for work without hands: Check/go.txt holds one word per line: test, shaders, windows, run, window, pack. New files are imported first
 static double next;
 static void Listen(){
  if(EditorApplication.timeSinceStartup<next||EditorApplication.isPlayingOrWillChangePlaymode||EditorApplication.isCompiling||EditorApplication.isUpdating)return;next=EditorApplication.timeSinceStartup+.7;
  const string go="Check/go.txt",todo="Check/todo.txt";if(File.Exists(go)){File.Delete(todo);File.Move(go,todo);File.WriteAllText("Check/state.txt","import\n");Unpack();AssetDatabase.Refresh(ImportAssetOptions.ForceSynchronousImport);return;}
  if(!File.Exists(todo))return;var l=new System.Collections.Generic.List<string>(File.ReadAllLines(todo));if(EditorUtility.scriptCompilationFailed){File.Delete(todo);File.WriteAllText("Check/state.txt","scripts do not compile\n");return;}if(l.Count==0){File.Delete(todo);File.WriteAllText("Check/state.txt","ready\n");return;}
  var w=l[0].Trim();if((w=="windows"||w=="run"||w=="window")&&System.Diagnostics.Process.GetProcessesByName("BASDORF").Length>0){File.WriteAllText("Check/state.txt","waits until the game is closed\n");return;}l.RemoveAt(0);File.WriteAllLines(todo,l);File.WriteAllText("Check/state.txt",w+"\n");if(w=="test")Test();else if(w=="shaders")Shaders();else if(w=="windows")Build(BuildOptions.None,Game,false);else if(w=="pack")Pack();else if(w=="run")Run(false);else if(w=="window")Run(true);
 }
 /// <summary>Check/new.zip: changed files of the project in one archive.</summary>
 static void Unpack(){
  const string z="Check/new.zip";if(!File.Exists(z))return;var root=Path.GetFullPath(".")+Path.DirectorySeparatorChar;
  using(var q=System.IO.Compression.ZipFile.OpenRead(z))foreach(var e in q.Entries){if(e.FullName.EndsWith("/"))continue;var to=Path.GetFullPath(Path.Combine(root,e.FullName));if(!to.StartsWith(root+"Assets")&&!to.StartsWith(root+"Check"))continue;Directory.CreateDirectory(Path.GetDirectoryName(to));using(var r=e.Open())using(var w=new FileStream(to,FileMode.Create))r.CopyTo(w);}
  File.Delete(z);
 }
 static void First(){
  if(EditorApplication.isPlayingOrWillChangePlaymode||EditorApplication.isCompiling){EditorApplication.delayCall+=First;return;}
  foreach(var n in new[]{"LeafSurface.hlsl","CardSurface.hlsl","SkySurface.hlsl","CubeSurface.hlsl","GlowSurface.hlsl","OutSurface.hlsl","Sky.shader","Screen.shader","GroundSurface.hlsl"}){var old="Assets/Basdorf/Resources/Shaders/"+n;if(File.Exists(old))AssetDatabase.DeleteAsset(old);}       // drawn differently since 2.2.0
  if(File.Exists("Assets/StreamingAssets/basdorf/tex_0.bpk"))AssetDatabase.DeleteAsset("Assets/StreamingAssets/basdorf/tex_0.bpk");          // its pictures are in walls_*.bpk now
  bool changed=false;void Set(bool wrong,Action f){if(!wrong)return;f();changed=true;}
  Set(PlayerSettings.colorSpace!=ColorSpace.Linear,()=>PlayerSettings.colorSpace=ColorSpace.Linear);Set(PlayerSettings.companyName!="BASDORF",()=>PlayerSettings.companyName="BASDORF");Set(PlayerSettings.productName!="BASDORF",()=>PlayerSettings.productName="BASDORF");Set(PlayerSettings.bundleVersion!=Version,()=>PlayerSettings.bundleVersion=Version);
  Set(PlayerSettings.fullScreenMode!=FullScreenMode.FullScreenWindow,()=>PlayerSettings.fullScreenMode=FullScreenMode.FullScreenWindow);Set(!PlayerSettings.resizableWindow,()=>PlayerSettings.resizableWindow=true);Set(!PlayerSettings.defaultIsNativeResolution,()=>PlayerSettings.defaultIsNativeResolution=true);Set(!PlayerSettings.enableFrameTimingStats,()=>PlayerSettings.enableFrameTimingStats=true);
  Set(PlayerSettings.GetUseDefaultGraphicsAPIs(BuildTarget.StandaloneWindows64)||PlayerSettings.GetGraphicsAPIs(BuildTarget.StandaloneWindows64)[0]!=GraphicsDeviceType.Direct3D11,()=>{PlayerSettings.SetUseDefaultGraphicsAPIs(BuildTarget.StandaloneWindows64,false);PlayerSettings.SetGraphicsAPIs(BuildTarget.StandaloneWindows64,new[]{GraphicsDeviceType.Direct3D11});});
  if(PlayerSettings.SplashScreen.show)PlayerSettings.SplashScreen.show=false;
  var icon=AssetDatabase.LoadAssetAtPath<Texture2D>(Icon);if(icon){var own=PlayerSettings.GetIcons(NamedBuildTarget.Unknown,IconKind.Any);Set(own.Length==0||own[0]!=icon,()=>{if(AssetImporter.GetAtPath(Icon) is TextureImporter t&&t.textureType!=TextureImporterType.GUI){t.textureType=TextureImporterType.GUI;t.textureCompression=TextureImporterCompression.Uncompressed;t.SaveAndReimport();}PlayerSettings.SetIcons(NamedBuildTarget.Unknown,new[]{AssetDatabase.LoadAssetAtPath<Texture2D>(Icon)},IconKind.Any);});}
  if(!File.Exists(Scene)){var s=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);EditorSceneManager.SaveScene(s,Scene);changed=true;}
  if(EditorBuildSettings.scenes.Length!=1||EditorBuildSettings.scenes[0].path!=Scene){EditorBuildSettings.scenes=new[]{new EditorBuildSettingsScene(Scene,true)};changed=true;}
  if(string.IsNullOrEmpty(EditorSceneManager.GetActiveScene().path))EditorSceneManager.OpenScene(Scene);if(changed){AssetDatabase.SaveAssets();Debug.Log("BASDORF: проект настроен. Нажми Play или выбери в меню BASDORF пункт «Играть».");}
 }
 public const string Version="2.10.0";
 [MenuItem("BASDORF/Играть",priority=0)] static void Play(){if(EditorApplication.isPlaying)return;if(EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo()){EditorSceneManager.OpenScene(Scene);EditorApplication.isPlaying=true;}}
 [MenuItem("BASDORF/Собрать игру для Windows",priority=20)] static void Windows(){Build(BuildOptions.None,Game,true);}
 [MenuItem("BASDORF/Открыть папку с игрой",priority=21)] static void Open(){var d=Path.GetFullPath("Builds/Windows");if(!Directory.Exists(d))EditorUtility.DisplayDialog("BASDORF","Сначала собери игру: меню BASDORF, «Собрать игру для Windows».","Хорошо");else EditorUtility.RevealInFinder(Path.Combine(d,"BASDORF.exe"));}
 [MenuItem("BASDORF/Проверка/Картинки, скорость, езда",priority=40)] static void Test(){Directory.CreateDirectory("Check");if(File.Exists("Check/job.txt"))File.Copy("Check/job.txt","Check/check.txt",true);else File.WriteAllText("Check/check.txt","quality 3\nplaces\nplace 0\nspeed 4\ndrive -179 314 725 14\n");Play();}
 [MenuItem("BASDORF/Проверка/Шейдеры",priority=41)] static void Shaders(){
  var w=new System.Text.StringBuilder();int bad=0;foreach(var g in AssetDatabase.FindAssets("t:Shader",new[]{"Assets/Basdorf"})){var p=AssetDatabase.GUIDToAssetPath(g);AssetDatabase.ImportAsset(p,ImportAssetOptions.ForceUpdate|ImportAssetOptions.ForceSynchronousImport);var s=AssetDatabase.LoadAssetAtPath<Shader>(p);var m=new Material(s);for(int i=0;i<m.passCount;i++){ShaderUtil.CompilePass(m,i,true);}UnityEngine.Object.DestroyImmediate(m);int n=ShaderUtil.GetShaderMessageCount(s);w.AppendLine(p+": "+(s.isSupported?"ok":"NOT SUPPORTED")+", messages "+n);foreach(var x in ShaderUtil.GetShaderMessages(s)){w.AppendLine("  "+x.severity+" "+x.platform+" "+x.file+":"+x.line+" "+x.message+" "+(x.messageDetails??"").Split('\n')[0]);if(x.severity==UnityEditor.Rendering.ShaderCompilerMessageSeverity.Error)bad++;}}
  foreach(var g in AssetDatabase.FindAssets("t:ComputeShader",new[]{"Assets/Basdorf"})){var p=AssetDatabase.GUIDToAssetPath(g);AssetDatabase.ImportAsset(p,ImportAssetOptions.ForceUpdate|ImportAssetOptions.ForceSynchronousImport);var s=AssetDatabase.LoadAssetAtPath<ComputeShader>(p);var l=ShaderUtil.GetComputeShaderMessages(s);w.AppendLine(p+": messages "+l.Length);foreach(var x in l){w.AppendLine("  "+x.severity+" "+x.platform+" "+x.file+":"+x.line+" "+x.message);if(x.severity==UnityEditor.Rendering.ShaderCompilerMessageSeverity.Error)bad++;}}
  Directory.CreateDirectory("Check");File.WriteAllText("Check/shaders.txt",w+"errors "+bad+"\n");Debug.Log("BASDORF: шейдеры проверены, ошибок "+bad);
 }
 /// <summary>Settings and .meta files of the project in one archive, for the repository.</summary>
 static void Pack(){var z="Check/project.zip";File.Delete(z);using(var f=new FileStream(z,FileMode.Create))using(var q=new System.IO.Compression.ZipArchive(f,System.IO.Compression.ZipArchiveMode.Create)){void Add(string n){using(var t=q.CreateEntry(n.Replace('\\','/')).Open()){var b=File.ReadAllBytes(n);t.Write(b,0,b.Length);}}foreach(var n in Directory.GetFiles("Assets","*.meta",SearchOption.AllDirectories))Add(n);foreach(var n in Directory.GetFiles("ProjectSettings","*",SearchOption.AllDirectories))Add(n);foreach(var n in Directory.GetFiles("Packages"))Add(n);Add(Scene);}}
 /// <summary>Starts the built game, without a window or as a player would, and lets it check itself. Results: Builds/Windows/Check.</summary>
 static void Run(bool window){Directory.CreateDirectory("Builds/Windows/Check");File.Copy("Check/job.txt","Builds/Windows/Check/check.txt",true);var p=new System.Diagnostics.Process();p.StartInfo.FileName=Path.GetFullPath(Game);p.StartInfo.Arguments=(window?"":"-batchmode ")+"-check -logFile \""+Path.GetFullPath("Builds/Windows/Check/player.log")+"\"";p.StartInfo.UseShellExecute=false;p.Start();}
 static string Messages(BuildReport r){var w=new System.Text.StringBuilder();var seen=new System.Collections.Generic.HashSet<string>();foreach(var step in r.steps)foreach(var m in step.messages)if(m.type!=LogType.Log&&seen.Add(m.content))w.AppendLine("["+m.type+"] "+step.name+": "+m.content);return w.ToString();}
 static void Build(BuildOptions o,string path,bool show){
  First();var d=Path.GetDirectoryName(path);Directory.CreateDirectory(d);var r=BuildPipeline.BuildPlayer(new BuildPlayerOptions{scenes=new[]{Scene},locationPathName=path,target=BuildTarget.StandaloneWindows64,targetGroup=BuildTargetGroup.Standalone,options=o});var s=r.summary;Directory.CreateDirectory("Check");File.WriteAllText("Check/build.txt",s.result+"\n"+s.totalErrors+" errors, "+s.totalWarnings+" warnings\n"+(s.totalSize/1048576)+" MB, "+s.totalTime+"\n"+Messages(r));
  if(s.result==BuildResult.Succeeded){Debug.Log("BASDORF: игра собрана, "+(s.totalSize/1048576)+" МБ. "+Path.GetFullPath(path));if(show)EditorUtility.RevealInFinder(path);}else Debug.LogError("BASDORF: сборка не удалась, ошибок "+s.totalErrors);
 }
}
