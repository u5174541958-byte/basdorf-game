"""Takes blocks out of the packs that a later pack replaces (the game opens them in the order of their names) or that nothing asks for. What surface.bpk replaces stays: surfaces.py starts from it.   thin.py [folder]"""
import sys,os,struct,collections
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))));sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from paths import PACKS
F=(sys.argv[1] if len(sys.argv)>1 else PACKS).rstrip('/')+'/';UNUSED=('tL.','tLN.','tI.','tJ.')
def read(f):
    b=open(f,'rb').read();assert b[:4]==b'BPK1',(f,b[:8]);return b
def entries(b):
    n=struct.unpack('<I',b[8:12])[0];o=12;E=[]
    for _ in range(n):
        name=b[o:o+24].rstrip(b'\0').decode();a,p,at,c,*m=struct.unpack('<IIqI4i',b[o+24:o+60]);E.append((name,a,p,at,c,tuple(m)));o+=60
    return E
def write(f,E,b):
    D=[];n=0;L=[]
    for name,a,p,at,c,m in E:L.append((name,a,p,n,c,m));D.append(b[at:at+p]);n+=p;e=-n%8;D.append(b'\0'*e);n+=e
    head=12+60*len(L)
    with open(f,'wb') as o:
        o.write(b'BPK1'+struct.pack('<II',1,len(L)))
        for name,a,p,at,c,m in L:o.write(name.encode().ljust(24,b'\0')+struct.pack('<IIqI4i',a,p,at+head,c,*m))
        for d in D:o.write(d)
if __name__=='__main__':
    N=sorted(f for f in os.listdir(F) if f.endswith('.bpk') and f!='surface.bpk');B={f:read(F+f) for f in N};E={f:entries(B[f]) for f in N};last={e[0]:f for f in N for e in E[f]};gone=collections.Counter();saved=0
    for f in N:
        keep=[e for e in E[f] if last[e[0]]==f and not e[0].startswith(UNUSED)]
        if len(keep)==len(E[f]):continue
        for e in E[f]:
            if e not in keep:gone[e[0].split('.')[0]]+=1;saved+=e[2]
        if keep:write(F+f,keep,B[f])
        else:os.remove(F+f);print('empty, removed:',f)
    print('blocks out',dict(gone),'MB less %.1f'%(saved/1e6))
