"""Checks Assets/Data without Unity: file format, index ranges, colliders, pictures of every zone.   python3 Tests/check_world.py"""
import gzip,json,struct,sys,os,array,math
P=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/Assets/Data/';T={'i2':'h','i1':'b','u1':'B','u2':'H','u4':'I','f4':'f'}
def zone(Z):
    if os.path.exists(Z+'world.bytes'):r=open(Z+'world.bytes','rb').read()
    else:                                    # northern zone: stored in four parts, checked against its SHA-256 like CityBuilder does
        import hashlib;R=os.path.dirname(os.path.dirname(P.rstrip('/')))+'/Northern/Binary/';r=b''.join(open(R+f'north{i}.bin','rb').read() for i in range(4))
        assert hashlib.sha256(r).hexdigest()==open(R+'sha256.txt').read().strip(),'northern zone checksum'
    r=gzip.decompress(r) if r[:2]==b'\x1f\x8b' else r
    assert r[:4]==b'BDW1','format';n=struct.unpack('<I',r[4:8])[0];J=json.loads(r[8:8+n]);b=(8+n+3)&~3
    def A(k):o,c,t=J['a'][k];a=array.array(T[t]);a.frombytes(r[b+o:b+o+c*a.itemsize]);return a
    sp,si,gp,gi,mp,mi,cs,cc,cb,ct,inst=[A(k) for k in('sp','si','gp','gi','mp','mi','cs','cc','cb','ct','id')];nv=len(sp)//3;ends=[c[0] for c in J['cells'][1:]]+[nv]
    assert len(J['cells'])==576,'cells'
    for c,e in zip(J['cells'],ends):
        for s,k in c[4]:
            assert k%3==0
            if k:assert c[0]+max(si[s:s+k])<nv,'town index'
        s,k=c[5];assert k%3==0 and (not k or max(gi[s:s+k])<len(gp)//3),'ground index'
    assert max(mi)<len(mp)//3,'model index'
    for a,w in((cs,7),(cc,5),(cb,7),(ct,9),(inst,11)):assert len(a)%w==0 and all(map(math.isfinite,a)),'numbers'
    assert all(max(cs[i+5],cs[i+6])>cs[i+4] for i in range(0,len(cs),7)),'wall height';assert all(cc[i+4]>cc[i+3] and 0<cc[i+2]<1.5 for i in range(0,len(cc),5)),'posts';assert all(min(cb[i+4:i+7])>0 for i in range(0,len(cb),7)),'boxes'
    for o in J['objs']:assert o[7]+o[8]<=len(cs)//7 and o[9]+o[10]<=len(cc)//5 and o[11]+o[12]<=len(cb)//7 and o[15]+o[16]<=len(ct)//9 and -1<=o[4]<576,o[0]
    assert os.path.getsize(Z+'surface.bytes')==2048*2048 and not[x for x in('ground_colour.jpg','roof_colour.jpg','map.jpg','classes_1.png','classes_2.png') if not os.path.exists(Z+x)],'pictures of the zone'
    print('PASS zone',os.path.basename(Z[:-1]),len(J['objs']),'objects,',sum(m['n'] for m in J['models']),'instances,',(len(si)+len(gi))//3,'triangles,',len(cs)//7,'wall colliders,',len(ct)//9,'roof colliders,',len(cc)//5,'posts,',len(cb)//7,'boxes')
zones=sorted(os.listdir(P+'Zones'));assert '0_0' in zones,'start zone'
for z in zones:zone(P+'Zones/'+z+'/')
f=set(os.listdir(P+'Textures'));need=[f'tile_{i:02d}.jpg' for i in range(20)]+[f'relief_{i:02d}.jpg' for i in range(20)]+['noise.png','sky.png','leaves.png','leaf_normals.png','trees.png','tree_normals.png'];assert not[x for x in need if x not in f],'pictures';assert len([x for x in f if x.startswith('atlas_') and x.endswith('.png')])==7
print('PASS shared pictures',len(f))
