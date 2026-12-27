"""Follow the prop box on the stage floor through the close recording: four corners per picture (parts of it), nan where it is out of sight. usage: track_box.py VIDEO OUT.npy TMP_FOLDER
Each stretch starts from one picture and goes both ways with the floor around the box, pulled back onto the first picture's own box where it matches."""
import cv2, json, numpy as np, os, sys

VIDEO, OUT, TMP = sys.argv[1:4]
# time and box (left, right, top, bottom as parts of the picture) read off by eye, then the stretch to follow it in
SEEDS=[(8.0,.536,.64,.732,.797,0,18.7),(23.0,.553,.682,.793,.870,21.8,27),(54.0,.596,.804,.878,.997,50.4,59.95),(100.0,.626,.789,.845,.939,92,111),(122.9,.489,.71,.869,.997,110,126.6),(130.2,.557,.661,.71,.764,126.5,132.99),(60.2,.1,.38,.595,.74,59.95,60.6)]
W,H=720,1280
def frames(a,b):
    v=cv2.VideoCapture(VIDEO); v.set(1,a); o=[]
    for i in range(b-a):
        ok,f=v.read()
        if not ok: break
        o.append(cv2.cvtColor(cv2.resize(f,(W,H),interpolation=cv2.INTER_AREA),cv2.COLOR_BGR2GRAY))
    return o
def run(n):
    t,x0,x1,y0,y1,a,b=SEEDS[n]; s=round(t*30); a=round(a*30); b=round(b*30); lo=min(a,s); F=frames(lo,max(b,s+1)); out={}
    R=np.float32([[x0*W,y0*H],[x1*W,y0*H],[x1*W,y1*H],[x0*W,y1*H]]); ref=F[s-lo]
    lk=dict(winSize=(25,25),maxLevel=4,criteria=(3,30,.01))
    for step in (1,-1):
        q=R.copy(); M=np.float32([[1,0,0],[0,1,0]]); i=s-lo; out[s]=(R.tolist(),1.)
        while 0<=i+step<len(F) and (a<=i+step+lo):
            p=F[i]; c=F[i+step]; m=np.zeros_like(p); w,h=np.ptp(q,0); cx,cy=q.mean(0); r=max(w,h)
            cv2.rectangle(m,(int(cx-r*1.3),int(cy-r*1.1)),(int(cx+r*1.3),int(cy+r*1.1)),255,-1)
            pts=cv2.goodFeaturesToTrack(p,120,.01,5,mask=m); ok=False
            if pts is not None and len(pts)>=8:
                n1,s1,_=cv2.calcOpticalFlowPyrLK(p,c,pts,None,**lk); b1,s2,_=cv2.calcOpticalFlowPyrLK(c,p,n1,None,**lk)
                g=(s1[:,0]==1)&(s2[:,0]==1)&(np.abs(b1-pts).max((1,2))<1.2)
                if g.sum()>=8:
                    D,inl=cv2.estimateAffinePartial2D(pts[g],n1[g],ransacReprojThreshold=2.5)
                    if D is not None and inl.sum()>=6: ok=True
            if not ok: D=np.float64([[1,0,0],[0,1,0]])
            M=(D@np.vstack([M,[0,0,1]])).astype(np.float32); q=cv2.transform(R[None],M)[0]
            # re-anchor: warp the reference to this picture, correct with ECC-like template shift
            sc=0.
            bx,by=q.min(0); ex,ey=q.max(0)
            if 0<bx and ex<W and 0<by and ey<H-2:
                wr=cv2.warpAffine(ref,M,(W,H),flags=cv2.INTER_LINEAR); T=wr[int(by):int(ey),int(bx):int(ex)]
                k=10; Y0,X0=max(int(by)-k,0),max(int(bx)-k,0); A=c[Y0:int(ey)+k,X0:int(ex)+k]
                if T.size and T.shape[0]>12 and T.shape[1]>12 and A.shape[0]>=T.shape[0] and A.shape[1]>=T.shape[1]:
                    res=cv2.matchTemplate(A,T,cv2.TM_CCOEFF_NORMED); _,sc,_,loc=cv2.minMaxLoc(res)
                    if sc>.6:
                        dx,dy=X0+loc[0]-int(bx),Y0+loc[1]-int(by); M[0,2]+=dx*.35; M[1,2]+=dy*.35; q=cv2.transform(R[None],M)[0]
            i+=step; out[i+lo]=(q.tolist(),float(sc))
    json.dump(out,open(TMP + "/trk%d.json" % n,"w")); v=[out[k][1] for k in sorted(out)]; print(n,t,len(out),"match med %.2f low %d%%"%(np.median(v),100*np.mean(np.array(v)<.6)))


if len(sys.argv) > 4: run(int(sys.argv[4])); sys.exit()   # one stretch, to spread them over the cores
for i in range(len(SEEDS)):
    if not os.path.exists(TMP + "/trk%d.json" % i): run(i)
R=[(0,0,18.7),(1,21.9,24.35),(2,50.55,59.95),(6,59.95,60.6),(3,92,110.9),(4,110.9,126.55),(5,126.55,133.1)]
n=int(cv2.VideoCapture(VIDEO).get(7)); o=np.full((n,4,2),np.nan)
for i,a,b in R:
    d=json.load(open(TMP + "/trk%d.json" % i))
    K=[k for k in range(round(a*30),min(round(b*30),n)) if str(k) in d]; Q=np.array([d[str(k)][0] for k in K]); G=np.exp(-.5*(np.arange(-3,4)/1.)**2); G/=G.sum(); q=np.pad(Q,((3,3),(0,0),(0,0)),mode="edge"); q=sum(g*q[j:j+len(Q)] for j,g in enumerate(G)); mv=np.abs(q-Q).max((1,2)); q[mv>4]=Q[mv>4]; o[K]=q/(720,1280)
np.save(OUT,o); print("pictures with the box",int(np.isfinite(o[:,0,0]).sum()),"of",n)
