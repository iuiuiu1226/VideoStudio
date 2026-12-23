# drums / bass / other from 26 s of the recording onward
import glob,numpy as np,soundfile as sf
x,sr=sf.read("mix44.wav",dtype="float32"); n=len(x); C=343980; HOP=C-66150; st=26*sr; fs=sorted(glob.glob("dr/*.npy")); L=st+HOP*len(fs)+C
acc=np.zeros((3,2,L),np.float32); wt=np.zeros(L,np.float32); w=np.minimum(1,np.minimum(np.arange(C)+1,C-np.arange(C))/66150).astype(np.float32)
for k,f in enumerate(fs): i=st+k*HOP; acc[:,:,i:i+C]+=np.load(f)*w; wt[i:i+C]+=w
a=(acc/np.maximum(wt,1e-6))[:,:,:n]
for j,nm in enumerate(("drums","bass","other")): sf.write(nm+".wav",a[j].T,sr,subtype="FLOAT")
nd=x-a[0].T; sf.write("nodrums44.wav",nd,sr,subtype="FLOAT"); db=lambda y:20*np.log10(np.sqrt((y**2).mean())+1e-9); s=slice(33*sr,96*sr); print("from 31 s: mix",db(x[s]),"drums",db(a[0].T[s]),"bass",db(a[1].T[s]),"other",db(a[2].T[s]))
