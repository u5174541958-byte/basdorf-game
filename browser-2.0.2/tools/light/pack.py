# lite.pkl -> lite.bin : u32 header length, JSON, then points (14 bytes), triangles (26 bytes), window states (1 byte), lamps (8 x float32)
import pickle,json,struct,gzip,math,numpy as np,collections,sys
D=pickle.load(open('/home/claude/lt/lite.pkl','rb'));PS=153.6;CS=51.2
import os
if os.path.exists('/home/claude/rl/objs.pkl'):
    for q,r,c,w,n in pickle.load(open('/home/claude/rl/objs.pkl','rb'))['lamp']:D['L'].append([round(float(q[0]),2),round(float(q[1]),2),round(float(q[2]),2),32,round(r,1),int(c[0])*65536+int(c[1])*256+int(c[2]),round(w,2),-1. if n is None else round(math.atan2(n[1],n[0])%(2*math.pi),3)])
cell=collections.defaultdict(list)
for p in D['P']:cell[math.floor(p[0]/CS),math.floor(p[2]/CS)].append(p)
pb=bytearray();H=dict(v=205,p={},t={},s={})
for (i,j),l in sorted(cell.items()):
    H['p'][f'{i},{j}']=[len(pb)//14,len(l)]
    for x,y,z,s,r,g,b,m,f,q in l:pb+=struct.pack('<HHhBBBBBBBB',min(65535,int(round((x-i*CS)*100))),min(65535,int(round((z-j*CS)*100))),int(round(y*100)),r,g,b,min(255,int(round(s*50))),m,f,q,0)
tb=bytearray();part=collections.defaultdict(list)
for t in D['T']:part[math.floor(np.mean(t[7::3])/PS),math.floor(np.mean(t[9::3])/PS)].append(t)
for (i,j),l in sorted(part.items()):
    H['t'][f'{i},{j}']=[len(tb)//26,len(l)];cx,cz=(i+.5)*PS,(j+.5)*PS
    for t in l:
        q=[int(round((v-[cx,0,cz][n%3])*200)) for n,v in enumerate(t[7:16])];tb+=struct.pack('<BBBBbbbx9h',*t[:4],*[int(round(v*120)) for v in t[4:7]],*[max(-32767,min(32767,v)) for v in q])
sb=bytearray()
for (k,f),l in sorted(D['S'].items()):
    H['s'].setdefault(k,[0,0,0,0]);H['s'][k][2*f]=len(sb);H['s'][k][2*f+1]=len(l);sb+=bytes(l)
import base64
H['i']={};H['c']={};pk=lambda x,z:f'{math.floor(x/PS)},{math.floor(z/PS)}'
for q in D.get('inst',[]):H['i'].setdefault(pk(q[1],q[3]),[]).append(q)
for x,z,r,a,b in D.get('solid',[]):H['c'].setdefault(pk(x,z),[]).append([round(v,2) for v in(x,z,r,a,b)])
H['q']=[[round(v,2) for v in q['l']]+[q['k']] for q in D.get('pole',[])];H['w']=base64.b64encode(bytes(int(min(24.,v)*10) if v==v else 240 for q in D.get('pole',[]) for v in q['w'])).decode()
lb=np.array(D['L'],np.float32).tobytes();H['l']=len(D['L']);pad=lambda b:b+b'\0'*(-len(b)%4)
pb,tb,sb=pad(pb),pad(tb),pad(sb);H['o']=[0,len(pb),len(pb)+len(tb),len(pb)+len(tb)+len(sb)]
h=json.dumps(H,separators=(',',':')).encode();h+=b' '*(-(len(h)+4)%4);raw=struct.pack('<I',len(h))+h+bytes(pb)+bytes(tb)+bytes(sb)+lb;z=gzip.compress(raw,9,mtime=0);open('/home/claude/lt/lite.bin','wb').write(z);print('raw',len(raw),'packed',len(z),'points',len(D['P']),'tris',len(D['T']))
