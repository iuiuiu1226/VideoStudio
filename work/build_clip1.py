import json, re, difflib, subprocess, sys
S='/tmp/claude-0/-home-user-VideoStudio/f41d6d9c-d2c8-5258-a83d-f961c4607f8b/scratchpad/'
W='/home/user/VideoStudio/work/'
rows=json.load(open(W+'sentences_clip1.json'))           # id,t,used,corr,note
small=[s for s in json.load(open(W+'transcript_五種行為.json')) if 689<=s['start']<=927]
words=json.load(open(S+'words_medium.json'))
P=re.compile(r'[\s,，。\.?？!！、「」:：;；]')
norm=lambda t:P.sub('',t)
# --- 對齊：small 句 -> medium 字詞 ---
A=''.join(norm(s['text']) for s in small)
bounds=[];c=0
for s in small:
    n=len(norm(s['text']));bounds.append((c,c+n));c+=n
Bchars=[];Bidx=[]
for i,w in enumerate(words):
    for ch in norm(w['w']): Bchars.append(ch);Bidx.append(i)
B=''.join(Bchars)
sm=difflib.SequenceMatcher(None,A,B,autojunk=False)
amap=[None]*len(A);last=0
for a,b,n in sm.get_matching_blocks():
    for k in range(n): amap[a+k]=b+k
cur=0
for i in range(len(A)):
    if amap[i] is None: amap[i]=cur
    else: cur=amap[i]
idw={}   # id -> list of word indices
for k,(c0,c1) in enumerate(bounds,1):
    if c1<=c0: idw['%03d'%k]=[];continue
    m0,m1=amap[c0],amap[c1-1]
    idw['%03d'%k]=sorted(set(Bidx[m0:m1+1]))
def trim_tail(k,chars):
    ws=idw[k];out=list(ws);n=0
    while out and n<chars:
        n+=len(norm(words[out[-1]]['w']));out.pop()
    idw[k]=out
trim_tail('078',4)   # 你明白嗎
trim_tail('019',2)   # 幹嘛
def trim_head(k,chars):
    ws=idw[k];n=0
    while ws and n<chars:
        n+=len(norm(words[ws[0]]['w']));ws.pop(0)
trim_head('005',1)   # 開頭的「好」
KEEP=[10,11,12,13,6,7,44,41,43,15,17,18,19,20,21,23,25,26,27,28,29,30,31,33,34,51,52,53,54,57,58,60,63,65,67]
KEEPS=['%03d'%k for k in KEEP]
kw=[]   # (id, word idx)
for k in KEEPS:
    for wi in idw[k]: kw.append((k,wi))
# --- 切段 ---
GAP=0.35
pieces=[];cur=None
kset={wi for k,wi in kw}
def pad_s(wi):
    w=words[wi];prev=words[wi-1] if wi>0 else None
    if prev is None: return w['s']-0.10
    if (wi-1) in kset: return max(w['s']-0.10,(prev['e']+w['s'])/2 if w['s']-prev['e']<0.2 else w['s']-0.10)
    return max(w['s']-0.10,prev['e'])+0.06
def pad_e(wi):
    w=words[wi];nxt=words[wi+1] if wi+1<len(words) else None
    if nxt is None: return w['e']+0.14
    if (wi+1) in kset: return min(w['e']+0.14,(w['e']+nxt['s'])/2 if nxt['s']-w['e']<0.28 else w['e']+0.14)
    return max(w['e'],min(w['e']+0.14,nxt['s']-0.03))
for n,(k,wi) in enumerate(kw):
    if cur is not None:
        pw=cur['last']
        contiguous = (wi==pw+1)
        gap=words[wi]['s']-words[pw]['e']
        if contiguous and gap<=GAP:
            cur['e']=pad_e(wi);cur['last']=wi;continue
        pieces.append(cur)
    cur={'s':pad_s(wi),'e':pad_e(wi),'last':wi}
pieces.append(cur)
for p in pieces: del p['last']
# --- 以聲音能量偵測靜音，剪掉段內長停頓（保留約 0.12 秒呼吸） ---
_r=subprocess.run(['ffmpeg','-nostdin','-ss','685','-t','250','-i',S+'audio.wav','-af','silencedetect=noise=-32dB:d=0.28','-f','null','-'],capture_output=True,text=True).stderr
sil=[];_st=None
for l in _r.split('\n'):
    m=re.search(r'silence_start: ([\d.]+)',l)
    if m:_st=float(m.group(1))+685
    m=re.search(r'silence_end: ([\d.]+)',l)
    if m and _st is not None: sil.append((_st,float(m.group(1))+685));_st=None
KEEP_BREATH=0.06
newp=[]
for p in pieces:
    cs=p['s']
    for a,b in sil:
        if a>cs+0.12 and b<p['e']-0.12:
            newp.append({'s':cs,'e':a+KEEP_BREATH}); cs=b-KEEP_BREATH
    newp.append({'s':cs,'e':p['e']})
pieces=newp
KB_LEAD,KB_TAIL=0.08,0.12
trimmed=[]
for p in pieces:
    s_,e_=p['s'],p['e']
    for a_,b_ in sil:
        if a_<=s_<b_ and b_<e_: s_=b_-KB_LEAD          # 起點落在靜音裡 → 移到說話開始處
        if s_<a_<e_<=b_: e_=a_+KB_TAIL                  # 終點落在靜音裡 → 移到說話結束處
        if a_<=s_ and b_>=e_: s_=e_=None;break          # 整段都是靜音 → 丟掉
    if s_ is not None and e_-s_>0.05: trimmed.append({'s':s_,'e':e_})
pieces=trimmed
for p in pieces:
    if 831.6<p['s']<831.8: p['s']=831.50   # 「真實」的「真」字開頭（能量從 831.55 起），避免被剪掉
for i in range(1,len(pieces)):
    if pieces[i-1]['s']<pieces[i]['s']<pieces[i-1]['e']: 
        m=(pieces[i]['s']+pieces[i-1]['e'])/2;pieces[i]['s']=m;pieces[i-1]['e']=m
# 在指定句子後面補自然停頓（畫面定格＋靜音），讓字幕與動畫多停一下
PAUSE_AFTER={}   # 不再使用定格停頓（使用者覺得突兀）
for _k,_h in PAUSE_AFTER.items():
    _e=words[idw[_k][-1]]['e']
    for p in pieces:
        if p['s']-0.01<=_e<=p['e']+0.2: p['hold']=_h;break
    else: print('WARN pause target not found',_k)
off=[];a=0
for p in pieces: off.append(a);a+=p['e']-p['s']+p.get('hold',0)
TOTAL=a
def s2o(t):
    for p,o in zip(pieces,off):
        if p['s']-1e-6<=t<=p['e']+1e-6: return o+(t-p['s'])
    best=min(range(len(pieces)),key=lambda i:min(abs(t-pieces[i]['s']),abs(t-pieces[i]['e'])))
    p=pieces[best];return off[best]+max(0,min(t,p['e'])-p['s'])
# --- 句子的成片時間 ---
sent={}
for k in KEEPS:
    ws=idw[k]
    def _mid_out(wi):
        w=words[wi];m=(w['s']+w['e'])/2
        for p_,o_ in zip(pieces,off):
            if p_['s']-1e-6<=m<=p_['e']+1e-6: return o_+(m-p_['s']),o_,o_+(p_['e']-p_['s']),m
        j=min(range(len(pieces)),key=lambda i:min(abs(m-pieces[i]['s']),abs(m-pieces[i]['e'])))
        p_=pieces[j];mm=min(max(m,p_['s']),p_['e']);return off[j]+(mm-p_['s']),off[j],off[j]+(p_['e']-p_['s']),mm
    o1,lo1,hi1,m1=_mid_out(ws[0]);o2,lo2,hi2,m2=_mid_out(ws[-1])
    st=max(lo1,o1-(m1-words[ws[0]]['s']));en=min(hi2,o2+(words[ws[-1]]['e']-m2))
    sent[k]=(st,max(en,st+0.05))
corr={r[0]:re.sub(r'\[.*?\]|○○','',r[3]).strip() for r in rows}
corr['019']='於是小孩子怕被媽媽罵，'
corr['017']='媽媽說：'
corr['026']='去跟另外的男生幽會，'
corr['025']='女方'
corr['028']='還騙他、說謊，'
corr['006']='說謊的意識能量差距，'
corr['065']='是誠信、'
corr['067']='真實。'
corr['071']='我是哪裡的人，'
corr['005']='在這邊跟大家分享，'
corr['078']='會有防備心，'
# --- 字幕卡 ---
def brk(t):
    if len(t)<=13: return t
    mid=len(t)/2;best=None
    for i,ch in enumerate(t[:-1]):
        if ch in '，、？' and (best is None or abs(i+1-mid)<abs(best-mid)): best=i+1
    if best is None or best<4 or len(t)-best<4: best=int(mid)
    return t[:best]+'\n'+t[best:]
SCENE_GROUPS=[[10,11,12,13],[6,7,44,41,43],[15,17,18,19,20,21],list(range(23,31)),[31,33,34],list(range(51,61)),[63,65,67]]
def scene_of(k):
    n=int(k)
    for i,g in enumerate(SCENE_GROUPS):
        if n in g: return i
cards=[];grp=None
def flush():
    global grp
    if grp: cards.append(grp); grp=None
for k in KEEPS:
    s_,e_=sent[k];t=corr[k]
    if grp and KEEPS.index(k)>0 and KEEPS[KEEPS.index(k)-1] in ('044','031'): flush()   # 「200 以下都是低頻的」單獨一張
    if grp and (scene_of(k)!=grp['sc'] or s_-grp['e']>=0.6 or grp['full']):
        flush()
    if grp is None:
        grp={'lines':[t],'o':s_,'e':e_,'sc':scene_of(k),'full':False}
        continue
    cur=grp['lines'][-1]
    if len(cur)+len(t)<=15 and len(grp['lines'])<=2:
        grp['lines'][-1]=cur+t;grp['e']=e_
    elif len(grp['lines'])==1:
        grp['lines'].append(t);grp['e']=e_
    elif len(grp['lines'])==2 and len(grp['lines'][1])+len(t)<=15:
        grp['lines'][1]+=t;grp['e']=e_
    else:
        flush()
        grp={'lines':[t],'o':s_,'e':e_,'sc':scene_of(k),'full':False}
    if len(grp['lines'])==2 and len(grp['lines'][1])>=9: grp['full']=True
flush()
for i,c in enumerate(cards):
    c['t']='\n'.join(l.rstrip('，、') if j==len(c['lines'])-1 else l for j,l in enumerate(c['lines']))
    nxt=cards[i+1]['o'] if i+1<len(cards) else TOTAL
    c['e']=min(nxt,c['e']+0.35)
    c['o']=max(0,c['o']-0.03)
# 使用者指定的斷點：男女朋友 / 女方去跟另外的男生約會
for c in cards:
    if c['t'].startswith('男女朋友'):
        c['t']='男女朋友，\n女方去跟另外的男生幽會'
    if c['t'].startswith('200 分以上'):
        c['t']='200 分以上\n高頻狀態、正向狀態'

MANUAL=[
 ('為什麼會想要說謊？',['010']),('它的動力來自於哪裡？',['011']),
 ('來自於怕，',['012']),('就是所謂的恐懼與罪惡感。',['013']),
 ('說謊的意識能量差距，',['006']),('大約在 100 到 125 分左右。',['007']),
 ('200 以下都是低頻的',['044']),
 ('我們的 200 分以上',['041']),('高頻狀態、正向狀態',['043']),
 ('當一個小孩子偷吃零食，',['015']),('媽媽說：「零食去哪了？」',['017','018']),
 ('於是小孩子怕被媽媽罵，',['019']),('進而說謊，是不是一種恐懼？',['020','021']),
 ('男女朋友，',['023']),('女方去跟另外的男生幽會',['025','026']),
 ('不跟自己的男朋友講，',['027']),('還騙他、說謊',['028']),
 ('那是不是一種罪惡感？',['029']),('也是因為怕嘛。',['030']),
 ('所以其實你會發現',['031']),
 ('非常大的原因都是',['033']),('恐懼與罪惡感驅動的。',['034']),
 ('因為我們在說謊的時候，',['051']),('我們的內在是沒有言行合一的',['052']),
 ('而且會為了想要掩蓋一個謊言，',['053']),('進而我們的內在',['054']),
 ('甚至會感覺到焦慮與不安，那這時候呢',['057','058']),
 ('影響人與人之間真實的連結。',['060']),
 ('那它反之的正向狀態是什麼？',['063']),('是誠信、真實。',['065','067']),
]
cards=[]
for _t,_ids in MANUAL:
    cards.append({'t':_t,'o':max(0,sent[_ids[0]][0]-0.03),'e':sent[_ids[-1]][1],'sc':scene_of(_ids[0])})
for i,c in enumerate(cards):
    nxt=cards[i+1]['o'] if i+1<len(cards) else TOTAL
    c['e']=min(nxt,c['e']+0.35)

def out_of_word_start(wi):
    w=words[wi];m=(w['s']+w['e'])/2
    for p_,o_ in zip(pieces,off):
        if p_['s']-1e-6<=m<=p_['e']+1e-6: return max(o_,o_+(w['s']-p_['s']))
    j=min(range(len(pieces)),key=lambda i:min(abs(m-pieces[i]['s']),abs(m-pieces[i]['e'])))
    return off[j]
def wtime(k,needle):
    chars=[];cw=[]
    for wi in idw[k]:
        for ch in norm(words[wi]['w']): chars.append(ch);cw.append(wi)
    pos=''.join(chars).find(needle)
    if pos<0:
        print('WARN needle not found',k,needle);return sent[k][0]
    return out_of_word_start(cw[pos])
def trig(val):
    if isinstance(val,str): return first(val)
    if isinstance(val[1],str): return wtime(val[0],val[1])+(val[2] if len(val)>2 else 0)
    return first(val[0])+val[1]
# --- 場景 ---
def first(k): return sent[k][0]
VIS=[
 {'k':'causes','a1':['013','恐懼'],'a2':['013','罪惡']},
 {'k':'meter','mk':['007','100'],'lo':['044','低頻'],'hi':['041','200'],'gap':['041','200',0.5]},
 {'k':'case','title':'案例一','chips':['偷吃零食','被媽媽追問','怕被媽媽罵','說謊'],'tag':'恐懼','at':[['015','偷'],['017','媽媽'],['019','怕被'],['020','說謊'],['021','恐懼']]},
 {'k':'case','title':'案例二','chips':['去跟別的男生幽會','不告訴男友','還騙他、說謊'],'tag':'罪惡感','at':[['026','去跟'],['027','不跟'],['028','還騙'],['029','罪惡']]},
 {'k':'causes','a1':['034','恐懼'],'a2':['034','罪惡']},
 {'k':'split','apart':['052','沒有'],'anx':['057','焦慮']},
 {'k':'virtue','q1':['065','誠信'],'q2':['067','真實']},
]
scenes=[]
for i,g in enumerate(SCENE_GROUPS):
    firstk=next(k for k in KEEPS if int(k) in g)
    o=0 if i==0 else first(firstk)
    # 場景切換與字幕卡同步（不提早進場）
    scenes.append({'o':o,'vis':json.loads(json.dumps(VIS[i]))})
DELAY={4:1.3}   # 第 4 個場景延後切換：讓前一個動畫（案例二）多停留，「也是因為怕嘛」之後不要立刻換
for _i,_d in DELAY.items():
    scenes[_i]['o']+=_d;scenes[_i]['nosnap']=True
for i,sc in enumerate(scenes): sc['e']=scenes[i+1]['o'] if i+1<len(scenes) else TOTAL
for sc in scenes:
    v=sc['vis']
    if 'at' in v: v['at']=[round(trig(x)-sc['o'],3) for x in v['at']]
    for key in ('arrow','hi','gap','mk','lo','a1','a2','apart','anx','q1','q2'):
        val=v.get(key)
        if val is None or val=='': continue
        v[key]=round(trig(val)-sc['o'],3)
HOLD=0.8
scenes[-1]['e']=TOTAL+HOLD
data={'total':round(TOTAL+HOLD,3),'pieces':[{'s':round(p['s'],3),'e':round(p['e'],3),'hold':p.get('hold',0)} for p in pieces],
      'subs':[{'o':round(c['o'],3),'e':round(c['e'],3),'text':c['t']} for c in cards],
      'scenes':[dict({'o':round(s['o'],3),'e':round(s['e'],3),'vis':s['vis']},**({'nosnap':True} if s.get('nosnap') else {})) for s in scenes]}
json.dump(data,open('/home/user/VideoStudio/remotion/src/clip1.json','w'),ensure_ascii=False,indent=1)
json.dump(data,open(S+'clip1_plan.json','w'),ensure_ascii=False,indent=1)
print('pieces',len(pieces),'total %.1fs'%TOTAL,'cards',len(cards))
for c in cards: print('%.1f-%.1f %s'%(c['o'],c['e'],c['t'].replace('\n','/')))
