using System;
using System.IO;
using UnityEditor;
using UnityEditor.Build.Reporting;
using UnityEditor.SceneManagement;
using UnityEngine;

/// <summary>Player builds. Every build starts from the current scene files (main scene and map parts); the city is built first when it is missing.</summary>
public static class BuildBasdorf {
 [MenuItem("BASDORF/Собрать для Windows",priority=40)] public static void Win(){Build(BuildTarget.StandaloneWindows64,"Builds/Windows/Basdorf.exe",BuildOptions.None);}
 [MenuItem("BASDORF/Собрать для браузера (WebGL)",priority=41)] public static void Web(){Build(BuildTarget.WebGL,"Builds/Web",BuildOptions.None);}
 [MenuItem("BASDORF/Собрать для Linux",priority=42)] public static void Linux(){Build(BuildTarget.StandaloneLinux64,"Builds/Linux/Basdorf.x86_64",BuildOptions.None);}
 /// <summary>Development build that checks itself: Basdorf.x86_64 -check writes check.txt and ends with code 0 or 1.</summary>
 public static void LinuxCheck(){Build(BuildTarget.StandaloneLinux64,"Builds/LinuxCheck/Basdorf.x86_64",BuildOptions.Development);}

 public static void Settings(){
  PlayerSettings.productName="BASDORF";PlayerSettings.companyName="Basdorf";PlayerSettings.bundleVersion="2.0.2";
  PlayerSettings.colorSpace=ColorSpace.Linear;PlayerSettings.bakeCollisionMeshes=true;PlayerSettings.runInBackground=false;
  PlayerSettings.WebGL.compressionFormat=WebGLCompressionFormat.Disabled;   // simple web servers and GitHub Pages send no Content-Encoding header
  PlayerSettings.WebGL.dataCaching=true;PlayerSettings.WebGL.initialMemorySize=256;PlayerSettings.WebGL.maximumMemorySize=2048;
 }
 static void Build(BuildTarget target,string file,BuildOptions options){
  var group=BuildPipeline.GetBuildTargetGroup(target);
  if(!BuildPipeline.IsBuildTargetSupported(group,target))throw new InvalidOperationException("Install Build Support for "+target+" in Unity Hub");
  if(!Application.isBatchMode&&!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())return;
  Settings();
  if(EditorUserBuildSettings.activeBuildTarget!=target){
   if(Application.isBatchMode)throw new InvalidOperationException("Start Unity with -buildTarget for "+target+": a running batch editor cannot change its platform.");
   if(!EditorUserBuildSettings.SwitchActiveBuildTarget(group,target))throw new InvalidOperationException("Cannot switch to "+target);
  }
  if(File.Exists(CityBuilder.ScenePath)){
   EditorSceneManager.OpenScene(CityBuilder.ScenePath);
   var existing=UnityEngine.Object.FindFirstObjectByType<BasdorfMap>();
   if(!existing||existing.version!=CityBuilder.Version)
    throw new InvalidOperationException("The generated map belongs to an older version. Open the project in Unity and run BASDORF / 1. Построить карту (backup is automatic), then build again. Existing scenes have not been overwritten.");
   CityBuilder.RefreshTextures();
  }else CityBuilder.Build();
  CityBuilder.OpenAll();
  if(StaticOcclusionCulling.umbraDataSize==0)try{CityBuilder.Occlusion();}catch(Exception e){Debug.LogWarning("BASDORF: built without occlusion culling. "+e.Message);}
  // Build into a fresh sibling directory: a failed build cannot erase the last working player.
  string folder=target==BuildTarget.WebGL?file:Path.GetDirectoryName(file);
  string staging=folder+".staging-"+Guid.NewGuid().ToString("N");Directory.CreateDirectory(staging);
  string stagedFile=target==BuildTarget.WebGL?staging:Path.Combine(staging,Path.GetFileName(file));
  EditorSceneManager.OpenScene(CityBuilder.ScenePath);var scenes=CityBuilder.Scenes();
  if(scenes.Length<2)throw new FileNotFoundException("No map parts in "+CityBuilder.PartFolder+": BASDORF -> build the map first");
  var report=BuildPipeline.BuildPlayer(scenes,stagedFile,target,options);
  if(report.summary.result!=BuildResult.Succeeded)throw new Exception("Build failed: "+report.summary.result+", "+report.summary.totalErrors+" errors; previous build retained; staging: "+staging);
  string expected=target==BuildTarget.WebGL?Path.Combine(staging,"index.html"):stagedFile;
  if(!File.Exists(expected))throw new IOException("Build reported success but output is absent: "+expected);
  File.WriteAllText(Path.Combine(staging,"build-info.txt"),"version="+PlayerSettings.bundleVersion+"\nlabel="+CityBuilder.Version+"\nunity="+Application.unityVersion+"\ntarget="+target+"\nutc="+DateTime.UtcNow.ToString("O")+"\n");
  string backup=folder+".previous-"+Guid.NewGuid().ToString("N");
  bool backedUp=false;
  try{
   if(Directory.Exists(folder)){Directory.Move(folder,backup);backedUp=true;}
   Directory.Move(staging,folder);
  }catch{
   if(backedUp&&!Directory.Exists(folder))Directory.Move(backup,folder);
   throw;
  }
  if(backedUp)Debug.Log("BASDORF: previous player preserved at "+backup);
  Debug.Log($"BASDORF: {target} build in {folder}, {report.summary.totalSize/1048576} MB, {report.summary.totalTime.TotalMinutes:F1} min.");

 }
}
