using UnityEngine;
public sealed partial class Basdorf {
 bool about;
 Vector2 last;
 bool drag;
 static readonly Color ink=new Color(.035f,.08f,.13f,.88f),lime=new Color(.77f,1,.46f);
 float W=>Screen.width/Scale;
 float H=>Screen.height/Scale;
 float Scale=>Mathf.Max(.48f,Mathf.Min(Screen.width/760f,Screen.height/495f));
 bool Touch=>Input.touchSupported||Application.isMobilePlatform;
 Rect Mini=>new Rect(15,Touch?62:H-202,Touch?145:180,Touch?145:180);
 Rect PauseKey=>new Rect(W-70,12,54,44);
 Rect CameraKey=>new Rect(W-145,12,68,44);
 Rect EnterKey=>new Rect(W-207,H-148,93,57);
 Rect LampKey=>new Rect(W-107,H-148,93,57);
 Rect BrakeKey=>new Rect(W-107,H-83,93,64);
 Rect RunKey=>new Rect(W-207,H-83,93,64);
 Vector2 Origin=>new Vector2(103,H-106);
 void SetupUI(){Input.simulateMouseWithTouches=true;}
 void Pause(){paused=!paused;stick=move=Vector2.zero;drag=false;Time.timeScale=paused?0:1;}
 void OpenMap(){map=!map;drag=false;stick=move=Vector2.zero;Time.timeScale=map?0:1;}
 void Look(Vector2 delta){yaw+=delta.x*.29f;pitch=Mathf.Clamp(pitch+delta.y*.27f,-6,65);delay=1.75f;}
 Vector2 GuiPoint(Vector2 p)=>new Vector2(p.x,Screen.height-p.y)/Scale;
 void Inputs(){
  stick=Vector2.zero;
  for(int i=0;i<Input.touchCount;i++){
   var t=Input.GetTouch(i);if(t.phase==TouchPhase.Ended||t.phase==TouchPhase.Canceled)continue;
   var p=GuiPoint(t.position);bool down=t.phase==TouchPhase.Began;
   if(BrakeKey.Contains(p)){handbrake=true;if(down)jump=true;}
   else if(RunKey.Contains(p))run=true;
   else if(EnterKey.Contains(p)||LampKey.Contains(p)||Mini.Contains(p)||p.y<60)continue;
   else if(p.x<222&&p.y>H-220){var d=p-Origin;stick=Vector2.ClampMagnitude(new Vector2(d.x,-d.y)/64,1);}
   else if(t.phase==TouchPhase.Moved)Look(new Vector2(t.deltaPosition.x,-t.deltaPosition.y)/Scale);
  }
  if(Input.touchCount==0){
   var cur=GuiPoint(Input.mousePosition);
   if(Input.GetMouseButtonDown(0)){drag=!Mini.Contains(cur)&&cur.y>64;last=cur;}
   if(!Input.GetMouseButton(0))drag=false;
   if(drag){Look(cur-last);last=cur;}
  }
 }
 GUIStyle label;
 void Box(Rect r,Color color){GUI.color=color;GUI.DrawTexture(r,Texture2D.whiteTexture);GUI.color=Color.white;}
 void Text(Rect r,string s,int size=16){label.fontSize=size;GUI.Label(r,s,label);}
 bool Button(Rect r,string s){Box(r,ink);Text(r,s);return GUI.Button(r,GUIContent.none,GUIStyle.none);}
 void Map(Rect r,bool full){
  Vector3 focus=(driving?car:player).position;
  var whole=world.limits.Length>0?world.limits[0]:new Rect(-505,-505,1010,1010);foreach(var l in world.limits)whole=Rect.MinMaxRect(Mathf.Min(whole.xMin,l.xMin),Mathf.Min(whole.yMin,l.yMin),Mathf.Max(whole.xMax,l.xMax),Mathf.Max(whole.yMax,l.yMax));
  Vector2 center=full?whole.center:new Vector2(focus.x,focus.z);
  float span=full?Mathf.Max(whole.width,whole.height*r.width/r.height)+50:(driving?260:170);
  Box(new Rect(r.x-2,r.y-2,r.width+4,r.height+4),new Color(.43f,.52f,.49f));Box(r,new Color(.10f,.14f,.14f));
  GUI.BeginGroup(r);float one=r.width/span,size=2*BasdorfMap.E*one;
  foreach(var z in world.zones)if(z.picture)GUI.DrawTexture(new Rect(r.width/2+(world.Middle(z).x-BasdorfMap.E-center.x)*one,r.height/2-(world.Middle(z).z+BasdorfMap.E-center.y)*one,size,size),z.picture);
  GUI.EndGroup();
  if(full)Names(r,center,one);
  Marker(r,center,span,new Vector3(232,0,-347),new Color(1f,.85f,.69f),full?"REWE":"R");
  Marker(r,center,span,new Vector3(-179,0,314),new Color(.66f,.85f,1f),full?"Basdorf Bf":"B");
  Marker(r,center,span,new Vector3(57,0,420),new Color(.96f,.86f,.52f),full?"Netto":"N");
  if(!driving)Marker(r,center,span,car.position,new Color(1,.64f,.22f),full?"Седан":"");
  Marker(r,center,span,focus,new Color(.66f,.85f,1f),"");
  var pivot=r.center+new Vector2(focus.x-center.x,center.y-focus.z)*r.width/span;
  var old=GUI.matrix;GUIUtility.RotateAroundPivot(driving?car.eulerAngles.y:yaw,pivot);Box(new Rect(pivot.x-2,pivot.y-13,4,10),lime);GUI.matrix=old;
  Box(new Rect(r.x+5,r.y+5,22,25),ink);Text(new Rect(r.x+5,r.y+5,22,25),"N",13);
  float metres=full?250:(driving?100:50),width=metres*one;Box(new Rect(r.x+10,r.yMax-10,width,2),Color.white);Text(new Rect(r.x+6,r.yMax-33,width+8,22),metres+" м",11);
 }
 /// <summary>Street names on the large map, turned along their street.</summary>
 void Names(Rect r,Vector2 center,float one){
  int size=Mathf.Clamp(Mathf.RoundToInt(9*one/.42f),8,13);
  foreach(var q in world.streets){
   var v=r.center+new Vector2(q.at.x-center.x,center.y-q.at.y)*one;if(!r.Contains(v))continue;
   var old=GUI.matrix;GUIUtility.RotateAroundPivot(q.turn,v);var place=new Rect(v.x-110,v.y-10,220,20);
   label.normal.textColor=ink;foreach(var d in new[]{Vector2.left,Vector2.right,Vector2.up,Vector2.down})Text(new Rect(place.position+d,place.size),q.text,size);
   label.normal.textColor=Color.white;Text(place,q.text,size);GUI.matrix=old;
  }
 }
 void Marker(Rect r,Vector2 center,float span,Vector3 p,Color color,string name){
  var v=r.center+new Vector2(p.x-center.x,center.y-p.z)*r.width/span;if(!r.Contains(v))return;
  Box(new Rect(v.x-5,v.y-5,10,10),color);
  if(name.Length==1){label.normal.textColor=ink;Text(new Rect(v.x-6,v.y-7,12,14),name,9);label.normal.textColor=Color.white;}else if(name.Length>0){var tag=new Rect(v.x-48,v.y+(name=="Седан"?9:-31),96,23);Box(tag,ink);Text(tag,name,14);}
 }
 void OnGUI(){
  if(!view)return;
  GUI.matrix=Matrix4x4.Scale(new Vector3(Scale,Scale,1));
  if(label==null)label=new GUIStyle(GUI.skin.label){font=Resources.Load<Font>("BasdorfUI"),alignment=TextAnchor.MiddleCenter,fontStyle=FontStyle.Bold};
  label.normal.textColor=Color.white;
  float x=W/2,y=H/2;
  if(!ready){
   Text(new Rect(x-200,y-70,400,56),"BASDORF",40);Text(new Rect(x-300,y-8,600,64),problem.Length>0?problem:"Запускаем карту…",15);return;
  }
  if(paused){
   Box(new Rect(0,0,W,H),ink);Text(new Rect(x-200,y-169,400,52),"BASDORF   /   "+world.version,24);
   Text(new Rect(x-320,y-117,640,52),"WASD   Движение      F   Сесть / выйти      Shift   Бег      C   Вид\nПробел   Прыжок / ручник      L   Фары      M   Карта",15);
   if(Button(new Rect(x-160,y-49,320,48),"Графика   •   "+new[]{"Низкая","Средняя","Высокая","Ультра"}[quality]))SetQuality((quality+1)%4);
   if(Button(new Rect(x-160,y+9,320,48),"К парковке REWE"))ResetTown();
   if(Button(new Rect(x-160,y+67,155,48),"Продолжить")){about=false;Pause();}if(Button(new Rect(x+5,y+67,155,48),"Об игре"))about=!about;
   if(about)Text(new Rect(0,y+122,W,84),"Карта и адреса: © OpenStreetMap contributors · ODbL 1.0 · openstreetmap.org/copyright\nЗдания, высоты, аэрофото: © GeoBasis-DE/LGB · dl-de/by-2-0 · Daten geändert\nТекстуры: Poly Haven, ambientCG · CC0. Наблюдения по фото: KartaView · CC BY-SA 4.0. Фасады и детали частично реконструированы приблизительно.",12);
   return;
  }
  if(map){
   Box(new Rect(0,0,W,H),ink);float h=H-67,w=Mathf.Min(W-38,h*.74f);Map(new Rect(x-w/2,y-h/2-15,w,h),true);
   if(Button(new Rect(x-115,H-44,230,38),"Закрыть карту"))OpenMap();return;
  }
  var title=new Rect(15,12,190,40);Box(title,ink);var caption="BASDORF  "+world.version;Text(title,caption,Mathf.Clamp(330/caption.Length,11,19));
  Text(new Rect(W-240,12,90,44),Mathf.RoundToInt(fps)+" FPS",15);
  if(Button(PauseKey,"II"))Pause();if(Button(CameraKey,"Вид"))cameraMode=(cameraMode+1)%3;
  Map(Mini,false);if(GUI.Button(Mini,GUIContent.none,GUIStyle.none))OpenMap();
  if(Touch){
   Box(new Rect(28,H-181,150,150),new Color(.04f,.06f,.08f,.38f));
   Box(new Rect(Origin.x-19+stick.x*52,Origin.y-19-stick.y*52,38,38),Color.white);
   if(Button(EnterKey,driving?"Выйти":"Сесть"))Use();if(Button(LampKey,"Фары"))ToggleLights();
   if(!driving)Button(RunKey,"Бег");Button(BrakeKey,driving?"Ручник":"Прыжок");
  }
  if(driving){
   var speed=new Rect(W-180,Touch?H-211:H-90,166,54);Box(speed,ink);Text(speed,(Speed<-.1f?"R  ":"D  ")+Mathf.RoundToInt(Mathf.Abs(Speed)*3.6f)+" км/ч",24);
  }
  string note=hold>.4f?(problem.Length>0?"Участок недоступен. Повторяю загрузку…":"Загружаю участок карты…"):helped>0?"Отсюда не выбраться. Возвращаю назад":rim>0?"Край карты: дальше ещё не построено":"";
  if(note.Length>0){var line=new Rect(x-190,64,380,40);Box(line,ink);Text(line,note,16);}
  if(!driving&&Vector3.Distance(car.position,player.position)<3.6f){
   var hint=new Rect(x-119,H-84,238,44);Box(hint,ink);Text(hint,Touch?"Нажми «Сесть»":"F    Сесть в седан");
  }
 }
}
