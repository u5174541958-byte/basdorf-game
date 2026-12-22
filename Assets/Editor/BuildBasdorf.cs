using System;
using System.IO;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEditor.Build.Reporting;
using UnityEngine;

public class BasdorfImport : AssetPostprocessor {
 void OnPreprocessTexture(){
  if(!assetPath.StartsWith("Assets/Resources/"))return;
  var t=(TextureImporter)assetImporter;
  t.npotScale=TextureImporterNPOTScale.None;
  t.mipmapEnabled=true;t.anisoLevel=4;t.maxTextureSize=2048;
  if(assetPath.EndsWith("_nor_gl.jpg")){t.textureType=TextureImporterType.NormalMap;t.sRGBTexture=false;}
  if(assetPath.EndsWith("_Rough.jpg"))t.sRGBTexture=false;
  if(assetPath.EndsWith("Mask.png")||assetPath.EndsWith("Atlas.png")){
   t.maxTextureSize=4096;t.wrapMode=TextureWrapMode.Clamp;
   t.textureCompression=TextureImporterCompression.Uncompressed;
  }
 }
}
public static class BuildBasdorf {
 const string FileName="Assets/Scenes/Basdorf.unity";
 [MenuItem("BASDORF/Open Scene")]
 public static void Open(){
  if(!EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())return;
  EditorSceneManager.OpenScene(FileName);
 }
 [MenuItem("BASDORF/Build Web")]
 public static void Web(){
  PlayerSettings.WebGL.compressionFormat=WebGLCompressionFormat.Disabled;
  Build(BuildTarget.WebGL,"Builds/Web");
 }
 [MenuItem("BASDORF/Build Windows x64")]
 public static void Win(){Build(BuildTarget.StandaloneWindows64,"Builds/Windows/Basdorf.exe");}
 [MenuItem("BASDORF/Build Linux x64")]
 public static void Linux(){Build(BuildTarget.StandaloneLinux64,"Builds/Linux/Basdorf.x86_64");}
 static void Build(BuildTarget target,string dest){
  if(!BuildPipeline.IsBuildTargetSupported(BuildPipeline.GetBuildTargetGroup(target),target))throw new InvalidOperationException("Install Build Support for "+target+" in Unity Hub");
  PlayerSettings.productName="BASDORF";PlayerSettings.bundleVersion="0.4.0";
  Directory.CreateDirectory(Path.GetDirectoryName(dest));
  var result=BuildPipeline.BuildPlayer(new[]{FileName},dest,target,BuildOptions.None);
  if(result.summary.result!=BuildResult.Succeeded)throw new Exception("Build failed: "+result.summary.result);
 }
}
