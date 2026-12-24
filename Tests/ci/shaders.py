"""Compiles every pass of Assets/Shaders with fxc, the Direct3D compiler that Unity uses on Windows, in its important variants.
python shaders.py <project> <Unity CGIncludes>"""
import sys,re,glob,os,subprocess,tempfile
P,CG=os.path.abspath(sys.argv[1]),os.path.abspath(sys.argv[2]);fx=sorted(glob.glob(r'C:\Program Files (x86)\Windows Kits\10\bin\10.*\x64\fxc.exe'))[-1];print(fx);bad=n=0
base=['SHADER_API_D3D11=1','SHADER_TARGET=50','UNITY_VERSION=60000062','SHADER_AVAILABLE_COMPUTE=1','UNITY_PASS_FORWARDBASE=1','UNITY_ENABLE_REFLECTION_BUFFERS=1','UNITY_PBS_USE_BRDF1=1','UNITY_SPECCUBE_BOX_PROJECTION=1','UNITY_SPECCUBE_BLENDING=1','UNITY_ENABLE_DETAIL_NORMALMAP=1','SHADER_API_DESKTOP=1','UNITY_LIGHT_PROBE_PROXY_VOLUME=1','UNITY_ENABLE_NATIVE_SHADOW_LOOKUPS=1','INSTANCING_BATCH=1']
base=[b for b in base if not b.startswith('INSTANCING_BATCH')]
for f in sorted(glob.glob(P+'/Assets/Shaders/*.shader')):
    s=open(f,encoding='utf-8').read()
    for k,m in enumerate(re.finditer(r'CGPROGRAM(.*?)ENDCG',s,re.S)):
        body=m.group(1);sets=[['DIRECTIONAL=1','SHADOWS_SCREEN=1'],['DIRECTIONAL=1']] if 'multi_compile_fwdbase' in body else [['SHADOWS_DEPTH=1']] if 'multi_compile_shadowcaster' in body else [['DIRECTIONAL=1']]
        if 'multi_compile_instancing' in body:sets+=[q+['INSTANCING_ON=1'] for q in sets]
        if 'LOD_FADE_CROSSFADE' in body:sets+=[q+['LOD_FADE_CROSSFADE=1'] for q in sets]
        code=re.sub(r'#pragma .*','',body)
        code=code.replace('#include "Basdorf','#include "'+P.replace('\\','/')+'/Assets/Shaders/Basdorf')
        code='#include "HLSLSupport.cginc"\n#include "UnityShaderVariables.cginc"\n#include "UnityShaderUtilities.cginc"\n'+code
        t=os.path.join(tempfile.gettempdir(),'p.hlsl');open(t,'w',encoding='utf-8').write(code)
        for q in sets:
            for stage,entry in(('vs_5_0','Vertex'),('ps_5_0','Fragment')):
                d=[x for v in base+q+(['SHADER_STAGE_VERTEX=1'] if stage[0]=='v' else ['SHADER_STAGE_FRAGMENT=1']) for x in('/D',v)]
                r=subprocess.run([fx,'/nologo','/T',stage,'/E',entry,'/Gec','/O1','/I',CG,'/I',P+'/Assets/Shaders',*d,'/Fo',t+'.o',t],capture_output=True,text=True);n+=1
                out=[l for l in (r.stdout+r.stderr).splitlines() if 'error' in l]
                if r.returncode:bad+=1;print('FAIL',os.path.basename(f),'pass',k,stage,' '.join(q));print('\n'.join(out[:6]) or (r.stdout+r.stderr)[:800])
        print('checked',os.path.basename(f),'pass',k,'variants',len(sets))
print('RESULT:',n,'programs,',bad,'failed');sys.exit(bool(bad))
