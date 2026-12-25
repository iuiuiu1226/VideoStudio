# follow a point through the viewing copy: track.py t0 x y t1 OUT  (x, y = 0-1 position at t0; follows forwards and backwards by whole-picture motion)
import cv2,numpy as np,sys
t0,x,y,ta,tb=map(float,sys.argv[1:6]); c=cv2.VideoCapture("a/p.mp4"); a,b,m=round(ta*30),round(tb*30),round(t0*30); c.set(1,a); G=[cv2.cvtColor(c.read()[1],6)[:620] for _ in range(b-a+1)]; P={m:np.array([x*540,y*960])}
def step(i,j,p):
    q=cv2.goodFeaturesToTrack(G[i-a],500,.01,6,mask=M(i,p)); r,s,_=cv2.calcOpticalFlowPyrLK(G[i-a],G[j-a],q,None,winSize=(31,31),maxLevel=4); k=s.ravel()==1; A,_=cv2.estimateAffinePartial2D(q[k],r[k],ransacReprojThreshold=2.5); return A@np.array([*p,1])
def M(i,p):
    z=np.zeros_like(G[0]); cv2.rectangle(z,(int(p[0])-230,int(p[1])-230),(int(p[0])+300,int(p[1])+120),255,-1); return z
for i in range(m,b): P[i+1]=step(i,i+1,P[i])
for i in range(m,a,-1): P[i-1]=step(i,i-1,P[i])
r=np.array([[i/30,P[i][0]/540,P[i][1]/960] for i in range(a,b+1)]); np.save(sys.argv[6],r); print(sys.argv[6],[(round(u[0],1),round(u[1],2),round(u[2],2)) for u in r[::15]])
