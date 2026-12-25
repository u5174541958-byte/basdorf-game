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
  PlayerSettings.productName="BASDORF";PlayerSettings.companyName="Basdorf";PlayerSettings.bundleVersion=CityBuilder.Version;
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
  if(File.Exists(CityBuilder.ScenePath))CityBuilder.RefreshTextures();else CityBuilder.Build();
  CityBuilder.OpenAll();
  if(StaticOcclusionCulling.umbraDataSize==0)try{CityBuilder.Occlusion();}catch(Exception e){Debug.LogWarning("BASDORF: built without occlusion culling. "+e.Message);}
  // never mix with files of an older build
  string folder=target==BuildTarget.WebGL?file:Path.GetDirectoryName(file);if(Directory.Exists(folder))Directory.Delete(folder,true);Directory.CreateDirectory(folder);
  EditorSceneManager.OpenScene(CityBuilder.ScenePath);var scenes=CityBuilder.Scenes();
  if(scenes.Length<2)throw new FileNotFoundException("No map parts in "+CityBuilder.PartFolder+": BASDORF -> build the map first");
  var report=BuildPipeline.BuildPlayer(scenes,file,target,options);
  if(report.summary.result!=BuildResult.Succeeded)throw new Exception("Build failed: "+report.summary.result+", "+report.summary.totalErrors+" errors");
  Debug.Log($"BASDORF: {target} build in {folder}, {report.summary.totalSize/1048576} MB, {report.summary.totalTime.TotalMinutes:F1} min.");
 }
}
