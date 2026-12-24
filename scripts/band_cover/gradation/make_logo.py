"""Cut the anime logo out of its white cloud (last frames of op.mp4, averaged). Usage: make_logo.py WORKDIR"""
import sys, cv2, numpy as np
WORK = sys.argv[1] + '/'
c=cv2.VideoCapture(WORK + "op.mp4"); c.set(1,2630); F=[]
while True:
    ok,f=c.read()
    if not ok: break
    F.append(f.astype(np.float32))
d=[np.abs(F[i]-F[-1]).mean() for i in range(len(F))]; print(len(F),"frames, difference to last:",np.round(d,1))
G=[f for f,k in zip(F,d) if k<1.2]; m=np.mean(G,0)[60:285,130:455]; print("averaged",len(G)); cv2.imwrite(WORK + "logo_src.png",m)
k=4; b=cv2.resize(m,None,fx=k,fy=k,interpolation=cv2.INTER_LANCZOS4); b=np.clip(b+.7*(b-cv2.GaussianBlur(b,(0,0),3.2)),0,255)/255
a=np.clip((1-b.min(2)-.05)/.95,0,1); a=np.clip(a*1.06,0,1); col=np.clip((b-(1-a[...,None]))/np.maximum(a,.02)[...,None],0,1)
h,w=a.shape; n,l,st,_=cv2.connectedComponentsWithStats((a>.12).astype(np.uint8)); keep=np.zeros_like(a)
for i in range(1,n):
    x,y,ww,hh,ar=st[i]
    if x>2 and y>2 and x+ww<w-2 and y+hh<h-2: keep[l==i]=1
    else: print("dropped edge piece",st[i])
a*=cv2.GaussianBlur(cv2.dilate(keep,np.ones((7,7))),(0,0),1.5); ys,xs=np.where(a>.2); print("logo box",xs.min(),ys.min(),xs.max(),ys.max(),"of",w,h)
o=np.dstack([col*255,a*255])[ys.min()-8:ys.max()+9,xs.min()-8:xs.max()+9]; cv2.imwrite(WORK + "logo.png",np.clip(o,0,255).astype(np.uint8)); v=o[...,:3]*(o[...,3:]/255)+255*(1-o[...,3:]/255); cv2.imwrite(WORK + "logo_view.png",np.clip(v,0,255).astype(np.uint8))
