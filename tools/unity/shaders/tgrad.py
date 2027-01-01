"""One function of the ground shader takes its derivatives as arguments, because it is called inside branches."""
def lay_hook(s):
    if 'vec3 lay(' not in s:return s
    a='vec3 lay(int i,vec2 p,float sz,float k,float w,bool two,float far){';assert a in s
    s=s.replace(a,'vec3 layG(int i,vec2 p,vec2 px,vec2 py,float sz,float k,float w,bool two,float far){',1)
    b='vec2 uv=p/sz,dx=dFdx(uv),dy=dFdy(uv);';assert b in s;s=s.replace(b,'vec2 uv=p/sz,dx=px/sz,dy=py/sz;',1)
    c='nz(p*1.1).b);c=mix';assert c in s;return s.replace(c,'textureGrad(tQ,p*1.1/256.,px*1.1/256.,py*1.1/256.).b);c=mix',1)
