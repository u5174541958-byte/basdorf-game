using UnityEditor;

/// <summary>The project has no stored PlayerSettings: colour space and web options are set when the editor starts.</summary>
[InitializeOnLoad]
internal static class BasdorfWebSettings {
 static BasdorfWebSettings(){
  if(PlayerSettings.colorSpace!=UnityEngine.ColorSpace.Linear)EditorApplication.delayCall+=BuildBasdorf.Settings;
 }
}
