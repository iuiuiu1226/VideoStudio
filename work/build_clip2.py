import json, re, difflib, subprocess, sys
S='/tmp/claude-0/-home-user-VideoStudio/f41d6d9c-d2c8-5258-a83d-f961c4607f8b/scratchpad/'
W='/home/user/VideoStudio/work/'
small=[s for s in json.load(open(W+'transcript_五種行為.json')) if 925<=s['start']<=1155]
words=json.load(open(S+'words2_medium.json'))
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
for k,(c0,c1) in enumerate(bounds,201):
    if c1<=c0: idw['%03d'%k]=[];continue
    m0,m1=amap[c0],amap[c1-1]
    idw['%03d'%k]=sorted(set(Bidx[m0:m1+1]))
def trim_tail(k,chars):
    ws=idw[k];out=list(ws);n=0
    while out and n<chars:
        n+=len(norm(words[out[-1]]['w']));out.pop()
    idw[k]=out
KEEP=[258,259,261,214,215,216,217,218,219,220,266,268,269,270,271,272,273,274,275,308,309,311,312,313,316,317,318,319,321,322,323,324,325,326,328,329,331,332,333,365,366,367,368,369,370,371,372]
KEEPS=['%03d'%k for k in KEEP]
corr={
'258':'貪小便宜，','259':'真的會影響，','261':'我們的能量場。',
'214':'不知道你們去','215':'菜市場，','216':'或者是','217':'去夜市買衣服的時候，','218':'會不會','219':'殺價？','220':'有殺價過的嗎？',
'266':'我們做這個行為，','268':'我們的內在，','269':'很深層的狀態是，','270':'渴望、','271':'索取別人，','272':'跟','273':'匱乏的狀態。','274':'匱乏就是，','275':'什麼都不夠，',
'308':'我們的內在，','309':'會覺得說，','311':'我就是','312':'想要省四十塊啊，','313':'想要省五十塊啊。',
'316':'當我們長期，','317':'可能在做任何事情，','318':'或者是在買賣的時候，','319':'是用這樣的心態的時候，','321':'我們的這個','322':'所謂的自尊感，','323':'跟我們','324':'所謂的個人自信，','325':'一定會','326':'受到影響。',
'328':'那對應的正向狀態','329':'是什麼呢？','331':'是豐盛，','332':'以及','333':'樂於分享。',
'343':'我們可能有','344':'好吃的餅乾零食，','345':'我們是不是也可以','346':'跟這個','347':'身邊的','348':'親朋好友去分享，','350':'進而活絡感情。',
'365':'施比受更有福嘛。','366':'我們首先','367':'當個手心向下的人，','368':'比','369':'手心向上的人，','370':'更能','371':'讓我們的內在，','372':'感到豐盛與自主。',
}

# --- 以字幕文字直接在精準字詞裡搜尋，覆蓋對齊結果（避免機器轉寫聽錯造成錯位） ---
_Bc=[];_Bi=[]
for _i,_w in enumerate(words):
    for _ch in norm(_w['w']): _Bc.append(_ch);_Bi.append(_i)
_BS=''.join(_Bc)
_seg_start={('%d'%(201+i)):sg['start'] for i,sg in enumerate(small)}
MATCH={'366':'我們首先','311':'我就是','331':'是豐盛','216':'或','365':'詩比壽更有福嘛','367':'當個向下的人','369':'向上的人'}   # 精準辨識實際聽到的字（跟字幕用字不同時用）
def find_words(k):
    q=norm(MATCH.get(k,corr[k]));T0=_seg_start[k]
    best=(0,None)
    for L in (len(q),len(q)+1,len(q)-1,len(q)+2):
        if L<1: continue
        for p in range(0,len(_BS)-L+1):
            t=words[_Bi[p]]['s']
            if abs(t-T0)>5: continue
            r=difflib.SequenceMatcher(None,q,_BS[p:p+L],autojunk=False).ratio()
            if r>best[0]+1e-9 or (abs(r-best[0])<1e-9 and best[1] is not None and abs(t-T0)<abs(words[_Bi[best[1][0]]]['s']-T0)): best=(r,(p,L))
    if best[0]<0.6: return None,best[0]
    p,L=best[1];return sorted(set(_Bi[p:p+L])),best[0]
for _k in [str(x) for x in KEEP]:
    _ws,_r=find_words(_k)
    if _ws is None: print('WARN 搜尋失敗',_k,corr[_k],'ratio %.2f'%_r);continue
    idw[_k]=_ws
    if _r<0.75: print('NOTE 比對度偏低',_k,corr[_k],'→',''.join(words[i]['w'] for i in _ws),'%.2f'%_r)
_seen={}
for _k in [str(x) for x in KEEP]:
    for _wi in idw[_k]:
        if _wi in _seen and _seen[_wi]!=_k: print('WARN 字詞重疊',_wi,words[_wi]['w'],_seen[_wi],_k)
        _seen[_wi]=_k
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
    return max(w['e'],min(w['e']+0.07,nxt['s']-0.03))   # 後面是被刪掉的字：尾端收緊，避免帶進下一個字的字頭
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
_r=subprocess.run(['ffmpeg','-nostdin','-ss','920','-t','240','-i',S+'audio.wav','-af','silencedetect=noise=-32dB:d=0.28','-f','null','-'],capture_output=True,text=True).stderr
sil=[];_st=None
for l in _r.split('\n'):
    m=re.search(r'silence_start: ([\d.]+)',l)
    if m:_st=float(m.group(1))+920
    m=re.search(r'silence_end: ([\d.]+)',l)
    if m and _st is not None: sil.append((_st,float(m.group(1))+920));_st=None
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
    if 943.3<p['s']<943.75: p['s']=943.82   # 「那個」從 943.45 起，「不知道」到 943.83 才開始
    if 1005.95<p['e']<1006.25: p['e']=1006.05   # 「行為」之後的「有沒有可能」字頭
    if 998.8<p['s']<999.1: p['s']=999.50   # 「我們的」字詞時間被拉長（含「就是會影響」），能量低谷在 999.55 前後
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
# --- 字幕卡 ---
def brk(t):
    if len(t)<=13: return t
    mid=len(t)/2;best=None
    for i,ch in enumerate(t[:-1]):
        if ch in '，、？' and (best is None or abs(i+1-mid)<abs(best-mid)): best=i+1
    if best is None or best<4 or len(t)-best<4: best=int(mid)
    return t[:best]+'\n'+t[best:]
SCENE_GROUPS=[[258,259,261],[214,215,216,217,218,219,220],[266,268,269,270,271,272,273,274,275],[308,309,311,312,313],[316,317,318,319,321,322,323,324,325,326],[328,329,331,332,333],[365,366,367,368,369,370,371,372]]
def scene_of(k):
    n=int(k)
    for i,g in enumerate(SCENE_GROUPS):
        if n in g: return i
cards=[];grp=None
def flush():
    global grp
    if grp: cards.append(grp); grp=None
units=[];_ids=[];_t=''
for k in KEEPS:
    _ids.append(k);_t+=corr[k]
    if _t[-1] in '，、？。！' or len(_t)>=10: units.append((_ids,_t));_ids=[];_t=''
if _ids: units.append((_ids,_t))
for ids,t in units:
    k=ids[0];s_=sent[ids[0]][0];e_=sent[ids[-1]][1]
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

MANUAL=[
 ('貪小便宜，真的會影響我們的能量場',['258','259','261']),
 ('不知道你們去菜市場，',['214','215']),('或者是去夜市買衣服的時候',['216','217']),
 ('會不會殺價？',['218','219']),('有殺價過的嗎？',['220']),
 ('我們做這個行為，我們的內在，',['266','268']),('很深層的狀態是渴望',['269','270']),
 ('索取別人，跟匱乏的狀態。',['271','272','273']),('匱乏就是，什麼都不夠',['274','275']),
 ('我們的內在，會覺得說，',['308','309']),('我就是想要省四十塊啊，',['311','312']),('想要省五十塊啊。',['313']),
 ('當我們長期，可能在做任何事情，',['316','317']),('或者是在買賣的時候',['318']),
 ('是用這樣的心態的時候，',['319']),('我們的這個所謂的自尊感',['321','322']),
 ('跟我們所謂的個人自信，',['323','324']),('一定會受到影響。',['325','326']),
 ('那對應的正向狀態是什麼呢？',['328','329']),('是豐盛，以及樂於分享。',['331','332','333']),
 ('施比受更有福嘛。',['365']),('我們手心當個向下的人',['366','367']),
 ('比向上的人，',['368','369']),('更能讓我們的內在',['370','371']),
 ('感到豐盛與自主。',['372']),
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
 {'k':'hook2','a1':['258','貪'],'a2':['259','影響'],'a3':['261','我們']},
 {'k':'dialog','a1':['214','不知道'],'a2':['219','殺價']},
 {'k':'lack','b1':['266','行為'],'b2':['268','內在'],'b3':['269','深'],'a1':['270','渴望'],'a2':['271','索取'],'a3':['273','匱乏'],'a4':['274','匱乏']},
 {'k':'save','a1':['312','省'],'a2':['313','五十']},
 {'k':'drop','a1':['322','自尊'],'a2':['324','自信'],'a3':['325','一定']},
 {'k':'virtue2','q1':['331','豐盛'],'q2':['332','以及'],'l1':'豐盛','l2':'樂於分享'},
 {'k':'hands','a1':['367','向下'],'a2':['369','向上'],'a3':['372','豐盛']},
]
scenes=[]
for i,g in enumerate(SCENE_GROUPS):
    firstk=next(k for k in KEEPS if int(k) in g)
    o=0 if i==0 else first(firstk)
    # 場景切換與字幕卡同步（不提早進場）
    scenes.append({'o':o,'vis':json.loads(json.dumps(VIS[i]))})
for i,sc in enumerate(scenes): sc['e']=scenes[i+1]['o'] if i+1<len(scenes) else TOTAL
for sc in scenes:
    v=sc['vis']
    if 'at' in v: v['at']=[round(trig(x)-sc['o'],3) for x in v['at']]
    for key in ('arrow','hi','gap','mk','lo','a1','a2','a3','a4','b1','b2','b3','apart','anx','q1','q2'):
        val=v.get(key)
        if val is None or val=='': continue
        v[key]=round(trig(val)-sc['o'],3)
HOLD=0.8
scenes[-1]['e']=TOTAL+HOLD
data={'total':round(TOTAL+HOLD,3),'pieces':[{'s':round(p['s'],3),'e':round(p['e'],3),'hold':p.get('hold',0)} for p in pieces],
      'subs':[{'o':round(c['o'],3),'e':round(c['e'],3),'text':c['t']} for c in cards],
      'scenes':[{'o':round(s['o'],3),'e':round(s['e'],3),'vis':s['vis']} for s in scenes]}
json.dump(data,open('/home/user/VideoStudio/remotion/src/clip2.json','w'),ensure_ascii=False,indent=1)
json.dump(data,open(S+'clip2_plan.json','w'),ensure_ascii=False,indent=1)
print('pieces',len(pieces),'total %.1fs'%TOTAL,'cards',len(cards))
for c in cards: print('%.1f-%.1f %s'%(c['o'],c['e'],c['t'].replace('\n','/')))
