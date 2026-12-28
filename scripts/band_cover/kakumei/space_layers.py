"""python3 space_layers.py WORK_FOLDER: the pictures the ending in space is made of (space.py), out of the first season's opening.

read:    an/space.mp4 (its title floating in space, 12.8 to 16 s, 30 fps), an/disc.mp4 (the saucer from the side, 58.2 to 58.7 s)
written: w/ring.png (the ringed planet), w/eclipse.png, w/disc.png (the saucer's outline). The letters stand in front of everything there: what they hide is taken from other moments."""
import cv2, numpy as np, os, sys

os.chdir(sys.argv[1]); os.makedirs("w", exist_ok=True); blur = lambda v, s: cv2.GaussianBlur(v, (0, 0), s); key = lambda f, r=60, g=75: ((f[..., 2].astype(int) - f[..., 1]) > r) & (f[..., 1] < g) & (f[..., 0] < g)
# ---- one tall picture of the space behind the letters
c=cv2.VideoCapture("an/space.mp4"); F=[]
while 1:
    ok,f=c.read()
    if not ok: break
    F.append(f)
lo=[cv2.GaussianBlur(cv2.cvtColor(f,cv2.COLOR_BGR2GRAY),(0,0),1.5).astype(np.float32) for f in F]; keep=[13]
for i in range(14,79):
    if np.abs(lo[i]-lo[keep[-1]]).mean()>.12: keep.append(i)
print(len(keep),keep[:12],keep[-6:]); H,W=lo[0].shape
def shift(a,b,guess):
    best=[]
    for x0,x1 in ((0,380),(1790,2136)):
        A,B=lo[a][:,x0:x1],lo[b][:,x0:x1]; e=[]
        for d in range(max(0,guess-14),guess+15): e.append((np.abs(A[d:]-B[:H-d]).mean(),d))
        m,d=min(e); E=dict((q,p) for p,q in e); l,r=E.get(d-1),E.get(d+1); s=d+(0 if l is None or r is None or l+r==2*m else .5*(l-r)/(l+r-2*m)); best.append((m,s,A.std()))
    (m0,s0,v0),(m1,s1,v1)=best; w0,w1=v0/(m0+.3),v1/(m1+.3); return (s0*w0+s1*w1)/(w0+w1),s0,s1
off=[0.]; g=70
for a,b in zip(keep,keep[1:]):
    s,s0,s1=shift(a,b,int(round(g))); g=s; off.append(off[-1]+s)
print("shifts",np.diff(off).round(1).tolist()); print("total",round(off[-1])); off=np.array(off)
stat=np.mean([((F[i][...,2].astype(int)-F[i][...,1])>70)&(F[i][...,1]<70) for i in keep if i<62],0)>.5; stat=cv2.dilate(stat.astype(np.uint8),np.ones((15,15)))
PH=int(off[-1])+H+2; acc=np.zeros((PH,W,3),np.float64); ws=np.zeros((PH,W,1),np.float64); Y=np.arange(H,dtype=np.float32)
fe=np.clip(np.minimum(Y+1,H-Y)/160,0,1)[:,None]
for k,i in enumerate(keep):
    f=F[i].astype(np.float32); red=(((f[...,2]-f[...,1])>60)&(f[...,1]<75)&(f[...,0]<75)).astype(np.uint8); m=np.maximum(cv2.dilate(red,np.ones((13,13))),stat); w=(1-cv2.GaussianBlur(m.astype(np.float32),(0,0),3)*1.0); w=np.where(m>0,1e-9,w)*fe*2.0**(k/2.5)
    y=off[k]; M=np.float32([[1,0,0],[0,1,y-int(y)]]); a=cv2.warpAffine(np.dstack([f*w[...,None],w]).astype(np.float32),M,(W,H+1)); y=int(y); acc[y:y+H+1]+=a[...,:3]; ws[y:y+H+1,:,0]+=a[...,3]
P=acc/np.maximum(ws,1e-12); hole=ws[...,0]<1e-3*2.0**0; print("holes",hole.mean().round(4)); np.save("w/pano_off.npy",off); cv2.imwrite("w/pano.png",P.clip(0,255).astype(np.uint8))
# ---- the ringed planet, out of the joined picture of pano.py; the two balls themselves are drawn anew, the letters had left their marks on them
P=cv2.imread("w/pano.png")[1000:2030].astype(np.float32); Y,X=np.mgrid[:P.shape[0],:W].astype(np.float32); ramp=lambda v:np.dstack([np.interp(v,[0,.25,.5,.75,1],c) for c in ([18,30,38,60,170],[20,36,90,185,240],[24,96,215,250,255])]).astype(np.float32)
def ball(P,cx,cy,R,sun,wide,least,most):
    r=np.hypot(X-cx,Y-cy); a=np.arctan2(Y-cy,X-cx); lit=np.clip(np.cos(a-np.radians(sun))*.5+.5,0,1)**2.6; k=least+(most-least)*lit; d=np.clip(R-r,0,None); w=7+wide*lit; v=k*(.75*np.exp(-d/w)+.25*np.exp(-d/(w*2.6))); m=np.clip(R-r+.5,0,1)[...,None]; o=ramp(v)*m+P*(1-m); hal=(np.exp(-np.clip(r-R,0,None)/(5+20*lit))*k*(1-m[...,0]))[...,None]; return o*(1-hal*.55)+ramp(k)*hal*.75
P=ball(P,1070,515,306,-28,46,.33,.92); u=np.clip((X-900)/470,0,1); yb=140+475-60*u-18*np.sin(np.pi*u); b=np.exp(-((Y-yb)/(4+6*u))**2)*((X>900)&(X<1372))*u**.8; P=P*(1-b[...,None]*.9)+b[...,None]*(np.float32([40,60,120])*(1-u[...,None])+np.float32([60,190,240])*u[...,None]); P=ball(P,1303,745,150,-8,30,.28,.9); S_=P.clip(0,255).astype(np.uint8); cv2.imwrite("w/ring.png",S_)
# ---- the eclipse: letters tumble in front of it; what they hide is filled along the circle
cx,cy,R=1090.,604.,537.; N=2400; RM=1500; acc=np.zeros((N,RM,3)); ws=np.zeros((N,RM)); X=np.arange(W)
for i,x0,x1 in [(j,0,1330) for j in (78,80,82,84,86,88)]+[(j,1330,W) for j in (91,92,93)]:
    f=F[i]; r=cv2.morphologyEx(key(f,85,110).astype(np.uint8),cv2.MORPH_OPEN,np.ones((9,9))); D=np.hypot(X[None]-cx,np.arange(H)[:,None]-cy)
    if x0: r[(D>R*.96)]=0
    r=cv2.dilate(r,np.ones((25,25))); moon=np.hypot(X[None]-614,np.arange(H)[:,None]-298)<165; edge=np.zeros((H,W),bool); edge[8:H-8]=1; w=((r==0)&~moon&edge&((D<R*1.02)|(i<84)|(X[None]>700))).astype(np.float32)*np.clip((X-x0+60)/120,0,1)*np.clip((x1+60-X)/120,0,1)
    z=cv2.warpPolar(np.dstack([f*w[...,None],w]).astype(np.float32),(RM,N),(cx,cy),RM,cv2.WARP_POLAR_LINEAR+cv2.INTER_LINEAR); acc+=z[...,:3]; ws+=z[...,3]
v=np.zeros((N,RM),np.uint8); v[ws>.35]=1; aa=np.degrees(np.arange(N)*2*np.pi/N); v[((aa>136)&(aa<248))[:,None]&(np.arange(RM)>R*.9)[None]&(np.arange(RM)<R*1.35)[None]]=0
vv=np.vstack([v,v,v]); dist=cv2.distanceTransform(vv,cv2.DIST_L2,5)[N:2*N]; real=acc/np.maximum(ws,1e-6)[...,None]; P=np.zeros((N,RM,3),np.float32); th=np.arange(N)
for r in range(RM):
    u=dist[:,r]>34
    if u.sum()<12: P[:,r]=P[:,r-1]; continue
    t=np.r_[th[u]-N,th[u],th[u]+N]
    for k in range(3): q=real[u,r,k]; P[:,r,k]=np.interp(th,t,np.r_[q,q,q])
fill=cv2.GaussianBlur(np.vstack([P,P,P]),(0,0),sigmaX=1.5,sigmaY=16)[N:2*N]; w=np.clip(dist/34,0,1)[...,None]; w=w*w*(3-2*w); P=(real*w+fill*(1-w)).astype(np.float32); print("eclipse: filled",(1-w).mean().round(3))
inn=np.exp(-np.clip(R*.955-np.arange(RM),0,None)/60)[None,:,None]; ring_=cv2.blur(P[:,int(R*.95):int(R*.96)].mean(1)[:,None],(1,9)).reshape(N,1,3); dark=np.float32([12,13,12]); P=np.where(np.arange(RM)[None,:,None]<R*.955,dark+(ring_-dark).clip(0)*inn,P)
le=np.clip((-np.cos(np.radians(aa))-.05)/.6,0,1)[:,None,None]; thin=np.exp(-np.clip(np.arange(RM)-R*1.005,0,None)/(R*.035))[None,:,None]; P=np.where(np.arange(RM)[None,:,None]>R*1.005,P*(1-le)+(dark+np.clip(P-dark,0,None)*thin)*le,P)
out=np.clip((np.arange(RM)-1050)/350,0,1)[None,:,None]; P=P*(1-out)+dark*out
HH,WW=1900,2136; ox,oy=0,350; Q=cv2.warpPolar(np.hstack([P,np.broadcast_to(np.float32([12,13,12]),(N,2000-RM,3))]).astype(np.float32),(WW,HH),(cx+ox,cy+oy),2000,cv2.WARP_POLAR_LINEAR+cv2.WARP_INVERSE_MAP+cv2.INTER_LINEAR); cv2.imwrite("w/eclipse.png",Q.clip(0,255).astype(np.uint8))
Q=Q.clip(0,255).astype(np.uint8)
# ---- the saucer from the side, a dark shape: how solid it is
c=cv2.VideoCapture("an/disc.mp4"); c.set(1,8); f=c.read()[1]; g=f.max(2).astype(np.float32); m=np.clip((95-g)/45,0,1); m[int(H*.5):]=0; n,L,st,_=cv2.connectedComponentsWithStats((m>.5).astype(np.uint8)); k=1+int(np.argmax(st[1:,4])); x,y,w,h=st[k,:4]; print("saucer",st[k].tolist(),f.shape); z0=np.zeros((H+400,W+400),np.uint8); z0[200:-200,200:-200]=L==k; z0=cv2.morphologyEx(z0,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(161,161)))[200:-200,200:-200]; z0[y+int(h*.62):]=(L==k)[y+int(h*.62):]; z0=cv2.morphologyEx(z0,cv2.MORPH_CLOSE,np.ones((15,3))); co,_=cv2.findContours(z0,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); z=np.zeros((H,W),np.uint8); cv2.drawContours(z,co,-1,255,-1); cv2.imwrite("w/disc.png",blur(z.astype(np.float32),1.2)[max(0,y-20):y+h+20,max(0,x-20):x+w+20].astype(np.uint8))
