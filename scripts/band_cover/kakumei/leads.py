"""Okarun and the Evil Eye in their changed looks, for ghosts.py, and the tools momo.py and aira.py share.      usage: leads.py WORK_FOLDER okarun evil
okarun  an4/ok5: drawings of the opening cut out with BiRefNet; what the mask took from the background goes by its colour, dark strands inside the hair stay
evil    an4/ev5: an official still cut out the same way; the crown the picture cuts off is drawn on, hair and earrings sway, the third eye beats"""
import cv2,numpy as np,os,sys
sm=lambda v,a,b:(lambda x:x*x*(3-2*x))(np.clip((v-a)/(b-a),0,1)); blur=lambda v,s:cv2.GaussianBlur(v,(0,0),s)
def comp(m,least,t=.4): n,L,st,_=cv2.connectedComponentsWithStats((m>t).astype(np.uint8)); ok=np.isin(L,[i for i in range(1,n) if st[i,4]>=least]); return m*cv2.dilate(ok.astype(np.uint8),np.ones((5,5)))
def largest(m,t=.4): n,L,st,_=cv2.connectedComponentsWithStats((m>t).astype(np.uint8)); return m*cv2.dilate((L==1+int(np.argmax(st[1:,4]))).astype(np.uint8),np.ones((5,5)))
def ell(k): return cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))
def save(d,n,c,a,g): os.makedirs("gh/"+d,exist_ok=True); cv2.imwrite(f"gh/{d}/c_{n:03d}.png",(np.clip(np.dstack([c*a[...,None],a]),0,1)*255+.5).astype(np.uint8)); cv2.imwrite(f"gh/{d}/g_{n:03d}.png",(np.clip(g,0,1)*255+.5).astype(np.uint8))


def hairarea(n,sh):  # inside of the hair, where its dark strands have the colour of the background
    L,R=((240,240,247,262,285),(515,512,503,482,470)) if n<2 else ((242,242,247,262,285),(512,512,505,482,470)) if n==2 else ((215,226,250,272,290),(530,530,515,488,470)) if n==3 else ((210,222,236,262,290),(522,526,512,482,470)); y=(0,60,105,140,172) if n!=2 else (0,70,115,150,182); P=[*zip(L,y),*list(zip(R,y))[::-1]]; z=np.zeros(sh,np.uint8); cv2.fillPoly(z,[np.int32(np.float32(P)*sh[1]/765)],1); return z>0
def okarun(n):
    f=cv2.imread(f"an4/ok5/f_{n:03d}.png").astype(np.float32)/255; m=cv2.imread(f"an4/ok5/m_{n:03d}.png",0).astype(np.float32)/255; g=blur(f,1.6); r=g[...,1]/np.maximum(g[...,0],.04); core=(((r>.33)&(g[...,1]>.03))|(g[...,2]>np.maximum(.2,g[...,0]*.95)))&(m>.5); core=cv2.morphologyEx(core.astype(np.uint8),cv2.MORPH_OPEN,ell(5)); core=cv2.morphologyEx(cv2.copyMakeBorder(core,60,60,60,60,cv2.BORDER_REPLICATE),cv2.MORPH_CLOSE,ell(41))[60:-60,60:-60]; core=largest(core.astype(np.float32)); core=(core>.5).astype(np.uint8); core|=(hairarea(n,m.shape)&(m>.4)).astype(np.uint8); core=cv2.dilate(core,ell(5)); return f,np.minimum(blur(cv2.erode(m,np.ones((3,3))),.8),blur(core.astype(np.float32),1.6))
def shine(N=6):
    """Okarun's drawings with the shine round them, all heads three quarters of the way to the same place (the fourth drawing lacks an arm)."""
    for n in range(N):
        f,m=okarun(n); q=2136/765; ex,ey=((372,243),(372,243),(380,255),(0,0),(385,242),(385,242))[n]; A=np.float32([[1,0,(372-ex)*q*.75],[0,1,(243-ey)*q*.75]])
        f,m=[cv2.warpAffine(v,A,v.shape[1::-1],flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE) for v in (f,m)]; m=np.clip(m,0,1); rim=np.float32([.62,.16,.72])
        g=(blur((m>.5).astype(np.float32),26)[...,None]*rim+blur(m*0,40)[...,None]*rim*.9)*(1-m[...,None])+blur(sm(f[...,2]-f[...,1],.55,.8)*m,16)[...,None]*np.float32([.1,.08,1.])*.6
        fade=1-sm(np.arange(m.shape[0],dtype=np.float32)/m.shape[0],.97,1)[:,None]; save("ok5",n,np.clip(f*np.float32([1.16,1.22,1.24]),0,1),m*fade,g*fade[...,None])


def evil(count=33,fps=15):
    f=cv2.imread("an4/ev5/f_000.png").astype(np.float32)/255; m=cv2.imread("an4/ev5/m_000.png",0).astype(np.float32)/255; f=f[:1072]; m=m[:1072]; m=largest(blur(cv2.erode(m,np.ones((3,3))),.8)); H,W0=m.shape; UP=150
    # the crown of his head, cut off by the film's top edge: its colours go on upwards inside a drawn outline
    row=np.where(m[2:8].min(0)>.5)[0]; a,b=int(row[0]),int(row[-1]); print("crown",a,b); SH=np.float32([(0,0),(.035,.28),(.09,.5),(.16,.68),(.24,.82),(.29,1.04),(.35,.94),(.43,1.0),(.49,1.26),(.545,1.0),(.63,.96),(.70,1.05),(.76,.76),(.86,.52),(.94,.26),(1,0)]); hh=108
    v=np.arange(UP,0,-1,np.float32)[:,None]; mx=np.clip(np.arange(W0,dtype=np.float32)[None]+(a+(b-a)*.5-np.arange(W0,dtype=np.float32)[None])*(1-1/np.maximum(.3,1-(v/170)**1.6))*1.0,a+6,b-6).astype(np.float32); top=f[3:7].mean(0); G=np.vstack([cv2.remap(top[None],mx,np.zeros_like(mx),cv2.INTER_LINEAR),f]); M=np.vstack([np.zeros((UP,W0),np.float32),m]); P=np.c_[a+SH[:,0]*(b-a),UP+4-SH[:,1]*hh]; P=np.vstack([P,[b,UP+14],[a,UP+14]]); o=np.zeros(M.shape,np.uint8); cv2.fillPoly(o,[np.int32(P*16)],255,cv2.LINE_AA,4); o=o.astype(np.float32)/255; ln=np.zeros(M.shape,np.uint8); cv2.polylines(ln,[np.int32(P[:len(SH)]*16)],False,255,3,cv2.LINE_AA,4); ln=(ln.astype(np.float32)/255)[...,None]; G=G*(1-ln*.75)+ln*.75*np.float32([.30,.12,.16]); M=np.maximum(M,o)
    PAD=90; G=cv2.copyMakeBorder(G,0,0,PAD,PAD,cv2.BORDER_REPLICATE); M=cv2.copyMakeBorder(M,0,0,PAD,PAD,cv2.BORDER_CONSTANT); H,W=M.shape; Y,X=np.mgrid[:H,:W].astype(np.float32); u=lambda x:x*1920/1100+PAD; w=lambda y:y*1920/1100+UP
    th=np.exp(-(((X-u(618))/72)**2+((Y-w(232))/150)**2)**2); eyes=sum(np.exp(-(((X-u(x))/34)**2+((Y-w(y))/30)**2)**2) for x,y in ((502,309),(661,323))); hue=sm(G[...,2]-G[...,1],.12,.4)
    hair=(np.exp(-(((X-u(575))/(u(840)-u(575)))**2+((Y-w(150))/330)**2)**3))*(1-sm(np.exp(-(((X-u(590))/300)**2+((Y-w(330))/250)**2)),.35,.8)); body=(M>.5).astype(np.float32); g0=blur(body,30)
    for n in range(count):
        t=n/fps; ph=2*np.pi*t/1.5; edge=np.clip(np.hypot((X-u(600))/470,(Y-w(260))/420),0,1.4)**2; dx=hair*edge*(9*np.sin(ph+Y*.010+X*.004)+4*np.sin(2.1*ph+X*.013)); dy=hair*edge*5*np.cos(ph*1.1+X*.008)
        for cx,x0,side in ((413,392,0),(721,700,1)): e=np.clip(Y-w(362),0,None); near=np.clip(1-(np.abs(X-u(cx)-e*.03*(1-side))-34)/40,0,1); near=near*near*(3-2*near); dx+=near*e*(.055*np.sin(2*np.pi*t/1.25+side*.6))
        c=cv2.remap(G,X-dx.astype(np.float32),Y-dy.astype(np.float32),cv2.INTER_CUBIC); k=cv2.remap(M,X-dx.astype(np.float32),Y-dy.astype(np.float32),cv2.INTER_LINEAR); on=.6+.4*np.sin(2*np.pi*t/1.29-1); flash=max(0,1-t/.2)
        c=c*np.float32([1.10,1.12,1.16]); c+=(th*hue)[...,None]*np.float32([.25,.12,.28])*(on*.8+flash)+(eyes*hue)[...,None]*np.float32([.2,.14,.25])*(on+flash); c+=flash*.35*np.float32([1.,.55,.9])*k[...,None]
        g=g0[...,None]*np.float32([.95,.28,.62])*(.6+.7*flash)*(1-k[...,None])+blur(th,60)[...,None]*np.float32([.95,.3,.95])*(.22+.2*on+.4*flash)+blur(eyes,24)[...,None]*np.float32([.9,.3,1.])*.25*on; fade=sm(H-Y,0,250)*sm(X,PAD,PAD+190)*sm(W-X,PAD,PAD+190); save("evil3",n,np.clip(c,0,1),k*fade,g*fade[...,None])


if __name__=="__main__":
    os.chdir(sys.argv[1])
    for a in sys.argv[2:]: {"okarun":shine,"evil":evil}[a](); print(a)
