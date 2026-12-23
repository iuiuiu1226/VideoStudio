import sys,glob,numpy as np,soundfile as sf
inp,d,start=sys.argv[1],sys.argv[2],float(sys.argv[3]); n=sf.info(inp).frames; sr=44100; C=352800; HOP=C-88200; st=int(start*sr); fs=sorted(glob.glob(d+"/*.npy")); L=st+HOP*len(fs)+C
acc=np.zeros((2,L),np.float32); wt=np.zeros(L,np.float32); w=np.minimum(1,np.minimum(np.arange(C)+1,C-np.arange(C))/88200).astype(np.float32)
for k,f in enumerate(fs): i=st+k*HOP; acc[:,i:i+C]+=np.load(f)*w; wt[i:i+C]+=w
sf.write(d+".wav",(acc/np.maximum(wt,1e-6))[:,:n].T,sr,subtype="FLOAT"); print(d,"joined",len(fs))
