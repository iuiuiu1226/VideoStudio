import json
P='/home/user/VideoStudio/remotion/src/clip3.json'
d=json.load(open(P))
def setabs(si,key,t):
    sc=d['scenes'][si];sc['vis'][key]=round(t-sc['o'],3)
D=0.12   # 動畫比開口晚一點點
setabs(1,'a3',9.5+D)      # 「妒忌」圓球：等講者說到「妒」
setabs(4,'q1',39.7+D)     # 「欣賞」
setabs(4,'q2',40.5+D)     # 「建設性表達」
setabs(4,'a1',44.7+D)     # 「看他的優點」字卡：講者說「看他的優點」時（原本掛在下一句，晚了約 1.6 秒）
json.dump(d,open(P,'w'),ensure_ascii=False,indent=1)
for i in (1,4): print(i,d['scenes'][i]['o'],d['scenes'][i]['vis'])
