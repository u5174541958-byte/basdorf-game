"""eye and target -> x,z,yaw,pitch,height,fov for shoot.py"""
import sys,math
sys.path.insert(0,"/home/claude/v11/audit")
from world import load
J,A=load()
def gy(x,z):
    E=614.4;u=min(max((x+E)/1.2,0),1023.9);v=min(max((E-z)/1.2,0),1023.9);i,j=int(u),int(v);return A['hg'][j*1025+i]/1000-30
def views(t):
    V=[]
    for v in t.split(';'):
        q=[float(t) for t in v.split(',')];ex,ez,tx,ty,tz=q[:5];h=q[5] if len(q)>5 else 1.7;d=math.hypot(tx-ex,tz-ez);fov=q[6] if len(q)>6 else min(70,max(14,2*math.degrees(math.atan(7/d))));V.append((ex,ez,math.degrees(math.atan2(tx-ex,tz-ez)),math.degrees(math.atan2(gy(ex,ez)+h-ty,d)),h,fov))
    return V
