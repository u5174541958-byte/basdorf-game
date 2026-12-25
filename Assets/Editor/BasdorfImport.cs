using System.IO;
using UnityEditor;
using UnityEngine;

/// <summary>Import rules for Assets/Data/Textures and the pictures of the zones in Assets/Data/Zones: mip maps, anisotropic filter, streaming and formats per platform.</summary>
public sealed class BasdorfImport : AssetPostprocessor {
 public const string Folder="Assets/Data/Textures/",Zones="Assets/Data/Zones/";
 void OnPreprocessTexture(){
  if(!assetPath.StartsWith(Folder)&&!assetPath.StartsWith(Zones))return;
  var t=(TextureImporter)assetImporter;string n=Path.GetFileNameWithoutExtension(assetPath);
  bool tile=n.StartsWith("tile_"),relief=n.StartsWith("relief_"),atlas=n.StartsWith("atlas_"),classes=n.StartsWith("classes_");
  bool numbers=relief||classes||n=="noise"||n=="leaf_normals"||n=="tree_normals";
  t.textureType=TextureImporterType.Default;t.textureShape=TextureImporterShape.Texture2D;t.sRGBTexture=!numbers;t.alphaIsTransparency=false;
  t.npotScale=TextureImporterNPOTScale.None;t.filterMode=FilterMode.Trilinear;t.mipmapEnabled=n!="map";t.mipmapFilter=TextureImporterMipFilter.BoxFilter;
  t.anisoLevel=tile||relief?8:n=="ground_colour"?8:atlas||n=="roof_colour"?4:1;
  t.wrapMode=tile||relief||n=="noise"?TextureWrapMode.Repeat:TextureWrapMode.Clamp;
  if(n=="sky"){t.wrapModeU=TextureWrapMode.Repeat;t.wrapModeV=TextureWrapMode.Clamp;}
  t.isReadable=tile||relief||atlas;                          // source of the texture arrays
  t.streamingMipmaps=!t.isReadable&&t.mipmapEnabled&&!classes&&n!="noise"&&n!="sky";
  if(n=="leaves"){t.mipMapsPreserveCoverage=false;}
  bool exact=classes||n=="noise"||n=="sky"||n=="map";        // distances and smooth gradients stay uncompressed
  int size=tile||relief?1024:atlas||n.StartsWith("lea")||n=="roof_colour"||classes||n=="sky"||n=="map"?2048:4096;
  // Windows, Linux: BC7. Web: uncompressed and smaller, because iPads have no DXT and desktop browsers often no ASTC.
  Set(t,"Standalone",size,exact?TextureImporterFormat.RGBA32:TextureImporterFormat.BC7);
  bool opaque=n=="ground_colour"||n=="roof_colour"||n=="map";
  Set(t,"WebGL",tile||relief?512:atlas||n.StartsWith("lea")?1024:n.StartsWith("tree")?2048:size,opaque?TextureImporterFormat.RGB16:TextureImporterFormat.RGBA32);
 }
 static void Set(TextureImporter t,string platform,int size,TextureImporterFormat format){
  var s=t.GetPlatformTextureSettings(platform);s.name=platform;s.overridden=true;s.maxTextureSize=size;s.format=format;
  s.textureCompression=TextureImporterCompression.CompressedHQ;t.SetPlatformTextureSettings(s);
 }
}
