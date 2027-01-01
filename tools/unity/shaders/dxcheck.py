"""Compiles every pass with Microsoft's DirectX compiler, without Unity.
DXC: path of the dxc program, CGINC: folder CGIncludes of a Unity editor (Editor/Data/CGIncludes)"""
import re,glob,os,subprocess,sys
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from paths import *
DXC,CG=os.environ.get('DXC','dxc'),os.environ['CGINC'];bad=0;T=WORK+'pass.hlsl'
DEF='#define SHADER_API_D3D11 1\n#define SHADER_TARGET 50\n#define UNITY_COMPILER_DXC 1\n#define DXC_SAMPLER_COMPATIBILITY 1\n#define UNITY_REVERSED_Z 1\n#define UNITY_UV_STARTS_AT_TOP 1\n'
for f in sorted(glob.glob(SHADERS+'*.shader')):
    for k,m in enumerate(re.finditer(r'HLSLPROGRAM(.*?)ENDHLSL',open(f).read(),re.S)):
        open(T,'w').write(DEF+re.sub(r'#pragma .*','',m.group(1)))
        for st,e in(('vs_6_0','Vert'),('ps_6_0','Frag')):
            r=subprocess.run([DXC,'-T',st,'-HV','2018','-E',e,'-Wno-conversion','-Wno-parentheses-equality','-I',SHADERS,'-I',CG,T,'-Fo',WORK+'pass.bin'],capture_output=True,text=True)
            if r.returncode:bad+=1;print('FAIL',os.path.basename(f),k,e);print('\n'.join(x[:230] for x in r.stderr.splitlines() if 'error' in x))
            else:print('ok',os.path.basename(f),k,e)
print('failed',bad);sys.exit(bad>0)
