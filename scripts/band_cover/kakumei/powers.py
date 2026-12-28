"""The two figures drawn with their powers, for ghosts.py.      usage: powers.py WORK_FOLDER
WORK_FOLDER/an4/NAME: f_000.png (drawing) and m_000.png (which part is the figure), one pair a drawing:
  pw2  Momo casting her power, 24 drawings of the first season's opening; the credits printed beside her are taken off her fingers
  jiji JIJI as he is, f_007 and m_007 only: his head out of the first season's opening (57.2 s); neck, collar and shoulders are drawn after it
  ev2  the Evil Eye from below, 12 drawings
written: gh/pw2 (24), gh/evil1 (12: JIJI as he is, the third eye opens, his hair turns white), gh/evil2 (12 drawings, then two brighter ones for the moment it cuts in)."""
import cv2, numpy as np, os, sys

os.chdir(sys.argv[1]); sm = lambda v, a, b: (lambda x: x * x * (3 - 2 * x))(np.clip((v - a) / (b - a), 0, 1)); blur = lambda v, s: cv2.GaussianBlur(v, (0, 0), s)
TEAL, VIO, PINK = np.float32([.95, .9, .12]), np.float32([.95, .28, .62]), np.float32([.95, .45, 1.])
for d in ("pw2", "evil1", "evil2"): os.makedirs("gh/" + d, exist_ok=True)


def keep(m, least): n, L, st, _ = cv2.connectedComponentsWithStats((m > .4).astype(np.uint8)); ok = np.isin(L, [i for i in range(1, n) if st[i, 4] >= least]); return m * cv2.dilate(ok.astype(np.uint8), np.ones((5, 5)))


def save(d, n, c, a, g): cv2.imwrite(f"gh/{d}/c_{n:03d}.png", (np.clip(np.dstack([c * a[..., None], a]), 0, 1) * 255 + .5).astype(np.uint8)); cv2.imwrite(f"gh/{d}/g_{n:03d}.png", (np.clip(g, 0, 1) * 255 + .5).astype(np.uint8))


def low(h): return (1 - sm(np.arange(h, dtype=np.float32) / h, .84, 1))[:, None]


# ---------------------------------------------------------------- Momo
for n in range(24):
    f=cv2.imread(f"an4/pw2/f_{n:03d}.png").astype(np.float32)/255; m=cv2.imread(f"an4/pw2/m_{n:03d}.png",0).astype(np.float32)/255; H,W=m.shape; X=np.arange(W)/W
    word=((f.min(2)>.55)&((X>.82)|(X<.3))[None]).astype(np.uint8); m*=1-blur(cv2.dilate(word,np.ones((13,13))).astype(np.float32),2); m=blur(cv2.erode(m,np.ones((3,3))),.8)*(keep(m,20000)>0); q=low(H)*(1-sm(X.astype(np.float32),.965,1))[None]; body=(m>.5).astype(np.float32); hand=sm(f[...,1]*.5+f[...,0]*.5,.72,.92)*m
    g=(blur(body,24)*.5+blur(hand,55)*.9)[...,None]*TEAL*(1-m[...,None])*q[...,None]; save("pw2",n,np.clip(f*1.04+hand[...,None]*np.float32([.1,.1,.06]),0,1),m*q,g)
# ---------------------------------------------------------------- the Evil Eye: one head out of two pictures of the same drawing (2 is lit and close but its hair is cut off by the film's top edge, 1 has all of it)
rd=lambda n:(cv2.imread(f"an4/ev1/f_{n:03d}.png"),cv2.imread(f"an4/ev1/m_{n:03d}.png",0)); (a,ma),(b,mb)=rd(1),rd(2); P=150
g=lambda x:cv2.createCLAHE(3,(8,8)).apply(cv2.cvtColor(x,cv2.COLOR_BGR2GRAY)); s=cv2.SIFT_create(6000); ka,da=s.detectAndCompute(g(a),(ma>128).astype(np.uint8)*255); kb,db=s.detectAndCompute(g(b),(mb>128).astype(np.uint8)*255)
m=[p for p,q in cv2.BFMatcher().knnMatch(da,db,k=2) if p.distance<.75*q.distance]; M,inl=cv2.estimateAffinePartial2D(np.float32([ka[x.queryIdx].pt for x in m]),np.float32([kb[x.trainIdx].pt for x in m]),ransacReprojThreshold=3); print(len(m),int(inl.sum()),M.round(3).tolist())
H,W=b.shape[:2]; M[1,2]+=P; sz=(W+200,H+P); A=cv2.warpAffine(a,M,sz,flags=cv2.INTER_CUBIC).astype(np.float32); MA=cv2.warpAffine(ma,M,sz).astype(np.float32)/255; B=np.zeros((H+P,W+200,3),np.float32); B[P:,:W]=b; MB=np.zeros((H+P,W+200),np.float32); MB[P:,:W]=mb/255.
# colour of the hair: number 1 brought to number 2, on the strip where both show it
y0=P+20; z=(MA>.95)&(MB>.95); z[:y0]=0; z[y0+260:]=0; X=np.c_[A[z],np.ones(z.sum())]; Y=B[z]; C,_r,_,_=np.linalg.lstsq(X[::7],Y[::7],rcond=None); A2=np.clip(A@C[:3].astype(np.float32)+C[3].astype(np.float32),0,255); print("rest",np.abs(A2[z]-B[z]).mean().round(1))
w=np.clip((np.arange(H+P,dtype=np.float32)-P-12)/50,0,1)[:,None]; F=B*w[...,None]+A2*(1-w[...,None]); K=MB*w+MA*(1-w)
n,L,st,_=cv2.connectedComponentsWithStats((K>.4).astype(np.uint8)); ok=np.isin(L,[i for i in range(1,n) if st[i,4]>3000]); K*=cv2.dilate(ok.astype(np.uint8),np.ones((7,7)))
def pad(x,p=70): return cv2.copyMakeBorder(x,p,p,p,p,cv2.BORDER_CONSTANT)
# 1: JIJI as everyone knows him, turned the other way so that both look in the same direction; a light opens on his forehead and the colours go
f=cv2.imread("an4/jiji/f_007.png"); m=cv2.imread("an4/jiji/m_007.png",0).astype(np.float32)/255; m[:,:1345]=0; m=keep(blur(cv2.erode(m,np.ones((3,3))),.8),20000); F=pad(f[:,1300:2136][:,::-1].copy(),90).astype(np.float32)/255; K=pad(m[:,1300:2136][:,::-1].copy(),90); H,W=K.shape; Y,X=np.mgrid[:H,:W].astype(np.float32); print("jiji",F.shape,[int(v) for v in (np.where(K>.5)[1].min(),np.where(K>.5)[1].max(),np.where(K>.5)[0].min(),np.where(K>.5)[0].max())]); TH=(333,520)
def area(pts,k=1.,dx=0,dy=0): z=np.zeros((H,W),np.uint8); cv2.fillPoly(z,[(np.float32([(x/k+dx,y/k+dy) for x,y in pts])*16).astype(np.int32)],255,cv2.LINE_AA,4); return z.astype(np.float32)/255
back=area([(0,0),(520,0),(520,168),(590,203),(645,262),(682,335),(697,430),(688,510),(664,590),(650,655),(740,760),(740,1100),(0,1100)],.8); K*=sm(blur(back,16),.42,.58); B=[(455,300),(480,350),(455,375),(455,410),(430,437),(385,462),(325,500),(275,548),(240,610),(912,610),(908,470),(893,370),(868,305),(838,270),(795,245),(755,198),(735,190),(700,120),(600,120)]; coat=area([(452,434),(500,402),(560,362),(620,326),(690,292),(800,254),(838,270),(868,305),(893,370),(908,470),(912,610),(240,610),(275,548),(325,500),(385,462),(430,437)],1,90,690); K=np.maximum(K,area(B,1,90,690))
q=cv2.medianBlur((F*255).astype(np.uint8),31).astype(np.float32)/255; z=blur(area([(640,470),(720,470),(720,745),(560,800),(560,690),(600,660),(655,640)],.8),3)[...,None]; F=F*(1-z)+q*z
z=coat[...,None]; navy=np.float32([.40,.13,.10])*(1.12-.35*np.clip((Y-1000)/300,0,1))[...,None]; F=F*(1-z)+navy*z; ln=np.zeros((H,W),np.uint8)
for l in ([(430,437),(385,462),(325,500),(275,548),(240,610)],[(452,434),(500,402),(560,362),(620,326),(690,292),(800,254),(838,270),(868,305),(893,370),(908,470),(912,610)],[(436,440),(470,520),(486,610)]): cv2.polylines(ln,[((np.float32(l)+[90,690])*16).astype(np.int32)],False,255,3,cv2.LINE_AA,4)
F*=1-ln[...,None]/255*.85; K*=np.clip((1290-Y)/60,0,1); body=(K>.5).astype(np.float32); gray=F.mean(2,keepdims=True)
skin=sm(blur(F[...,1],1.2),.5,.62); hair=(1-blur(np.maximum(skin,area([(500,560),(560,520),(660,470),(700,700),(740,760),(740,1100),(0,1100),(0,600),(185,600),(225,520)],.8)*sm(Y,620,690)),2))*(1-coat); v=np.clip((gray-.10)/(.33-.10),0,1); pale=(np.float32([.30,.12,.17])*(1-v)+np.float32([.97,.87,1.])*v)*np.clip(v*6+.12,0,1); eye=np.exp(-(((X-TH[0]+.12*(Y-TH[1]))/30)**2+((Y-TH[1])/76)**2)**2)
mask=np.exp(-((Y-655-.03*(X-400))/62)**4)*sm(X,0,1)*(1-hair)          # the dark band over his eyes
for n in range(12):
    p=[0,0,0,.1,.25,.45,.65,.85,1,1,1,1][n]; pulse=[0,0,0,.35,.8,1.2,1.5,1.8,2.1,1.7,1.9,2.4][n]; h=hair[...,None]*p; dim=1-p*np.float32([.2,.62,.45]); c=(F*dim)*(1-h)+pale*h; wh=sm(gray[...,0],.55,.8)*mask; c*=1-.6*p*(mask*(1-wh))[...,None]; c=np.clip(c,0,1)*(1-eye[...,None]*min(1,pulse))+eye[...,None]*np.minimum(1,pulse)*(np.float32([.72,.18,.92])+(eye[...,None]**6)*np.float32([.28,.6,.08])); c+=blur(eye,40)[...,None]*(np.float32([-.05,-.5,-.02])*p+PINK*.3*(1-p))*min(pulse,1.6)
    g=blur(body,26)[...,None]*VIO*(.4+.4*p)*(1-K[...,None])*np.clip((1230-Y)/120,0,1)[...,None]+blur(eye,60)[...,None]*PINK*.3*pulse; save("evil1",n,np.clip(c,0,1),K,g)
# 2: the look from below; the film cuts the hair off, its own strands go on upwards inside a drawn outline
UP=190; SHAPE=np.float32([(0,0),(0.,.2),(.03,.42),(.09,.63),(.17,.79),(.26,.9),(.36,.95),(.47,.96),(.62,1.),(.565,.86),(.79,.86),(.72,.70),(.95,.68),(.88,.5),(1.1,.44),(1.0,.24),(1.03,.1),(1.,0)])
for n in range(12):
    f=cv2.imread(f"an4/ev2/f_{n:03d}.png"); m=cv2.imread(f"an4/ev2/m_{n:03d}.png",0).astype(np.float32)/255; h,w=m.shape; q=w/620
    if n<7: z=np.zeros_like(m); z[:int(100*q),:int((200 if n<3 else 190)*q)]=1; m*=1-blur(z,2)
    else: z=np.zeros_like(m); cv2.circle(z,(int(180*q),int(79*q)),int(25*q),1,-1); m*=1-blur(z,2)
    m=keep(m,20000); row=np.where(m[3:9].min(0)>.5)[0]; row=row[(row>150*q)&(row<540*q)]; cut=np.split(row,np.where(np.diff(row)>12)[0]+1); cut=max(cut,key=len); a,b=cut[0],cut[-1]
    top=f[4:9].mean(0); v=np.arange(UP,0,-1,np.float32)[:,None]; mx=np.clip(np.arange(w,dtype=np.float32)[None]-v*.42,a+4,b-4).astype(np.float32); G=np.vstack([cv2.remap(top[None].astype(np.float32),mx,np.zeros_like(mx),cv2.INTER_LINEAR),f.astype(np.float32)]); M=cv2.copyMakeBorder(m,UP,0,0,0,cv2.BORDER_CONSTANT); P=np.c_[a+SHAPE[:,0]*(b-a),UP+6-SHAPE[:,1]*(UP-24)]; P=np.vstack([P,[b,UP+20],[a,UP+20]]); o=np.zeros((h+UP,w),np.uint8); cv2.fillPoly(o,[np.int32(P*16)],255,cv2.LINE_AA,4); o=o.astype(np.float32)/255
    line=o-cv2.erode(o,np.ones((7,7))); line[UP-4:]=0; G=G.astype(np.float32)/255*(1-line[...,None]*.8)+line[...,None]*.8*np.float32([.36,.14,.28]); M=np.maximum(M,o); M=pad(blur(cv2.erode(M,np.ones((3,3))),.8)); G=pad(G); hh,ww=M.shape
    Y,X=np.mgrid[:hh,:ww].astype(np.float32); th=np.exp(-(((X-70-318*q)/(24*q))**2+((Y-70-UP-(148 if n<6 else 152)*q)/(52*q))**2)**2)*sm(G[...,2]-G[...,1],.08,.3); body=(M>.5).astype(np.float32); fl=[1,0][n>0]
    g=blur(body,30)[...,None]*VIO*.68*(1-M[...,None])+blur(th,46)[...,None]*PINK*.26; save("evil2",n,np.clip(G*1.04+blur(th,14)[...,None]*PINK*.05,0,1),M,g)
    if n==0: save("evil2",12,np.clip(G*1.3+.28*M[...,None]*PINK,0,1),M,np.clip(g*1.8+blur(body,60)[...,None]*PINK*.45,0,1)); save("evil2",13,np.clip(G*1.15+.12*M[...,None]*PINK,0,1),M,g*1.4)
