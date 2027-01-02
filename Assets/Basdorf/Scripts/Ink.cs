using System;
using System.Collections.Generic;
using UnityEngine;

/// <summary>Small drawing tool for pictures that are made while playing: map, small map, display of the car. Coordinates in pixels, y goes down.</summary>
public sealed class Ink : IDisposable {
 readonly Material m;readonly Font normal,bold;RenderTexture before;Texture now;bool letters,srgb;int W,H;
 public Ink(Font normal,Font bold){this.normal=normal;this.bold=bold;m=new Material(Resources.Load<Shader>("Shaders/Ink")){hideFlags=HideFlags.HideAndDontSave};}
 /// <summary>topFirst: the first row of the texture is the upper edge of the picture (display of the car).</summary>
 public void Begin(RenderTexture t,bool topFirst=false){before=RenderTexture.active;RenderTexture.active=t;srgb=GL.sRGBWrite;GL.sRGBWrite=QualitySettings.activeColorSpace==ColorSpace.Linear;W=t.width;H=t.height;GL.PushMatrix();GL.LoadPixelMatrix(0,W,topFirst?0:H,topFirst?H:0);now=null;letters=false;Use(Texture2D.whiteTexture,false,true);}
 public void End(){GL.PopMatrix();RenderTexture.active=before;GL.sRGBWrite=srgb;}
 /// <summary>Empties the picture: nothing but glass.</summary>
 public void Clear(){GL.Clear(false,true,Color.clear);}
 /// <summary>In OnGUI: a picture with see-through parts over the screen.</summary>
 public void Over(Rect r,Texture t,float strength=1){if(Event.current.type!=EventType.Repaint||!t)return;m.SetFloat("_Strength",strength);Graphics.DrawTexture(r,t,m,1);now=null;}
 void Use(Texture t,bool l,bool force=false){if(!force&&now==t&&letters==l)return;now=t;letters=l;m.mainTexture=t;m.SetFloat("_Letters",l?1:0);m.SetPass(0);}
 public static Color Hex(uint v,float a=1)=>new Color((v>>16&255)/255f,(v>>8&255)/255f,(v&255)/255f,a);
 public void Rect(float x,float y,float w,float h,Color c){Use(Texture2D.whiteTexture,false);GL.Begin(GL.QUADS);GL.Color(c);GL.TexCoord2(.5f,.5f);GL.Vertex3(x,y,0);GL.Vertex3(x+w,y,0);GL.Vertex3(x+w,y+h,0);GL.Vertex3(x,y+h,0);GL.End();}
 /// <summary>Part of a picture. u,v: lower left corner in the picture, uw,vh: size.</summary>
 public void Image(Texture t,float x,float y,float w,float h,float u,float v,float uw,float vh,Color c){Use(t,false);GL.Begin(GL.QUADS);GL.Color(c);GL.TexCoord2(u,v+vh);GL.Vertex3(x,y,0);GL.TexCoord2(u+uw,v+vh);GL.Vertex3(x+w,y,0);GL.TexCoord2(u+uw,v);GL.Vertex3(x+w,y+h,0);GL.TexCoord2(u,v);GL.Vertex3(x,y+h,0);GL.End();}
 readonly List<Vector2> pts=new List<Vector2>();
 void Fan(float cx,float cy,Color c){Use(Texture2D.whiteTexture,false);GL.Begin(GL.TRIANGLES);GL.Color(c);GL.TexCoord2(.5f,.5f);for(int i=0;i<pts.Count;i++){var a=pts[i];var b=pts[(i+1)%pts.Count];GL.Vertex3(cx,cy,0);GL.Vertex3(a.x,a.y,0);GL.Vertex3(b.x,b.y,0);}GL.End();}
 public void Round(float x,float y,float w,float h,float r,Color c){r=Mathf.Min(r,Mathf.Min(w,h)/2);pts.Clear();for(int q=0;q<4;q++){float ox=q==0||q==3?x+w-r:x+r,oy=q<2?y+h-r:y+r;for(int i=0;i<=6;i++){float t=(q*90+i*15)*Mathf.Deg2Rad;pts.Add(new Vector2(ox+r*Mathf.Cos(t),oy+r*Mathf.Sin(t)));}}Fan(x+w/2,y+h/2,c);}
 /// <summary>Rounded plate, one colour at the upper edge, another at the lower.</summary>
 public void Plate(float x,float y,float w,float h,float r,Color top,Color low){r=Mathf.Min(r,Mathf.Min(w,h)/2);pts.Clear();for(int q=0;q<4;q++){float ox=q==0||q==3?x+w-r:x+r,oy=q<2?y+h-r:y+r;for(int i=0;i<=5;i++){float t=(q*90+i*18)*Mathf.Deg2Rad;pts.Add(new Vector2(ox+r*Mathf.Cos(t),oy+r*Mathf.Sin(t)));}}Use(Texture2D.whiteTexture,false);GL.Begin(GL.TRIANGLES);GL.TexCoord2(.5f,.5f);Color mid=Color.Lerp(top,low,.5f);for(int i=0;i<pts.Count;i++){var a=pts[i];var b=pts[(i+1)%pts.Count];GL.Color(mid);GL.Vertex3(x+w/2,y+h/2,0);GL.Color(Color.Lerp(top,low,(a.y-y)/h));GL.Vertex3(a.x,a.y,0);GL.Color(Color.Lerp(top,low,(b.y-y)/h));GL.Vertex3(b.x,b.y,0);}GL.End();}
 public void Disc(float x,float y,float r,Color c)=>Round(x-r,y-r,2*r,2*r,r,c);
 /// <summary>A round piece of a picture.</summary>
 public void Medal(Texture t,float x,float y,float r,Color c){Use(t,false);GL.Begin(GL.TRIANGLES);GL.Color(c);const int n=56;for(int i=0;i<n;i++){float a=i*2*Mathf.PI/n,b=(i+1)*2*Mathf.PI/n,ca=Mathf.Cos(a),sa=Mathf.Sin(a),cb=Mathf.Cos(b),sb=Mathf.Sin(b);GL.TexCoord2(.5f,.5f);GL.Vertex3(x,y,0);GL.TexCoord2(.5f+.5f*ca,.5f-.5f*sa);GL.Vertex3(x+r*ca,y+r*sa,0);GL.TexCoord2(.5f+.5f*cb,.5f-.5f*sb);GL.Vertex3(x+r*cb,y+r*sb,0);}GL.End();}
 public void Tri(float ax,float ay,float bx,float by,float cx,float cy,Color c){Use(Texture2D.whiteTexture,false);GL.Begin(GL.TRIANGLES);GL.Color(c);GL.TexCoord2(.5f,.5f);GL.Vertex3(ax,ay,0);GL.Vertex3(bx,by,0);GL.Vertex3(cx,cy,0);GL.End();}
 /// <summary>Piece of a ring. Degrees, 0 points up, clockwise.</summary>
 public void Ring(float x,float y,float r0,float r1,float from,float to,Color c){int n=Mathf.Max(2,Mathf.CeilToInt(Mathf.Abs(to-from)/5));Use(Texture2D.whiteTexture,false);GL.Begin(GL.QUADS);GL.Color(c);GL.TexCoord2(.5f,.5f);for(int i=0;i<n;i++){float a=Mathf.Lerp(from,to,(float)i/n)*Mathf.Deg2Rad,b=Mathf.Lerp(from,to,(i+1f)/n)*Mathf.Deg2Rad;float sa=Mathf.Sin(a),ca=-Mathf.Cos(a),sb=Mathf.Sin(b),cb=-Mathf.Cos(b);GL.Vertex3(x+sa*r0,y+ca*r0,0);GL.Vertex3(x+sa*r1,y+ca*r1,0);GL.Vertex3(x+sb*r1,y+cb*r1,0);GL.Vertex3(x+sb*r0,y+cb*r0,0);}GL.End();}
 /// <summary>Area with a colour above and one below.</summary>
 public void Fade(float x,float y,float w,float h,Color top,Color low){Use(Texture2D.whiteTexture,false);GL.Begin(GL.QUADS);GL.TexCoord2(.5f,.5f);GL.Color(top);GL.Vertex3(x,y,0);GL.Vertex3(x+w,y,0);GL.Color(low);GL.Vertex3(x+w,y+h,0);GL.Vertex3(x,y+h,0);GL.End();}
 public void Line(float ax,float ay,float bx,float by,float w,Color c){float dx=bx-ax,dy=by-ay,l=Mathf.Sqrt(dx*dx+dy*dy);if(l<.01f)return;dx*=w/2/l;dy*=w/2/l;Use(Texture2D.whiteTexture,false);GL.Begin(GL.QUADS);GL.Color(c);GL.TexCoord2(.5f,.5f);GL.Vertex3(ax-dy-dx,ay+dx-dy,0);GL.Vertex3(ax+dy-dx,ay-dx-dy,0);GL.Vertex3(bx+dy+dx,by-dx+dy,0);GL.Vertex3(bx-dy+dx,by+dx+dy,0);GL.End();}
 /// <summary>Arrow of the player: turn 0 points up, clockwise.</summary>
 public void Arrow(float x,float y,float size,float turn,Color fill,Color edge){
  void Part(float k,Color c){float s=Mathf.Sin(turn),q=Mathf.Cos(turn);Vector2 P(float a,float b)=>new Vector2(x+(a*q-b*s)*k,y+(a*s+b*q)*k);var t=P(0,-11);var r=P(7,8);var m=P(0,4);var l=P(-7,8);Use(Texture2D.whiteTexture,false);GL.Begin(GL.TRIANGLES);GL.Color(c);GL.TexCoord2(.5f,.5f);GL.Vertex3(t.x,t.y,0);GL.Vertex3(r.x,r.y,0);GL.Vertex3(m.x,m.y,0);GL.Vertex3(t.x,t.y,0);GL.Vertex3(m.x,m.y,0);GL.Vertex3(l.x,l.y,0);GL.End();}
  Part(size/11*1.38f,edge);Part(size/11,fill);
 }
 public void Diamond(float x,float y,float r,Color fill,Color edge){void D(float k,Color c){pts.Clear();pts.Add(new Vector2(x,y-k));pts.Add(new Vector2(x+k*.88f,y));pts.Add(new Vector2(x,y+k));pts.Add(new Vector2(x-k*.88f,y));Fan(x,y,c);}D(r*1.35f,edge);D(r,fill);}
 public float Width(string s,int size,bool strong=false){var f=strong?bold:normal;f.RequestCharactersInTexture(s,size);float w=0;foreach(char ch in s)if(f.GetCharacterInfo(ch,out var i,size))w+=i.advance;return w;}
 /// <summary>align -1 left, 0 middle, 1 right; y is the middle of the letters. halo: dark edge for letters on the map.</summary>
 public void Text(string s,float x,float y,int size,Color c,int align=-1,bool strong=false,float max=1e9f,float halo=0,float turn=0){
  if(string.IsNullOrEmpty(s))return;float w=Width(s,size,strong);while(w>max&&size>8){size--;w=Width(s,size,strong);}if(halo>0){var d=Hex(0x162421,c.a);for(int k=0;k<8;k++)Letters(s,x+Mathf.Cos(k*.785f)*halo,y+Mathf.Sin(k*.785f)*halo,size,d,align,strong,w,turn);}Letters(s,x,y,size,c,align,strong,w,turn);
 }
 void Letters(string s,float x,float y,int size,Color c,int align,bool strong,float w,float turn){
  var f=strong?bold:normal;Use(f.material.mainTexture,true);float px=align<0?0:align==0?-w/2:-w,py=size*.36f,C=Mathf.Cos(turn),S=Mathf.Sin(turn);void V(float a,float b)=>GL.Vertex3(x+a*C-b*S,y+a*S+b*C,0);GL.Begin(GL.QUADS);GL.Color(c);
  foreach(char ch in s){if(!f.GetCharacterInfo(ch,out var i,size))continue;float l=px+i.minX,r=px+i.maxX,t=py-i.maxY,b=py-i.minY;GL.TexCoord(i.uvTopLeft);V(l,t);GL.TexCoord(i.uvTopRight);V(r,t);GL.TexCoord(i.uvBottomRight);V(r,b);GL.TexCoord(i.uvBottomLeft);V(l,b);px+=i.advance;}GL.End();
 }
 public void Dispose(){if(m)UnityEngine.Object.Destroy(m);}
}
