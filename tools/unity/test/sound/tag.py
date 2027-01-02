import sherpa_onnx as s,wave,numpy as np,glob,sys
d=glob.glob('ced/*/')[0];c=s.AudioTaggingConfig(model=s.AudioTaggingModelConfig(ced=d+'model.int8.onnx',num_threads=4),labels=d+'class_labels_indices.csv',top_k=8);A=s.AudioTagging(c)
for f in sys.argv[1:]:
    w=wave.open(f);x=np.frombuffer(w.readframes(w.getnframes()),np.int16)/32768.;
    for n,(a,b) in {'start':(0,3),'starter':(0,1.0),'idle':(2.4,4.1),'revs':(4.2,6)}.items():
        q=A.create_stream();q.accept_waveform(48000,(x[int(a*48000):int(b*48000)]*3).clip(-1,1).astype(np.float32));print(f[:-4],n,' | '.join('%s %.2f'%(e.name[:26],e.prob) for e in A.compute(q)[:5]))
