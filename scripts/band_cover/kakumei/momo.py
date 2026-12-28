"""Momo in her school uniform casting her power, for ghosts.py.      usage: momo.py WORK_FOLDER   (an/mo6_src.png -> gh/mo6)
Cut out of the official group visual (x 0-1100, y 900-1800) along a drawn outline, GrabCut in small tiles; hands of light grow out of hers."""
import cv2,numpy as np,os,sys
from multiprocessing import Pool
from leads import sm,blur,ell,largest,save
if __name__=="__main__": os.chdir(sys.argv[1])
Z=1.929
OUT=[(258,618),(235,598),(212,575),(195,545),(190,510),(170,480),(150,460),(142,430),(118,390),(100,362),(85,335),(73,300),(73,286),(85,290),(90,250),(92,222),(103,200),(118,196),(128,212),(140,250),(155,292),(168,330),(175,300),(170,262),(176,250),(190,250),(200,285),(208,340),(214,385),(232,440),(252,472),(270,455),(295,425),(312,420),(318,432),(300,462),(285,490),(288,502),(310,515),(340,530),(372,512),(395,508),(440,522),(500,530),(600,533),(700,538),(780,535),(820,545),(920,553),(1010,546),(1030,520),(1037,490),(1036,450),(1042,400),(1048,360),(1062,310),(1085,265),(1115,235),(1150,208),(1160,205),(1152,180),(1145,150),(1158,170),(1180,185),(1215,162),(1250,138),(1278,128),(1270,110),(1280,115),(1290,125),(1330,110),(1390,100),(1395,92),(1420,80),(1435,85),(1470,88),(1500,90),(1528,110),(1540,140),(1545,165),(1570,185),(1595,215),(1608,250),(1612,300),(1612,350),(1607,400),(1603,422),(1615,430),(1622,470),(1620,510),(1617,555),(1612,578),(1650,592),(1668,578),(1690,530),(1712,470),(1728,430),(1745,413),(1765,418),(1777,435),(1777,480),(1765,530),(1740,575),(1715,620),(1690,655),(1705,670),(1760,658),(1810,650),(1850,615),(1880,595),(1910,587),(1930,600),(1930,625),(1910,655),(1880,680),(1840,705),(1790,720),(1745,730),(1745,740),(1800,760),(1850,770),(1920,775),(1955,780),(1965,795),(1955,815),(1930,828),(1890,828),(1840,818),(1790,815),(1760,805),(1740,825),(1715,850),(1718,870),(1712,920),(1715,975),(1715,1010),(1712,1040),(1700,1080),(1685,1120),(1675,1170),(1660,1260),(1640,1330),(1620,1390),(1605,1440),(1615,1470),(1650,1525),(1600,1530),(1540,1520),(1450,1490),(1370,1440),(1300,1380),(1250,1310),(1233,1275),(1240,1250),(1262,1230),(1258,1210),(1275,1185),(1310,1145),(1318,1110),(1315,1070),(1290,1040),(1250,1000),(1225,960),(1215,910),(1218,860),(1212,850),(1180,825),(1120,810),(1050,795),(950,790),(850,785),(760,770),(680,752),(600,735),(520,712),(460,708),(400,710),(360,695),(310,670),(250,665),(235,640),(220,605)]
def cutout():
    f=cv2.imread("an/mo6_src.png"); f=cv2.resize(f,None,fx=2,fy=2,interpolation=cv2.INTER_LANCZOS4); H,W=f.shape[:2]; p=np.int32(np.float32(OUT)/Z*2); z=np.zeros((H,W),np.uint8); cv2.fillPoly(z,[p],1); inn=cv2.erode(z,ell(23)); out=cv2.dilate(z,ell(23)); t=np.full((H,W),cv2.GC_BGD,np.uint8); t[out>0]=cv2.GC_PR_BGD; t[z>0]=cv2.GC_PR_FGD; t[inn>0]=cv2.GC_FGD; t[(out==0)]=cv2.GC_BGD
    # small pieces at a time: the colours on both sides of the line are few there
    R=np.zeros((H,W),np.float32); N=np.zeros((H,W),np.float32); s=260; g=cv2.bilateralFilter(f,9,40,7)
    for y in range(0,H-60,s//2):
        for x in range(0,W-60,s//2):
            Y,X=slice(y,min(y+s,H)),slice(x,min(x+s,W)); q=t[Y,X].copy()
            if not ((q==2)|(q==3)).any(): r=(q==1).astype(np.float32)
            elif (q==1).sum()<50 or (q==0).sum()<50: r=((q==1)|(q==3)).astype(np.float32)
            else: cv2.grabCut(g[Y,X].copy(),q,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK); r=((q==1)|(q==3)).astype(np.float32)
            wy=np.hanning(r.shape[0]+2)[1:-1]; wx=np.hanning(r.shape[1]+2)[1:-1]; w=np.outer(wy,wx).astype(np.float32)+1e-3; R[Y,X]+=r*w; N[Y,X]+=w
    m=(R/N>.5).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_OPEN,ell(3)); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,ell(5)); m=(largest(m.astype(np.float32))>.5).astype(np.uint8); return f,blur(m.astype(np.float32),1.1)
K=.84; PX,PY=150,190; FPS,N=30,52
def base():
    f,m=cutout(); f=f.astype(np.float32)/255; m=(m*255).astype(np.uint8).astype(np.float32)/255; H,W=m.shape; Y,X=np.mgrid[:H,:W].astype(np.float32)
    b=f[...,0]-f[...,2]; ear=np.zeros((H,W),np.uint8); cv2.ellipse(ear,(1212,538),(75,38),-55,0,360,1,-1); near=((X<1262)&(X>1060)&(Y<560)&(Y>170))|((X>1470)&(X<1620)&(Y>78)&(Y<165)); gold=(f[...,1]>f[...,2]*.8)&(f[...,0]<.3)
    cut=((b>-.02)|(gold&(X>1470)))&near&(ear==0); cut|=(b>.02)&(Y>780)&(X<1262); cut=cv2.dilate(cv2.morphologyEx(cut.astype(np.uint8),cv2.MORPH_OPEN,ell(3)),ell(3)); m=np.minimum(m,1-blur(cut.astype(np.float32),.9)); m=largest(m)
    f=cv2.resize(f,None,fx=K,fy=K,interpolation=cv2.INTER_AREA); m=cv2.resize(m,None,fx=K,fy=K,interpolation=cv2.INTER_AREA); f=cv2.copyMakeBorder(f,PY,0,PX,PX,cv2.BORDER_REPLICATE); m=cv2.copyMakeBorder(m,PY,0,PX,PX,cv2.BORDER_CONSTANT); h=int(PY+1560*K); return f[:h],m[:h]
F,M=base(); H,W=M.shape; Y,X=np.mgrid[:H,:W].astype(np.float32); u=lambda x:x*K+PX; w=lambda y:y*K+PY
def poly(P): z=np.zeros((H,W),np.uint8); cv2.fillPoly(z,[np.int32([(u(x),w(y)) for x,y in P])],1); return z.astype(np.float32)*(M>.5)
R=poly([(1215, 783), (1223, 765), (1260, 767), (1348, 790), (1400, 790), (1452, 772), (1503, 731), (1555, 679), (1576, 622), (1602, 550), (1617, 477), (1633, 446), (1659, 435), (1680, 456), (1683, 508), (1672, 581), (1664, 638), (1700, 612), (1752, 539), (1778, 467), (1799, 430), (1825, 427), (1844, 456), (1841, 508), (1810, 591), (1779, 643), (1752, 684), (1835, 684), (1897, 664), (1949, 618), (1985, 605), (2004, 622), (1997, 658), (1960, 707), (1908, 733), (1806, 757), (1811, 769), (1897, 795), (2001, 799), (2035, 814), (2035, 838), (2001, 862), (1939, 860), (1856, 843), (1820, 838), (1783, 877), (1742, 903), (1700, 901), (1638, 877), (1597, 895), (1514, 895), (1452, 877), (1415, 849), (1348, 862), (1275, 843), (1234, 815)]); L=poly([(50,180),(230,230),(250,420),(345,420),(300,530),(268,650),(180,640),(60,300)])
HANDS=[(R,(1660,800),(1.4,)),(L,(215,470),(1.75,))]
def one(n):
    t=n/FPS; gr=sm(np.float32(t),.05,.62); beat=.5+.5*np.cos(2*np.pi*(t+.1)/.3226); on=sm(np.float32(t),.02,.3)
    # hair on the left moves in the wind of the power, the rest rises a little
    hz=np.exp(-(((X-u(1130))/(150*K))**2+((Y-w(470))/(230*K))**2)**2); dx=hz*6*np.sin(2*np.pi*(t/.9)-(Y-w(200))/170)*sm(Y,w(200),w(480)); c=cv2.remap(F,X+dx,Y,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE); a=np.clip(cv2.remap(M,X+dx,Y,cv2.INTER_CUBIC),0,1)
    c=np.clip(c,0,1)*np.float32([1.0,.97,.93]); shade=1-.5*sm(Y,w(860),w(1420)); c*=shade[...,None]; teal=np.float32([.86,.92,.12]); lit=np.zeros((H,W),np.float32); fill=np.zeros((H,W),np.float32); rim=np.zeros((H,W),np.float32)
    for mk,(px,py),(z,) in HANDS:
        s=1+(z-1)*gr+.02*beat*gr; q=1/s; A=np.float32([[q,0,u(px)*(1-q)],[0,q,w(py)*(1-q)]]); big=cv2.warpAffine(cv2.dilate(mk,ell(9)),A,(W,H),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP); big=blur(big,5); big=sm(big,.35,.65); e=np.clip(big-sm(blur(big,9),.62,1.),0,1); fill=np.maximum(fill,big); rim=np.maximum(rim,e); lit=np.maximum(lit,blur(mk,40))
    ins=fill*(.30+.10*beat); al=np.clip(np.maximum(a,on*np.maximum(ins,rim*.8)),0,1); mix=(on*np.clip(ins*.9+rim*.75,0,1))[...,None]; un=np.maximum(al,1e-3)[...,None]
    tc=teal*(.8+.35*rim[...,None])+rim[...,None]*np.float32([.12,.12,.45]); pre=c*a[...,None]*(1-mix)+tc*np.maximum(mix,0)*1.0; pre+=(a*lit*.22*on)[...,None]*np.float32([.7,.75,.1]); col=pre/un
    g=(blur((a>.5).astype(np.float32),24)*.55)[...,None]*teal*(1-al[...,None])+(blur(fill,30)*on*(.55+.2*beat))[...,None]*teal*(1-.55*al[...,None])
    fade=(1-sm(Y,H*.8,H-4)); save("mo6",n,np.clip(col,0,1),al*fade,g*fade[...,None]); return n
if __name__=="__main__":
    with Pool(4) as p: print(len(p.map(one,range(N))),W,H)
