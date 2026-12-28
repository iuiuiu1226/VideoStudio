"""Momo's grandmother Seiko with her bat and Turbo Granny, the lucky cat, for ghosts.py.      usage: grannies.py WORK_FOLDER   (-> gh/seiko, gh/cat)
seiko  src1/s2_up.png: an official drawing on white (bat on her shoulder, black and red cape), four times larger by enlarge.py. A dark top is painted under the open cardigan;
       cape, bun and bat move, her glasses flash.
cat    src1/tg_up.png: the official character art, four times larger by enlarge.py. It dashes in (smeared for the first pictures), nods on the beat, a gleam runs over its coin."""
import cv2,numpy as np,os,sys
from multiprocessing import Pool
from leads import sm,blur,ell,largest,save
if __name__=="__main__": os.chdir(sys.argv[1])
FPS,N,BEAT=30,63,.3226; GOLD=np.float32([.18,.55,1.])
poly=lambda sh,*P:cv2.fillPoly(np.zeros(sh,np.uint8),[np.int32(p) for p in P],1)
def seiko():
    i=cv2.imread("src1/s2_up.png")[...,:3]; h,w=i.shape[:2]; n,L,st,_=cv2.connectedComponentsWithStats((i.min(2)>246).astype(np.uint8),connectivity=4); edge=(set(L[0])|set(L[:,0])|set(L[:,-1]))-{0}; out=np.isin(L,[*edge,L[1550,850]]).astype(np.uint8)          # the white round her, and between arm and scarf
    m=blur(1-cv2.dilate(out,ell(5)).astype(np.float32),1.2); f=i.astype(np.float32)/255; f[cv2.dilate(out,ell(7))>0]=np.float32([.08,.05,.05])
    q=i.astype(int); skin=((q[...,2]-q[...,1]>24)&(q[...,2]>140)).astype(np.uint8)*poly((h,w),[(1000,1740),(1385,1740),(1400,1850),(1300,1990),(1120,2260),(960,2010)]); skin=cv2.morphologyEx(skin,cv2.MORPH_CLOSE,ell(41)); skin=cv2.dilate((largest(skin.astype(np.float32))>.5).astype(np.uint8),ell(5))
    Y=np.mgrid[:h,:w][0].astype(np.float32); inner=np.float32([.17,.13,.14])*(1-.35*sm(1930-Y,0,90))[...,None]; k=blur(skin.astype(np.float32),1.2)[...,None]; f=f*(1-k)+inner*k          # a dark top under the cardigan
    return [cv2.resize(v[:2900],None,fx=.6,fy=.6,interpolation=cv2.INTER_AREA) for v in (f,m)]
def cat():
    i=cv2.imread("src1/tg_up.png",-1); i=cv2.resize(i,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA).astype(np.float32)/255; i=cv2.copyMakeBorder(i,60,20,260,260,cv2.BORDER_CONSTANT); return i[...,:3],i[...,3]
def gleam(X,Y,x,y,v,k):  # a star of light
    dx,dy=np.abs(X-x),np.abs(Y-y); return v*np.clip(np.exp(-(dx/(70*k)+dy/(5*k)))+np.exp(-(dy/(70*k)+dx/(5*k)))+np.exp(-((dx**2+dy**2)/(15*k)**2)),0,1)
def one(a):
    who,n=a; F,M=ART[who]; H,W=M.shape; Y,X=np.mgrid[:H,:W].astype(np.float32); t=n/FPS; nod=np.cos(2*np.pi*t/(2*BEAT)); hit=max(0,1-((t/BEAT)%1)/.6)
    if who=="seiko":          # places in px of the enlarged drawing: hair, cape, bat
        x,y=X/.6,Y/.6; bun=np.clip((900-y)/700,0,1)**1.5; low=np.clip((y-2100)/800,0,1)*(np.clip((850-x)/300,0,1)+np.clip((x-2130)/250,0,1)); far=np.clip((x-2060)/700,0,1)*np.clip((2000-y)/80,0,1)
        dx=.6*(bun*26*np.sin(2*np.pi*t/1.3+y*.002)+low*34*np.sin(2*np.pi*t/1.05-y*.006)); dy=.6*(6*nod+far*16*np.sin(2*np.pi*t/(2*BEAT)+.6)); w=0
    else:
        up=np.clip((1000-Y)/1000,0,1); ear=np.clip((330-Y)/300,0,1); side=np.sign(X-W/2); dy=up*(9*nod+6); dx=up**2*10*np.sin(2*np.pi*t/(4*BEAT))+ear**2*side*8*max(0,np.sin(2*np.pi*t/(4*BEAT)+1)); w=int(260*max(0,1-t/.26)**1.5)
    c=cv2.remap(F,X+dx.astype(np.float32),Y+dy.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); k=np.clip(cv2.remap(M,X+dx.astype(np.float32),Y+dy.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT),0,1); c=np.clip(c,0,1)
    if who=="cat":
        coin=sm(c[...,2]-c[...,0],.3,.5)*(Y>900)*(1-sm(c[...,2]-c[...,1],.3,.45)); c=c+(coin*np.exp(-((X+Y*.5-(900+2600*((t*.8+.45)%1)))/70)**2))[...,None]*.55; c=c*np.float32([1,.985,.99])
    if w>3: q=np.dstack([c*k[...,None],k]); q=cv2.blur(q,(w|1,1)); k=q[...,3]; c=q[...,:3]/np.maximum(k,1e-3)[...,None]
    g=(blur((k>.5).astype(np.float32),26)*(.62+.22*hit))[...,None]*GOLD*(1-k[...,None])
    if who=="seiko": v=np.exp(-((t-.72)/.10)**2)+.8*np.exp(-((t-1.69)/.10)**2); s=gleam(X,Y,905-dx,722-dy,v,1.)[...,None]; c=c+s*np.float32([1,.97,.95]); g=g+blur(s[...,0],10)[...,None]*np.float32([.8,.85,1.])*.7
    save(who,n,np.clip(c,0,1),k,g); return n
ART=dict(seiko=seiko(),cat=cat()) if os.path.exists("src1/s2_up.png") else {}
if __name__=="__main__":
    k=[int(v) for v in sys.argv[2:]] or range(N)
    with Pool(3) as p: print(len(p.map(one,[(w,n) for w in ART for n in k],chunksize=2)),[v[1].shape for v in ART.values()])
