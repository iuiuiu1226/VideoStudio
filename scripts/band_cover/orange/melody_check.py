# run in the work folder; sep/m/<camera second>.npy: 8 s pieces of separated voice
# melody of the separated voice: pitch curve, gaps between phrases, and where the first half's melody repeats
import numpy as np,os
sr=44100; H=441; T0=170; N=int((236-T0)*100); W=2048; E=np.full(N,-120.); P=np.full(N,np.nan)
for a in(170,178,186,204,212,220,228):
    f=f"sep/m/{a}.npy"
    if not os.path.exists(f): print("missing",a); continue
    x=np.load(f); x=(x if x.ndim==1 else x.mean(0)).astype(np.float64); fr=np.lib.stride_tricks.sliding_window_view(np.pad(x,(W//2,W)),W)[::H][:800]; e=10*np.log10((fr**2).mean(1)+1e-12); i=(a-T0)*100; E[i:i+len(e)]=e
    X=np.fft.rfft(fr*np.hanning(W),4*W,axis=1); ac=np.fft.irfft(np.abs(X)**.7,axis=1); lo,hi=int(sr/900),int(sr/170); k=ac[:,lo:hi].argmax(1)+lo; q=ac[np.arange(len(ac)),k]/ac[:,0]; p=12*np.log2(sr/k/440)+69; p[(q<.25)|(e<-42)]=np.nan; P[i:i+len(p)]=p
np.save("sep/m/E.npy",E); np.save("sep/m/P.npy",P); t=T0+np.arange(N)/100
def gaps(a,b):
    out=[]; on=False
    for i in range(int((a-T0)*100),int((b-T0)*100)):
        quiet=E[i:i+8].max()<-36
        if quiet and not on: s=i; on=True
        elif not quiet and on: out.append((round(T0+s/100,2),round(T0+(i+7)/100,2))); on=False
    return [g for g in out if g[1]-g[0]>.12]
print("gaps first half",gaps(171.5,192)); print("gaps second half",gaps(204,236))
C=lambda a,b:P[int((a-T0)*100):int((b-T0)*100)]
A=C(171.9,190.9); best=[]
for d in np.arange(28,38,.02):
    i=int(round((171.9+d-T0)*100)); B=P[i:i+len(A)]
    if len(B)<len(A): continue
    m=~np.isnan(A)&~np.isnan(B)
    if m.sum()<200: continue
    z=(A[m]-B[m]+6)%12-6; best.append((round(float((np.abs(z)<.7).mean()),3),round(float(d),2),int(m.sum())))
print("melody repeats after (share of matching notes, seconds):",sorted(best,reverse=True)[:6]); print("33.3 s:",[b for b in best if abs(b[1]-33.3)<.05])
for a,b in((172,191),(205,235)):
    print("notes",a); r=""; 
    for u in np.arange(a,b,.15):
        v=C(u,u+.15); v=v[~np.isnan(v)]; r+=("%.0f"%np.median(v) if len(v)>5 else "--")+" "
        if round((u-a)/.15)%20==19: print("  to %.1f:"%(u+.15),r); r=""
    print("  end:",r)
