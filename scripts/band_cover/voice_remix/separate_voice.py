import sys,numpy as np,soundfile as sf,onnxruntime as ort
model,inp,out,start,k=sys.argv[1],sys.argv[2],sys.argv[3],float(sys.argv[4]),int(sys.argv[5]); x,sr=sf.read(inp,dtype="float32"); x=x.T; C=352800; HOP=C-88200; i=int(start*sr)+k*HOP
if i>=x.shape[1]-sr//2: sys.exit(3)
c=x[:,i:i+C]; c=np.pad(c,((0,0),(0,C-c.shape[1]))); so=ort.SessionOptions(); so.intra_op_num_threads=4; so.enable_cpu_mem_arena=False; so.enable_mem_pattern=False
np.save(f"{out}/{k:02d}.npy",ort.InferenceSession(model,so,providers=["CPUExecutionProvider"]).run(None,{"mix":c[None]})[0][0,0])
