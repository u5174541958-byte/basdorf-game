"""Rebuild visual road profiles and local detail anchors from the same world mask as navigation.
No collision, road topology, or tile vertex edits. Coordinates in metres, +z north.
"""
from scenery_grid import A,D,J,np,gzip
from scipy.spatial import cKDTree
from scipy.ndimage import map_coordinates

def world(i,j,step=.6):
    return np.stack([(j+.5)*step-614.4,1843.2-(i+.5)*step],-1)

def inside(p,margin):
    return ((p.max(-1)>500+margin)&(p.max(-1)<1500-margin)&(p.min(-1)>-500+margin))

def sample(q,p):
    return map_coordinates(q,[(1843.2-p[...,1])/.6-.5,(p[...,0]+614.4)/.6-.5],order=1)

def build():
    # Mirror the streamed 1.9.8 surface overrides before estimating any axes.
    for key,runs in J['roadPass'].items():
        x,z=map(int,key.split(','))
        baseX=(x+4)*256
        baseY=(11-z)*256
        for channel,start,values in runs:
            idx=np.arange(start,start+len(values))
            A[channel,baseY+idx//256,baseX+idx%256]=values
    road=A[0]>128
    p=world(*np.where(road))
    cloud=cKDTree(p)
    # Centre offsets are vectors, so changes in direction never wrap at +/- pi.
    grid=world(*np.indices((1024,1024)),2.4)
    i,j=np.where(inside(grid,0)&(A[0].reshape(1024,4,1024,4).max((1,3))>24))
    xy=grid[i,j]
    field=np.zeros((1280,1024,4),np.uint8)
    info=[]
    for point in xy:
        local=p[cloud.query_ball_point(point,10.5)]-point
        if len(local)<65:continue
        cov=local.T@local/len(local)-np.outer(local.mean(0),local.mean(0))
        values,basis=np.linalg.eigh(cov)
        tangent=basis[:,1]; normal=basis[:,0]
        a=local[(abs(local@tangent)<5.4)]
        edge=a@normal
        if not len(edge):continue
        lo,hi=np.percentile(edge,[1,99])
        mid=(lo+hi)*.5
        width=.5*(hi-lo)+.06
        # Reject parking aprons and junctions with ambiguous cross sections.
        fit=np.clip((.47-values[0]/max(.1,values[1]))*4.5,0,1)
        fit*=np.clip((5.15-width)*1.8,0,1)*np.clip((width-1.6)*2,0,1)
        info.append((point,tangent,normal,mid,width,fit))
    xy,t,n,m,w,f=[np.asarray(z) for z in zip(*info)]
    ix=((xy[:,0]+614.4)/2.4).astype(int);iy=((1843.2-xy[:,1])/2.4).astype(int)
    field[iy,ix,:2]=np.clip(np.rint(128.-n*m[:,None]*20.),0,255)
    field[iy,ix,2]=np.clip(np.rint(w*43),0,255)
    field[iy,ix,3]=np.rint(f*255)
    # A sparse 4.8 m grid places aligned details without surface polygons.
    # Each intersecting cell stores the same world-space origin, direction and type.
    bits=field[1024:].reshape(512,512,4)
    rng=np.random.default_rng(198)
    counts=np.zeros(4,int)
    def stamp(o,tangent,kind):
        if not inside(o,3):return
        r=[0,.58,2.1,.48][kind]
        x,y=np.rint((o+[614.4,-1843.2])*25).astype(int)*[1,-1]
        a=round((np.arctan2(tangent[1],tangent[0])%np.pi)*255/np.pi)
        coords=[]
        for row in range(int((y-r*25)//120),1+int((y+r*25)//120)):
            for col in range(int((x-r*25)//120),1+int((x+r*25)//120)):
                if bits[row,col,3] or not inside(world(row,col,4.8),0):return
                coords.append((row,col))
        for row,col in coords:bits[row,col]=[x-120*col+68,y-120*row+68,a,kind]
        counts[kind]+=1
    # Inlets follow existing raised curbs, excluding flush transitions.
    for runs in J['curbRuns'].values():
        for row in runs:
            if min(row[12:])<.08 or rng.random()>.055:continue
            u=np.array(row[:12]).reshape(4,3)[:,[0,2]]
            v=u[2]-u[1];v/=np.linalg.norm(v)
            normal=np.array([-v[1],v[0]])
            for side in (-1,1):
                o=u.mean(0)+normal*.39*side
                if sample(A[0],o[None])[0]>133 and sample(A[1],(o-normal*.94*side)[None])[0]>128:
                    stamp(o,v,3);break
    valid=np.where((abs(m)<1.17)&(f>.84)&(w>2.25))[0]
    for k in rng.permutation(valid):
        if rng.random()>.106:continue
        kind=1 if rng.random()<.54 else 2
        o=xy[k]+n[k]*(m[k]+rng.uniform(-1.3,1.3))
        if sample(A[0],o[None])[0]<146:continue
        stamp(o,t[k],kind)
    assert not field[:1024][~inside(grid,0)].any()
    assert min(counts[1:])>0
    data=gzip.compress(field.tobytes(),compresslevel=9,mtime=0)
    (D/'road-surface.bin').write_bytes(data)
    print('profiles',len(info),'covers, repairs, inlets',counts[1:],'bytes',len(data))
if __name__=='__main__':build()
