"""Explicit derivatives. Inside main() every texture(), nz(), dFdx(), dFdy(), fwidth(), bump() and lay() gets its derivatives by
evaluating the coordinate again one pixel further right and up (vW, vU and tex are linear on a triangle). So no gradient
instruction is left in a branch and the Direct3D compiler keeps real branches instead of calculating all materials."""
import re
from glsl2hlsl import strip_comments,close,args
ID=re.compile(r'(?<![\w.])[A-Za-z_]\w*')
TY='float|int|bool|vec2|vec3|vec4|ivec2|ivec3|ivec4|bvec2|bvec3|mat2|mat3'
OPS=('texture','nz','dFdx','dFdy','fwidth','bump','lay')
OPR=re.compile(r'(?<![\w.])(texture|nz|dFdx|dFdy|fwidth|bump|lay)\s*\(')
IMPURE=re.compile(r'(?<![\w.])(texture\w*|nz|texelFetch|dFdx|dFdy|fwidth|bump|lay|shadow|light|reflectedStreet|worldDetail|streetLight|beam|tone|discard|return|uSig)\b')
VARY={'vW':'vec3','vU':'vec2','tex':'vec2','P':'vec3','vR':'vec3','d':None}
class Node:pass
def parse(s,i=0,end=None):
    """statements of a block: list of (kind, text, parts)"""
    end=len(s) if end is None else end;out=[]
    def ws(i):
        while i<end and s[i].isspace():i+=1
        return i
    def stmt(i):
        i=ws(i);n=Node();n.a=i
        if s[i]=='{':
            e=close(s,i);n.k='block';n.body=parse(s,i+1,e-1);n.e=e;return n
        m=re.match(r'(if|for|while)\s*\(',s[i:])
        if m:
            p=i+m.end()-1;e=close(s,p);n.k=m.group(1);n.cond=s[p+1:e-1];n.then=stmt(e);n.e=n.then.e;n.els=None
            if n.k=='if':
                j=ws(n.e)
                if s[j:j+4]=='else' and not s[j+4:j+5].isidentifier():n.els=stmt(j+4);n.e=n.els.e
            return n
        j=i;d=0
        while s[j]!=';' or d:
            if s[j] in '([{':d+=1
            elif s[j] in ')]}':d-=1
            j+=1
        n.k='s';n.text=s[i:j];n.e=j+1;return n
    while True:
        i=ws(i)
        if i>=end:return out
        n=stmt(i);out.append(n);i=n.e
def text(n):
    if n.k=='s':return n.text+';'
    if n.k=='block':return '{'+''.join(text(c) for c in n.body)+'}'
    r=f'{n.k}({n.cond})'+text(n.then)
    return r+(' else '+text(n.els) if n.els else '')
DECL=re.compile(r'^(const\s+)?('+TY+r')\s+([A-Za-z_]\w*)\s*(=|,|$)')
class Trans:
    def __init__(s,types,vary,fresh='_g'):s.types=dict(types);s.vary=vary;s.n=0;s.fresh=fresh;s.warn=[]
    def type_of(s,e,env):
        e=e.strip()
        while e.startswith('(') and close(e,0)==len(e):e=e[1:-1].strip()
        m=re.fullmatch(r'([A-Za-z_]\w*)((?:\.\w+)?)',e)
        if m:
            t=env['t'].get(m.group(1)) or s.types.get(m.group(1))
            if m.group(2):return {1:'float',2:'vec2',3:'vec3',4:'vec4'}[len(m.group(2))-1]
            return t
        m=re.match(r'(vec[234]|float)\s*\(',e)
        if m and close(e,m.end()-1)==len(e):return m.group(1)
        # a product or sum: the widest operand
        w=0
        for q in ID.finditer(re.sub(r'(dot|length|distance)\s*\([^()]*\)','1.',e)):
            r=e[q.end():q.end()+5];sw=re.match(r'\.(\w+)',e[q.end():]);t=env['t'].get(q.group()) or s.types.get(q.group())
            k=len(sw.group(1)) if sw else {'float':1,'int':1,'vec2':2,'vec3':3,'vec4':4}.get(t,0);w=max(w,k)
        return {1:'float',2:'vec2',3:'vec3',4:'vec4'}.get(w)
    def deps(s,e,env):
        r=[]
        for m in ID.finditer(e):
            v=m.group()
            if v in env['d']:r+=[x for x in env['d'][v]]
            elif v in s.vary and v not in env['t']:r.append(None)
        return r
    def slice_(s,e,env):
        """statements that have to run again; None when nothing depends on the position"""
        d=s.deps(e,env)
        if not d:return None
        seen=[];[seen.append(x) for x in d if x is not None and x not in seen];seen.sort(key=lambda x:x[0]);return ''.join(x[1] for x in seen)
    def shifted(s,e,t,env,pre):
        k=s.n;s.n+=1;sl=s.slice_(e,env);a,b=f'{s.fresh}{k}x',f'{s.fresh}{k}y'
        if sl is None:return None
        V=s.vary;sv=''.join(f'{t_} _s{v}={v};' for v,t_ in V.items());bk=''.join(f'{v}=_s{v};' for v in V)
        X=''.join(f'{v}=_s{v}+_dx{v};' for v in V);Y=''.join(f'{v}=_s{v}+_dy{v};' for v in V)
        pre.append(f'{t} {a},{b};{{{sv}{X}{{{sl}{a}={e};}}{Y}{{{sl}{b}={e};}}{bk}}}');return f'({a}-({e}))',f'({b}-({e}))'
    def expr(s,e,env,pre):
        """replaces the gradient operations of an expression; what has to run before goes to pre"""
        while True:
            # innermost operation that is left
            M=[m for m in OPR.finditer(e)]
            if not M:return e.replace('@','')
            m=M[-1];j=close(e,m.end()-1);f=m.group(1);A=args(e[m.end():j-1]);r=None
            A=[x for x in A]
            if f=='texture':
                arr=s.types.get(A[0],'')=='sampler2DArray';u=A[1];q=re.match(r'vec3\s*\(',u) if arr else None
                if arr and q and close(u,q.end()-1)==len(u) and len(args(u[q.end():-1]))==2:c=args(u[q.end():-1])[0];
                elif arr:c=f'({u}).xy'
                else:c=u
                g=s.shifted(c,'vec2',env,pre) or ('vec2(0.)','vec2(0.)');r=f'@textureGrad({A[0]},{u},{g[0]},{g[1]})'
            elif f=='nz':
                g=s.shifted(A[0],'vec2',env,pre) or ('vec2(0.)','vec2(0.)');r=f'@textureGrad(tQ,({A[0]})/256.,{g[0]}/256.,{g[1]}/256.)'
            elif f in('dFdx','dFdy','fwidth'):
                t=s.type_of(A[0],env)
                if t is None:s.warn.append('type? '+A[0]);t='vec2'
                g=s.shifted(A[0],t,env,pre)
                if g is None:
                    s.warn.append(f'{f}({A[0]}) kept');r=f'@{f[:1]}@{f[1:]}({A[0]})'
                    e=e[:m.start()]+f'KEEP{f}({A[0]})'+e[j:];continue
                r=g[0] if f=='dFdx' else g[1] if f=='dFdy' else f'(abs({g[0]})+abs({g[1]}))'
            elif f=='bump':
                g=s.shifted(A[2],'vec2',env,pre);assert g,A;r=f'bumpG({A[0]},_dxvW,_dyvW,{g[0]},{g[1]},{A[3]},{A[4]})'
            elif f=='lay':
                g=s.shifted(A[1],'vec2',env,pre);assert g,A;r=f'layG({A[0]},{A[1]},{g[0]},{g[1]},{",".join(A[2:])})'
            e=e[:m.start()]+r+e[j:]
            e=e.replace('@textureGrad','textureGrad')
    def split(s,t):
        """a declaration with several names becomes several declarations"""
        m=DECL.match(t)
        if not m:return [t]
        b=t[m.end(2):];return [f'{m.group(1) or ""}{m.group(2)} {x}' for x in args(b)]
    def run(s,body,env,order):
        out=[]
        for n in body:
            if n.k=='s':
                for t in s.split(n.text):
                    order[0]+=1;k=order[0];pre=[];m=DECL.match(t)
                    if m:
                        v=m.group(3);ty=m.group(2);rhs=t[m.end():] if m.group(4)=='=' else None
                        pure=rhs is not None and not IMPURE.search(rhs);d=s.deps(rhs,env) if rhs else []
                        nt=s.expr(t,env,pre);out+=pre;out.append(nt+';');env['t'][v]=ty
                        env['d'].pop(v,None)
                        if pure and d:
                            sl=[];[sl.append(x) for x in d if x is not None and x not in sl];env['d'][v]=sl+[(k,t+';')]
                        elif rhs is None:env['d'][v]=[(k,t+';')] if False else env['d'].get(v) or [];env['d'].pop(v);env['open'][v]=(k,t+';')
                        continue
                    a=re.match(r'^([A-Za-z_]\w*)((?:\.\w+|\[[^\]]*\])*)\s*([-+*/]?=)(?!=)',t)
                    nt=s.expr(t,env,pre);out+=pre;out.append(nt+';')
                    if a and a.group(1) in env['t']:
                        v=a.group(1);rhs=t[a.end():];pure=not IMPURE.search(rhs);d=s.deps(rhs,env)
                        if pure and (d or v in env['d']):
                            sl=list(env['d'].get(v,[]));[sl.append(x) for x in d if x is not None and x not in sl]
                            if v in env['open'] and env['open'][v] not in sl:sl.insert(0,env['open'][v])
                            if v not in env['d'] and v not in env['open']:
                                # the variable was constant until now: give the copy its present value
                                c=f'{s.fresh}c{k}{v}';sl.insert(0,(k-.5,f'{env["t"][v]} {v}={c};'));out.insert(len(out)-1,f'{env["t"][v]} {c}={v};')
                            env['d'][v]=sl+[(k,t+';')]
                        elif not pure:
                            env['d'].pop(v,None)
            elif n.k=='block':out.append('{'+''.join(s.run(n.body,env_in(env),order))+'}')
            else:
                order[0]+=1;k=order[0];pre=[];c=n.cond
                if n.k=='for':
                    assert not OPR.search(c),c;inner=env_in(env);h=c.split(';')[0];m=DECL.match(h.strip())
                    if m:inner['t'][m.group(3)]=m.group(2)
                    out.append(f'for({c}){{'+''.join(s.run(blk(n.then),inner,order))+'}');continue
                c=s.expr(c,env,pre);out+=pre
                e1=env_in(env);a=''.join(s.run(blk(n.then),e1,order));r=f'if({c}){{{a}}}';e2=None
                if n.els:
                    e2=env_in(env);b=''.join(s.run(blk(n.els),e2,order));r+=f' else {{{b}}}'
                out.append(r)
                # variables from outside that changed in the branches
                for v in sorted(assigned(n)&set(env['t'])):
                    f=filt(n,v,env)
                    if f is None:env['d'].pop(v,None);continue
                    d=s.deps(f,env)
                    if not d and v not in env['d']:continue
                    sl=list(env['d'].get(v,[]));[sl.append(x) for x in d if x is not None and x not in sl]
                    if v not in env['d']:
                        if v in env['open']:sl.insert(0,env['open'][v])
                        else:
                            c_=f'{s.fresh}c{k}{v}';sl.insert(0,(k-.5,f'{env["t"][v]} {v}={c_};'));out.insert(len(out)-1,f'{env["t"][v]} {c_}={v};')
                    env['d'][v]=sorted(set(sl))+[(k,f)]
        return out
def blk(n):return n.body if n.k=='block' else [n]
def env_in(e):return {'t':dict(e['t']),'d':{k:list(v) for k,v in e['d'].items()},'open':dict(e['open'])}
def assigned(n):
    r=set()
    def w(n,loc):
        if n.k=='s':
            m=DECL.match(n.text)
            if m:loc.update(re.match(r'\s*([A-Za-z_]\w*)',x).group(1) for x in args(n.text[m.end(2):]));return
            a=re.match(r'^([A-Za-z_]\w*)((?:\.\w+|\[[^\]]*\])*)\s*([-+*/]?=)(?!=)',n.text)
            if a and a.group(1) not in loc:r.add(a.group(1))
            a=re.match(r'^([A-Za-z_]\w*)(\+\+|--)$',n.text)
            if a and a.group(1) not in loc:r.add(a.group(1))
        elif n.k=='block':
            l=set(loc);[w(c,l) for c in n.body]
        else:
            w(n.then,set(loc))
            if n.els:w(n.els,set(loc))
    w(n,set());return r
def filt(n,v,env):
    """the branch reduced to what changes v; None when something in it cannot run again"""
    if n.k=='s':return n.text+';'
    def need(body):
        # backwards: statements that v needs
        want={v};keep=[]
        for c in reversed(body):
            A=assigned(c);m=DECL.match(c.text) if c.k=='s' else None;D=set(re.match(r'\s*([A-Za-z_]\w*)',x).group(1) for x in args(c.text[m.end(2):])) if m else set()
            if c.k=='s' and c.text.strip() in('return','discard') or c.k=='s' and c.text.startswith(('return','o=')):continue
            if (A|D)&want:
                t=filt(c,v,env) if c.k!='s' else c.text+';'
                if t is None or IMPURE.search(t):return None
                keep.append(t);want|=set(m.group() for m in ID.finditer(t))
        return ''.join(reversed(keep))
    a=need(blk(n.then));b=need(blk(n.els)) if n.els else ''
    if a is None or b is None or IMPURE.search(n.cond):return None
    if n.k!='if':return None
    return f'if({n.cond}){{{a}}}'+(f' else {{{b}}}' if b else '')
def transform(src,vary,types):
    """src: whole fragment shader (GLSL); returns it with an explicit main()"""
    s=strip_comments(src);i=s.index('void main');b=s.index('{',i);e=close(s,b)
    T=Trans(types,vary);env={'t':{},'d':{},'open':{}};body=parse(s,b+1,e-1)
    top=''.join(f'{t} _dx{v}=dFdx({v}),_dy{v}=dFdy({v});' for v,t in vary.items())
    L=T.run(body,env,[0]);r=s[:i]+'void main(){\n'+top+'\n'+'\n'.join(L)+'\n}';r=r.replace('KEEP','')
    extra='vec3 bumpG(vec3 N,vec3 a,vec3 b,vec2 s,vec2 t,vec2 m,float k){vec3 A=cross(b,N),B=cross(N,a);vec3 T=A*s.x+B*t.x,U=A*s.y+B*t.y;float i=max(dot(T,T),dot(U,U));if(i<1e-12)return N;i=inversesqrt(i);return normalize(N-(T*m.x+U*m.y)*i*k);}\n'
    r=r[:r.index('void main')]+extra+r[r.index('void main'):];return r,T.warn
def types_of(src):
    t={}
    for m in re.finditer(r'uniform\s+(?:highp\s+|mediump\s+|lowp\s+)?(\w+)\s+([^;]+);',strip_comments(src)):
        for n in m.group(2).split(','):t[n.strip()]=m.group(1)
    for m in re.finditer(r'(?m)(?<![\w(,])(?:flat\s+)?in\s+(\w+)\s+([\w,\s]+);',strip_comments(src)):
        for n in m.group(2).split(','):t[n.strip()]=m.group(1)
    return t
