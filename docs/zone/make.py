"""One way for every new zone: data -> build -> checks -> list of photos.   python3 zone/make.py <east> <north> [first step] [last step]
steps: data cut classes ground pictures build check photos. A zone goes online only when it is listed under "open" in zone/zones.json (then: python3 bundle.py)."""
import sys,os,subprocess,time,json
R='/home/claude/v11/';a,b=int(sys.argv[1]),int(sys.argv[2]);z=f'{a}_{b}';env=dict(os.environ,ZONE=z);D=R+f'data/zones/{z}/'
S=dict(data=[['zone/data.py',str(a),str(b)]],cut=[['gen/meas.py']],classes=[['gen/classes.py'],['gen/groups.py']],ground=[['gen/ground.py'],['gen/roof2026.py']],pictures=[['gen/maps.py']],build=[['zone/build.py']],check=[['zone/check.py']],photos=[['zone/photos.py']])
K=list(S);i=K.index(sys.argv[3]) if len(sys.argv)>3 else 0;j=K.index(sys.argv[4]) if len(sys.argv)>4 else len(K)-1
if __name__=='__main__':
    assert (a,b)!=(0,0),'the first zone has its own way: gen/build.py';os.makedirs(D,exist_ok=True)
    if not os.path.exists(D+'solar.json'):json.dump([],open(D+'solar.json','w'))
    for k in K[i:j+1]:
        for c in S[k]:
            t=time.time();r=subprocess.run(['python3',*[R+c[0]],*c[1:]],cwd=R+os.path.dirname(c[0]),env=env,capture_output=True,text=True);open(f'/tmp/zone_{z}_{k}.txt','a' if c is not S[k][0] else 'w').write(r.stdout+r.stderr)
            print(f'{k:9s} {c[0]:18s} {time.time()-t:5.0f} s','ok' if r.returncode==0 else 'FAILED\n'+(r.stdout+r.stderr)[-1500:],flush=True)
            if r.returncode:sys.exit(1)
