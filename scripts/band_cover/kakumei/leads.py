"""The Evil Eye for ghosts.py, and the tools momo.py, okarun.py and aira.py share.      usage: leads.py WORK_FOLDER
an4/ev5: an official still cut out with BiRefNet; the crown the picture cuts off is drawn on, hair and earrings sway, the third eye beats"""
import cv2,numpy as np,os,sys
sm=lambda v,a,b:(lambda x:x*x*(3-2*x))(np.clip((v-a)/(b-a),0,1)); blur=lambda v,s:cv2.GaussianBlur(v,(0,0),s)
def comp(m,least,t=.4): n,L,st,_=cv2.connectedComponentsWithStats((m>t).astype(np.uint8)); ok=np.isin(L,[i for i in range(1,n) if st[i,4]>=least]); return m*cv2.dilate(ok.astype(np.uint8),np.ones((5,5)))
def largest(m,t=.4): n,L,st,_=cv2.connectedComponentsWithStats((m>t).astype(np.uint8)); return m*cv2.dilate((L==1+int(np.argmax(st[1:,4]))).astype(np.uint8),np.ones((5,5)))
def ell(k): return cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(k,k))
def save(d,n,c,a,g): os.makedirs("gh/"+d,exist_ok=True); cv2.imwrite(f"gh/{d}/c_{n:03d}.png",(np.clip(np.dstack([c*a[...,None],a]),0,1)*255+.5).astype(np.uint8)); cv2.imwrite(f"gh/{d}/g_{n:03d}.png",(np.clip(g,0,1)*255+.5).astype(np.uint8))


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
    evil()
