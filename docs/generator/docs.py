"""Inventories for the repository from the finished build.   python3 docs.py <project>"""
import sys,csv,json,pickle,numpy as np
from base import DATA
from pack import ground
import ground as GR,survey
P=sys.argv[1].rstrip('/')+'/';W=pickle.load(open(DATA+'world.pkl','rb'));B,log=survey.fix(GR.lod2_raw())
note={}
for i,x,z,h,n in log['shift']:note[i]=f'высота крыши исправлена по bDOM: {h} -> {n} м'
for i,x,z,h,n in log['scale']:note[i]=f'в LoD2 высота взята с верхушек деревьев ({h} м), принята {n} м, требует проверки'
for i,x,z,b0,b1 in log['roof']:note[i]=f'форма крыши измерена по bDOM 2026: в LoD2 на {b0:.0f} м² она отличалась больше чем на 1 м'
for i,x,z,h,n in log['shape']:note[i]='новый дом: форма крыши измерена по bDOM'
rows=[];other=[]
for o in W:
    T=[v.reshape(-1)['p'] for v in o[5] if v is not None and len(v)]
    if T:q=np.concatenate(T).reshape(-1,3);a,b=q.min(0),q.max(0)
    elif o[4]:
        c=o[4][0];v=c[1:3] if c[0]=='cyl' else (c[1][0],c[1][2]) if c[0]=='box' else c[1][0] if c[0]=='ring' else c[1];a=b=np.array((v[0],ground(*v[:2]),v[1]),float)
    else:continue
    c=(a+b)/2;ok='да' if o[3] else 'требует проверки'
    if o[1] in('building','structure'):
        k=o[0].split()[-1];rows.append([o[0],'здание' if o[1]=='building' else 'сарай/навес',round(float(c[0]),2),round(float(c[2]),2),round(float(ground(c[0],c[2])),2),round(float(b[0]-a[0]),1),round(float(b[2]-a[2]),1),round(float(b[1]-ground(c[0],c[2])),1),o[2],ok,len(o[4]),note.get(k,'')])
    else:other.append([o[0],o[1],round(float(c[0]),2),round(float(c[1]),2),round(float(c[2]),2),round(float(b[0]-a[0]),2),round(float(b[1]-a[1]),2),round(float(b[2]-a[2]),2),o[2],ok,len(o[4])])
def save(f,h,l):
    with open(P+f,'w',newline='',encoding='utf-8-sig') as s:w=csv.writer(s,delimiter=';');w.writerow(h);w.writerows(l)
save('BUILDING_INVENTORY.csv',['объект','вид','X','Z','земля Y','ширина X','ширина Z','высота','источник','внешний вид подтверждён снимком','коллайдеры','примечание'],rows)
save('OBJECT_INVENTORY.csv',['объект','вид','X','Y','Z','ширина X','высота','ширина Z','источник','подтверждён','коллайдеры'],other)
save('REMOVED_BUILDINGS.csv',['LoD2','X','Z','высота в LoD2','причина'],[[i,x,z,h,'в модели поверхности и на ортофото 2026 года на этом месте здания нет'] for i,x,z,h in log['gone']])
s=dict(buildings=sum(r[1]=='здание' for r in rows),sheds=sum(r[1]!='здание' for r in rows),photo=sum(r[9]=='да' for r in rows),other=len(other),removed=len(log['gone']),shifted=len(log['shift']),scaled=len(log['scale']),shaped=len(log['shape']),roofs=len(log['roof']),instances={k:len(l) for k,l in pickle.load(open(DATA+'inst.pkl','rb')).items()})
json.dump(s,open(DATA+'stats.json','w'),ensure_ascii=False,indent=1);print(s)
