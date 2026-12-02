import json, re, difflib, subprocess, sys
S='/tmp/claude-0/-home-user-VideoStudio/f41d6d9c-d2c8-5258-a83d-f961c4607f8b/scratchpad/'
W='/home/user/VideoStudio/work/'
small=json.load(open(W+'transcript_五種行為.json'))[760:955]
words=json.load(open(S+'words4_medium.json'))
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
for k,(c0,c1) in enumerate(bounds,640):
    if c1<=c0: idw['%03d'%k]=[];continue
    m0,m1=amap[c0],amap[c1-1]
    idw['%03d'%k]=sorted(set(Bidx[m0:m1+1]))
def trim_tail(k,chars):
    ws=idw[k];out=list(ws);n=0
    while out and n<chars:
        n+=len(norm(words[out[-1]]['w']));out.pop()
    idw[k]=out
KEEP=[679,680,681,682,660,661,662,663,664,665,666,668,670,671,672,673,674,685,686,687,688,689,695,696,697,698,699,706,708,709,734,735,736,737,738,742,745,746,748,791,792,793,794,795,796,797,798,799,803,804,813,814,815,818,820,826,827,830,831,832,833]
KEEPS=['%03d'%k for k in KEEP]
corr={'679':'別人說他好，','680':'他那個真的','681':'尾巴就飛起來了，','682':'翹起來了。','660':'他對應的呢，','661':'就是','662':'175 分的','663':'驕傲，','664':'但是你會發現，','665':'這種人，','666':'往往都很有能力，','668':'在工作上，','670':'很受主管，','671':'或老闆的看重。','672':'但是呢，','673':'他會非常依賴','674':'外部的評價。','685':'一旦有人批評他，','686':'他就會','687':'毛會豎起來，','688':'準備要跟人家','689':'爭鬥。','695':'是用一種','696':'高姿態，','697':'來掩飾','698':'內在的','699':'脆弱與恐懼。','706':'他很難','708':'對身邊的人','709':'有同理心。','734':'其實你會看到很多人，','735':'他們有可能','736':'都是這個頻率的人，','737':'看似很強大，','738':'在外人的眼裡，','742':'高攀不起的人的那種狀態。','745':'他很容易','746':'會被外界的質疑，','748':'影響到他的內在狀態。','791':'那他對應的正向狀態呢，','792':'是謙遜','793':'與真正的自信。','794':'對自己真的有','795':'由內而外發生的自信，','796':'跟','797':'自以為是，','798':'這兩者是','799':'蠻不一樣的。','803':'真正的自信是，','804':'清楚自己的價值，','813':'同時對世界','814':'保持開放','815':'與尊重。','818':'無需透過','820':'貶低別人，','826':'來','827':'證明自己。','830':'那他對應的是','831':'200 至 310','832':'的','833':'意識能量的狀態。'}
# --- 以字幕文字直接在精準字詞裡搜尋，覆蓋對齊結果（避免機器轉寫聽錯造成錯位） ---
_Bc=[];_Bi=[]
for _i,_w in enumerate(words):
    for _ch in norm(_w['w']): _Bc.append(_ch);_Bi.append(_i)
_BS=''.join(_Bc)
_seg_start={('%d'%(640+i)):sg['start'] for i,sg in enumerate(small)}
MATCH={}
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
def _wi(t,txt): return next(i for i,w in enumerate(words) if abs(w['s']-t)<0.03 and w['w']==txt)
idw['689']=[_wi(1521.22,'爭'),_wi(1521.52,'鬥')]
idw['697']=[_wi(1528.86,'來'),_wi(1529.20,'掩'),_wi(1529.42,'在')]
idw['706']=[_wi(1539.26,'它'),_wi(1539.90,'很'),_wi(1539.90,'很')+1]
idw['791']=[_wi(1641.32,'它')+k for k in range(8)]
idw['745']=[_wi(1588.98,'它')+k for k in range(3)]
idw['820']=[_wi(1677.32,'噹')+k for k in range(3)]
idw['830']=[_wi(1686.74,'它')+k for k in range(4)]
idw['831']=[_wi(1687.98,'200')+k for k in range(4)]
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
_r=subprocess.run(['ffmpeg','-nostdin','-ss','1455','-t','245','-i',S+'audio.wav','-af','silencedetect=noise=-30dB:d=0.28','-f','null','-'],capture_output=True,text=True).stderr
sil=[];_st=None
for l in _r.split('\n'):
    m=re.search(r'silence_start: ([\d.]+)',l)
    if m:_st=float(m.group(1))+1455
    m=re.search(r'silence_end: ([\d.]+)',l)
    if m and _st is not None: sil.append((_st,float(m.group(1))+1455));_st=None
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
_r2=subprocess.run(['ffmpeg','-nostdin','-ss','1455','-t','245','-i',S+'audio.wav','-af','silencedetect=noise=-38dB:d=0.04','-f','null','-'],capture_output=True,text=True).stderr
_dips=[];_st2=None
for _l in _r2.split('\n'):
    _m=re.search(r'silence_start: ([\d.]+)',_l)
    if _m:_st2=float(_m.group(1))+1455
    _m=re.search(r'silence_end: ([\d.]+)',_l)
    if _m and _st2 is not None: _dips.append((_st2,float(_m.group(1))+1455));_st2=None
for p in pieces:
    cand=[b for a_,b in _dips if p['s']-0.30<=b<=p['s']+0.25]
    if cand:
        b=min(cand,key=lambda x:abs(x-p['s']));p['s']=b-0.03          # 起點對準「開口」
    cand=[a_ for a_,b in _dips if p['e']-0.25<=a_<=p['e']+0.30]
    if cand:
        a_=min(cand,key=lambda x:abs(x-p['e']));p['e']=max(p['s']+0.1,a_+0.03)   # 終點對準「收尾」
for p in pieces:
    if 1641.2<p['s']<1641.4: p['s']=1641.70   # 前面 0.07 秒是殘留的氣音，真正開口在 1641.78
    if 1521.1<p['s']<1521.3: p['e']=1521.68
    if 1647.0<p['s']<1647.2: p['e']=1650.07   # 「自信」後面是停頓和一聲換氣   # 「爭鬥」說完後面是靜音
# 句尾後面的靜音也剪掉：片段結尾落在（或幾乎貼著）靜音裡 → 收在說完話處
_r3=subprocess.run(['ffmpeg','-nostdin','-ss','1455','-t','245','-i',S+'audio.wav','-af','silencedetect=noise=-30dB:d=0.1','-f','null','-'],capture_output=True,text=True).stderr
sil3=[];_s3=None
for _l in _r3.split('\n'):
    _m=re.search(r'silence_start: ([\d.]+)',_l)
    if _m:_s3=float(_m.group(1))+1455
    _m=re.search(r'silence_end: ([\d.]+)',_l)
    if _m and _s3 is not None: sil3.append((_s3,float(_m.group(1))+1455));_s3=None
for p in pieces:
    for a_,b_ in sil3:
        if a_>p['s']+0.25 and b_>=p['e']-0.25 and a_<p['e']-0.1:
            p['e']=a_+0.10;break
pieces=[p for p in pieces if p['s']<1691.6]   # 最後的「OK，好」不要
# 句尾／句首不要切到字：片段邊界後（前）面聲音還沒結束，就順著聲音延伸到說完（再多留一點點尾音）
import numpy as np
_pcm=np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-ss','1455','-t','245','-i',S+'audio.wav','-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout,dtype=np.int16).astype(float)
def _rms(t0,t1):
    i0=max(0,int((t0-1455)*16000));i1=int((t1-1455)*16000)
    x=_pcm[i0:i1]
    return float(np.sqrt((x**2).mean())/100) if len(x) else 0.0
THR=3.0
ext_log=[]
for p in pieces:
    e0=p['e'];t=p['e']
    while t-e0<0.3 and _rms(t,t+0.07)>THR: t+=0.02
    if t>e0+0.019: p['e']=t+0.06;ext_log.append(('end',round(e0,2),round(p['e'],2)))
print('延伸邊界',ext_log)
for p in pieces:   # 這三個句尾的最後一個字音（「重」「評」「信」）在短暫停頓後才收尾，原本被切掉
    if 1499.30<p['e']<1499.36: p['e']+=0.24
    if 1503.50<p['e']<1503.55: p['e']+=0.26
    if 1645.98<p['e']<1646.02: p['e']+=0.22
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
SCENE_GROUPS=[[679,680,681,682],[660,661,662,663,664],[665,666,668,670,671,672,673,674],[685,686,687,688,689],[695,696,697,698,699,706,708,709],[734,735,736,737,738,742,745,746,748],[791,792,793],[794,795,796,797,798,799,803,804,813,814,815],[818,820,826,827],[830,831,832,833]]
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
 ('別人說他好，',['679']),('他那個真的尾巴就飛起來了，',['680','681']),('翹起來了。',['682']),
 ('他對應的呢，',['660']),('就是 175 分的驕傲，',['661','662','663']),('但是你會發現，',['664']),
 ('這種人，',['665']),('往往都很有能力，',['666']),('在工作上，',['668']),('很受主管，或老闆的看重。',['670','671']),
 ('但是呢，',['672']),('他會非常依賴外部的評價。',['673','674']),
 ('一旦有人批評他，',['685']),('他就會毛會豎起來，',['686','687']),('準備要跟人家爭鬥。',['688','689']),
 ('是用一種高姿態，',['695','696']),('來掩飾內在的脆弱與恐懼。',['697','698','699']),('他很難對身邊的人有同理心。',['706','708','709']),
 ('其實你會看到很多人，',['734']),('他們有可能都是這個頻率的人，',['735','736']),('看似很強大，',['737']),('在外人的眼裡，',['738']),('高攀不起的人的那種狀態。',['742']),
 ('他很容易會被外界的質疑，',['745','746']),('影響到他的內在狀態。',['748']),
 ('那他對應的正向狀態呢，',['791']),('是謙遜與真正的自信。',['792','793']),
 ('對自己真的有',['794']),('由內而外發生的自信，',['795']),('跟自以為是，',['796','797']),('這兩者是蠻不一樣的。',['798','799']),
 ('真正的自信是，',['803']),('清楚自己的價值，',['804']),('同時對世界保持開放與尊重。',['813','814','815']),
 ('無需透過貶低別人，',['818','820']),('來證明自己。',['826','827']),
 ('那他對應的是 200 至 310',['830','831']),('的意識能量狀態。',['832','833']),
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
 {'k':'hook','a1':['679','別人'],'a2':['681','尾巴']},
 {'k':'meter','a1':['662','175']},
 {'k':'chipsv','icon':'check','title':'這種人','chips':['很有能力','受主管・老闆看重'],'tag':'依賴\n外部評價','at':[['666','能力'],['670','主管'],['673','依賴']]},
 {'k':'spike','a1':['685','批'],'a2':['687','毛']},
 {'k':'mask','a1':['696','高姿態'],'a2':['697','掩'],'a3':['699','脆弱'],'a4':['709','同理']},
 {'k':'shell','a1':['737','強'],'a3':['746','質疑'],'a4':['748','影響']},
 {'k':'virtue3','l1':'謙遜','l2':'真正的\n自信','q1':['792','謙遜'],'q2':['793','自信']},
 {'k':'versus','a1':['804','價值'],'a2':['814','開放'],'a3':['797','自以為']},
 {'k':'noneed','a1':['818','無需'],'a2':['820','噹'],'a3':['827','證明']},
 {'k':'meter','a1':['831','200',-0.05],'a2':['831','至'],'a3':['831','310']},
]
scenes=[]
for i,g in enumerate(SCENE_GROUPS):
    firstk=next(k for k in KEEPS if int(k) in g)
    o=0 if i==0 else first(firstk)
    # 場景切換與字幕卡同步（不提早進場）
    START={4:lambda:wtime('696','高')-0.15,5:lambda:first('735'),7:lambda:first('795'),9:lambda:wtime('831','200')-0.05}
    _sc={'o':o,'vis':json.loads(json.dumps(VIS[i]))}
    if i in START: _sc['o']=START[i]();_sc['nosnap']=True   # 前一個動畫多停一下，等講者說到這裡再換
    scenes.append(_sc)
for i,sc in enumerate(scenes): sc['e']=scenes[i+1]['o'] if i+1<len(scenes) else TOTAL
for sc in scenes:
    v=sc['vis']
    if 'at' in v: v['at']=[round(trig(x)-sc['o'],3) for x in v['at']]
    for key in ('arrow','hi','gap','mk','lo','a1','a2','a3','a4','apart','anx','q1','q2'):
        val=v.get(key)
        if val is None or val=='': continue
        v[key]=round(trig(val)-sc['o'],3)
HOLD=0.8
scenes[-1]['e']=TOTAL+HOLD
data={'total':round(TOTAL+HOLD,3),'pieces':[{'s':round(p['s'],3),'e':round(p['e'],3),'hold':p.get('hold',0)} for p in pieces],
      'subs':[{'o':round(c['o'],3),'e':round(c['e'],3),'text':c['t']} for c in cards],
      'scenes':[dict({'o':round(s['o'],3),'e':round(s['e'],3),'vis':s['vis']},**({'nosnap':True} if s.get('nosnap') else {})) for s in scenes]}
json.dump(data,open('/home/user/VideoStudio/remotion/src/clip4.json','w'),ensure_ascii=False,indent=1)
json.dump(data,open(S+'clip4_plan.json','w'),ensure_ascii=False,indent=1)
print('pieces',len(pieces),'total %.1fs'%TOTAL,'cards',len(cards))
for c in cards: print('%.1f-%.1f %s'%(c['o'],c['e'],c['t'].replace('\n','/')))
if len(sys.argv)>1:
    for k in KEEPS: print(k,corr[k],'|',' '.join('%s@%.1f'%(words[i]['w'],words[i]['s']) for i in idw[k]))
