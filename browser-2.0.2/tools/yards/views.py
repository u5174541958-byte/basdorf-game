# street and garden views of plots: views.py OUT.json kind filter...
import pickle,json,sys,math,random,numpy as np
import plan2 as B
Z=pickle.load(open('plan2b.pkl','rb'));NM=list(B.OBJ)
def street(z,d=8.5,h=1.7):
    g=[q for q in z['g']];r=B.R[z['n']];q=B.Q1[z['n']];w=q.get('walk') or q.get('drv')
    if not w:return None
    p=w['p'];c=w['c'];hc=z['c'];t=p['t'];s=1 if (hc[0]-c[0])*t[0]+(hc[1]-c[1])*t[1]>0 else -1
    e=(c[0]+p['o'][0]*d-t[0]*s*3.5,c[1]+p['o'][1]*d-t[1]*s*3.5);return [f"s{z['n']}",round(e[0],2),round(e[1],2),h,round((c[0]*2+hc[0])/3,2),round((c[1]*2+hc[1])/3,2),1.0,66]
def garden(z,h=2.6):
    r=B.R[z['n']];hc=np.array(z['c']);i=np.array(r['in']);b=None
    for x,y in r['ring']:
        v=np.array((x,y))-hc;s=v@i
        if b is None or s>b[0]:b=(s,(x,y))
    e=np.array(b[1]);v=hc-e;l=np.hypot(*v);e=e+v/l*1.4;return [f"g{z['n']}",round(float(e[0]),2),round(float(e[1]),2),h,round(float(hc[0]),2),round(float(hc[1]),2),.6,72]
if __name__=='__main__':
    kind,sel=sys.argv[2],sys.argv[3:];V=[]
    for s in sel:
        for z in Z:
            if s.isdigit() and z['n']==int(s) or not s.isdigit() and z['adr'].startswith(s):
                for k in kind:
                    v=street(z) if k=='s' else garden(z)
                    if v:V.append(v)
                if not s.isdigit():break
    json.dump(V,open(sys.argv[1],'w'));print(len(V),[v[0] for v in V])
