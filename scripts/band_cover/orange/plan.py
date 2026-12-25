import json, sys
S = sys.argv[1]  # work folder: a/ (camera sound, tracks), w/ (4K working clips)
C={"A":12,"B1":169,"B2":179,"B3":189,"B4":199,"C1":230,"C2":239}; clips={k:[f"{S}/w/{k}.mp4",v] for k,v in C.items()}
def plan(name,first_end,chorus):
    snd=[[13.005,first_end,0],[chorus,205.018,0],[231.375,239.93,0],[243.35,247.28,4]]; T=[0]
    for a,b,_ in snd: T.append(T[-1]+b-a)
    o=lambda c: next(T[i]+c-a for i,(a,b,_) in enumerate(snd) if a<=c<=b); f=lambda t: round(t*30)/30
    s=[[0,13.005,{}],[7.8,None,{}]]
    s+=[[f(o(177.416 if name=="long" else 184.6)),None,{"zoom":1.45,"track":S+"/a/tr2.npy","dx":-.05,"dy":.24,"smooth":.5}],[f(o(182.2)),None,{}]] if name=="long" else []
    s+=[[f(o(193.75)),14.50,{"zoom":1.55,"cx":.72,"cy":.34,"bw":1}],[f(o(194.60)),194.60,{"zoom":[[203.45,1.9],[204.15,1.0]],"cx":.5,"cy":.5,"follow":[[203.45,1],[204.15,0]],"track":S+"/a/tr1.npy","dx":.165,"dy":.095,"smooth":.35}]]
    s+=[[f(T[2]+2.0),None,{}],[f(T[3]),None,{}]]
    json.dump({"wav":S+"/a/a48.wav","clips":clips,"sound":snd,"shots":s,"crf":17,"preset":"medium","fade_out":.08,"joins":[.03,.18,.3]},open(f"{S}/{name}.json","w"),indent=1); print(name,"total %.2f s"%T[-1],"joins",[round(x,2) for x in T],[(round(x[0],2),x[1]) for x in s])
plan("long",20.805,172.015); plan("short",20.505,181.335)
