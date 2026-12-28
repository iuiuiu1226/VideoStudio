"""Aira changed, diving down with her long hair behind her, for ghosts.py.      usage: aira.py WORK_FOLDER   (an/ai2_src.jpg -> gh/aira2)
An official still, 2001 px wide, all in orange light: head and hair only, back in her own colours. The hair is cut by the top of the still: keep that edge above the picture."""
import cv2,numpy as np,os,sys
from multiprocessing import Pool
from leads import sm,blur,ell,largest,save
if __name__=="__main__": os.chdir(sys.argv[1])
OUT=[(330,-5),(400,38),(530,120),(640,187),(760,264),(880,337),(990,403),(978,440),(970,500),(980,560),(998,610),(1022,648),(1050,640),(1075,646),(1098,652),(1085,625),(1062,600),(1045,578),(1052,560),(1075,565),(1105,585),(1140,601),(1170,580),(1200,545),(1222,540),(1250,535),(1252,570),(1240,600),(1215,625),(1200,642),(1203,700),(1209,714),(1232,670),(1262,592),(1268,530),(1254,480),(1262,412),(1277,383),(1292,322),(1400,326),(1480,313),(1530,272),(1553,205),(1568,98),(1540,165),(1480,242),(1430,266),(1380,262),(1318,224),(1318,100),(1300,-5)]
FPS,N=30,81; PX,PY=60,60
def base():
    f=cv2.imread("an/ai2_src.jpg"); f[:26,:]=f[:26,:]; H,W=f.shape[:2]; hole=np.zeros((H,W),np.uint8); cv2.ellipse(hole,(1006,62),(44,52),20,0,360,255,-1); cv2.ellipse(hole,(1144,0),(28,24),0,0,360,255,-1); cv2.ellipse(hole,(1066,47),(9,9),0,0,360,255,-1); f=cv2.inpaint(f,hole,7,cv2.INPAINT_TELEA)
    raw=f.copy(); soft=cv2.bilateralFilter(cv2.bilateralFilter(cv2.medianBlur(f,5),11,38,7),11,30,7); hz=np.zeros((H,W),np.uint8); cv2.fillPoly(hz,[np.int32([(200,-5),(1660,-5),(1660,330),(1290,330),(1262,365),(1180,372),(1175,440),(1080,350),(1045,350),(1005,408),(860,360)])],255); hz=blur(hz.astype(np.float32)/255,4)[...,None]; f=(soft*hz+cv2.bilateralFilter(raw,5,18,3)*(1-hz)).astype(np.uint8)
    z=np.zeros((H,W),np.uint8); cv2.fillPoly(z,[np.int32(OUT)],1); inn=cv2.erode(z,ell(11),borderValue=1); out=cv2.dilate(z,ell(13)); t=np.full((H,W),0,np.uint8); t[out>0]=2; t[z>0]=3; t[inn>0]=1
    R=np.zeros((H,W),np.float32); D=np.zeros((H,W),np.float32); s=140; g=cv2.bilateralFilter(f,7,30,5)
    for y in range(0,760,s//2):
        for x in range(240,1640,s//2):
            Y,X=slice(y,min(y+s,H)),slice(x,min(x+s,W)); q=t[Y,X].copy()
            if not ((q==2)|(q==3)).any(): r=(q==1).astype(np.float32)
            elif (q==1).sum()<30 or (q==0).sum()<30: r=((q==1)|(q==3)).astype(np.float32)
            else: cv2.grabCut(g[Y,X].copy(),q,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK); r=((q==1)|(q==3)).astype(np.float32)
            w=np.outer(np.hanning(r.shape[0]+2)[1:-1],np.hanning(r.shape[1]+2)[1:-1]).astype(np.float32)+1e-3; R[Y,X]+=r*w; D[Y,X]+=w
    m=(R/np.maximum(D,1e-6)>.5).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,ell(3)); m=cv2.morphologyEx(cv2.copyMakeBorder(m,20,20,20,20,cv2.BORDER_REPLICATE),cv2.MORPH_CLOSE,ell(5))[20:-20,20:-20]; m=largest(m.astype(np.float32)); even=sm(blur(cv2.copyMakeBorder(m,40,40,40,40,cv2.BORDER_REPLICATE),4.5)[40:-40,40:-40],.36,.64); thin=sm(blur(m,1.6),.25,.75); m=even*hz[...,0]+thin*(1-hz[...,0])
    v=f.astype(np.float32)/255; b,gr,r=v[...,0],v[...,1],v[...,2]; skin=sm(gr-b*.2,.36,.6); hair=sm(r-gr,.35,.55)*(1-skin)
    pale=np.stack([gr*1.12,gr*1.04,gr*1.10],-1); pink=np.stack([r*.44+b*.25,r*.07+b*.12,r*.86+b*.06],-1); dark=np.stack([r*.36,r*.16,r*.34],-1); c=pale*skin[...,None]+pink*hair[...,None]+dark*(1-skin-hair)[...,None]
    return np.clip(c,0,1)[:740,280:1620],m[:740,280:1620]
F,M=base(); F=cv2.copyMakeBorder(F,PY,40,PX,PX,cv2.BORDER_REPLICATE); M=cv2.copyMakeBorder(M,PY,40,PX,PX,cv2.BORDER_REPLICATE); M[-40:]=0; M[:,:PX]=0; M[:,-PX:]=0
H,W=M.shape; Y,X=np.mgrid[:H,:W].astype(np.float32); u=lambda x:x-280+PX; w=lambda y:y+PY
def one(n):
    t=n/FPS; far=sm(np.hypot(X-u(1150),(Y-w(420))*1.1),190,800); ph=2*np.pi*(t/.95)-np.hypot(X-u(1150),Y-w(420))/150; amp=16*far; nx,ny=.53,-.85; bang=np.exp(-(((X-u(1470))/130)**2+((Y-w(230))/130)**2)**2); d=amp*np.sin(ph); dy=ny*d+bang*8*np.sin(2*np.pi*t/.8-(X-u(1300))/110); dx=nx*d
    c=np.clip(cv2.remap(F,X+dx,Y+dy,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),0,1); a=np.clip(cv2.remap(M,X+dx,Y+dy,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE),0,1); beat=.5+.5*np.cos(2*np.pi*(t-.05)/.6452)
    eye=np.exp(-(((X-u(1092))/40)**2+((Y-w(474))/20)**2)**2)+np.exp(-(((X-u(1216))/26)**2+((Y-w(470))/24)**2)**2); red=sm(cv2.cvtColor(c,cv2.COLOR_BGR2HSV)[...,1],.25,.55); c=c+(eye*red)[...,None]*np.float32([.35,.05,.5])*(.55+.45*beat)
    g=(blur((a>.5).astype(np.float32),22)*(.62+.14*beat))[...,None]*np.float32([.62,.14,1.])*(1-a[...,None])+(blur(eye,14)*(.35+.4*beat))[...,None]*np.float32([.5,.1,1.])
    save("aira2",n,np.clip(c,0,1),a,g); return n
if __name__=="__main__":
    with Pool(4) as p: print(len(p.map(one,range(N))),W,H)
