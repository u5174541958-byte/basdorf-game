"""Turns the fragment shaders of the browser edition into HLSL functions for Unity.
One source for both editions: after a change of the browser shaders run this again."""
import re
RES={'line':'line_','point':'point_','linear':'linear_','sample':'sample_','pass':'pass_','half':'half_','matrix':'matrix_','vector':'vector_','texture_':'texture_','precise':'precise_','shared':'shared_','string':'string_','triangle':'tri_','register':'register_','lit':'lit_','dot_':'dot_'}
def strip_comments(s):
    s=re.sub(r'//[^\n]*','',s);return re.sub(r'/\*.*?\*/','',s,flags=re.S)
def close(s,i):
    """index after the bracket that closes the one at i"""
    d=0;o=s[i];c={'(':')','[':']','{':'}'}[o]
    for k in range(i,len(s)):
        if s[k]==o:d+=1
        elif s[k]==c:
            d-=1
            if d==0:return k+1
    raise ValueError('bracket '+s[i:i+80])
def args(s):
    a=[];d=0;b=0
    for k,ch in enumerate(s):
        if ch in '([{':d+=1
        elif ch in ')]}':d-=1
        elif ch==',' and d==0:a.append(s[b:k]);b=k+1
    a.append(s[b:]);return [x.strip() for x in a]
def calls(s,name,f):
    """replaces every name(...) by f([arguments]); innermost first"""
    p=re.compile(r'(?<![\w.])'+name+r'\s*\(');pos=len(s)
    while True:
        m=None
        for q in p.finditer(s,0,pos):m=q
        if not m:return s
        e=close(s,m.end()-1);s=s[:m.start()]+f(args(s[m.end():e-1]))+s[e:];pos=m.start()
TYPE={'vec2':'float2','vec3':'float3','vec4':'float4','ivec2':'int2','ivec3':'int3','ivec4':'int4','bvec2':'bool2','bvec3':'bool3','bvec4':'bool4','uvec4':'uint4','mat2':'float2x2','mat3':'float3x3','mat4':'float4x4'}
TEX={'sampler2D':'Texture2D','sampler2DArray':'Texture2DArray','samplerCube':'TextureCube','sampler2DArrayShadow':'Texture2DArray'}
def convert(src,hooks=()):
    s=strip_comments(src);s=re.sub(r'#version[^\n]*','',s);s=re.sub(r'precision\s+\w+\s+\w+\s*;','',s)
    s=re.sub(r'layout\(std140\)\s*uniform\s+Frame\s*\{.*?\};','',s,flags=re.S);s=re.sub(r'layout\([^)]*\)','',s)
    for a,b in hooks:
        assert a in s or hasattr(a,'sub'),a[:90]
        s=a.sub(b,s) if hasattr(a,'sub') else s.replace(a,b)
    for k,v in RES.items():s=re.sub(r'(?<![\w.])'+k+r'(?![\w(])',v,s)
    tex={};uni=[];inn=[];out=[]
    def decl(m):
        t,names=m.group(1),[n.strip() for n in m.group(2).split(',')]
        for n in names:
            if t in TEX:tex[n]=t
            else:uni.append((t,n))
        return ''
    s=re.sub(r'(?<!\w)uniform\s+(?:highp\s+|mediump\s+|lowp\s+)?(\w+)\s+([^;]+);',decl,s)
    def vin(m):
        for n in m.group(3).split(','):inn.append((m.group(2),n.strip(),bool(m.group(1))))
        return ''
    s=re.sub(r'(?m)(?<![\w(,])(flat\s+)?in\s+(\w+)\s+([\w,\s]+);',vin,s)
    def vout(m):
        for n in m.group(2).split(','):out.append((m.group(1),n.strip()))
        return ''
    s=re.sub(r'(?m)(?<![\w(,])out\s+(\w+)\s+([\w,\s]+);',vout,s)
    # array constructors
    def arr(m):
        e=close(s_[0],m.end()-1);return m,e
    while True:
        m=re.search(r'\b(\w+)\s*\[\s*\d*\s*\]\s*\(',s)
        if not m or m.group(1) not in TYPE and m.group(1) not in('float','int'):break
        e=close(s,m.end()-1);s=s[:m.start()]+'{'+s[m.end():e-1]+'}'+s[e:]
    # textures
    smp=lambda n:'sampler'+n
    def T(a):return a[0]
    s=calls(s,'textureGrad',lambda a:f'{a[0]}.SampleGrad({smp(a[0])},{",".join(a[1:])})')
    s=calls(s,'textureLod',lambda a:f'{a[0]}.SampleLevel({smp(a[0])},{",".join(a[1:])})')
    s=calls(s,'texelFetch',lambda a:f'{a[0]}.Load({"int4" if tex.get(a[0])=="sampler2DArray" else "int3"}({a[1]},{a[2]}))')
    s=calls(s,'texture',lambda a:f'{a[0]}.Sample({smp(a[0])},{a[1]})' if len(a)==2 else f'{a[0]}.SampleBias({smp(a[0])},{a[1]},{a[2]})')
    # matrices: a GLSL matrix is kept with its columns as rows, so M*v becomes mul(v,M)
    mats=set(re.findall(r'\bmat[234]\s+(\w+)\s*=',s))
    def operand(s,i):
        """end of the factor that starts at i"""
        while s[i]==' ':i+=1
        if s[i]=='(':k=close(s,i)
        else:
            k=re.match(r'[\w.]+',s[i:]).end()+i
            if k<len(s) and s[k]=='(':k=close(s,k)
        while k<len(s) and s[k] in '.[':
            k=close(s,k) if s[k]=='[' else re.match(r'\.\w+',s[k:]).end()+k
        return k
    def matmul(s):
        for n in mats:
            p=re.compile(r'(?<![\w.])(transpose\('+n+r'\)|'+n+r')\s*\*')
            while True:
                m=p.search(s)
                if not m:break
                k=operand(s,m.end());s=s[:m.start()]+f'mul({s[m.end():k]},{m.group(1)})'+s[k:]
        while True:
            m=re.search(r'(?<![\w.])mat([234])\s*\(',s)
            if not m:break
            e=close(s,m.end()-1);body=s[m.start():e].replace('mat'+m.group(1),f'float{m.group(1)}x{m.group(1)}',1);r=re.match(r'\s*\*\s*(?=[A-Za-z_(])',s[e:])
            if r:
                i=e+r.end();k=operand(s,i);s=s[:m.start()]+f'mul({s[i:k]},{body})'+s[k:]
            else:s=s[:m.start()]+body+s[e:]
        return s
    s=matmul(s)
    for g,op in(('lessThan','<'),('greaterThan','>'),('lessThanEqual','<='),('greaterThanEqual','>='),('equal','=='),('notEqual','!=')):s=calls(s,g,lambda a,op=op:f'(({a[0]}){op}({a[1]}))')
    s=calls(s,'atan',lambda a:f'atan2({a[0]},{a[1]})' if len(a)==2 else f'atan({a[0]})')
    s=calls(s,'mod',lambda a:f'GMod({a[0]},{a[1]})')
    for g,h in(('mix','lerp'),('fract','frac'),('inversesqrt','rsqrt'),('dFdx','ddx'),('dFdy','ddy')):s=re.sub(r'(?<![\w.])'+g+r'\s*\(',h+'(',s)
    for g,h in TYPE.items():
        if g.startswith('mat'):continue
        n=int(g[-1]);s=calls(s,g,lambda a,h=h:f'(({h})({a[0]}))' if len(a)==1 else f'{h}({",".join(a)})')
    for g,h in TYPE.items():s=re.sub(r'(?<![\w.])'+g+r'(?!\w)',h,s)
    # globals
    lines=[];d=0;buf='';glob=[]
    i=0
    # statements on the top level: constants and variables become static
    def top(s):
        r=[];i=0;n=len(s)
        while i<n:
            j=i
            while j<n and s[j] not in ';{':j+=1
            if j>=n:r.append(s[i:]);break
            if s[j]==';':r.append(s[i:j+1]);i=j+1;continue
            # brace: initialiser or function body
            if '=' in s[i:j]:
                e=close(s,j)
                while s[e]!=';':e+=1
                r.append(s[i:e+1]);i=e+1;continue
            e=close(s,j);r.append(s[i:e]);i=e
        return r
    o=[]
    for t in top(s):
        u=t.strip()
        if not u:continue
        if u.endswith('}'):o.append(u)
        elif re.match(r'(const\s+)?\w+\s+\w+.*',u,re.S):o.append('static '+u)
        else:o.append(u)
    s='\n'.join(o);s=re.sub(r'\bvoid main\s*\(\s*\)','void Main()',s)
    s=re.sub(r'\b(highp|mediump|lowp)\s+','',s)
    return dict(code=s,tex=tex,uni=uni,inn=inn,out=out)
