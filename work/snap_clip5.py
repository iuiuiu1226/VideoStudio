import json, re, subprocess, sys
S='/tmp/claude-0/-home-user-VideoStudio/f41d6d9c-d2c8-5258-a83d-f961c4607f8b/scratchpad/'
cut=sys.argv[1]                       # 剪好的來源片段（成片時間 0 = 檔案開頭）
d=json.load(open(S+'clip5_plan.json'))
r=subprocess.run(['ffmpeg','-nostdin','-i',cut,'-vn','-af','silencedetect=noise=-36dB:d=0.08','-f','null','-'],capture_output=True,text=True).stderr
onsets=[float(m.group(1)) for m in re.finditer(r'silence_end: ([\d.]+)',r)]
TOL=0.45
DELAY=0.0   # 動畫比講者說到的詞晚一點點出現，避免搶拍
def snap(t):
    near=[x for x in onsets if abs(x-t)<=TOL]
    return min(near,key=lambda x:abs(x-t)) if near else t
# 字幕卡：對準講者開口
subs=d['subs'];moved=[]
for i,c in enumerate(subs):
    o=snap(c['o']);moved.append(round(o-c['o'],2));c['o']=round(o,3)
for i,c in enumerate(subs):
    nxt=subs[i+1]['o'] if i+1<len(subs) else d['total']
    c['e']=round(min(nxt,c['e']+0.8),3)       # 字幕卡之間不留空白（除非講者真的停很久）
    if c['e']<=c['o']: c['e']=round(c['o']+0.5,3)
# 動畫觸發點與場景切換：先換成絕對時間、對準開口瞬間，再換回場景內的相對時間
KEYS=('hi','gap','mk','lo','a1','a2','a3','a4','a5','apart','anx','q1','q2')
abs_trig=[]
for sc in d['scenes']:
    v=sc['vis'];t={}
    for k in KEYS:
        if v.get(k) is not None: t[k]=sc['o']+v[k]+DELAY
    if 'at' in v: t['at']=[sc['o']+x+DELAY for x in v['at']]
    abs_trig.append(t)
for i,sc in enumerate(d['scenes']):
    if i>0 and not sc.get('nosnap'):
        near=min(subs,key=lambda c:abs(c['o']-sc['o']))
        sc['o']=round(near['o'] if abs(near['o']-sc['o'])<0.6 else snap(sc['o']),3)   # 場景切換對齊字幕卡
for i,sc in enumerate(d['scenes']):
    sc['e']=d['scenes'][i+1]['o'] if i+1<len(d['scenes']) else sc['e']
    v=sc['vis'];t=abs_trig[i]
    for k in KEYS:
        if k in t: v[k]=round(max(0,t[k]-sc['o']),3)
    if 'at' in t: v['at']=[round(max(0,x-sc['o']),3) for x in t['at']]
json.dump(d,open('/home/user/VideoStudio/remotion/src/clip5.json','w'),ensure_ascii=False,indent=1)
print('字幕卡平均位移 %+.2f 秒'%(sum(moved)/len(moved)))
