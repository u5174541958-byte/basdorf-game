# the ground height exactly as the running game computes it (steps included)
import sys;sys.path.insert(0,'/home/claude/yd');import os;_d=os.getcwd();os.chdir('/home/claude/yd')
from game import Part,M,PS
os.chdir(_d)
import numpy as np,math
_q={}
def P_(k):
    if k not in _q:
        h,f,q=Part(k).ground();_q[k]=(h,f.astype(float),q.astype(float))
    return _q[k]
def jg(x,z,full=False):
    i0,j0=math.floor(x/PS),math.floor(z/PS);k=f'{i0},{j0}'
    if k not in M['chunks']:return float('nan')
    A=P_(k);u=(x-i0*PS)/1.2;v=((j0+1)*PS-z)/1.2;I=min(127,int(u));J=min(127,int(v));f=u-I;g=v-J;e=(math.floor((x+614.4)/1.2)+math.floor((614.4-z)/1.2))&1
    def h(t):
        a,b,c,d=t[J,I],t[J,I+1],t[J+1,I],t[J+1,I+1]
        if e==0:return a+(b-a)*f+(d-b)*g if f>g else a+(d-c)*f+(c-a)*g
        return a+(b-a)*f+(c-a)*g if f+g<1 else d+(c-d)*(1-f)+(b-d)*(1-g)
    y=h(A[0]);F=h(A[1]);r=y-h(A[2])/1000 if F<0 else y
    return (r,y,F,h(A[2])) if full else r
