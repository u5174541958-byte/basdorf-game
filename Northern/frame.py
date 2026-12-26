from pathlib import Path
import numpy as np, csv,pyproj
root=Path(__file__).resolve().parents[1]
def proj(src,dst):return pyproj.Transformer.from_crs(src,dst,always_xy=True).transform
utm=proj(4326,25833);wgs=proj(25833,4326)
pts=[]
for row in list(csv.reader(open(root/'PHOTO_LIST.csv',encoding='utf-8-sig'),delimiter=';'))[1:]:
 if 'query=' in row[4]:
  lat,lon=map(float,row[4].split('query=')[1].split(','))
  pts.append((float(row[5]),float(row[6]),1,*utm(lon,lat)))
p=np.array(pts); M=np.linalg.lstsq(p[:,:3],p[:,3:],rcond=None)[0];res=np.linalg.norm(p[:,:3]@M-p[:,3:],axis=1)
def trans(x,z):return (M[0,0]*x+M[1,0]*z+M[2,0], M[0,1]*x+M[1,1]*z+M[2,1])
def geo(x,z):return wgs(*trans(x,z))
def local(e,n):return (np.array([e,n]).T-M[2])@np.linalg.inv(M[:2])
if __name__=='__main__':
 print(len(p),M,np.percentile(res,[50,95,100]))
 for x,z in [(0,0),(0,1000),(-500,500),(500,500),(-500,1500),(500,1500)]:print(x,z,trans(x,z),geo(x,z))
