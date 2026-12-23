# Build the closing logo screen for メガネを外して (1080x1920, 88 frames), used as a full-frame overlay.
# usage: megane_end_card.py WORKDIR A|B   -> clip_A.mp4 / clip_B.mp4 in the current folder
#   A: song logo from the MV opening (8.36 s; the same screen at the end of the MV is covered by YouTube cards)
#      on a matching pop background drawn here, because the source is landscape
#   B: anime logo screen from the TV opening (10.55 s) floating on black
# WORKDIR/work3 must hold mv_rot.mp4 and a4_crop.mp4 (not in the repo).
import sys,subprocess,cv2,numpy as np
S,which=sys.argv[1:3]; W,H,N=1080,1920,88
def frames(src,ss,vf,w,h,n):
    p=subprocess.run(["ffmpeg","-nostdin","-v","error","-ss",str(ss),"-i",src,"-vf",vf,"-frames:v",str(n),"-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
    return np.frombuffer(p,np.uint8).reshape(-1,h,w,3)
def sm(a): a=np.clip(a,0,1); return a*a*(3-2*a)
enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r","30","-i","-","-c:v","libx264","-crf","12","-preset","veryfast","-pix_fmt","yuv420p",f"clip_{which}.mp4"],stdin=subprocess.PIPE)
if which=="A":   # song logo from the MV on a matching pop background
    cw,ch=560,436; w,h=W,int(W*ch/cw)//2*2
    fr=frames(S+"/work3/mv_rot.mp4",8.36,f"crop={cw}:{ch}:112:2,scale={w}:{h}:flags=lanczos,unsharp=5:5:0.6,fps=30",w,h,N)
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32); y0=(H-h)//2-40
    edge=np.median(np.concatenate([fr[:,3:12].reshape(-1,3),fr[:,-12:-3].reshape(-1,3)]),0); print("edge colour",edge,len(fr))
    r=np.hypot((xx-W/2)/W,(yy-H/2)/H*1.3); bg=np.float32(edge)[None,None]+(0.45-r)[...,None]*np.float32([10,26,14])
    dots=(((xx%14-7)**2+(yy%14-7)**2)<6)|((((xx+7)%14-7)**2+((yy+7)%14-7)**2)<6); bg=bg-dots[...,None]*np.float32([4,12,6]); bg=np.clip(bg,0,255)
    m=sm(np.minimum(np.arange(h)/110,(h-1-np.arange(h))/110))[:,None,None].astype(np.float32)
    def circ(im,cx,cy,rad,c1,c2,kind):
        x,y=int(cx-rad)-2,int(cy-rad)-2; n=2*rad+4; ya,yb,xa,xb=max(0,y),min(H,y+n),max(0,x),min(W,x+n)
        if ya>=yb or xa>=xb: return
        Y,X=np.mgrid[ya:yb,xa:xb].astype(np.float32); a=np.clip(rad-np.hypot(X-cx,Y-cy),0,1)[...,None]
        k=(((X+Y)%44)<20) if kind=="s" else (np.hypot((X-cx)%84-42,(Y-cy)%84-42)<24)
        im[ya:yb,xa:xb]=im[ya:yb,xa:xb]*(1-a)+np.where(k[...,None],np.float32(c2),np.float32(c1))*a
    def bar(im,x,y,L,c): 
        o=im.astype(np.uint8).copy(); cv2.line(o,(int(x),int(y)),(int(x+L),int(y-L)),c,46,cv2.LINE_AA); im[:]=o
    def star(im,x,y,r,c,rot):
        p=np.array([[x+(r if i%2==0 else r*.48)*np.sin(rot+i*np.pi/5),y-(r if i%2==0 else r*.48)*np.cos(rot+i*np.pi/5)] for i in range(10)],np.float32)
        o=im.astype(np.uint8).copy(); cv2.fillPoly(o,[(p*16).astype(np.int32)],c,cv2.LINE_AA,4); im[:]=o
    for i in range(N):
        t=i/30; im=bg.copy()
        bar(im,-60+t*46,430-t*46,330,(214,20,238)); bar(im,700-t*40,1900+t*40,420,(178,255,24))
        circ(im,905-t*30,215+t*24,150,(214,196,60),(196,226,100),"s"); circ(im,170+t*34,1640-t*26,175,(88,150,246),(140,84,240),"d"); circ(im,840+t*12,1500+t*20,84,(240,120,214),(228,150,232),"s")
        for x,y,q,c in ((250,150,34,(150,60,238)),(560,300,24,(220,170,90)),(690,1700,34,(150,60,238)),(420,1480,24,(220,140,190)),(980,1720,26,(220,170,90))): star(im,x+t*10,y-t*16,q,c,t*.5+x)
        f=fr[min(i,len(fr)-1)].astype(np.float32); im[y0:y0+h]=im[y0:y0+h]*(1-m)+f*m
        z=1+.05*t/2.9; M=np.float32([[z,0,W/2*(1-z)],[0,z,H/2*(1-z)]]); im=cv2.warpAffine(np.clip(im,0,255).astype(np.uint8),M,(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        enc.stdin.write(im.tobytes())
else:            # anime logo screen from the opening, floating on black
    fr=frames(S+"/work3/a4_crop.mp4",10.55,"crop=548:205:20:18,scale=1096:410:flags=lanczos,unsharp=5:5:0.6,fps=30",1096,410,N); print(len(fr))
    yv=np.minimum(np.arange(410)/40,(409-np.arange(410))/16); xv=np.minimum(np.arange(1096)/26,(1095-np.arange(1096))/26); m=(sm(yv)[:,None]*sm(xv)[None])[...,None].astype(np.float32)
    for i in range(N):
        z=.90+.085*i/N; M=np.float32([[z,0,W/2-548*z],[0,z,930-205*z]])
        enc.stdin.write(cv2.warpAffine((fr[min(i,len(fr)-1)]*m).astype(np.uint8),M,(W,H),flags=cv2.INTER_LINEAR).tobytes())
enc.stdin.close(); enc.wait()
