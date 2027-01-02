"""compiles every pass and every kernel with dxc (quick look for mistakes before they go to the PC)"""
import re,glob,os,subprocess,sys
S=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../../Assets/Basdorf/Resources/Shaders/');CG=os.environ['UNITY_DATA']+'/CGIncludes';DXC=os.environ.get('DXC','dxc');T='/tmp/pass.hlsl';bad=0;good=[];only=sys.argv[1:]
DEF='#define SHADER_API_D3D11 1\n#define SHADER_TARGET 50\n#define UNITY_COMPILER_DXC 1\n#define DXC_SAMPLER_COMPATIBILITY 1\n#define UNITY_REVERSED_Z 1\n#define UNITY_UV_STARTS_AT_TOP 1\n'
def run(src,prof,e,name):
    global bad
    if bad>=6:return
    open(T,'w').write(DEF+re.sub(r'#pragma .*','',src));r=subprocess.run([DXC,'-T',prof,'-HV','2018','-E',e,'-Wno-conversion','-Wno-parentheses-equality','-Wno-for-redefinition','-I',S,'-I',CG,T,'-Fo','/tmp/pass.bin'],capture_output=True,text=True)
    if r.returncode:bad+=1;print('FAIL',name,e);print('\n'.join([x[:230] for x in r.stderr.splitlines() if 'error' in x][:5]))
    else:good.append(name+' '+e)
for f in sorted(glob.glob(S+'*.shader')):
    n=os.path.basename(f)
    if only and not any(o in n for o in only):continue
    t=open(f).read();inc=''.join(re.findall(r'HLSLINCLUDE(.*?)ENDHLSL',t,re.S))
    for k,m in enumerate(re.finditer(r'HLSLPROGRAM(.*?)ENDHLSL',t,re.S)):
        c=inc+m.group(1);v=re.search(r'#pragma vertex (\w+)',c).group(1);p=re.search(r'#pragma fragment (\w+)',c).group(1);run(c,'vs_6_0',v,f'{n} {k}');run(c,'ps_6_0',p,f'{n} {k}')
for f in sorted(glob.glob(S+'*.compute')):
    n=os.path.basename(f)
    if only and not any(o in n for o in only):continue
    c=open(f).read()
    for e in re.findall(r'#pragma kernel (\w+)',c):run(c,'cs_6_0',e,n)
print('ok',len(good),'failed',bad)
