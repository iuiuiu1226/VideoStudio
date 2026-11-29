import json, re, subprocess, sys
S='/tmp/claude-0/-home-user-VideoStudio/f41d6d9c-d2c8-5258-a83d-f961c4607f8b/scratchpad/'
cut=sys.argv[1]                       # 剪好的來源片段（成片時間 0 = 檔案開頭）
d=json.load(open(S+'clip1_plan.json'))
r=subprocess.run(['ffmpeg','-nostdin','-i',cut,'-vn','-af','silencedetect=noise=-36dB:d=0.08','-f','null','-'],capture_output=True,text=True).stderr
onsets=[float(m.group(1)) for m in re.finditer(r'silence_end: ([\d.]+)',r)]
TOL=0.45
def snap(t):
    near=[x for x in onsets if abs(x-t)<=TOL]
    return min(near,key=lambda x:abs(x-t)) if near else t
# 字幕卡：對準講者開口
subs=d['subs'];moved=[]
for i,c in enumerate(subs):
    o=snap(c['o']);moved.append(round(o-c['o'],2));c['o']=round(o,3)
for i,c in enumerate(subs):
    nxt=subs[i+1]['o'] if i+1<len(subs) else d['total']
    c['e']=round(min(c['e'],nxt) if c['e']>c['o']+0.3 else nxt,3)
    if c['e']<=c['o']: c['e']=round(c['o']+0.5,3)
# 動畫觸發點：用絕對時間對準後，再換回場景內的相對時間
KEYS=('hi','gap','mk','lo','a1','a2','apart','anx','q1','q2')
for sc in d['scenes']:
    v=sc['vis']
    for k in KEYS:
        if v.get(k) is not None: v[k]=round(snap(sc['o']+v[k])-sc['o'],3)
    if 'at' in v: v['at']=[round(snap(sc['o']+x)-sc['o'],3) for x in v['at']]
json.dump(d,open('/home/user/VideoStudio/remotion/src/clip1.json','w'),ensure_ascii=False,indent=1)
print('字幕卡平均位移 %+.2f 秒；位移：'%(sum(moved)/len(moved)),moved)
