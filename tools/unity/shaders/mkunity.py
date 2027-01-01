"""Takes what the surfaces of the town are made of from the shader texts of the browser edition (explicit derivatives, then HLSL).   python3 mkunity.py [OUT]
Written by this program: TownSurface, GroundSurface, ReweSurface, DmSurface, CutRule (.hlsl). All other files next to them are written by hand: light, air, sky, camera.
The browser edition mixes surface and light in one program; here the light is cut out and every surface is handed over as colour, normal, roughness ... with G()."""
import sys,os,re
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from paths import *
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from grad import transform,types_of,strip_comments
from glsl2hlsl import convert,TEX,TYPE
from tgrad import lay_hook
G=WORK+'glsl/';OUT=sys.argv[1] if len(sys.argv)>1 else SHADERS.rstrip('/');os.makedirs(OUT,exist_ok=True)
NOTE='// Generated from the shaders of the browser edition by tools/unity/shaders. Change them there and run mkunity.py again.\n'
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
def body(i,name,vary,hooks=(),post=(),patch=None):
    s=strip_comments(open(f'{G}{i}_f.glsl').read())
    if patch:s=patch(s)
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
def surface(r,file,skip=(),shadow=False,extra=''):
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
def prune(s):
    """drops functions and textures that nothing uses any more"""
    F={};i=0
    for m in re.finditer(r'\b(?:void|float|int|bool|vec[234]|ivec[234]|mat[234])\s+(\w+)\s*\(([^;{}]*)\)\s*\{',s):
        if m.start()<i:continue
        k=m.end();d=1
        while d:c=s[k];d+=(c=='{')-(c=='}');k+=1
        F.setdefault(m.group(1),[]).append((m.start(),k));i=k
    use=set();todo=['main']
    while todo:
        f=todo.pop()
        if f in use:continue
        use.add(f)
        for a,b in F.get(f,[]):todo+=[w for w in re.findall(r'\b(\w+)\s*\(',s[a:b]) if w in F and w not in use]
    for a,b in sorted((x for f,l in F.items() if f not in use for x in l),reverse=True):s=s[:a]+s[b:]
    for m in reversed(list(re.finditer(r'(uniform\s+(?:highp\s+)?sampler\w+\s+)([\w,\s]+);',s))):
        names=[n.strip() for n in m.group(2).split(',')];rest=s[:m.start()]+s[m.end():];keep=[n for n in names if re.search(r'\b'+n+r'\b',rest)]
        s=s[:m.start()]+(m.group(1)+','.join(keep)+';' if keep else '')+s[m.end():]
    return s
# ---- cutting the light out
OUTS='''out vec4 gA,gN,gM,gE;out vec2 gW;
void G(vec3 a,vec3 nn,float r,float f,float metal,float open,vec3 e,float kind,float mask,float alpha){gA=vec4(a,open);gN=vec4(nn,r);gM=vec4(metal,f,kind,mask);gE=vec4(e,alpha);}
'''
def between(s,a,b,new,name):
    i=s.index(a);j=s.index(b,i);assert i>=0 and j>i,name;return s[:i]+new+s[j:]
def own_dark(s):
    s=re.sub(r'float darkness\(\)\{.*?\}','float darkness(){return bfDark();}',s,count=1);return re.sub(r'float noonLight\(\)\{.*?\}','float noonLight(){return bfDay();}',s,count=1)
def town_patch(s):
    def sub(a,b):
        nonlocal s
        assert s.count(a)==1,(s.count(a),a[:90]);s=s.replace(a,b)
    sub('out vec4 o;','out vec4 o;\nuniform int uHash;\n'+OUTS);s=own_dark(s)
    sub('o=vec4(mix(vec3(.33,.42,.48),vec3(.84,.72,.53),darkness()),1.);return;','G(vec3(.02),N,.1,.04,0.,1.,indoor(mix(vec3(.09,.14,.20),vec3(.67,.47,.24),darkness())),2.,1.,1.);return;')
    sub('o=vec4(q.y<32.49?mix(vec3(.33,.42,.48),vec3(.78,.74,.65),darkness()):vec3(.32,.34,.36),1.);return;','G(vec3(.02),N,.1,.04,0.,1.,indoor(q.y<32.49?mix(vec3(.09,.14,.20),vec3(.57,.50,.38),darkness()):vec3(.085,.095,.107)),2.,1.,1.);return;')
    sub('{o=vec4(texture(tConsole,vU).rgb,1.);return;}','{vec3 pic=texture(tConsole,vU).rgb;G(vec3(.01),N,.16,.04,0.,1.,indoor(pic*pic)*.8,3.,1.,1.);return;}')
    sub('em=textureLod(tE,reflect(-V,N),1.2).rgb*(.034+f*.23);ro=.21;f0=.045;','ro=.05;f0=.045;');sub('em=textureLod(tE,reflect(-V,N),1.25).rgb*(.045+.2*pow(1.-clamp(abs(dot(V,N)),0.,1.),4.))*gl;','em=vec3(0.);ro=mix(.6,.05,gl);f0=.045;');sub('vec3 r=reflectedStreet(vW,reflect(-V,N),1.27);','vec3 r=vec3(0.);')
    # windows: the frame, the pane, the lit room behind it
    sub('vec3 c=light(alb,n,vW,ro,f0,ao,0.,shadow(vW,N)*(ty<tx&&d.y>0.?0.:.7));o=vec4(tone(c,vW),1.);return;}','G(alb,n,ro,f0,0.,ao,vec3(0.),0.,ty<tx&&d.y>0.?0.:.7,1.);return;}')
    sub('float sh=shadow(vW,N);if(s3.z>0.&&dist<70.)','float sh=1.;if(s3.z>0.&&dist<70.)')
    s=between(s,'  vec3 c=light(alb,N,vW,ro,f0,ao,0.,sh);\n  if(id<40 && dist<62.','  float nightly=darkness();','  vec3 c=vec3(0.);\n','window')
    sub('  o=vec4(tone(c,vW),1.);return;\n }else if(m<40)','  G(alb*mix(1.,.55,gl),N,mix(ro,.035,gl),f0,0.,ao,c,gl>.5?2.:0.,sh,1.);return;\n }else if(m<40)')
    # car paint, dark glass, pools
    s=between(s,'{ro=.42;vec3 V=normalize(cam.xyz-vW);float f=.04+.96*',' else if(m==68||m==69)','{G(alb,N,.26,.045,0.,ao,vec3(0.),3.,1.,1.);return;}\n','paint')
    s=between(s,'{vec3 V=normalize(cam.xyz-vW);float fr=.035+.42*',' else if(m==166)','{G(vec3(.012,.018,.020),N,.035,.045,0.,1.,vec3(0.),2.,1.,.42);return;}\n','dark glass')
    i=s.index('float sh0=shadow(vW,N);vec3 cc=alb*(sunC.rgb');j=s.index('return;',i)+7;s=s[:i]+'G(alb*.85,rn,.045,.022,0.,1.,vec3(0.),5.,1.,1.);return;'+s[j:]
    # cut-outs are decided by noise that changes with every picture; the mean over time is smooth
    i=s.index(' if(uCut==1){float w=fwidth(al);');j=s.index('\n',i);s=s[:i]+' if(uCut==1){float w=fwidth(al);if(m!=76&&m!=98&&m!=170&&(m<166||m>168)&&m!=171)al=clamp((al-.42)/max(w,.02)+.5,0.,1.);if(uHash==1){if(m==76||m==98)discard;if(al<hsh())discard;al=1.;}else if(uHash==2&&m!=76&&m!=98)discard;else if(al<.02)discard;}'+s[j:]
    i=s.index(' if(me<.05&&ro>.45&&(m<=3||');end='o=vec4(tone(c,vW),uCut==1?al:1.);}';j=s.rindex(end)
    tail=s[i:j];fill=tail[tail.index(' if((m==104||m==106||m==107)'):];a='c=mix(c,alb*key*vec3(1.,.947,.89)+.024*key,fill*.95);';assert a in fill
    fill=fill.replace(a,'em+=indoor((alb*key*vec3(1.,.947,.89)+.024*key)*.8)*fill*.95;alb*=1.-fill*.95;')
    s=s[:i]+fill+' G(alb,n,ro,f0,me,ao,em,m==100||m==102||m==68||m==69?3.:0.,1.,al);}'+s[j+len(end):]
    k=s.index('void main(');assert 'o=vec4(' not in s[k:],s[k:][s[k:].index('o=vec4('):][:200];return s
def ground_patch(s):
    def sub(a,b):
        nonlocal s
        assert s.count(a)==1,(s.count(a),a[:90]);s=s.replace(a,b)
    sub('out vec4 o;','out vec4 o;\n'+OUTS);s=own_dark(s)
    sub('o=vec4(tone(light(b,N,vW,.86,.035,1.,0.,shadow(vW,N)),vW),1.);return;}','G(b,N,.9,.03,0.,1.,vec3(0.),4.,1.,1.);gW=vec2(0.);return;}')
    i=s.index('vec3 c0=light(al,normalize(N+N2),vW,.8,');j=s.index('return;}',i);s=s[:i]+'G(al,normalize(N+N2),.85,.04,0.,ao*.95+.05,vec3(0.),4.,1.,1.);gW=vec2(0.);'+s[j:]
    i=s.index(' float sh=shadow(vW,N);\n');s=s[:i]+''' float hard=clamp(a+c*.8+v*.55,0.,1.),pool=0.;
 if(hard>.05)pool=smoothstep(.535,.60,nz(p*.31+vec2(17.,4.)).r*.55+nz(p*.93+vec2(3.,51.)).g*.45)*smoothstep(0.,.35,hard)*(1.-shelter*.8);
 G(alb,n,ro,.035,0.,ao,vec3(0.),4.,1.,1.);gW=vec2(hard,pool);}'''
    assert 'o=vec4(' not in s[s.index('void main('):];return s
def shop_patch(s):
    def sub(a,b):
        nonlocal s
        assert s.count(a)==1,(s.count(a),a[:90]);s=s.replace(a,b)
    s=own_dark(s);sub('out vec4 o;','out vec4 o;\n'+OUTS)
    m=re.search(r'vec3 res=light\(albedo,wn,wp,(.*?),\.04,1\.,metal,shadow\(wp,wn\)\);',s);assert m;rough=m.group(1);s=s[:m.start()]+'vec3 res=vec3(0.);'+s[m.end():]
    sub('o=vec4(tone(res,wp),1.);return;','G(albedo,wn,'+rough+',.04,metal,1.,res,0.,1.,1.);return;')
    sub('o=vec4(pow(clamp(lit,0.,1.),vec3(.4545)),alpha);','G(vec3(0.),vec3(0.,1.,0.),1.,0.,0.,1.,indoor(lit),6.,1.,alpha);');return s
INDOOR='''Texture2D tEye;
/// rooms with their own light keep the brightness they were painted with, whatever the eye has got used to outside
float3 indoor(float3 l){l=saturate(l);return l/(1.06-.9*l)*.9/clamp(tEye.Load(int3(0,0,0)).r,.1,8.);}
'''
INSIDE='''Texture2D tEye;
/// the sales floors were painted with their own light: this is what the film curve and its saturation (Lens.shader, last step) turn back into exactly that picture
float3 indoor(float3 l){l=min(saturate(l*1.06),.985);float3 y=lerp(.2*pow(max(l,1e-5)/.2,.769),l,smoothstep(0.,.2,l));y=lerp(y,.48-.52*log((1.-l)/.52),step(.48,l));float g=dot(y,float3(.2126,.7152,.0722));return max(g+(y-g)/1.15,0.)/clamp(tEye.Load(int3(0,0,0)).r,.1,8.);}
'''
PHOTO='''Texture2DArray tRoofA,tRoofB;SamplerState samplertRoofA;
static float gWall=1.;                               // shade between bricks, in grooves
float3 WallN(float4 v){gWall=v.w;return float3(1.-v.xy,v.z);}
/// roof tiles: photo with relief, colour half from the map
void Tiles(float3 N,float3 tint,float dist,float3 wx,float3 wy,inout float3 alb,inout float3 n,inout float ro,inout float ao){
 float3 axis=normalize(float3(-N.z,0.,N.x)),up=cross(axis,N);const float2 size=float2(3.05,3.96);float2 q=float2(dot(vW,axis),dot(vW,up))/size,x=float2(dot(wx,axis),dot(wx,up))/size,y=float2(dot(wy,axis),dot(wy,up))/size;
 float clay=smoothstep(.018,.108,tint.r-tint.b);float k=clay>.43?0.:1.;float4 a=tRoofA.SampleGrad(samplertRoofA,float3(q,k),x,y),b=tRoofB.SampleGrad(samplertRoofA,float3(q,k),x,y);float3 base=clamp(tint,float3(.032,.029,.028),float3(.46,.32,.29)),own=lerp(float3(.082,.088,.096),float3(.300,.085,.042),clay);
 alb=lerp(base,own,.55)*a.rgb*4.;n=normalize(N+(axis*(b.x*2.-1.)+up*(b.y*2.-1.))*1.25);ro=lerp(.78,b.z,.6);ao*=lerp(1.,b.w,.9);
}
'''
def photo(c):
    """walls and roofs take normal, roughness and shade from the new pictures"""
    o='';i=0
    while True:
        j=c.find('tN.SampleGrad(',i)
        if j<0:break
        k=j+14;d=1
        while d:d+=(c[k]=='(')-(c[k]==')');k+=1
        assert c[k:k+4]=='.rgb',c[k:k+20];o+=c[i:j]+'WallN('+c[j:k]+')';i=k+4
    c=o+c[i:];c=between(c,'if(m==3&&N.y>.18&&N.y<.995){','} else {if(opt.x>.5&&dist<90.){','if(m==3&&N.y>.18&&N.y<.995){Tiles(N,tint,dist,_dxvW,_dyvW,alb,n,ro,ao);','tiles')
    assert 'st/1.53' in c;c=c.replace('st/1.53','st/1.05');a='ro=lerp(ro,q.z,.5);';assert a in c;c=c.replace(a,'ro=lerp(ro,q.z,.7);');a='{gA=float4(a,open);';assert c.count(a)==1;c=c.replace(a,'{gA=float4(a,open*lerp(1.,gWall,.85));')
    # lamps of other cars and of the train: number of the piece 3 dark, 4 lamps on, 5 brakes, 6 both; windows and letters of the train
    for a,b in(('lamp.w>.5&&vT.w>1.5?4.:.05','carLamp()>.5?4.:.05'),('vT.w>1.5&&lampD.w>.2?lampD.w*3.5:.10','carBrake()>.1?carBrake()*3.5:.10')):assert c.count(a)==1,a;c=c.replace(a,b)
    a=c.index('float dist=distance(vW,cam.xyz);')+len('float dist=distance(vW,cam.xyz);');return c[:a]+'if(m>=200){if(m==200)G((float3)(.013),N,.05,.06,0.,1.,tint*(carLamp()>.5?.30:.003),3.,1.,1.);else G((float3)(.02),N,.4,.04,0.,1.,tint*1.5,0.,1.,1.);return;}'+c[a:]
CAR='float carLamp(){return vT.w>2.5?(frac((vT.w-3.)*.5)>.25?1.:0.):(lamp.w>.5&&vT.w>1.5?1.:0.);}\nfloat carBrake(){return vT.w>2.5?(vT.w>4.5?1.:vT.w>3.5?.4:0.):(vT.w>1.5&&lampD.w>.2?lampD.w:0.);}\n'
W={'vW':'vec3','vU':'vec2'};S_={'P':'vec3','tex':'vec2'}
WIN=('vec2(vW.x+614.4,614.4-vW.z)/1228.8','vec2(vW.x+614.4,1843.2-vW.z)/2457.6')
town=body('03','town',W,[WIN,('float((uSig[id>>5]>>(id&31))&1)','sigOn(id)')],[('fwidth(al)','fwidth(al)')],lambda t:prune(town_patch(t)));town['code']=photo(town['code']);surface(town,'TownSurface.hlsl',skip=('uSig',),extra='float sigOn(int i){return _BfSig[i>>2][i&3];}\n'+INDOOR+PHOTO+CAR)
rewe=body('31','rewe',S_,(),(),lambda t:prune(shop_patch(t)));surface(rewe,'ReweSurface.hlsl',extra=INSIDE)
dm=body('33','dm',S_,(),(),lambda t:prune(shop_patch(t)));surface(dm,'DmSurface.hlsl',extra=INSIDE)
# the rule for cut-outs in the shadow pass comes from the browser shader as well
c=open(G+'17_f.glsl').read();c=c[c.index('void main(){')+12:c.rindex('}')]
r=convert('#version 300 es\nin vec2 vU;in float vM;uniform sampler2DArray tX;out vec4 o;void main(){'+c+'}');k=r['code'];k=k[k.index('{')+1:k.rindex('}')].strip();open(OUT+'/CutRule.hlsl','w',encoding='utf-8').write(NOTE+'Texture2DArray tX;SamplerState samplertX;\nvoid CutRule(float vM,float2 vU){'+k+'}\n')
