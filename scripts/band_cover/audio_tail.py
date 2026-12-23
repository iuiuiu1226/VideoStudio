# Let the last chord of メガネを外して ring out: the same recording plus a reverb tail made from its own last notes.
# Reads far48.wav (48 kHz stereo wide-camera audio) and writes far_tail.wav in the current folder.
import wave,numpy as np
w=wave.open("far48.wav"); x=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).astype(np.float64)/32768
sr=48000; off=.23; T=lambda t:int((t+off)*sr); END=T(98.2); y=np.zeros((END,2)); y[:len(x)]=x[:END]
f0,f1=T(94.90),len(x); y[f0:f1]*=(np.cos(np.linspace(0,np.pi/2,f1-f0))**1.0)[:,None]
src=x[T(94.10):].copy(); n=len(src); src[-480:]*=np.linspace(1,0,480)[:,None]
rng=np.random.default_rng(5); L=int(3*sr); t=np.arange(L)/sr
wet=[]
for c in range(2):
    ir=rng.normal(size=L); F=np.fft.rfft(ir); fr=np.fft.rfftfreq(L,1/sr); F*=1/(1+(fr/3800)**2)*(fr/(fr+160)); ir=np.fft.irfft(F,L)*10**(-3*t/3.4); ir[:int(.012*sr)]=0; ir/=np.sqrt((ir**2).sum())
    N=1<<int(np.ceil(np.log2(n+L))); wet.append(np.fft.irfft(np.fft.rfft(src[:,c],N)*np.fft.rfft(ir,N),N)[:n+L])
wet=np.array(wet).T; a=T(94.10); m=min(len(wet),END-a); env=np.clip((np.arange(m)/sr-.78)/.30,0,1)[:,None]
y[a:a+m]+=wet[:m]*env*.55
r=lambda s,e:20*np.log10(np.sqrt((y[T(s):T(e)]**2).mean())+1e-9)
print([(s/10,round(r(s/10,s/10+.2),1)) for s in range(940,980,3)],"peak",abs(y).max(), "unchanged before 94.5:",np.abs(y[:T(94.5)]-x[:T(94.5)]).max())
o=wave.open("far_tail.wav","wb"); o.setnchannels(2); o.setsampwidth(2); o.setframerate(sr); o.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes())
