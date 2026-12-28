"""Momo's grandmother Seiko with her bat and Turbo Granny, the lucky cat, for ghosts.py.      usage: grannies.py WORK_FOLDER   (-> gh/seiko, gh/cat)
seiko  an4/se: an official still, 1920 px wide, cut out with BiRefNet, which misses the bat: that is added along its outline. The yellow evening light is taken out, her glasses flash once.
       The still cuts her hair at the top and the bat at the right: keep both edges on the edges of the picture.
cat    src1/tg_up.png: the official character art, four times larger by enlarge.py. It dashes in (smeared for the first pictures), nods on the beat, a gleam runs over its coin."""
import cv2,numpy as np,os,sys
from multiprocessing import Pool
from leads import sm,blur,ell,largest,save
if __name__=="__main__": os.chdir(sys.argv[1])
FPS,N,BEAT=30,63,.3226; GOLD=np.float32([.18,.55,1.])
poly=lambda sh,*P:cv2.fillPoly(np.zeros(sh,np.uint8),[np.int32(p) for p in P],1)
def seiko():
    f=cv2.imread("an4/se/f_000.png").astype(np.float32)/255; m=cv2.imread("an4/se/m_000.png",0).astype(np.float32)/255; sh=m.shape
    bat=blur(poly(sh,[(1500,190),(1548,176),(1600,178),(1680,187),(1760,199),(1840,214),(1925,230),(1925,340),(1840,327),(1760,313),(1680,299),(1600,281),(1530,265),(1500,250)]).astype(np.float32),.9); m=np.maximum(m,bat)
    m[poly(sh,[(-1,-1),(940,-1),(940,480),(1080,640),(1120,760),(1100,840),(1105,872),(1111,880),(1109,900),(1102,921),(1095,980),(1090,1015),(1077,1081),(-1,1081)])>0]=0; m=largest(blur(cv2.erode(m,ell(3)),.7))
    sky=[(1259,241),(1261,250),(1263,256),(1267,260),(1270,270),(1272,283),(1274,293),(1264,293),(1260,291),(1255,292),(1255,270),(1256,250)],[(1264,307),(1274,306),(1274,318),(1268,317),(1265,313)],[(1255,317),(1261,325),(1268,329),(1275,330),(1277,344),(1281,354),(1287,365),(1297,382),(1302,392),(1290,401),(1280,408),(1279,414),(1276,420),(1268,410),(1256,407)],[(1276,420),(1283,415),(1307,399),(1310,400),(1314,408),(1296,413)]
    m=m*(1-blur(poly(sh,*sky).astype(np.float32),.7))          # the sky between arm, face, glasses and cigarette
    f=f*np.float32([1.62,1.15,1.05]); y=f.mean(-1,keepdims=True); f=y+(f-y)*1.12; return np.clip((f-.03)*1.03,0,1)[:,880:],m[:,880:]
def cat():
    i=cv2.imread("src1/tg_up.png",-1); i=cv2.resize(i,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA).astype(np.float32)/255; i=cv2.copyMakeBorder(i,60,20,260,260,cv2.BORDER_CONSTANT); return i[...,:3],i[...,3]
def gleam(X,Y,x,y,v,k):  # a star of light
    dx,dy=np.abs(X-x),np.abs(Y-y); return v*np.clip(np.exp(-(dx/(70*k)+dy/(5*k)))+np.exp(-(dy/(70*k)+dx/(5*k)))+np.exp(-((dx**2+dy**2)/(15*k)**2)),0,1)
def one(a):
    who,n=a; F,M=ART[who]; H,W=M.shape; Y,X=np.mgrid[:H,:W].astype(np.float32); t=n/FPS; nod=np.cos(2*np.pi*t/(2*BEAT)); hit=max(0,1-((t/BEAT)%1)/.6)
    if who=="seiko":
        up=np.clip((760-Y)/760,0,1); far=np.clip((X-660)/380,0,1); arm=np.exp(-(((X-250)/230)**2+((Y-230)/260)**2)**2); dx=up*7*np.sin(2*np.pi*t/1.9); dy=up*4*np.cos(2*np.pi*t/.95)+far*far*(17*np.sin(2*np.pi*t/.6452))+arm*5*np.sin(2*np.pi*t/.6452+.7); bun=np.clip((190-Y)/190,0,1)*np.exp(-((X-600)/150)**2); dx=dx+bun*8*np.sin(2*np.pi*t/.95+1); w=0
    else:
        up=np.clip((1000-Y)/1000,0,1); ear=np.clip((330-Y)/300,0,1); side=np.sign(X-W/2); dy=up*(9*nod+6); dx=up**2*10*np.sin(2*np.pi*t/(4*BEAT))+ear**2*side*8*max(0,np.sin(2*np.pi*t/(4*BEAT)+1)); w=int(260*max(0,1-t/.26)**1.5)
    c=cv2.remap(F,X+dx.astype(np.float32),Y+dy.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); k=np.clip(cv2.remap(M,X+dx.astype(np.float32),Y+dy.astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE if who=="seiko" else cv2.BORDER_CONSTANT),0,1); c=np.clip(c,0,1)
    if who=="cat":
        coin=sm(c[...,2]-c[...,0],.3,.5)*(Y>900)*(1-sm(c[...,2]-c[...,1],.3,.45)); c=c+(coin*np.exp(-((X+Y*.5-(900+2600*((t*.8+.45)%1)))/70)**2))[...,None]*.55; c=c*np.float32([1,.985,.99])
    if w>3: q=np.dstack([c*k[...,None],k]); q=cv2.blur(q,(w|1,1)); k=q[...,3]; c=q[...,:3]/np.maximum(k,1e-3)[...,None]
    g=(blur((k>.5).astype(np.float32),26)*(.62+.22*hit))[...,None]*GOLD*(1-k[...,None])
    if who=="seiko": v=np.exp(-((t-.72)/.10)**2)+.8*np.exp(-((t-1.69)/.10)**2); s=gleam(X,Y,523-dx,291-dy,v,.62)[...,None]; c=c+s*np.float32([1,.97,.95]); g=g+blur(s[...,0],10)[...,None]*np.float32([.8,.85,1.])*.7
    save(who,n,np.clip(c,0,1),k,g); return n
ART=dict(seiko=seiko(),cat=cat()) if os.path.exists("an4/se") else {}
if __name__=="__main__":
    k=[int(v) for v in sys.argv[2:]] or range(N)
    with Pool(3) as p: print(len(p.map(one,[(w,n) for w in ART for n in k],chunksize=2)),[v[1].shape for v in ART.values()])
