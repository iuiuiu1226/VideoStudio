"""Drawings four times larger with a model for line art, in tiles; clear edges are enlarged the same way.      usage: enlarge.py IN.png OUT.png RealESRGAN_x4plus_anime_6B.onnx"""
import cv2,numpy as np,onnxruntime as ort,sys
so=ort.SessionOptions(); so.intra_op_num_threads=4; net=ort.InferenceSession(sys.argv[3],so,providers=["CPUExecutionProvider"]); nm=net.get_inputs()[0].name
def up(g,T=192,P=12):
    H,W=g.shape[:2]; o=np.zeros((H*4,W*4,3),np.float32); q=cv2.copyMakeBorder(g,P,P+T,P,P+T,cv2.BORDER_REFLECT)
    for y in range(0,H,T):
        for x in range(0,W,T):
            t=q[y:y+T+2*P,x:x+T+2*P]
            if t.max()-t.min()<2: r=cv2.resize(t,None,fx=4,fy=4).astype(np.float32)/255
            else: r=net.run(None,{nm:(t[...,::-1].astype(np.float32)/255).transpose(2,0,1)[None].copy()})[0][0].transpose(1,2,0)[...,::-1]
            r=r[P*4:(P+T)*4,P*4:(P+T)*4]; h=min(T*4,H*4-y*4); w=min(T*4,W*4-x*4); o[y*4:y*4+h,x*4:x*4+w]=r[:h,:w]
    return (np.clip(o,0,1)*255+.5).astype(np.uint8)
if __name__=="__main__":
    i=cv2.imread(sys.argv[1],-1)
    if i.shape[2]==4:
        a=i[...,3:].astype(np.float32)/255; c=i[...,:3].astype(np.float32); near=cv2.inpaint(i[...,:3],(i[...,3]<250).astype(np.uint8),3,cv2.INPAINT_TELEA).astype(np.float32); c=(c*a+near*(1-a)).astype(np.uint8); cv2.imwrite(sys.argv[2],np.dstack([up(c),up(cv2.cvtColor(i[...,3],cv2.COLOR_GRAY2BGR))[...,1]]))
    else: cv2.imwrite(sys.argv[2],up(i))
