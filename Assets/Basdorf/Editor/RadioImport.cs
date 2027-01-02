using UnityEditor;
using UnityEngine;

/// <summary>The shows of the radio stations are an hour long: they are read from the disk while they play. Logos are small pictures.</summary>
public sealed class RadioImport : AssetPostprocessor {
 bool Mine=>assetPath.Contains("/Resources/Radio/");
 void OnPreprocessAudio(){
  if(!Mine)return;var i=(AudioImporter)assetImporter;i.forceToMono=false;i.loadInBackground=true;var s=i.defaultSampleSettings;s.loadType=AudioClipLoadType.Streaming;s.compressionFormat=AudioCompressionFormat.Vorbis;s.quality=.5f;s.sampleRateSetting=AudioSampleRateSetting.PreserveSampleRate;s.preloadAudioData=false;i.defaultSampleSettings=s;
 }
 void OnPreprocessTexture(){if(!Mine)return;var i=(TextureImporter)assetImporter;i.textureType=TextureImporterType.Default;i.mipmapEnabled=true;i.maxTextureSize=512;i.wrapMode=TextureWrapMode.Clamp;i.textureCompression=TextureImporterCompression.CompressedHQ;}
}
