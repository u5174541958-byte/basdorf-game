using System;

/// <summary>Traffic lights, push buttons and the speed display. One number per lamp, 1 = lit. A port of roads.js.</summary>
public sealed class Signals {
 public readonly float[] on=new float[40];double c,g=22,pt,near;int p;bool w4,w6,hold4;readonly float[] push,radar;
 static readonly int[] Seg={63,6,91,79,102,109,125,7,127,111};
 public Signals(float[] push,float[] radar){this.push=push;this.radar=radar;}
 void Set(int i,bool v)=>on[i]=v?1:0;
 void Car(int b,string s){Set(b,s=="r"||s=="ry");Set(b+1,s=="y"||s=="ry");Set(b+2,s=="g");}
 void Ped(int b,bool go){Set(b,!go);Set(b+1,go);}
 public void Step(double dt,Game q){
  if(dt<=0)return;dt=Math.Min(dt,.25);
  // main crossing, 70 s: main road 34 s, cross street 18 s
  double t=c=(c+dt)%70;string A=t<34?"g":t<37?"y":t<69?"r":"ry",B=t<39?"r":t<40?"ry":t<58?"g":t<61?"y":"r";Car(0,A);Car(3,B);Ped(6,t>=2&&t<24);Ped(8,t>=41&&t<51);
  if(hold4&&t<39)hold4=false;if(w4&&t>=40.5&&t<41.5){w4=false;hold4=true;}Ped(10,hold4&&t>=41&&t<51);Set(12,w4);
  // push button crossing at Tannenstrasse
  g+=dt;if(p==0&&w6&&g>14){p=1;pt=0;}if(p!=0)pt+=dt;double u=pt;string C="g";bool w=false;if(p!=0){if(u<2)C="g";else if(u<5)C="y";else if(u<23)C="r";else if(u<24)C="ry";else{p=0;g=0;w6=false;}w=u>=6.5&&u<16.5;if(u>=6.5&&u<7)w6=false;}Car(13,C);Ped(16,w);Set(18,w6);
                                               // 19 to 22 belong to the level crossings, see Life
  // whoever stands at a button on foot has pressed it after a moment
  int at=0;if(!q.driving)for(int i=0;i+2<push.Length;i+=3)if(Math.Abs(q.p.x-push[i])<1.25&&Math.Abs(q.p.z-push[i+1])<1.25)at=(int)push[i+2];near=at!=0?near+dt:0;if(near>.55){if(at==4&&!hold4)w4=true;if(at==6&&p==0)w6=true;}
  // speed display: shows the car that comes towards it
  int v=-1;if(radar!=null&&radar.Length>2){double dx=q.c.x-radar[0],dz=q.c.z-radar[1],a=radar[2]*Math.PI/180,al=dx*Math.Sin(a)+dz*Math.Cos(a),ac=Math.Abs(dx*Math.Cos(a)-dz*Math.Sin(a)),ve=-(q.c.vx*Math.Sin(a)+q.c.vz*Math.Cos(a));if(al>4&&al<95&&ac<9&&ve>1)v=(int)Math.Round(ve*3.6);}
  Digits(v);
 }
 void Digits(int v){int a=v<0?0:Seg[v/10%10],b=v<0?0:Seg[v%10];for(int i=0;i<7;i++){Set(24+i,v>=10&&(a>>i&1)==1);Set(31+i,(b>>i&1)==1);}}
}
