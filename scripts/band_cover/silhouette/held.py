"""held.py PLAN.json : run it before a preview goes out. For every stretch of the plan: does the clip run out (its last picture would be held), and how long does it stand still?"""
import json,cv2,sys,functools
import numpy as np
P=json.load(open(sys.argv[1])); FPS=30
@functools.lru_cache(None)
def diffs(f):
    c=cv2.VideoCapture(f); o=[]; p=None
    while c.grab():
        x=cv2.resize(cv2.cvtColor(c.retrieve()[1],6),(480,270) if c.get(3)>c.get(4) else (270,480),interpolation=3).astype(np.int16); o.append(0 if p is None else float((abs(x-p)>10).mean()*100)); p=x
    return o
def look(name,f,first,k0,k1,t0):
    n=int(cv2.VideoCapture(f).get(7)); a,b=k0-first,k1-first; over=max(0,b-(n-1))
    s=''
    if n<1000:
        d=diffs(f)[max(a,0)+1:min(b,n-1)+1]; run=best=0; at=0
        for i,v in enumerate(d):
            run=run+1 if v<.6 else 0
            if run>best: best,at=run,i-run+1
        s=f'longest still {best/30:.2f}s from {t0+at/30:.2f}; pictures that move {sum(v>=.6 for v in d)}/{len(d)}'
    print(f'{t0:6.2f}-{t0+(k1-k0)/30:6.2f} {name:8s}', f'RUNS OUT by {over/30:.2f}s' if over>1 else '', s)
S=P['shots']
for i,(t,n,o) in enumerate(S):
    e=S[i+1][0] if i+1<len(S) else P['title']['last']
    c=P['clips'][n]; f,first=(c[0],0) if isinstance(c[0],str) else c[0]; off=c[2]
    if n!='B': look(n,f,first,round((t+off)*FPS),round((e+off)*FPS)-1,t)
for D in P['drawn']:
    for i,p in enumerate(D['play']):
        e=D['play'][i+1][0] if i+1<len(D['play']) else D['to']; f=p[1]; look(f.split('/')[-1][:-4],f,0,round(p[2]*30),round((p[2]+e-p[0])*30)-1,p[0])
for D in P['duo']:
    for c in D['cells']:
        for i,p in enumerate(c['play']):
            e=c['play'][i+1][0] if i+1<len(c['play']) else D['to']; f,first=(p[1],0) if isinstance(p[1],str) else p[1]
            if 'B.mp4' not in f: look('*'+f.split('/')[-1][:-4],f,first,round(p[2]*30),round((p[2]+e-p[0])*30)-1,p[0])
