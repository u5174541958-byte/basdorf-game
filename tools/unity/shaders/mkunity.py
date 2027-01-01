"""Writes the shaders of the Unity edition from the shader texts of the browser edition (explicit derivatives, then HLSL).   python3 mkunity.py [OUT]"""
import sys,os,re
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from paths import *
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from grad import transform,types_of,strip_comments
from glsl2hlsl import convert,TEX,TYPE
from tgrad import lay_hook
G=WORK+'glsl/';OUT=sys.argv[1] if len(sys.argv)>1 else SHADERS.rstrip('/');os.makedirs(OUT,exist_ok=True)
NOTE='// Generated from the shaders of the browser edition by tools/unity/shaders. Change them there and run mkunity.py again.\n'
FRAME='''// What every shader of the town shares: camera, sun, shadow maps, headlamps. Set once per picture by View.cs.
#ifndef BASDORF_FRAME
#define BASDORF_FRAME
#include "UnityShaderVariables.cginc"
float4x4 _BfVP,_BfSM[3],_BfL;
float4 _BfCam,_BfSun,_BfSunC,_BfSplit,_BfPar,_BfLamp,_BfLampD,_BfOpt,_BfSig[10];
#define VP _BfVP
#define cam _BfCam
#define sun _BfSun
#define sunC _BfSunC
#define split _BfSplit
#define par _BfPar
#define lamp _BfLamp
#define lampD _BfLampD
#define opt _BfOpt
#define GMod(x,y) ((x)-(y)*floor((x)/(y)))
static float4 gl_FragCoord;static bool gl_FrontFacing;
// The upper 8 bit channels of a vertex: normal with an offset of 128, then a number.
struct Corner{float3 p:POSITION;float4 n:NORMAL;float4 c:COLOR;float2 u:TEXCOORD0;};
float3 Normal8(float4 n){return (n.xyz*255.-128.)/127.;}
float Number8(float4 n){return floor(n.w*255.+.5);}
// Things that stand in the town in large numbers: place and heading, size and fade, tint
struct Thing{float4 P,S,T;};
StructuredBuffer<Thing> _BfThings;float _BfFirst,_BfThing;float4 _BfTurn;
float3 Turn(float3 v){return v+2.*cross(_BfTurn.xyz,cross(_BfTurn.xyz,v)+_BfTurn.w*v);}
float3 Yaw(float3 p,float a){float c=cos(a),s=sin(a);return float3(p.x*c+p.z*s,p.y,p.z*c-p.x*s);}
float3 Town(float3 p){return mul(unity_ObjectToWorld,float4(p,1.)).xyz;}
// The glazed service window of REWE is drawn by its own shader: the old pane collapses to a point.
float3 ServicePane(float3 p){float3 c=float3(187.355,2.72,-317.335),d=abs(p-c);return all(abs(d-float3(.18,.725,.78))<.012)?c:p;}
float2 SignUV(float m,float2 u){return m>=33.&&m<40.?clamp(m==37.?abs(u):u,.00145,.99855):u;}
#endif
'''
SHADOW='''
Texture2D _BfShadow0,_BfShadow1,_BfShadow2;SamplerComparisonState sampler_BfShadow0;
float shTap(int i,float3 q){float s;if(i==0)s=_BfShadow0.SampleCmpLevelZero(sampler_BfShadow0,q.xy,q.z);else if(i==1)s=_BfShadow1.SampleCmpLevelZero(sampler_BfShadow0,q.xy,q.z);else s=_BfShadow2.SampleCmpLevelZero(sampler_BfShadow0,q.xy,q.z);return s;}
float3 shPos(int i,float3 p){return mul(_BfSM[i],float4(p,1.)).xyz;}
#if UNITY_REVERSED_Z
#define SHBEYOND(z) ((z)<0.)
#else
#define SHBEYOND(z) ((z)>1.)
#endif
'''
def body(i,name,vary,hooks=(),post=()):
    s=strip_comments(open(f'{G}{i}_f.glsl').read())
    if 'float shTap(' in s:
        s=re.sub(r'float\s+shTap\(.*?\}\s*','',s,count=1,flags=re.S);a='(SM[i]*vec4(p,1.)).xyz*.5+.5';assert a in s;s=s.replace(a,'shPos(i,p)');a='||q.z>1.)continue;';assert a in s;s=s.replace(a,'||SHBEYOND(q.z))continue;')
        s=re.sub(r'uniform\s+sampler2DArrayShadow\s+tS;','',s)
    s=s.replace('highp sampler2D tCity','sampler2D tCity')
    for a,b in hooks:
        assert a in s,(name,a[:80]);s=s.replace(a,b)
    w=[]
    if vary:s=lay_hook(s);s,w=transform(s,vary,types_of(s))
    r=convert(s);c=r['code'];c=re.sub(r'(?<![\w.])(\w+)==float3\(',lambda m:f'all({m.group(1)}==float3(',c)
    # close the bracket of all(a==float3(...)
    o='';k=0
    for m in re.finditer(r'all\(\w+==float3\(',c):
        from glsl2hlsl import close
        e=close(c,m.end()-1);o+=c[k:e]+')';k=e
    c=o+c[k:]
    for a,b in post:assert a in c,(name,a[:80]);c=c.replace(a,b)
    r['code']=c;print(name,len(c),'kept:',w[:6]);return r
def surface(r,file,skip=(),shadow=True,extra=''):
    """the generated part: textures, numbers, static inputs, all functions and Main()"""
    h=NOTE+'#include "Basdorf.hlsl"\n'+(SHADOW if shadow else '')
    for n,t in r['tex'].items():
        if n in skip:continue
        h+=f"{TEX[t]} {n};SamplerState sampler{n};\n"
    for t,n in r['uni']:
        if n.split('[')[0] in skip:continue
        h+=f'float {n}_f;\n#define {n} ((int)({n}_f+.5))\n' if t=='int' else f'{TYPE.get(t,t)} {n};\n'
    for t,n,f in r['inn']:h+=f'static {TYPE.get(t,t)} {n};\n'
    for t,n in r['out']:h+=f'static {TYPE.get(t,t)} {n};\n'
    open(OUT+'/'+file,'w',encoding='utf-8').write(h+extra+r['code']+'\n')
W={'vW':'vec3','vU':'vec2'};S_={'P':'vec3','tex':'vec2'}
WIN=('vec2(vW.x+614.4,614.4-vW.z)/1228.8','vec2(vW.x+614.4,1843.2-vW.z)/2457.6')
town=body('03','town',W,[WIN,('float((uSig[id>>5]>>(id&31))&1)','sigOn(id)')],[('fwidth(al)','fwidth(al)')]);surface(town,'TownSurface.hlsl',skip=('uSig',),extra='float sigOn(int i){return _BfSig[i>>2][i&3];}\n')
gnd=body('05','ground',{'vW':'vec3'},[('vec2(p.x+614.4,614.4-p.y)/1228.8','vec2(p.x+614.4,1843.2-p.y)/2457.6'),('fwidth(uv.x)*1228.8','fwidth(uv.x)*2457.6'),('fwidth(fiss)','min(.4,.9*fwidth(p.x))')]);surface(gnd,'GroundSurface.hlsl')
fol=body('07','leaf',W);surface(fol,'LeafSurface.hlsl')
imp=body('09','card',None);surface(imp,'CardSurface.hlsl')
rewe=body('31','rewe',S_);surface(rewe,'ReweSurface.hlsl')
dm=body('33','dm',S_);surface(dm,'DmSurface.hlsl')
sky=body('19','sky',None);surface(sky,'SkySurface.hlsl',shadow=False)
cube=body('21','cube',None);surface(cube,'CubeSurface.hlsl',shadow=False)
glow=body('23','glow',None);surface(glow,'GlowSurface.hlsl',shadow=False)
out=body('25','out',None,[]);surface(out,'OutSurface.hlsl',shadow=False)
open(OUT+'/Basdorf.hlsl','w',encoding='utf-8').write(FRAME)
STATE='''  [HideInInspector]_Cull("",Float)=2
  [HideInInspector]_ZW("",Float)=1
  [HideInInspector]_Src("",Float)=1
  [HideInInspector]_Dst("",Float)=0
  [HideInInspector]_A2C("",Float)=0
  [HideInInspector]_OF("",Float)=0
  [HideInInspector]_OU("",Float)=0
'''
PASS='''   Cull [_Cull]
   ZWrite [_ZW]
   ZTest LEqual
   Blend [_Src] [_Dst]
   AlphaToMask [_A2C]
   Offset [_OF],[_OU]
'''
def shader(name,note,code,state=True,passes=None):
    s=f'{NOTE}// {note}\nShader "Basdorf/{name}"{{\n Properties{{\n{STATE if state else ""} }}\n SubShader{{\n  Tags{{"Queue"="Geometry" "RenderType"="Opaque"}}\n'
    for head,c in passes or [(PASS,code)]:s+='  Pass{\n'+head+'   HLSLPROGRAM\n   #pragma target 5.0\n   #pragma vertex Vert\n   #pragma fragment Frag\n'+c+'   ENDHLSL\n  }\n'
    open(f'{OUT}/{name}.shader','w',encoding='utf-8').write(s+' }\n}\n')
shader('Town','Walls, roofs, fences, signs, vehicles, lamps. Render states and the numbers uCut, uFar, uPull come from the material (View.cs).','''
   #include "TownSurface.hlsl"
   float uPull;
   struct V2F{float4 pos:SV_Position;float3 w:TEXCOORD0;float3 n:TEXCOORD1;float2 u:TEXCOORD2;nointerpolation float m:TEXCOORD3;float4 c:TEXCOORD4;nointerpolation float4 t:TEXCOORD5;};
   V2F Vert(Corner v,uint id:SV_InstanceID){
    V2F o;float3 n=Normal8(v.n);o.m=Number8(v.n);o.t=float4(1.,1.,1.,0.);
    if(_BfThing>.5){Thing q=_BfThings[(uint)(_BfFirst+.5)+id];o.w=Turn(Yaw(v.p*q.S.xyz,q.P.w))+q.P.xyz;o.n=Turn(Yaw(n/q.S.xyz,q.P.w));o.t=q.T;}
    else{o.w=ServicePane(Town(v.p));o.n=n;}
    o.u=SignUV(o.m,v.u);o.c=v.c;o.pos=mul(VP,float4(o.w+(cam.xyz-o.w)*uPull,1.));return o;
   }
   float4 Frag(V2F i,bool face:SV_IsFrontFace):SV_Target{
    gl_FragCoord=i.pos;gl_FrontFacing=face;vW=i.w;vN=i.n;vU=i.u;vM=i.m;vC=i.c;vT=i.t;Main();return o;
   }
''')
shader('Ground','Terrain, carriageways, pavements. uFar = 1: coarse ground of parts that are not loaded.','''
   #include "GroundSurface.hlsl"
   struct V2F{float4 pos:SV_Position;float3 w:TEXCOORD0;float3 n:TEXCOORD1;nointerpolation float k:TEXCOORD2;};
   V2F Vert(Corner v){V2F o;o.w=Town(v.p);o.n=Normal8(v.n);o.k=Number8(v.n);o.pos=mul(VP,float4(o.w,1.));return o;}
   float4 Frag(V2F i):SV_Target{gl_FragCoord=i.pos;gl_FrontFacing=true;vW=i.w;vN=i.n;vK=i.k;Main();return float4(o.rgb,1.);}
''')
shader('Leaf','Trees, shrubs, hedges near the camera and blades of grass (tint.w = 1).','''
   #include "LeafSurface.hlsl"
   Texture2D tB;SamplerState samplertB;float uG;
   struct V2F{float4 pos:SV_Position;float3 w:TEXCOORD0;float3 n:TEXCOORD1;float2 u:TEXCOORD2;float4 c:TEXCOORD3;nointerpolation float3 t:TEXCOORD4;float f:TEXCOORD5;};
   V2F Vert(Corner v,uint id:SV_InstanceID){
    V2F o;Thing q=_BfThings[(uint)(_BfFirst+.5)+id];float3 p=v.p*q.S.xyz,n=Normal8(v.n)/q.S.xyz;if(q.T.w>.5)p.y*=1.-smoothstep(uG*.55,uG,distance(q.P.xyz,cam.xyz));
    p=Yaw(p,q.P.w);o.n=Yaw(n,q.P.w);float3 w=p+q.P.xyz;float t=cam.w,h=clamp(p.y*.09,0.,1.);
    w.x+=(sin(t*1.1+w.z*.13+w.x*.21)*.055*h*h+sin(t*3.3+v.p.x*3.1+v.p.y*2.3)*.022*v.c.g)*par.z;w.z+=(cos(t*.9+w.x*.17)*.05*h*h+sin(t*2.9+v.p.z*3.7+v.p.y)*.02*v.c.g)*par.z;
    o.w=w;o.u=v.u;o.c=v.c;o.t=q.T.rgb;o.f=q.S.w;
    if(q.T.w>.5){float3 b=tB.SampleLevel(samplertB,float2(q.P.x+614.4,1843.2-q.P.z)/2457.6,1.).rgb;b=b*b*(b*.305+.68)+b*.0125;b*=lerp(1.,.66,smoothstep(614.4,642.4,max(q.P.z,q.P.x)));o.t=b*q.T.rgb;o.f=2.+clamp(v.p.y,0.,1.);}
    o.pos=mul(VP,float4(w,1.));return o;
   }
   float4 Frag(V2F i,bool face:SV_IsFrontFace):SV_Target{gl_FragCoord=i.pos;gl_FrontFacing=face;vW=i.w;vN=i.n;vU=i.u;vC=i.c;vT=i.t;vF=i.f;Main();return o;}
''')
shader('Cards','Trees far away: pictures from eight sides on upright cards, one mesh per map part. The card fades in where the tree model fades out.','''
   #include "CardSurface.hlsl"
   float _BfReach;
   struct Card{float3 p:POSITION;float4 t:COLOR;float4 q:TEXCOORD0;float4 s:TEXCOORD1;};     // place; tint/2; side, height, heading, row; half width, height, foot, size
   struct V2F{float4 pos:SV_Position;float3 w:TEXCOORD0;float2 u:TEXCOORD1;nointerpolation float4 r:TEXCOORD2;nointerpolation float3 t:TEXCOORD3;float h:TEXCOORD4;nointerpolation float f:TEXCOORD5;};
   V2F Vert(Card v){
    V2F o;float3 P0=Town(v.p);float3 d=cam.xyz-P0;float2 e=normalize(d.xz);float a=atan2(e.x,e.y)-v.q.z;float k=floor(GMod(a/6.2831853*8.+.5,8.));float3 R=float3(-e.y,0.,e.x);
    float3 w=P0+R*v.q.x*v.s.x+float3(0.,v.q.y*v.s.y-v.s.z,0.);o.w=w;o.h=v.q.y;o.u=(float2(k,v.q.w)+float2(v.q.x*.5+.5,v.q.y)*.98+.01)/float2(8.,16.);o.r=float4(R,v.q.z);o.t=v.t.rgb*2.;
    float t=length(d)/_BfReach/sqrt(max(.25,v.s.w)),g=(92.-t)/5.52,f=1.;                       // same distances as the models (linden1 ... spruce2)
    if(t>=92.){g=(900.-t)/54.;f=g<1.?max(.02,g):1.;if(t>900.)f=0.;}else if(g>.5)f=g<1.?-(g*2.-1.):0.;
    o.f=f;o.pos=f==0.?float4(0.,0.,0.,-1.):mul(VP,float4(w,1.));return o;
   }
   float4 Frag(V2F i):SV_Target{gl_FragCoord=i.pos;gl_FrontFacing=true;vW=i.w;vU=i.u;vR=i.r;vT=i.t;vH=i.h;vF=i.f;Main();return o;}
''')
def shop(name,file,world,view,pivot,door):
    shader(name,'Sales floor, store rooms and shop front, with sliding entrance and three emergency doors.',f'''
   #include "{file}"
   float uOpen;float3 uFire;
   struct Face{{float3 p:POSITION;float3 n:NORMAL;float4 q:TEXCOORD0;float3 a:TEXCOORD1;}};
   struct V2F{{float4 pos:SV_Position;float3 P_:TEXCOORD0;float3 N_:TEXCOORD1;float3 A_:TEXCOORD2;float3 V_:TEXCOORD3;float2 tex_:TEXCOORD4;nointerpolation int2 k:TEXCOORD5;}};
   V2F Vert(Face v){{
    V2F o;float3 p=v.p,n=v.n;float2 pr=v.q.zw;o.k=int2((int)(pr.x+.5),pr.y<1.5?0:1+((int)(pr.y+.5)-2)/2);
    if(pr.y<1.5)p.x+=pr.y*uOpen;
    else{{int code=(int)(pr.y+.5)-2,i=code/2;float e=code%2==0?-1.:1.;float2 pv={pivot};float a=uFire[i]*1.5707963*e*{door},c=cos(a),s=sin(a);p.xz-=pv;p.xz=pv+float2(c*p.x-s*p.z,s*p.x+c*p.z);n.xz=float2(c*n.x-s*n.z,s*n.x+c*n.z);}}
    o.P_=p;o.N_=n;o.A_=v.a;o.tex_=v.q.xy;float3 w={world};float3 d=cam.xyz-w;o.V_={view};o.pos=mul(VP,float4(w,1.));return o;
   }}
   float4 Frag(V2F i,bool face:SV_IsFrontFace):SV_Target{{gl_FragCoord=i.pos;gl_FrontFacing=face;P=i.P_;N=i.N_;A=i.A_;V=i.V_;tex=i.tex_;kind=i.k.x;leaf=i.k.y;Main();return o;}}
''')
shop('Rewe','ReweSurface.hlsl','float3(231.9+.97499*p.x-.22225*p.z,1.04+p.y,-323.94+.22225*p.x+.97499*p.z)','float3(dot(d.xz,float2(.97499,.22225)),d.y,dot(d.xz,float2(-.22225,.97499)))','i==0?float2(-31.5+e*1.04,33.35):i==1?float2(-2.43+e*1.04,39.13):float2(29.87,15.25+e*1.04)','(i==2?1.:-1.)')
shop('Dm','DmSurface.hlsl','float3(263.27209+.22225*p.x+.97499*p.z,-.56+p.y,-399.96909-.97499*p.x+.22225*p.z)','float3(dot(d.xz,float2(.22225,-.97499)),d.y,dot(d.xz,float2(.97499,.22225)))','float2(i==1?9.92:-9.92,(i==0?13.5:i==1?25.2:39.1)+e*1.04)','(i==1?1.:-1.)')
DEPTH='''   Cull Off
   ZWrite On
   ZTest LEqual
   ColorMask 0
   Offset 1.5,2
'''
shader('Shadow','Depth for the three shadow maps: town, cut-outs, things, leaves.',None,False,[
 (DEPTH,'''   #include "Basdorf.hlsl"
   struct V2F{float4 pos:SV_Position;nointerpolation float m:TEXCOORD0;};
   V2F Vert(Corner v){V2F o;o.m=Number8(v.n);o.pos=mul(_BfL,float4(ServicePane(Town(v.p)),1.));return o;}
   void Frag(V2F i){if((int)(i.m+.5)==123)discard;}
'''),(DEPTH,'''   #include "Basdorf.hlsl"
   Texture2DArray tX;SamplerState samplertX;
   struct V2F{float4 pos:SV_Position;nointerpolation float m:TEXCOORD0;float2 u:TEXCOORD1;};
   V2F Vert(Corner v){V2F o;o.m=Number8(v.n);o.u=SignUV(o.m,v.u);o.pos=mul(_BfL,float4(ServicePane(Town(v.p)),1.));return o;}
   void Frag(V2F i){CUTRULE}
'''),(DEPTH,'''   #include "Basdorf.hlsl"
   struct V2F{float4 pos:SV_Position;nointerpolation float m:TEXCOORD0;};
   V2F Vert(Corner v,uint id:SV_InstanceID){V2F o;Thing q=_BfThings[(uint)(_BfFirst+.5)+id];o.m=Number8(v.n);o.pos=mul(_BfL,float4(ServicePane(Turn(Yaw(v.p*q.S.xyz,q.P.w))+q.P.xyz),1.));return o;}
   void Frag(V2F i){if((int)(i.m+.5)==123)discard;}
'''),(DEPTH,'''   #include "Basdorf.hlsl"
   Texture2D tL;SamplerState samplertL;
   struct V2F{float4 pos:SV_Position;float3 u:TEXCOORD0;};
   V2F Vert(Corner v,uint id:SV_InstanceID){V2F o;Thing q=_BfThings[(uint)(_BfFirst+.5)+id];o.u=float3(v.u,v.c.b);o.pos=mul(_BfL,float4(Turn(Yaw(v.p*q.S.xyz,q.P.w))+q.P.xyz,1.));return o;}
   void Frag(V2F i){if(i.u.z>.5&&tL.Sample(samplertL,i.u.xy).a<.42)discard;}
''')])
# the rule for cut-outs in the shadow pass comes from the browser shader as well
c=open(G+'17_f.glsl').read();c=c[c.index('void main(){')+12:c.rindex('}')];print('cut rule:',c)
r=convert('#version 300 es\nin vec2 vU;in float vM;uniform sampler2DArray tX;out vec4 o;void main(){'+c+'}');k=r['code'];k=k[k.index('{')+1:k.rindex('}')].strip().replace('vM','i.m').replace('vU','i.u');p=OUT+'/Shadow.shader';s=open(p).read().replace('CUTRULE',k);open(p,'w').write(s)
SCREEN='''   struct V2F{float4 pos:SV_Position;float2 q:TEXCOORD0;};
   V2F Vert(float4 p:POSITION,float2 u:TEXCOORD0){V2F o;o.pos=mul(unity_MatrixVP,mul(unity_ObjectToWorld,float4(p.xyz,1.)));o.q=u*2.-1.;return o;}
'''
shader('Sky','Sky, clouds at dusk, sun, moon and stars behind everything.',None,False,[('   Cull Off\n   ZWrite Off\n   ZTest LEqual\n','''   #include "SkySurface.hlsl"
   float4 _BfRayR,_BfRayU,_BfRayF;
   struct V2F{float4 pos:SV_Position;float3 d:TEXCOORD0;};
   V2F Vert(uint id:SV_VertexID){V2F o;float2 p=float2(id==1?3.:-1.,id==2?3.:-1.);o.d=_BfRayF.xyz+_BfRayR.xyz*p.x+_BfRayU.xyz*p.y;
    #if UNITY_REVERSED_Z
    o.pos=float4(p,0.,1.);
    #else
    o.pos=float4(p,1.,1.);
    #endif
    return o;}
   float4 Frag(V2F i):SV_Target{gl_FragCoord=i.pos;vD=i.d;Main();return o;}
'''),('   Cull Off\n   ZWrite Off\n   ZTest Always\n','''   #include "CubeSurface.hlsl"
   struct V2F{float4 pos:SV_Position;float2 q:TEXCOORD0;};
   V2F Vert(uint id:SV_VertexID){V2F o;float2 p=float2(id==1?3.:-1.,id==2?3.:-1.);o.pos=float4(p,.5,1.);
    #if UNITY_UV_STARTS_AT_TOP
    p.y=-p.y;
    #endif
    o.q=p;return o;}
   float4 Frag(V2F i):SV_Target{gl_FragCoord=i.pos;q=i.q;Main();return o;}
''')])
LINEAR='float3 Lin(float3 c){return lerp(c/12.92,pow(max((c+.055)/1.055,1e-5),2.4),step(.04045,c));}\n   '
shader('Screen','Glow of lamps and signs, contact shadows, sharpness, light around the sun. Used through CommandBuffer.Blit. The picture is kept in display values; only the last step turns it into linear light for the back buffer.',None,False,[('   Cull Off\n   ZWrite Off\n   ZTest Always\n','''   #include "UnityShaderVariables.cginc"
   #include "GlowSurface.hlsl"
'''+SCREEN+'''   float4 Frag(V2F i):SV_Target{gl_FragCoord=i.pos;q=i.q;Main();return o;}
'''),('   Cull Off\n   ZWrite Off\n   ZTest Always\n','''   #include "OutSurface.hlsl"
'''+SCREEN+'''   float _BfLinear;
   '''+LINEAR+'''float4 Frag(V2F i):SV_Target{gl_FragCoord=i.pos;q=i.q;Main();return float4(_BfLinear>.5?Lin(o.rgb):o.rgb,1.);}
''')])
# depth of a multisampled target is read from its first sample
p=OUT+'/OutSurface.hlsl';s=open(p).read()
a='float z=tP.Sample(samplertP,clamp(uv,uK.zw,uK.xy-uK.zw)).x;';assert a in s;s=s.replace(a,'float z=DepthAt(clamp(uv,uK.zw,uK.xy-uK.zw));')
a='float z=tP.Sample(samplertP,clamp(u,uK.zw,uK.xy-uK.zw)).r;';assert a in s;s=s.replace(a,'float z=DepthAt(clamp(u,uK.zw,uK.xy-uK.zw));')
assert 'Texture2D tP;SamplerState samplertP;\n' in s;s=s.replace('Texture2D tP;SamplerState samplertP;\n','');i=s.index('static float2 q;');s=s[:i]+'''#if UNITY_REVERSED_Z
#define TURNED
#endif
Texture2DMS<float> tPM;Texture2D<float> tP;float _BfDepthMS;
float DepthAt(float2 uv){int3 p=int3((int2)(uv*.5/uK.zw),0);return _BfDepthMS>.5?tPM.Load(p.xy,0):tP.Load(p);}
'''+s[i:];open(p,'w').write(s)
open(OUT+'/Halo.shader','w',encoding='utf-8').write(NOTE+'''// Points of light: street lamps, doors, strings of lights, signals far away. Six corners per point from a buffer.
Shader "Basdorf/Halo"{
 SubShader{
  Tags{"Queue"="Transparent"}
  Pass{
   Cull Off
   ZWrite Off
   ZTest LEqual
   Blend One OneMinusSrcColor
   HLSLPROGRAM
   #pragma target 5.0
   #pragma vertex Vert
   #pragma fragment Frag
   #include "Basdorf.hlsl"
   struct Spark{float4 p;uint a,b;};
   StructuredBuffer<Spark> _BfSparks;float4 uV,_BfSize;float _BfFirst2;
   struct V2F{float4 pos:SV_Position;float2 q:TEXCOORD0;nointerpolation float3 c:TEXCOORD1;nointerpolation float2 k:TEXCOORD2;};
   float4 U8(uint v){return float4(v&255,(v>>8)&255,(v>>16)&255,v>>24)/255.;}
   V2F Vert(uint id:SV_VertexID){
    V2F o;Spark s=_BfSparks[id/6+(uint)(_BfFirst2+.5)];float4 aP=s.p,aC=U8(s.a),aK=U8(s.b);uint n=id%6;float2 e=float2(n==1||n==2||n==4?1.:-1.,n==2||n==4||n==5?1.:-1.);
    float3 w=aP.xyz,d3=cam.xyz-w;float d=length(d3);w+=d3/max(d,.01)*min(.26,d*.25)*min(1.,aP.w*1.6);float4 c=mul(VP,float4(w,1.));
    float m=floor(aK.x*255.+.5),f=aK.y,t=cam.w,g=1.;
    if(m==1.)g=.35+.65*step(.5,frac(t*.7+f));else if(m==2.)g=.12+.88*smoothstep(.0,.35,abs(frac(t*.16+f)*2.-1.)-.30);else if(m==4.)g=.55+.45*sin(t*(5.+f*9.)+f*40.);else if(m==5.)g=.86+.14*sin(t*31.+f*9.)*sin(t*17.);
    float px=aP.w*uV.x/max(c.w,.3),s_=max(px,uV.y),size=min(s_,uV.w),k=px/s_;
    o.c=aC.rgb*aC.rgb*g*aK.z*uV.z*min(1.,k*k*2.2)*exp(-d*par.x*1.35);o.k=float2(clamp((s_-3.)/9.,0.,1.),smoothstep(260.,20.,s_));
    c.xy+=e*size*_BfSize.zw*c.w;o.q=e;o.pos=d<.35||c.w<.05||max(max(o.c.r,o.c.g),o.c.b)<.002?float4(0.,0.,0.,-1.):c;return o;
   }
   float4 Frag(V2F i):SV_Target{
    float r=dot(i.q,i.q);if(r>1.)discard;float a=1.-r,h=.030/(r+.030)*a*a,core=exp(-r*95.)*1.7;float3 vC=i.c;float2 vK=i.k;
    float3 c=lerp(vC*a*1.25,vC*(h*.95+.075*a*a*a)*vK.y+lerp(vC,(float3)(dot(vC,(float3)(.34))),.45)*core,vK.x);return float4(c*(1.+.6*vK.y),1.);
   }
   ENDHLSL
  }
 }
}
''')
