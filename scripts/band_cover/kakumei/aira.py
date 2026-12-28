"""Aira changed, half length, for ghosts.py.      usage: aira.py WORK_FOLDER   (src1/ai5_up.png -> gh/aira3)
The official character art (x 60-1180, y 20-1010), first drawn four times larger by enlarge.py. The long hair waves the more the further it is from her head, the eye glows; her hand on the hip stays below the fade."""
import cv2,numpy as np,os,sys,heapq
from multiprocessing import Pool
from leads import sm,blur,ell,save
if __name__=="__main__": os.chdir(sys.argv[1])
K=2.2; X0,Y0,X1,Y1=60,150,1180,930; PAD=70; FPS,N=30,81
im=cv2.imread("src1/ai5_up.png",-1); im=im[(Y0-20)*4:(Y1-20)*4,(X0-60)*4:(X1-60)*4]; im=im.astype(np.float32)/255; im[...,:3]*=im[...,3:]; im=cv2.resize(im,(int((X1-X0)*K),int((Y1-Y0)*K)),interpolation=cv2.INTER_AREA); im=cv2.copyMakeBorder(im,0,0,PAD,PAD,cv2.BORDER_CONSTANT); a=im[...,3]; c=im[...,:3]; H,W=a.shape; Y,X=np.mgrid[:H,:W].astype(np.float32); u=lambda x:(x-X0)*K+PAD; w=lambda y:(y-Y0)*K
pink=((c[...,2]-c[...,1]>.3)&(c[...,2]-c[...,0]>.12)&(a>.5)).astype(np.float32); bow=np.zeros((H,W),np.uint8); cv2.fillPoly(bow,[np.int32([(u(x),w(y)) for x,y in ((505,672),(655,672),(655,800),(505,800))])],1); pink=pink*(1-bow)
q=6; wh=(W//q,H//q); s=cv2.resize(a,wh,interpolation=cv2.INTER_AREA)>.5; pk=cv2.resize(pink,wh,interpolation=cv2.INTER_AREA)>.4; hx,hy=int(u(560)/q),int(w(470)/q); D=np.full(s.shape,1e9,np.float32); hq=[(0.,hy,hx)]; D[hy,hx]=0
while hq:
    d,y,x=heapq.heappop(hq)
    if d>D[y,x]: continue
    for dy,dx,l in ((0,1,1),(1,0,1),(0,-1,1),(-1,0,1),(1,1,1.414),(1,-1,1.414),(-1,1,1.414),(-1,-1,1.414)):
        yy,xx=y+dy,x+dx
        if 0<=yy<s.shape[0] and 0<=xx<s.shape[1] and s[yy,xx] and d+l<D[yy,xx]: D[yy,xx]=d+l; heapq.heappush(hq,(d+l,yy,xx))
ok=(D<1e8).astype(np.float32); V=np.where(ok>0,D*q/K,0); phi=cv2.GaussianBlur(V*ok,(0,0),10)/np.maximum(cv2.GaussianBlur(ok,(0,0),10),1e-4); body=cv2.morphologyEx((s&~pk).astype(np.uint8),cv2.MORPH_OPEN,ell(5)); amp=sm(cv2.distanceTransform(1-body,cv2.DIST_L2,5)*q/K,8,260); amp=cv2.GaussianBlur(amp.astype(np.float32),(0,0),5); phi=cv2.resize(phi,(W,H),interpolation=cv2.INTER_CUBIC); amp=cv2.resize(amp,(W,H),interpolation=cv2.INTER_CUBIC)
eye=np.exp(-(((X-u(601))/(23*K))**2+((Y-w(541))/(15*K))**2)**2); lit=blur(pink,5)
def one(n):
    t=n/FPS; A=(20+26*np.exp(-t/.5))*K; ph=2*np.pi*t/1.45-phi/125; dx=(amp*A*np.sin(ph)).astype(np.float32); dy=(amp*A*.6*np.cos(ph*.9+.6)).astype(np.float32); z=cv2.remap(im,X-dx,Y-dy,cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT); k=np.clip(z[...,3],0,1); p=np.clip(z[...,:3]/np.maximum(k,1e-3)[...,None],0,1); beat=.5+.5*np.cos(2*np.pi*(t-.05)/.6452)
    hl=np.clip(cv2.remap(lit,X-dx,Y-dy,cv2.INTER_LINEAR),0,1)[...,None]; shade=(1-.25*sm(Y,w(640),w(860)))[...,None]; col=p*shade*(1-hl)*np.float32([1.02,.95,.97])+p*hl*(1.03+.08*np.sin(ph))[...,None]; red=sm(p[...,2]-p[...,1],.2,.5); col+=(eye*red)[...,None]*np.float32([.3,.05,.45])*(.5+.5*beat)
    g=(blur((k>.5).astype(np.float32),24)*.6)[...,None]*np.float32([.62,.14,1.])*(1-k[...,None])+(blur(eye,16)*(.3+.4*beat))[...,None]*np.float32([.5,.1,1.]); save("aira3",n,np.clip(col,0,1),k,g); return n
if __name__=="__main__":
    with Pool(2) as p: print("aira",len(p.map(one,range(N))),W,H)
