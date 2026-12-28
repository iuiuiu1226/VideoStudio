"""Okarun changed, from the front with his shoulders, for ghosts.py.      usage: okarun.py WORK_FOLDER   (an4/ok7: an official still, 2048 px wide, cut out with BiRefNet -> gh/ok7)
The red flames and the hair burn upwards, the eyes glow on the beat. The still cuts his hair at the top: keep that edge above the picture."""
import cv2,numpy as np,os,sys
from multiprocessing import Pool
from leads import sm,blur,ell,save
if __name__=="__main__": os.chdir(sys.argv[1])
FPS,N=30,46
def base():
    f=cv2.imread("an4/ok7/f_000.png").astype(np.float32)/255; m=cv2.imread("an4/ok7/m_000.png",0).astype(np.float32)/255; hole=np.zeros(m.shape,np.uint8)
    for P in ([(408,452),(424,470),(452,522),(484,548),(484,580),(434,616),(412,592),(402,500)],[(232,836),(238,880),(236,900),(216,900),(216,836)],[(262,944),(322,944),(312,1000),(299,1078),(288,1030)],[(1524,512),(1526,546),(1500,546),(1508,524)]): cv2.fillPoly(hole,[np.int32(P)],1)
    dark=(f[...,2]-f[...,1]<.09).astype(np.uint8); m=m*(1-blur((cv2.dilate(hole*dark,ell(3))*hole).astype(np.float32),1.)); n,L,st,_=cv2.connectedComponentsWithStats((m>.5).astype(np.uint8)); red=f[...,2]-f[...,1]
    for i in range(1,n):
        if st[i,4]<6000 and red[L==i].mean()<.15: m[cv2.dilate((L==i).astype(np.uint8),ell(9))>0]=0
    keep=cv2.dilate((m>.5).astype(np.uint8),ell(7)); m=m*keep; return f,blur(cv2.erode(m,np.ones((3,3))),.8)
F,M=base(); H,W=M.shape; Y,X=np.mgrid[:H,:W].astype(np.float32); face=np.exp(-(((X-1022)/330)**2+((Y-660)/430)**2)**3); shoulder=sm(Y,560,900)*np.exp(-(((X-1020)/640)**2)**4); red=blur(np.clip((F[...,2]-F[...,1]-.15)/.3,0,1),14); FREE=blur(((1-face)*(1-shoulder*.8)*(.35+.65*np.maximum(red,sm(-Y,-420,-40)))).astype(np.float32),10)
def one(n):
    t=n/FPS; A=FREE*11; ph=2*np.pi*(Y/210+t*1.9); dx=A*(np.sin(ph+1.6*np.sin(X/120))+.5*np.sin(ph*1.9+X/70)); dy=A*.8*np.cos(ph*.8+X/95); c=np.clip(cv2.remap(F,X+dx,Y+dy,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),0,1); a=np.clip(cv2.remap(M,X+dx,Y+dy,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),0,1); beat=.5+.5*np.cos(2*np.pi*(t-.05)/.3226)
    eye=sum(np.exp(-(((X-x)/46)**2+((Y-582)/30)**2)**2) for x in (902,1152)); hot=np.clip((c[...,2]-c[...,1]-.3)/.4,0,1); c=c*np.float32([1.10,1.04,1.06]); c+=(hot*.10*(.6+.4*beat))[...,None]*np.float32([.1,.25,1.]); c+=(eye*sm(c[...,2]-c[...,0],.1,.5))[...,None]*np.float32([.05,.25,.5])*(.5+.5*beat)
    g=(blur((a>.5).astype(np.float32),24)*.6)[...,None]*np.float32([.20,.08,1.])*(1-a[...,None])+(blur(eye,22)*(.35+.4*beat))[...,None]*np.float32([.04,.16,1.]); fade=1-sm(Y/H,.93,1); save("ok7",n,np.clip(c,0,1),a*fade,g*fade[...,None]); return n
if __name__=="__main__":
    with Pool(2) as p: print("okarun",len(p.map(one,range(N))),W,H)
