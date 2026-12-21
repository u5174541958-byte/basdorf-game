using UnityEditor;

[InitializeOnLoad]
internal static class BasdorfWebSettings
{
    static BasdorfWebSettings()
    {
        // Cloud Build uses its own entry point instead of BuildBasdorf.Web.
        // GitHub Pages does not allow custom Content-Encoding headers.
        if (EditorUserBuildSettings.activeBuildTarget == BuildTarget.WebGL &&
            PlayerSettings.WebGL.compressionFormat != WebGLCompressionFormat.Disabled)
            PlayerSettings.WebGL.compressionFormat = WebGLCompressionFormat.Disabled;
    }
}
