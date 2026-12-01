import json
P='/home/user/VideoStudio/remotion/src/clip1.json'
d=json.load(open(P));T=37.94   # 「嘛」講完、「所以」開口
for c in d['subs']:
    if c['text']=='也是因為怕嘛。': c['e']=T
    if c['text']=='所以其實你會發現': c['o']=T
sc=d['scenes'][4];delta=sc['o']-T
print('scene4 old o',sc['o'],'->',T)
sc['o']=T;sc['nosnap']=True
d['scenes'][3]['e']=T
v=sc['vis']
for k in ('a1','a2'):
    if v.get(k) is not None: v[k]=round(max(0,v[k]+delta),3)
v['a1']=round(40.78+0.12-T,3);v['a2']=round(41.76+0.12-T,3)
json.dump(d,open(P,'w'),ensure_ascii=False,indent=1)
print(v,[ (c['o'],c['e'],c['text']) for c in d['subs'] if 36<c['o']<41])
