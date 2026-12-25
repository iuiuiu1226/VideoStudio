# usage: anime_cuts.py (in the folder with user.json)
# picture changes inside each anime stretch: frames used, and where the clip itself cuts
import cv2,json,numpy as np
d=json.load(open("user.json")); C={}
for p in d["anime"]:
    for f,st,du,fx,zo in p["segs"]:
        if f not in C:
            c=cv2.VideoCapture(f); F=[]
            while 1:
                ok,x=c.read()
                if not ok: break
                F.append(cv2.resize(x,(96,45),interpolation=cv2.INTER_AREA).astype(np.int16))
            C[f]=np.abs(np.diff(np.array(F),axis=0)).mean((1,2,3))
        e=C[f]; a,b=round(st*30),round((st+du)*30)-1; m=[(i+1,round(float(e[i]))) for i in range(len(e)) if e[i]>15]; bad=[x for x in m if a<x[0]<=b]
        print("%5.2f %-7s uses frames %d-%d of %d, clip cuts at %s %s"%(p["at"],f.split("/")[-1][:-4],a,b,len(e)+1,m,"<<< INSIDE %s"%bad if bad else ""))
