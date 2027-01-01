"""Shader texts of the browser edition as files: work/glsl/NN_v.glsl and NN_f.glsl, in the order in which the browser compiles them"""
import sys,os,glob
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from paths import *
sys.path.insert(0,ROOT+'/tools/unity/pack')
from raw import load
for f in glob.glob(WORK+'glsl/*.glsl'):os.remove(f)
L,_=load(WORK+'raw/shaders.bin')
for i,(t,s) in enumerate(L):open(f'{WORK}glsl/{i:02d}_{t}.glsl','w',encoding='utf-8').write(s)
print(len(L),'shaders')
