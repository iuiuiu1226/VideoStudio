import sys,numpy as np,soundfile as sf,onnxruntime as ort
model,k=sys.argv[1],int(sys.argv[2]); x,sr=sf.read("mix44.wav",dtype="float32"); v,_=sf.read("voc_rof.wav",dtype="float32"); b=(x-v).T
so=ort.SessionOptions(); so.intra_op_num_threads=4; so.enable_cpu_mem_arena=False; so.enable_mem_pattern=False
s=ort.InferenceSession(model,so,providers=["CPUExecutionProvider"]); C=s.get_inputs()[0].shape[-1]; assert isinstance(C,int); HOP=C-66150
r=b.mean(0); mu,sd=r.mean(),r.std(); p=(np.pad(b,((0,0),(0,2*C)))-mu)/sd; st=int(26*sr)+k*HOP
if st>=b.shape[1]: sys.exit(3)
o=s.run(None,{s.get_inputs()[0].name:p[None,:,st:st+C]})[0][0]*sd; np.save(f"dr/{k:02d}.npy",o[:3].astype(np.float32)); print(C,o.shape)
