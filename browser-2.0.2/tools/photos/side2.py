# side2.py LAT/LNG n|s : plots on the left and on the right of the camera with the place of their street front along the road
import sys,os,math,numpy as np
P=sys.argv[1:];os.chdir('/home/claude/yd');sys.path.insert(0,'/home/claude/yd');sys.path.insert(0,'/home/claude/sv')
import plan1 as A
from pts import xz
from plotnear import road
import notes2 as Q
for pt,md in zip(P[::2],P[1::2]):
    la,ln=map(float,pt.split('/'));x,z=xz(la,ln);d,nm,h=road(x,z);h=math.radians(h+(180 if md[0]=='s' else 0));f=np.array([math.sin(h),math.cos(h)]);r=np.array([f[1],-f[0]]);print(pt,nm,'camera',round(float(x)),round(float(z)),'heading',round(math.degrees(h))%360)
    for n,q in enumerate(A.R):
        for p in q['pc']:
            if p['lab'][0]!='r' or p['L']<3:continue
            a,b=[np.array(p[k])-np.array([x,z]) for k in('a','b')];s=sorted([a@f,b@f]);o=((a+b)/2)@r
            if s[1]>-4 and s[0]<34 and abs(o)<16:print('   ','right' if o>0 else 'left ',f'{abs(o):4.1f} m',f'along {s[0]:5.1f} .. {s[1]:5.1f}',n,q['adr'],'noted' if 'F' in Q.N.get(n,{}) or n in Q.OPEN else '','houses',[j for j in(q['house'] if isinstance(q['house'],(list,tuple)) else [q['house']])][:3])
