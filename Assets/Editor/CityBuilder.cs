using System;
using System.Collections.Generic;
using System.IO;
using System.Globalization;
using System.Security.Cryptography;
using UnityEditor;
using UnityEditor.SceneManagement;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.SceneManagement;
using Object=UnityEngine.Object;

/// <summary>
/// Builds the editable city from Assets/Data/Zones: a main scene with sky, player, car, plants and the light versions of all parts, and one scene
/// for every part of 153.6 x 153.6 m that is loaded around the player. Every house, sign, fence, lamp, tree and car becomes one GameObject with
/// its own LOD group and its own colliders: moving or deleting it moves or deletes its physics as well.
/// A new zone needs only its folder Assets/Data/Zones/east_north: all zones share one grid of parts and one set of materials.
/// </summary>
public static partial class CityBuilder {
 public const string ScenePath="Assets/Scenes/Basdorf.unity",Out="Assets/Generated",Data="Assets/Data",Version="Technical 2.0.2 RC",PartFolder="Assets/Scenes/Parts";
 const float Fov=61;

 sealed class Materials {public Material town,props,decals,cutouts,ground,foliage,cards,grass,sky;}
 static WorldData w;static Materials mat;static Transform root;      // root: main scene or the part that is being filled
 static Vector2Int zone;static string bagFolder;static Vector3 Origin=>new Vector3(zone.x*2*WorldData.E,0,zone.y*2*WorldData.E);
 static readonly Dictionary<string,Transform> groups=new Dictionary<string,Transform>();
 static readonly Dictionary<string,Mesh> meshes=new Dictionary<string,Mesh>();static readonly Dictionary<string,GameObject> prefabs=new Dictionary<string,GameObject>();

 [InitializeOnLoadMethod]
 static void FirstStart(){
  if(Application.isBatchMode||File.Exists(ScenePath)||SessionState.GetBool("BASDORF asked",false))return;
  EditorApplication.delayCall+=()=>{
   SessionState.SetBool("BASDORF asked",true);
   if(!EditorApplication.isPlayingOrWillChangePlaymode&&EditorUtility.DisplayDialog("BASDORF","Карта ещё не построена. Построить сейчас? Это займёт несколько минут.","Построить","Позже"))Build();
  };
 }
 [MenuItem("BASDORF/1. Построить карту",priority=1)]
 public static void BuildMenu(){
  if(File.Exists(ScenePath)&&!EditorUtility.DisplayDialog("BASDORF","Сцена "+ScenePath+" будет создана заново. Сохранённые сцены, модели и GUID будут автоматически скопированы в Backups/BASDORF. Ручные изменения не переносятся в новую карту автоматически.","Построить заново","Отмена"))return;
  if(EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())Build();
 }
 [MenuItem("BASDORF/Открыть сцену",priority=20)]
 public static void Open(){if(EditorSceneManager.SaveCurrentModifiedScenesIfUserWantsTo())OpenAll();}
 /// <summary>Main scene first, then all parts.</summary>
 public static string[] Scenes(){
  var o=new List<string>{ScenePath};if(Directory.Exists(PartFolder))foreach(var f in Directory.GetFiles(PartFolder,"*.unity"))o.Add(f.Replace('\\','/'));o.Sort(1,o.Count-1,StringComparer.Ordinal);return o.ToArray();
 }
 /// <summary>Main scene and all parts side by side, for editing and checking.</summary>
 public static Scene OpenAll(){
  var main=EditorSceneManager.OpenScene(ScenePath,OpenSceneMode.Single);
  foreach(var f in Scenes())if(f!=ScenePath)EditorSceneManager.OpenScene(f,OpenSceneMode.Additive);
  return main;
 }

 public static void Build(){
  var clock=System.Diagnostics.Stopwatch.StartNew();
  string backup=null;
  try{
   Progress("Проверяем данные карты",.02f);
   var folders=ZoneFolders();
   var playable=ReadPlayableLimits(folders);
   PreflightZones(folders,playable); // Never destroy the old map before validating its replacement.
   #if UNITY_EDITOR && !LOGIC_TEST
   // Refuse to close a dirty scene, even if the user pressed Don't Save in the dialog.
   for(int i=0;i<SceneManager.sceneCount;i++)if(SceneManager.GetSceneAt(i).isDirty)
    throw new InvalidOperationException("Сначала сохрани все открытые сцены или отмени изменения. Карта не изменена.");
   #endif
   AssetDatabase.SaveAssets();
   backup=BackupPreviousBuild();
   if(backup!=null)Debug.Log("BASDORF: предыдущая карта защищена копией "+backup);
   var scene=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Single);
   groups.Clear();meshes.Clear();prefabs.Clear();sharedStacks=null;
   if(AssetDatabase.IsValidFolder(Out)&&!AssetDatabase.DeleteAsset(Out))throw new IOException("Cannot remove "+Out);
   Directory.CreateDirectory(Out+"/Meshes");Directory.CreateDirectory(Out+"/Prefabs");
   if(Directory.Exists(PartFolder)&&!AssetDatabase.DeleteAsset(PartFolder))throw new IOException("Cannot remove "+PartFolder);
   Directory.CreateDirectory(PartFolder);AssetDatabase.Refresh();
   root=new GameObject("BASDORF map").transform;var main=root;var map=root.gameObject.AddComponent<BasdorfMap>();map.version=Version;map.streamer=root.gameObject.AddComponent<PartStreamer>();
   int objects=0,plants=0,models=0;var zones=new List<BasdorfMap.Zone>();var names=new List<BasdorfMap.Name>();var scenes=new List<EditorBuildSettingsScene>{new EditorBuildSettingsScene(ScenePath,true)};
   var field=MakeField();
   for(int z=0;z<folders.Count;z++){
    zone=folders[z];string folder=ZoneFolder(zone);Progress("Читаем карту "+zone,.03f);w=WorldData.Load(ZoneBytes(folder));
    RepairColliderOwnership();
    if(zone.x==0&&zone.y==1)w.ApplyRoofSamples(folder+"/buildings01.csv");
    Progress("Готовим материалы",.06f);mat=MakeMaterials(folder,z==0?"":" "+zone.x+" "+zone.y);
    if(z==0){MakeSky(map);MakeActors(map);map.playerStart=w.playerStart;map.carStart=w.carStart;if(!EditorSceneManager.SaveScene(scene,ScenePath))throw new IOException("Cannot save "+ScenePath);}
    zones.Add(new BasdorfMap.Zone{index=zone,picture=AssetDatabase.LoadAssetAtPath<Texture2D>(folder+"/map.jpg"),ground=AssetDatabase.LoadAssetAtPath<Texture2D>(folder+"/ground_colour.jpg"),surface=AssetDatabase.LoadAssetAtPath<TextAsset>(folder+"/surface.bytes"),heights=Bytes("heights_"+zone.x+"_"+zone.y,w.HeightBytes())});
    foreach(var q in w.streets)names.Add(new BasdorfMap.Name{text=q.name,at=q.at+new Vector2(Origin.x,Origin.z),turn=q.turn});
    plants+=MakePlants(field);MakeFar(map,main);Colliders();
    for(int i=0;i<WorldData.Parts*WorldData.Parts;i++){
     var p=new Vector2Int(i/WorldData.Parts,i%WorldData.Parts);Progress("Рельеф, дома и деревья, участок "+(i+1)+" из 64",.1f+.8f*i/64);
     var index=zone*WorldData.Parts+p-Vector2Int.one*(WorldData.Parts/2);string path=PartFolder+"/part_"+index.x+"_"+index.y+".unity";
     var part=EditorSceneManager.NewScene(NewSceneSetup.EmptyScene,NewSceneMode.Additive);SceneManager.SetActiveScene(part);
     root=new GameObject("Участок "+index.x+" "+index.y).transform;root.position=Origin;groups.Clear();bagFolder=index.x+"_"+index.y;
     objects+=MakeCells(p);models+=MakeModels(p);
     SurveyBuildings(p,root,Vector3.zero,true);
     if(!EditorSceneManager.SaveScene(part,path))throw new IOException("Cannot save "+path);
     SceneManager.SetActiveScene(scene);EditorSceneManager.CloseScene(part,true);root=main;groups.Clear();
     map.streamer.parts.Find(q=>q.index==index).scene=path;scenes.Add(new EditorBuildSettingsScene(path,true));
    }
   }
   FinishField(field);map.zones=zones.ToArray();map.limits=playable;map.streets=names.ToArray();
   Progress("Сохраняем сцену",.95f);AssetDatabase.SaveAssets();EditorSceneManager.MarkSceneDirty(scene);
   if(!EditorSceneManager.SaveScene(scene,ScenePath))throw new IOException("Cannot save "+ScenePath);
   EditorBuildSettings.scenes=scenes.ToArray();
   Debug.Log($"BASDORF: {objects} objects, {models} trees, lamps and cars, {plants} shrubs and hedge pieces built in {clock.Elapsed.TotalSeconds:F0} s.");
  }catch(Exception e){
   if(backup!=null)Debug.LogWarning("BASDORF: сборка карты прервана; сохранённая копия: "+backup+"\n"+e.Message);
   throw;
  }finally{EditorUtility.ClearProgressBar();w=null;}
 }
 static string ZoneFolder(Vector2Int z)=>Data+"/Zones/"+z.x.ToString(CultureInfo.InvariantCulture)+"_"+z.y.ToString(CultureInfo.InvariantCulture);
 /// <summary>Snapshot all paths that a rebuild may overwrite, including Unity meta/GUID files.
 /// Outside Assets so Unity cannot import it; an incomplete copy never authorizes a rebuild.</summary>
 static string BackupPreviousBuild(){
  string[] paths={Out,Out+".meta","Assets/Scenes","Assets/Scenes.meta","ProjectSettings/EditorBuildSettings.asset"};
  if(!Directory.Exists(Out)&&!Directory.Exists("Assets/Scenes")&&!File.Exists(Out+".meta")&&!File.Exists("Assets/Scenes.meta"))return null;
  string parent="Backups/BASDORF";
  Directory.CreateDirectory(parent);
  string complete=parent+"/"+DateTime.UtcNow.ToString("yyyyMMddTHHmmssfff",CultureInfo.InvariantCulture)+"-"+Guid.NewGuid().ToString("N").Substring(0,8);
  string temporary=complete+".incomplete";
  Directory.CreateDirectory(temporary);
  foreach(string relative in paths){
   string target=Path.Combine(temporary,relative);
   if(Directory.Exists(relative))CopyDirectory(relative,target);
   else if(File.Exists(relative))CopyFile(relative,target);
  }
  File.WriteAllText(Path.Combine(temporary,"README.txt"),"BASDORF pre-rebuild snapshot UTC "+DateTime.UtcNow.ToString("O",CultureInfo.InvariantCulture)+"\nRestore with Unity closed: see Technical-Regeneration.md. Do not mix with regenerated assets.\n");
  Directory.Move(temporary,complete);
  return complete;
 }
 static void CopyDirectory(string source,string target){
  if((File.GetAttributes(source)&FileAttributes.ReparsePoint)!=0)throw new IOException("Cannot back up linked directory "+source);
  Directory.CreateDirectory(target);
  foreach(string file in Directory.GetFiles(source))CopyFile(file,Path.Combine(target,Path.GetFileName(file)));
  foreach(string dir in Directory.GetDirectories(source))CopyDirectory(dir,Path.Combine(target,Path.GetFileName(dir)));
 }
 static void CopyFile(string source,string target){
  if((File.GetAttributes(source)&FileAttributes.ReparsePoint)!=0)throw new IOException("Cannot back up linked file "+source);
  Directory.CreateDirectory(Path.GetDirectoryName(target));File.Copy(source,target,false);
  if(new FileInfo(source).Length!=new FileInfo(target).Length)throw new IOException("Incomplete backup of "+source);
  using(var hash=SHA256.Create())using(var a=File.OpenRead(source))using(var b=File.OpenRead(target)){
   if(BitConverter.ToString(hash.ComputeHash(a))!=BitConverter.ToString(hash.ComputeHash(b)))
    throw new IOException("Backup checksum mismatch for "+source);
  }
 }

 /// <summary>Read the currently selected package, never fall back from an invalid split package to historical data.</summary>
 internal static byte[] ZoneBytes(string folder){
  string path=Path.Combine(folder,"world.bytes");
  string[] matches=Directory.GetFiles(folder,"world-part*.bytes");
  if(File.Exists(path)&&matches.Length>0)throw new InvalidDataException("Ambiguous world.bytes and split files in "+folder);
  byte[] data;
  if(File.Exists(path))data=File.ReadAllBytes(path);
  else if(matches.Length>0){
   var parts=new SortedDictionary<int,string>();
   foreach(string f in matches){
    string name=Path.GetFileName(f);
    string n=name.Substring("world-part".Length,name.Length-"world-part".Length-".bytes".Length);
    if(!int.TryParse(n,NumberStyles.None,CultureInfo.InvariantCulture,out int i)||i<0||n!=i.ToString(CultureInfo.InvariantCulture)||parts.ContainsKey(i))
     throw new InvalidDataException("Invalid world part name "+f);
    parts.Add(i,f);
   }
   using(var ms=new MemoryStream()){
    int expected=0;
    foreach(var part in parts){
     if(part.Key!=expected++)throw new InvalidDataException("Missing world part "+(expected-1)+" in "+folder);
     using(var f=File.OpenRead(part.Value)){if(f.Length==0)throw new InvalidDataException("Empty world part "+part.Value);f.CopyTo(ms);}
    }
    data=ms.ToArray();
   }
  }else{
   if(Path.GetFileName(folder)!="0_1")throw new FileNotFoundException(path);
   using(var ms=new MemoryStream()){
    for(int i=0;i<4;i++)using(var part=File.OpenRead("Northern/Binary/north"+i+".bin")){if(part.Length==0)throw new InvalidDataException("Empty legacy north part "+i);part.CopyTo(ms);}
    data=ms.ToArray();
   }
   VerifyHash(data,"Northern/Binary/sha256.txt");
  }
  string checksum=Path.Combine(folder,"world.sha256");
  if(File.Exists(checksum))VerifyHash(data,checksum);
  if(data.Length<20)throw new InvalidDataException("Empty or truncated world data in "+folder);
  return data;
 }
 static void VerifyHash(byte[] data,string checksum){
  using(var hash=SHA256.Create()){
   if(!string.Equals(BitConverter.ToString(hash.ComputeHash(data)).Replace("-",""),File.ReadAllText(checksum).Trim(),StringComparison.OrdinalIgnoreCase))
    throw new InvalidDataException("World checksum mismatch: "+checksum);
  }
 }
 static List<Vector2Int> ZoneFolders(){
  var o=new List<Vector2Int>();
  foreach(var d in Directory.GetDirectories(Data+"/Zones")){
   var q=Path.GetFileName(d).Split('_');
   if(q.Length!=2||!int.TryParse(q[0],out int x)||!int.TryParse(q[1],out int y))continue;
   if(Math.Abs((long)x)>10000||Math.Abs((long)y)>10000)throw new InvalidDataException("Zone index exceeds supported world scale "+d);
   var index=new Vector2Int(x,y);
   if(Path.GetFileName(d)!=x.ToString(CultureInfo.InvariantCulture)+"_"+y.ToString(CultureInfo.InvariantCulture))
    throw new InvalidDataException("Non-canonical zone directory "+d);
   // Every coordinate directory is an intended zone: missing data is an error, not a silently dropped region.
   o.Add(index);
  }
  o.Sort((a,b)=>a.sqrMagnitude!=b.sqrMagnitude?a.sqrMagnitude.CompareTo(b.sqrMagnitude):a.x!=b.x?a.x.CompareTo(b.x):a.y.CompareTo(b.y));
  if(!o.Contains(new Vector2Int(0,0)))throw new FileNotFoundException("Missing start zone "+Data+"/Zones/0_0");
  return o;
 }
 static void PreflightZones(List<Vector2Int> folders,Rect[] playable){
  foreach(var index in folders){
   string folder=ZoneFolder(index);
   foreach(string file in new[]{"map.jpg","ground_colour.jpg","roof_colour.jpg","classes_1.png","classes_2.png","surface.bytes"})
    if(!File.Exists(Path.Combine(folder,file)))throw new FileNotFoundException("Missing zone input "+Path.Combine(folder,file));
   if(new FileInfo(Path.Combine(folder,"surface.bytes")).Length!=2048L*2048L)throw new InvalidDataException("Invalid surface map size "+folder);
   var world=WorldData.Load(ZoneBytes(folder));
   if(world.cells.Count!=WorldData.Cells*WorldData.Cells||world.HeightBytes().Length!=WorldData.Grid*WorldData.Grid*4)
    throw new InvalidDataException("Invalid zone terrain dimensions "+folder);
   if(index==new Vector2Int(0,0)){
    bool Contains(Vector3 p){foreach(var r in playable)if(p.x>=r.xMin&&p.x<=r.xMax&&p.z>=r.yMin&&p.z<=r.yMax)return true;return false;}
    if(!Contains(world.playerStart)||!Contains(world.carStart))throw new InvalidDataException("Playable bounds exclude player or car start");
   }
  }
 }
 /// <summary>A logical 1 km tile grid, independent of the 1228.8 m streamed terrain grid.
 /// Join neighboring tiles, never use a bounding box that includes a missing zone.</summary>
 internal static Rect[] PlayableLimits(List<Vector2Int> folders){
  var pending=new HashSet<Vector2Int>(folders);
  var result=new List<Rect>();
  while(pending.Count>0){
   // Deterministic order: first row at lowest z, then the westernmost tile.
   Vector2Int first=default;
   bool found=false;
   foreach(var p in pending)if(!found||p.y<first.y||(p.y==first.y&&p.x<first.x)){first=p;found=true;}
   int endX=first.x+1;while(pending.Contains(new Vector2Int(endX,first.y)))endX++;
   int endZ=first.y+1;
   while(true){
    bool next=true;for(int x=first.x;x<endX;x++)if(!pending.Contains(new Vector2Int(x,endZ))){next=false;break;}
    if(!next)break;endZ++;
   }
   for(int z=first.y;z<endZ;z++)for(int x=first.x;x<endX;x++)pending.Remove(new Vector2Int(x,z));
   result.Add(new Rect(first.x*1000f-500,first.y*1000f-500,(endX-first.x)*1000f,(endZ-first.y)*1000f));
  }
  return result.ToArray();
 }
 static Rect[] ReadPlayableLimits(List<Vector2Int> folders){
  // A persistent explicit manifest is required for intentional expansions outside the original four-zone footprint.
  string manifest=Data+"/playable-bounds.csv";
  Rect[] result;
  if(File.Exists(manifest)){
   var rectangles=new List<Rect>();int line=0;
   foreach(string raw in File.ReadAllLines(manifest)){
    line++;string row=raw.Trim();if(row.Length==0||row.StartsWith("#",StringComparison.Ordinal))continue;
    var parts=row.Split(',');
    if(parts.Length!=4)throw new InvalidDataException("Invalid playable bounds on line "+line);
    var n=new float[4];
    for(int i=0;i<4;i++)if(!float.TryParse(parts[i],NumberStyles.Float,CultureInfo.InvariantCulture,out n[i])||float.IsNaN(n[i])||float.IsInfinity(n[i]))
     throw new InvalidDataException("Invalid playable coordinate on line "+line);
    if(n[2]<=n[0]||n[3]<=n[1])throw new InvalidDataException("Inverted playable bounds on line "+line);
    rectangles.Add(new Rect(n[0],n[1],n[2]-n[0],n[3]-n[1]));
   }
   result=rectangles.ToArray();
  }else result=PlayableLimits(folders);
  if(result.Length==0)throw new InvalidDataException("No playable area");
  var built=new HashSet<Vector2Int>(folders);
  foreach(var r in result){
   // Every streamed tile having a nonzero intersection must exist. Test half-open maxima.
   int x0=Mathf.FloorToInt((r.xMin+WorldData.E)/(2*WorldData.E)),z0=Mathf.FloorToInt((r.yMin+WorldData.E)/(2*WorldData.E));
   int x1=Mathf.CeilToInt((r.xMax+WorldData.E)/(2*WorldData.E))-1,z1=Mathf.CeilToInt((r.yMax+WorldData.E)/(2*WorldData.E))-1;
   long nx=(long)x1-x0+1,nz=(long)z1-z0+1;
   if(nx<=0||nz<=0||nx>built.Count||nz>built.Count||nx*nz>built.Count)throw new InvalidDataException("Playable bounds exceed available terrain");
   for(long z=z0;z<=z1;z++)for(long x=x0;x<=x1;x++)if(!built.Contains(new Vector2Int((int)x,(int)z)))
    throw new InvalidDataException("Playable bounds cross missing physical zone "+x+"_"+z);
  }
  return result;
 }
 static void Progress(string text,float share){if(!Application.isBatchMode)EditorUtility.DisplayProgressBar("BASDORF",text,share);else Debug.Log("BASDORF: "+text);}

 // ---- materials
 static Texture2D Picture(string file){
  var t=AssetDatabase.LoadAssetAtPath<Texture2D>(BasdorfImport.Folder+file);if(!t)throw new FileNotFoundException(BasdorfImport.Folder+file);return t;
 }
 /// <summary>Joins equal pictures into a texture array in the format of the active platform. Keeps the asset, so materials stay linked.</summary>
 static Texture2DArray Stack(string name,string prefix,bool linear,TextureWrapMode wrap,int aniso){
  var files=new List<string>();
  foreach(var f in Directory.GetFiles(BasdorfImport.Folder))if(Path.GetFileName(f).StartsWith(prefix,StringComparison.Ordinal)&&!f.EndsWith(".meta",StringComparison.Ordinal))files.Add(f.Replace('\\','/'));
  files.Sort(StringComparer.Ordinal);if(files.Count==0)throw new FileNotFoundException(BasdorfImport.Folder+prefix+"*");
  Texture2DArray a=null;
  for(int i=0;i<files.Count;i++){
   var t=AssetDatabase.LoadAssetAtPath<Texture2D>(files[i]);if(!t)throw new FileNotFoundException(files[i]);
   if(a==null)a=new Texture2DArray(t.width,t.height,files.Count,t.format,t.mipmapCount,linear){name=name,wrapMode=wrap,filterMode=FilterMode.Trilinear,anisoLevel=aniso};
   if(t.width!=a.width||t.format!=a.format)throw new InvalidDataException(files[i]+" differs in size or format from the first picture");
   for(int m=0;m<t.mipmapCount;m++)a.SetPixelData(t.GetPixelData<byte>(m),m,i);
  }
  a.Apply(false,false);
  string path=Out+"/"+name+".asset";var old=AssetDatabase.LoadAssetAtPath<Texture2DArray>(path);
  if(old){EditorUtility.CopySerialized(a,old);Object.DestroyImmediate(a);a=old;}else AssetDatabase.CreateAsset(a,path);
  var s=new SerializedObject(a);var readable=s.FindProperty("m_IsReadable");if(readable!=null){readable.boolValue=false;s.ApplyModifiedPropertiesWithoutUndo();}   // no second copy in main memory
  EditorUtility.SetDirty(a);return a;
 }
 /// <summary>After a change of the platform: texture arrays in the new format.</summary>
 public static void RefreshTextures(){
  if(!AssetDatabase.IsValidFolder(Out))return;
  Stack("albedo","tile_",false,TextureWrapMode.Repeat,8);Stack("relief","relief_",true,TextureWrapMode.Repeat,8);Stack("atlas","atlas_",false,TextureWrapMode.Clamp,4);AssetDatabase.SaveAssets();
 }
 /// <summary>Materials of one zone: the ground and roof photos and the surface maps belong to the zone, everything else is shared.</summary>
 static Materials MakeMaterials(string folder,string tag){
  Texture2D Own(string file)=>AssetDatabase.LoadAssetAtPath<Texture2D>(folder+"/"+file)??throw new FileNotFoundException(folder+"/"+file);
  if(tag.Length>0&&sharedStacks==null)throw new InvalidDataException("the first zone makes the shared textures");
  if(sharedStacks==null)sharedStacks=new[]{Stack("albedo","tile_",false,TextureWrapMode.Repeat,8),Stack("relief","relief_",true,TextureWrapMode.Repeat,8),Stack("atlas","atlas_",false,TextureWrapMode.Clamp,4)};
  Texture2DArray albedo=sharedStacks[0],relief=sharedStacks[1],atlas=sharedStacks[2];
  Material Make(string name,string shader,bool instanced){
   var s=Shader.Find(shader);if(!s)throw new MissingReferenceException("Shader "+shader+" is missing");
   var m=new Material(s){name=name+tag,enableInstancing=instanced};
   void Tex(string p,Texture t){if(m.HasProperty(p))m.SetTexture(p,t);}
   Tex("_Albedo",albedo);Tex("_Relief",relief);Tex("_Atlas",atlas);Tex("_RoofColour",Own("roof_colour.jpg"));Tex("_GroundColour",Own("ground_colour.jpg"));
   if(m.HasProperty("_ZoneAt"))m.SetVector("_ZoneAt",Origin);
   Tex("_Classes1",Own("classes_1.png"));Tex("_Classes2",Own("classes_2.png"));Tex("_Noise",Picture("noise.png"));Tex("_SkyMap",Picture("sky.png"));
   Tex("_Leaves",Picture("leaves.png"));Tex("_LeafNormals",Picture("leaf_normals.png"));Tex("_Trees",Picture("trees.png"));Tex("_TreeNormals",Picture("tree_normals.png"));
   AssetDatabase.CreateAsset(m,Out+"/"+name+tag+".mat");return m;
  }
  return new Materials{town=Make("Town","Basdorf/Town",false),props=Make("Props","Basdorf/Town",true),decals=Make("Decals","Basdorf/Town Decals",false),cutouts=Make("Cutouts","Basdorf/Town Cutouts",false),
   ground=Make("Ground","Basdorf/Ground",false),foliage=Make("Foliage","Basdorf/Foliage",true),cards=Make("Tree Cards","Basdorf/Tree Cards",true),grass=Make("Grass","Basdorf/Grass",true),sky=Make("Sky","Basdorf/Sky",false)};
 }
 static Texture2DArray[] sharedStacks;
 static void MakeSky(BasdorfMap map){
  var sun=new GameObject("Sun").AddComponent<Light>();sun.transform.SetParent(root,false);sun.transform.rotation=Quaternion.Euler(42,53,0);sun.type=LightType.Directional;
  sun.color=Color.white;sun.intensity=1;sun.shadows=LightShadows.Soft;sun.shadowStrength=1;sun.shadowBias=.03f;sun.shadowNormalBias=.30f;map.sun=sun;
  RenderSettings.sun=sun;RenderSettings.skybox=mat.sky;RenderSettings.fog=false;RenderSettings.ambientMode=AmbientMode.Flat;RenderSettings.ambientLight=Color.black;
  var view=new GameObject("Preview Camera"){tag="MainCamera"}.AddComponent<Camera>();view.transform.SetParent(root,false);var p=w.playerStart;
  view.transform.SetPositionAndRotation(new Vector3(p.x-2,w.Height(p.x,p.z)+2.4f,p.z-6),Quaternion.Euler(6,12,0));view.fieldOfView=60;view.farClipPlane=1300;view.nearClipPlane=.12f;view.allowHDR=false;
 }

 // ---- terrain and objects
 static readonly Dictionary<string,string> GroupNames=new Dictionary<string,string>{{"building","Здания"},{"structure","Сараи и навесы"},{"sign","Знаки и вывески"},{"marking","Разметка и люки"},{"furniture","Уличная мебель"},{"fence","Заборы"},
  {"rail","Пути"},{"train","Поезда"},{"signal","Светофоры"},{"trees","Стволы и пни"},{"lamps","Опоры"},{"cars","Машины"}};
 static Transform Group(string kind){
  if(groups.TryGetValue(kind,out var t))return t;
  t=new GameObject(GroupNames.TryGetValue(kind,out var n)?n:kind).transform;t.SetParent(root,false);groups[kind]=t;return t;
 }
 static MeshRenderer Show(GameObject g,Mesh mesh,params Material[] m){
  g.AddComponent<MeshFilter>().sharedMesh=mesh;var r=g.AddComponent<MeshRenderer>();r.sharedMaterials=m;
  r.lightProbeUsage=LightProbeUsage.Off;r.reflectionProbeUsage=ReflectionProbeUsage.Off;return r;
 }
 static void Static(GameObject g,bool occluder){GameObjectUtility.SetStaticEditorFlags(g,StaticEditorFlags.BatchingStatic|StaticEditorFlags.OccludeeStatic|(occluder?StaticEditorFlags.OccluderStatic:0));}
 /// <summary>Screen height at which an object of this size is seen from a distance, for LODGroup.</summary>
 static float Relative(float size,float distance)=>Mathf.Clamp(size/(2*distance*Mathf.Tan(Fov*.5f*Mathf.Deg2Rad)),.0005f,.95f);
 static float Largest(Bounds b)=>Mathf.Max(b.size.x,b.size.y,b.size.z);

 static int MakeCells(Vector2Int only){
  int made=0;var parts=new List<int>();var byCell=new List<WorldData.Item>[w.cells.Count];
  foreach(var o in w.items)if(o.cell>=0)(byCell[o.cell]??(byCell[o.cell]=new List<WorldData.Item>())).Add(o);
  var ground=Group("Рельеф и дороги");
  for(int c=0;c<w.cells.Count;c++){
   if(WorldData.PartOf(c)!=only)continue;
   var cell=w.cells[c];string bag=$"{Out}/Meshes/part_{bagFolder}_{c%WorldData.Cells%3+c/WorldData.Cells%3*3}.asset";Object owner=null;
   void Keep(Mesh m){if(owner==null){AssetDatabase.CreateAsset(m,bag);owner=m;}else AssetDatabase.AddObjectToAsset(m,owner);}
   var land=w.GroundMesh(cell);
   if(land){
    land.name="Ground "+c;land.RecalculateUVDistributionMetrics();Keep(land);
    var g=new GameObject(land.name){layer=BasdorfMap.Layer};g.transform.SetParent(ground,false);Show(g,land,mat.ground).shadowCastingMode=ShadowCastingMode.Off;
    g.AddComponent<MeshCollider>().sharedMesh=land;Static(g,true);
   }
   if(byCell[c]==null)continue;
   foreach(var o in byCell[c]){MakeObject(o,parts,Keep);made++;}
  }
  return made;
 }
 static void MakeObject(WorldData.Item o,List<int> parts,Action<Mesh> keep){
  var pivot=new Vector3(o.center.x,w.Height(o.center.x,o.center.z),o.center.z);
  var go=new GameObject(o.name){layer=BasdorfMap.Layer};go.transform.SetParent(Group(o.kind),false);go.transform.localPosition=pivot;
  var info=go.AddComponent<MapObject>();info.kind=o.kind;info.source=o.source;info.verified=o.verified;
  bool occluder=o.kind=="building"||o.kind=="structure",two=o.count[1]>0&&o.count[0]+o.count[2]+o.count[3]>0;
  Material[] Mats(){var m=new Material[parts.Count];for(int i=0;i<m.Length;i++)m[i]=parts[i]==0?mat.town:parts[i]==1?mat.decals:mat.cutouts;return m;}
  MeshRenderer Level(string name,bool fine){
   var mesh=w.ObjectMesh(o,pivot,fine,parts);if(!mesh)return null;mesh.name=o.name+(fine?"":" far");keep(mesh);
   var g=go;if(two){g=new GameObject(name){layer=BasdorfMap.Layer};g.transform.SetParent(go.transform,false);}
   var r=Show(g,mesh,Mats());Static(g,occluder);return r;
  }
  var near=Level("LOD0",true);var far=two?Level("LOD1",false):null;Static(go,occluder);
  if(near){
   // The whole object changes its level or disappears at once, also its windows, signs and supports.
   float size=Mathf.Max(.2f,Largest(near.bounds));float gone=o.kind=="sign"?300:o.kind=="marking"?350:o.kind=="furniture"?450:o.kind=="fence"?500:o.kind=="signal"||o.kind=="lamps"?700:0;
   if(o.far>gone&&gone>0)gone=o.far;float last=gone>0?Relative(size,gone+size*.5f):0;
   var lods=far?new[]{new LOD(Mathf.Max(last+.001f,Relative(size,160+size*.5f)),new Renderer[]{near}),new LOD(last,new Renderer[]{far})}:new[]{new LOD(last,new Renderer[]{near})};
   var g=go.AddComponent<LODGroup>();g.SetLODs(lods);g.RecalculateBounds();
  }
  var solid=w.SolidMesh(o,pivot,false);if(solid){keep(solid);go.AddComponent<MeshCollider>().sharedMesh=solid;}
  for(int i=0;i<o.cylN;i++)Post(go,pivot,(o.cyl+i)*5,Vector3.one);
  RoadRepair.Fence(w,zone,o,go);
 }
 /// <summary>Upright capsule with the measured radius, lower and upper edge.</summary>
 static CapsuleCollider Post(GameObject go,Vector3 origin,int k,Vector3 scale){
  var a=w.cylinders;var c=go.AddComponent<CapsuleCollider>();c.direction=1;float s=Mathf.Max(scale.x,scale.z);
  c.radius=a[k+2]/s;c.height=Mathf.Max(2*a[k+2]/s,(a[k+4]-a[k+3])/scale.y);
  c.center=new Vector3((a[k]-origin.x)/s,((a[k+3]+a[k+4])*.5f-origin.y)/scale.y,(a[k+1]-origin.z)/s);return c;
 }

 // ---- shrubs, hedges, sleepers: drawn in batches by PlantField
 static bool Batched(WorldData.Model m)=>m.number>0&&!m.tree&&!m.name.StartsWith("lamp")&&!m.name.StartsWith("car_");
 static Mesh ModelMesh(WorldData.Model m,int lod){
  string name=m.name+(lod>0?"_"+lod:"");if(meshes.TryGetValue(name,out var mesh))return mesh;
  mesh=w.ModelMesh(m,lod);AssetDatabase.CreateAsset(mesh,Out+"/Meshes/"+name+".asset");return meshes[name]=mesh;
 }
 static TextAsset Bytes(string name,byte[] data){
  string path=Out+"/"+name+".bytes";File.WriteAllBytes(path,data);AssetDatabase.ImportAsset(path,ImportAssetOptions.ForceSynchronousImport);return AssetDatabase.LoadAssetAtPath<TextAsset>(path);
 }
 static readonly List<byte[]> plantBytes=new List<byte[]>();
 static PlantField MakeField(){
  var go=new GameObject("Кусты, изгороди, трава"){layer=BasdorfMap.Layer};go.transform.SetParent(root,false);plantBytes.Clear();return go.AddComponent<PlantField>();
 }
 static int MakePlants(PlantField field){
  Progress("Кусты и живые изгороди",.08f);int n=0,row=0;foreach(var b in plantBytes)n+=b.Length/44;int before=n,shown=0;
  void Add(WorldData.Model m,PlantField.Kind k){k.first=n;k.count=m.number;field.kinds.Add(k);plantBytes.Add(w.InstanceBytes(m,Origin));n+=m.number;}
  foreach(var m in w.models){
   int number=m.tree?row++:0;if(m.number==0)continue;
   if(m.tree){Add(m,new PlantField.Kind{name=m.name+" card",card=true,distances=new[]{1600f},material=mat.cards,lods=new[]{Card(m,number)}});continue;}
   if(!Batched(m))continue;
   var k=new PlantField.Kind{name=m.name,distances=m.dist,material=m.leaf?mat.foliage:mat.props,shadows=m.leaf,lods=new Mesh[m.start.Length]};
   for(int l=0;l<k.lods.Length;l++)k.lods[l]=ModelMesh(m,l);Add(m,k);shown+=m.number;
  }
  if(field.grass==null||field.grass.Length<3){
   field.grassMaterial=mat.grass;field.grass=new Mesh[3];foreach(var m in w.models){int i=Array.IndexOf(new[]{"grass1","grass2","weed1"},m.name);if(i>=0)field.grass[i]=ModelMesh(m,0);}
  }
  return n>before?shown:0;
 }
 static void FinishField(PlantField field){
  int n=0;foreach(var b in plantBytes)n+=b.Length;var all=new byte[n];n=0;foreach(var b in plantBytes){Buffer.BlockCopy(b,0,all,n,b.Length);n+=b.Length;}field.instances=Bytes("plants",all);plantBytes.Clear();
 }

 // ---- light version of every part in the main scene
 // OSM footprint and measured roof plane. Neutral facade, no inferred openings.
 static void SurveyBuildings(Vector2Int p,Transform parent,Vector3 shift,bool near){
  var groups=new Dictionary<string,List<string[]>>();
  foreach(var file in new[]{"survey_buildings.csv","landmarks.csv"}){
   var path=ZoneFolder(zone)+"/"+file;if(!File.Exists(path))continue;
   foreach(var line in File.ReadLines(path)){
   var r=line.Split(',');if(int.Parse(r[1])!=p.x+zone.x*8-4||int.Parse(r[2])!=p.y+zone.y*8-4)continue;
   if(!groups.TryGetValue(r[0],out var list))groups[r[0]]=list=new List<string[]>();list.Add(r);
   }
  }
  foreach(var kv in groups){
   var v=new List<Vector3>();var n=new List<Vector3>();var uv=new List<Vector2>();var kind=new List<Vector2>();var c=new List<Color32>();var t=new List<int>();var solidTriangles=new List<int>();
   foreach(var r in kv.Value){
    float F(int i)=>float.Parse(r[i],System.Globalization.CultureInfo.InvariantCulture);
    var normal=new Vector3(F(7),F(8),F(9));var col=new Color32(byte.Parse(r[4]),byte.Parse(r[5]),byte.Parse(r[6]),255);
    // The two surveyed crossing paint strips are visuals, not raised physical obstacles.
    bool paint=kv.Key=="landmark_north_crossing_-1_5"&&r[4]=="225"&&r[5]=="223"&&r[6]=="213";
    for(int k=0;k<3;k++){if(!paint)solidTriangles.Add(v.Count);
     int i=10+3*k;t.Add(v.Count);v.Add(new Vector3(F(i)-zone.x*1228.8f,F(i+1),F(i+2)-zone.y*1228.8f)-shift);n.Add(normal);uv.Add(Vector2.zero);kind.Add(new Vector2(F(3),0));c.Add(col);
    }
   }
   // Give survey geometry a real local pivot and per-part asset path; preserve its world position.
   if(v.Count==0)continue;
   var lo=v[0];var hi=v[0];foreach(var vertex in v){lo=Vector3.Min(lo,vertex);hi=Vector3.Max(hi,vertex);}
   var pivot=(lo+hi)*.5f;for(int i=0;i<v.Count;i++)v[i]-=pivot;
   var mesh=new Mesh{name="OSM "+kv.Key};if(v.Count>65535)mesh.indexFormat=IndexFormat.UInt32;
   mesh.SetVertices(v);mesh.SetNormals(n);mesh.SetUVs(0,uv);mesh.SetUVs(1,kind);mesh.SetColors(c);mesh.SetTriangles(t,0);mesh.RecalculateBounds();
   AssetDatabase.CreateAsset(mesh,Out+"/Meshes/survey_"+zone.x+"_"+zone.y+"_"+p.x+"_"+p.y+"_"+kv.Key+(near?"_near":"_far")+".asset");
   var go=new GameObject(mesh.name){layer=BasdorfMap.Layer};go.transform.SetParent(parent,false);go.transform.localPosition=pivot;
   var renderer=Show(go,mesh,mat.town);Static(go,true);
   if(near){
    var lod=go.AddComponent<LODGroup>();lod.SetLODs(new[]{new LOD(0,new Renderer[]{renderer})});lod.RecalculateBounds();
    var collision=mesh;
    if(solidTriangles.Count!=t.Count){
     collision=new Mesh{name=mesh.name+" solid",indexFormat=mesh.indexFormat};collision.SetVertices(v);collision.SetTriangles(solidTriangles,0);collision.RecalculateBounds();
     AssetDatabase.CreateAsset(collision,Out+"/Meshes/survey_"+zone.x+"_"+zone.y+"_"+p.x+"_"+p.y+"_"+kv.Key+"_collision.asset");
    }
    go.AddComponent<MeshCollider>().sharedMesh=collision;var info=go.AddComponent<MapObject>();info.kind=kv.Key.StartsWith("landmark_")?"landmark":"building";info.source="OSM and GeoBasis-DE/LGB DOP20/bDOM; approximate details";info.verified=false;
   }
  }
 }
 static void MakeFar(BasdorfMap map,Transform parent){
  var holder=new GameObject("Дальний вид "+zone.x+" "+zone.y).transform;holder.SetParent(parent,false);holder.position=Origin;var used=new List<int>();var lists=new List<WorldData.Item>[64];
  foreach(var o in w.items)if(o.cell>=0){var p=WorldData.PartOf(o.cell);int i=p.x*WorldData.Parts+p.y;(lists[i]??(lists[i]=new List<WorldData.Item>())).Add(o);}
  string bag=Out+"/Meshes/far_"+zone.x+"_"+zone.y+".asset";Object owner=null;void Keep(Mesh m){if(owner==null){AssetDatabase.CreateAsset(m,bag);owner=m;}else AssetDatabase.AddObjectToAsset(m,owner);}
  for(int i=0;i<64;i++){
   var p=new Vector2Int(i/WorldData.Parts,i%WorldData.Parts);var at=WorldData.PartCenter(p);var index=zone*WorldData.Parts+p-Vector2Int.one*(WorldData.Parts/2);
   var go=new GameObject(index.x+" "+index.y){layer=BasdorfMap.Layer};go.transform.SetParent(holder,false);go.transform.localPosition=at;
   var land=w.FarGround(p,at);land.name="Far ground "+index;Keep(land);var g=new GameObject("Рельеф"){layer=BasdorfMap.Layer};g.transform.SetParent(go.transform,false);Show(g,land,mat.ground).shadowCastingMode=ShadowCastingMode.Off;
   if(lists[i]!=null){
    var mesh=w.FarMesh(lists[i],at,used);
    if(mesh){mesh.name="Far "+index;Keep(mesh);var h=new GameObject("Здания"){layer=BasdorfMap.Layer};h.transform.SetParent(go.transform,false);var m=new Material[used.Count];for(int k=0;k<m.Length;k++)m[k]=used[k]==0?mat.town:mat.decals;Show(h,mesh,m);}
   }
   SurveyBuildings(p,go.transform,at,false);
   go.SetActive(false);                                    // shown in Play mode while the scene of the part is not loaded
   map.streamer.parts.Add(new PartStreamer.Part{index=index,far=go});
  }
 }

 // ---- trees, lamps, cars as prefabs
 static readonly Dictionary<string,string> ModelGroups=new Dictionary<string,string>{{"lamp","Фонари"},{"car_","Припаркованные машины"}};
 static Mesh Card(WorldData.Model m,int row){
  if(meshes.TryGetValue(m.name+" card",out var mesh))return mesh;
  mesh=meshes[m.name+" card"]=new Mesh{name=m.name+" card"};float t=m.height+.4f;var size=new Vector2(m.width,t);var r=new Vector2(.4f,row);
  mesh.SetVertices(new List<Vector3>{new Vector3(-1,0,0),new Vector3(-1,1,0),new Vector3(1,1,0),new Vector3(1,0,0)});
  mesh.SetUVs(0,new List<Vector2>{size,size,size,size});mesh.SetUVs(1,new List<Vector2>{r,r,r,r});mesh.SetTriangles(new[]{0,1,2,0,2,3},0);
  mesh.bounds=new Bounds(new Vector3(0,m.height*.5f,0),new Vector3(m.width*2,t*1.05f,m.width*2));AssetDatabase.CreateAsset(mesh,Out+"/Meshes/"+m.name+"_card.asset");return mesh;
 }
 static GameObject Prefab(WorldData.Model m,int row){
  if(prefabs.TryGetValue(m.name,out var made))return made;
  var g=new GameObject(m.name){layer=BasdorfMap.Layer};float size=Mathf.Max(m.height,m.width*2);var lods=new List<LOD>();int meshes=m.start.Length,levels=meshes+(m.tree?1:0);
  for(int l=0;l<levels;l++){
   var c=new GameObject("LOD"+l){layer=BasdorfMap.Layer};c.transform.SetParent(g.transform,false);
   var r=l<meshes?Show(c,ModelMesh(m,l),m.leaf?mat.foliage:mat.props):Show(c,Card(m,row),mat.cards);if(l>=meshes)r.shadowCastingMode=ShadowCastingMode.Off;
   float end=l<levels-1?Relative(size,m.dist[l]):m.tree?0:Relative(size,700);lods.Add(new LOD(end,new Renderer[]{r}));
  }
  var group=g.AddComponent<LODGroup>();group.fadeMode=LODFadeMode.CrossFade;group.animateCrossFading=true;group.SetLODs(lods.ToArray());group.RecalculateBounds();
  g.AddComponent<Paint>();var info=g.AddComponent<MapObject>();info.kind=m.tree?"tree":m.name.StartsWith("lamp")?"lamp":"car";info.verified=false;
  info.source=m.tree?"Position and height: surface model and aerial photo 2026 (LGB), species estimated":m.name.StartsWith("lamp")?"OpenStreetMap, aerial photo 2026 (LGB)":"Aerial photo 2026 (LGB), type generic";
  var saved=PrefabUtility.SaveAsPrefabAsset(g,Out+"/Prefabs/"+m.name+".prefab");Object.DestroyImmediate(g);return prefabs[m.name]=saved;
 }
 // colliders of trees and cars are listed separately in the map file: look them up by position
 static readonly Dictionary<long,List<int>> posts=new Dictionary<long,List<int>>(),boxes=new Dictionary<long,List<int>>();static readonly HashSet<int> used=new HashSet<int>(),usedBox=new HashSet<int>();
 static readonly Dictionary<int,int> solidOf=new Dictionary<int,int>();      // number of a tree, lamp or car -> its post or box
 static long Key(float x,float z)=>(long)Mathf.FloorToInt(x)*100000+Mathf.FloorToInt(z);
 static void Colliders(){
  posts.Clear();boxes.Clear();used.Clear();usedBox.Clear();
  void Put(Dictionary<long,List<int>> d,float x,float z,int i){long k=Key(x,z);if(!d.TryGetValue(k,out var l))d[k]=l=new List<int>();l.Add(i);}
  foreach(var o in w.items)if(o.cell<0){
   for(int i=o.cyl;i<o.cyl+o.cylN;i++)Put(posts,w.cylinders[i*5],w.cylinders[i*5+1],i);
   for(int i=o.box;i<o.box+o.boxN;i++)Put(boxes,w.boxes[i*7],w.boxes[i*7+2],i);
  }
  // for the whole zone at once: a tree and the list that holds its post can lie in different parts
  solidOf.Clear();
  foreach(var m in w.models){
   if(m.number==0||Batched(m))continue;bool car=m.name.StartsWith("car_");
   for(int i=m.first;i<m.first+m.number;i++){
    var at=w.InstanceAt(i).position;int k=car?Find(boxes,usedBox,at,1.2f,q=>new Vector2(w.boxes[q*7],w.boxes[q*7+2])):Find(posts,used,at,.35f,q=>new Vector2(w.cylinders[q*5],w.cylinders[q*5+1]));
    if(k>=0&&(car?usedBox:used).Add(k))solidOf[i]=k;
   }
  }
 }
 static int Find(Dictionary<long,List<int>> d,HashSet<int> taken,Vector3 p,float reach,Func<int,Vector2> at){
  int best=-1;float r=reach*reach,b=r;int n=Mathf.CeilToInt(reach);
  for(int i=-n;i<=n;i++)for(int j=-n;j<=n;j++)if(d.TryGetValue(Key(p.x+i,p.z+j),out var l))foreach(int k in l){if(taken.Contains(k))continue;float q=(at(k)-new Vector2(p.x,p.z)).sqrMagnitude;if(q<b){b=q;best=k;}}
  return best;
 }
 static Vector2Int PartAt(Vector3 p)=>new Vector2Int(Mathf.Clamp(Mathf.FloorToInt((p.x+WorldData.E)/WorldData.PartSize),0,WorldData.Parts-1),Mathf.Clamp(Mathf.FloorToInt((p.z+WorldData.E)/WorldData.PartSize),0,WorldData.Parts-1));
 static int MakeModels(Vector2Int only){
  int made=0,row=0;
  foreach(var m in w.models){
   int number=m.tree?row++:0;if(m.number==0||Batched(m))continue;
   var prefab=Prefab(m,number);string group=m.tree?"Деревья":ModelGroups[m.name.Substring(0,4)];
   for(int i=0;i<m.number;i++){
    var d=w.InstanceAt(m.first+i);if(PartAt(d.position)!=only)continue;var g=(GameObject)PrefabUtility.InstantiatePrefab(prefab,Group(group));
    g.transform.localPosition=d.position;g.transform.localRotation=Quaternion.Euler(0,d.yaw*Mathf.Rad2Deg,0);g.transform.localScale=d.scale;
    var paint=g.GetComponent<Paint>();paint.tint=new Vector4(d.tint.r,d.tint.g,d.tint.b,0);paint.Apply();
    if(m.name.StartsWith("car_")){
     if(solidOf.TryGetValue(m.first+i,out int k)){
      var b=w.boxes;k*=7;float turn=Mathf.Abs(Mathf.DeltaAngle(b[k+3]*Mathf.Rad2Deg,d.yaw*Mathf.Rad2Deg));bool across=turn>45&&turn<135;var c=g.AddComponent<BoxCollider>();
      c.center=Quaternion.Inverse(g.transform.localRotation)*(new Vector3(b[k],b[k+1],b[k+2])-d.position);c.size=across?new Vector3(b[k+6],b[k+5],b[k+4]):new Vector3(b[k+4],b[k+5],b[k+6]);
     }
    }else{
     if(solidOf.TryGetValue(m.first+i,out int k))Post(g,d.position,k*5,d.scale);
     else if(m.name.StartsWith("lamp")||m.tree){
      // A missing source post must not make a visible trunk/pole non-solid.
      // Conservative estimated trunk only; never give the whole tree canopy a collider.
      float horizontal=Mathf.Max(d.scale.x,d.scale.z),vertical=d.scale.y;
      float radius=m.tree?Mathf.Clamp(m.height*vertical*.014f,.04f,.32f):.07f;
      float height=Mathf.Min(m.height*vertical,m.tree?2.5f:3f);
      var c=g.AddComponent<CapsuleCollider>();c.direction=1;c.radius=radius/horizontal;
      c.height=Mathf.Max(2*c.radius,height/vertical);c.center=new Vector3(0,c.height*.5f,0);
      var info=g.GetComponent<MapObject>();info.source+="; trunk/pole collider estimated (source post missing)";
     }
    }
    FitLampPost(g,m);
    RoadRepair.Lamp(w,zone,m,m.first+i,g);
    made++;
   }
  }
  // what is left belongs to hedges and groups without a model of their own
  var holder=Group("Коллайдеры изгородей");Mesh first=null;
  foreach(var o in w.items){
   if(o.cell>=0||PartAt(o.center)!=only)continue;
   var pivot=new Vector3(o.center.x,w.Height(o.center.x,o.center.z),o.center.z);var rest=new List<int>();for(int i=o.cyl;i<o.cyl+o.cylN;i++)if(!used.Contains(i))rest.Add(i);
   if(o.segN==0&&rest.Count==0)continue;
   var g=new GameObject(o.name){layer=BasdorfMap.Layer};g.transform.SetParent(holder,false);g.transform.localPosition=pivot;
   int boxesKept=o.boxN;o.boxN=0;var solid=o.segN>0?w.SolidMesh(o,pivot,false):null;o.boxN=boxesKept;
   if(solid){if(first==null){AssetDatabase.CreateAsset(solid,Out+"/Meshes/part_"+bagFolder+"_hedges.asset");first=solid;}else AssetDatabase.AddObjectToAsset(solid,first);g.AddComponent<MeshCollider>().sharedMesh=solid;}
   foreach(int i in rest)Post(g,pivot,i*5,Vector3.one);
  }
  return made;
 }

 // ---- pedestrian and own car
 static void MakeActors(BasdorfMap map){
  WorldData.Model Named(string n)=>w.models.Find(m=>m.name==n)??throw new InvalidDataException("Model "+n+" is missing");
  Transform Joint(string name,Transform parent,Vector3 at){var t=new GameObject(name).transform;t.SetParent(parent,false);t.localPosition=at;return t;}
  void Body(string model,Transform parent,Mesh mesh){Show(Joint(model,parent,Vector3.zero).gameObject,mesh,mat.props);}
  Mesh body=ModelMesh(Named("p_body"),0),thigh=ModelMesh(Named("p_thigh"),0),shin=ModelMesh(Named("p_shin"),0),upper=ModelMesh(Named("p_uarm"),0),lower=ModelMesh(Named("p_farm"),0);
  var player=map.player=Joint("Player",root,new Vector3(w.playerStart.x,w.Height(w.playerStart.x,w.playerStart.z),w.playerStart.z));player.rotation=Quaternion.Euler(0,w.playerStart.y,0);
  map.hips=Joint("Hips",player,new Vector3(0,.915f,0));map.chest=Joint("Chest",map.hips,Vector3.zero);Body("Body",map.chest,body);
  for(int i=0;i<2;i++){
   float s=i==0?-1:1;string side=i==0?" left":" right";
   map.legs[i]=Joint("Leg"+side,map.hips,new Vector3(s*.095f,-.025f,0));Body("Thigh",map.legs[i],thigh);map.shins[i]=Joint("Shin"+side,map.legs[i],new Vector3(0,-.42f,0));Body("Lower leg",map.shins[i],shin);
   map.arms[i]=Joint("Arm"+side,map.chest,new Vector3(s*.222f,.475f,0));Body("Upper arm",map.arms[i],upper);map.forearms[i]=Joint("Forearm"+side,map.arms[i],new Vector3(0,-.285f,0));Body("Lower arm",map.forearms[i],lower);
  }
  var car=map.car=Joint("Car",root,new Vector3(w.carStart.x,w.Height(w.carStart.x,w.carStart.z),w.carStart.z));car.rotation=Quaternion.Euler(0,w.carStart.y,0);
  map.carBody=Joint("Body",car,Vector3.zero);Show(map.carBody.gameObject,ModelMesh(Named("mycar"),0),mat.props);var wheel=ModelMesh(Named("wheel"),0);
  for(int i=0;i<4;i++){
   float s=i<2?-1:1,z=i%2==0?1.44f:-1.40f;map.axles[i]=Joint("Wheel "+i,car,new Vector3(s*.80f,.325f,z));
   var rim=Joint("Rim",map.axles[i],Vector3.zero);rim.localRotation=Quaternion.Euler(0,s<0?180:0,0);Show(rim.gameObject,wheel,mat.props);
  }
  var paint=car.gameObject.AddComponent<Paint>();paint.tint=new Vector4(.018f,.055f,.125f,2);paint.Apply();
 }

 // ---- occlusion culling
 [MenuItem("BASDORF/2. Рассчитать Occlusion Culling",priority=2)]
 public static void Occlusion(){
  if(!File.Exists(ScenePath))Build();
  OpenAll();
  StaticOcclusionCulling.smallestOccluder=6;StaticOcclusionCulling.smallestHole=.4f;StaticOcclusionCulling.backfaceThreshold=100;
  if(!StaticOcclusionCulling.Compute())Debug.LogWarning("BASDORF: occlusion data could not be computed, the game runs without it.");
  EditorSceneManager.MarkAllScenesDirty();EditorSceneManager.SaveOpenScenes();
 }
}
