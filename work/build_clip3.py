import json, re, difflib, subprocess, sys
S='/tmp/claude-0/-home-user-VideoStudio/f41d6d9c-d2c8-5258-a83d-f961c4607f8b/scratchpad/'
W='/home/user/VideoStudio/work/'
small=[s for s in json.load(open(W+'transcript_五種行為.json')) if 1150<=s['start']<=1500]
words=json.load(open(S+'words3_medium.json'))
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
for k,(c0,c1) in enumerate(bounds,401):
    if c1<=c0: idw['%03d'%k]=[];continue
    m0,m1=amap[c0],amap[c1-1]
    idw['%03d'%k]=sorted(set(Bidx[m0:m1+1]))
def trim_tail(k,chars):
    ws=idw[k];out=list(ws);n=0
    while out and n<chars:
        n+=len(norm(words[out[-1]]['w']));out.pop()
    idw[k]=out
KEEP=[463,482,483,484,485,488,489,490,491,492,496,498,499,500,502,503,504,505,507,550,551,553,554,563,565,571,572,573,574,575,576,578,581,582,592,593,594,599,600,601,631,632,633,634,635,636,637,638]
KEEPS=['%03d'%k for k in KEEP]
corr={
'463':'你怎麼穿成這樣啊？',
'482':'其實我們','483':'批評','484':'與','485':'貶低他人的狀態，','488':'是來自','489':'自身內在的','490':'不安全感，','491':'或','492':'妒忌。',
'496':'如果有一個人，','498':'同事','499':'比你晚進這間公司，','500':'又比你優秀，','502':'又比你','503':'讓主管看重，','504':'那你會不會對他','505':'有產生妒忌心？','507':'他憑什麼？',
'550':'這些會批評人啊，','551':'或者是貶低他人的人，','553':'他就是透過打擊，','554':'來獲得短暫的優越感。','563':'嘴巴其實都蠻壞的，','565':'他也會破壞他的人際關係，','571':'人際關係不好之外，','572':'他的這個','573':'能量場，','574':'相對的','575':'也會','576':'變低頻。',
'578':'那他的正向狀態是什麼？','581':'欣賞，','582':'以及建設性的表達。','592':'我們可以試著','593':'看他的優點，','594':'欣賞別人的優點。','599':'我們盡量不要帶著情緒，','600':'去表達事情，','601':'我們可以講客觀事實。',
'631':'350 的接納，','632':'接納不完美的自己，','633':'以及接納不完美的','634':'對方，','635':'他的愛，','636':'不是 125 分自私的愛，','637':'而是','638':'慈悲的愛。',
}
# --- 以字幕文字直接在精準字詞裡搜尋，覆蓋對齊結果（避免機器轉寫聽錯造成錯位） ---
_Bc=[];_Bi=[]
for _i,_w in enumerate(words):
    for _ch in norm(_w['w']): _Bc.append(_ch);_Bi.append(_i)
_BS=''.join(_Bc)
_seg_start={('%d'%(401+i)):sg['start'] for i,sg in enumerate(small)}
MATCH={'463':'你怎麼穿成這樣','498':'同事','504':'那你會不會對他','571':'人際關係不好之外','633':'以及接納不完美的','636':'不是125分自私的愛','553':'他就是透過打擊'}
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
_r=subprocess.run(['ffmpeg','-nostdin','-ss','1150','-t','310','-i',S+'audio.wav','-af','silencedetect=noise=-32dB:d=0.28','-f','null','-'],capture_output=True,text=True).stderr
sil=[];_st=None
for l in _r.split('\n'):
    m=re.search(r'silence_start: ([\d.]+)',l)
    if m:_st=float(m.group(1))+1150
    m=re.search(r'silence_end: ([\d.]+)',l)
    if m and _st is not None: sil.append((_st,float(m.group(1))+1150));_st=None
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
_r2=subprocess.run(['ffmpeg','-nostdin','-ss','1150','-t','310','-i',S+'audio.wav','-af','silencedetect=noise=-38dB:d=0.04','-f','null','-'],capture_output=True,text=True).stderr
_dips=[];_st2=None
for _l in _r2.split('\n'):
    _m=re.search(r'silence_start: ([\d.]+)',_l)
    if _m:_st2=float(_m.group(1))+1150
    _m=re.search(r'silence_end: ([\d.]+)',_l)
    if _m and _st2 is not None: _dips.append((_st2,float(_m.group(1))+1150));_st2=None
for p in pieces:
    cand=[b for a_,b in _dips if p['s']-0.30<=b<=p['s']+0.25]
    if cand:
        b=min(cand,key=lambda x:abs(x-p['s']));p['s']=b-0.03          # 起點對準「開口」
    cand=[a_ for a_,b in _dips if p['e']-0.25<=a_<=p['e']+0.30]
    if cand:
        a_=min(cand,key=lambda x:abs(x-p['e']));p['e']=max(p['s']+0.1,a_+0.03)   # 終點對準「收尾」
for p in pieces:
    if 1266.0<p['s']<1266.2 and 1267.1<p['e']<1267.4: p['s']=1266.42;p['e']=1266.97   # 去掉「好」與「同事哦」的「哦」
    if 1341.5<p['s']<1341.8: p['s']=1341.08      # 「這些」從 1341.10 起，能量低谷在 1341.65
    if 1358.95<p['s']<1359.15: p['s']=1358.87    # 「嘴巴」前的低谷在 1358.85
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
SCENE_GROUPS=[[463],[482,483,484,485,488,489,490,491,492],[496,498,499,500,502,503,504,505,507],[550,551,553,554,563,565,571,572,573,574,575,576],[578,581,582,592,593,594,599,600,601],[631,632,633,634,635,636,637,638]]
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
 ('你怎麼穿成這樣啊？',['463']),
 ('其實我們批評與貶低他人的狀態，',['482','483','484','485']),
 ('是來自自身內在的不安全感或妒忌。',['488','489','490','491','492']),
 ('如果有一個人，',['496']),('同事比你晚進這間公司，',['498','499']),
 ('又比你優秀，',['500']),('又比你讓主管看重，',['502','503']),
 ('那你會不會對他有產生妒忌心？',['504','505']),('他憑什麼？',['507']),
 ('這些會批評人啊，',['550']),('或者是貶低他人的人，',['551']),
 ('他就是透過打擊，',['553']),('來獲得短暫的優越感。',['554']),
 ('嘴巴其實都蠻壞的，',['563']),('他也會破壞他的人際關係，',['565']),
 ('人際關係不好之外，',['571']),('他的這個能量場，',['572','573']),('相對的也會變低頻。',['574','575','576']),
 ('那他的正向狀態是什麼？',['578']),('欣賞，以及建設性的表達。',['581','582']),
 ('我們可以試著看他的優點，',['592','593']),('欣賞別人的優點。',['594']),
 ('我們盡量不要帶著情緒，',['599']),('去表達事情，',['600']),('我們可以講客觀事實。',['601']),
 ('350 的接納，',['631']),('接納不完美的自己，',['632']),('以及接納不完美的對方，',['633','634']),
 ('他的愛，',['635']),('不是 125 分自私的愛，',['636']),('而是慈悲的愛。',['637','638']),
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
 {'k':'quote','a1':['463','你']},
 {'k':'orbs','l1':'不安全感','l2':'妒忌','tag':'批評・貶低他人','a1':['483','批評'],'a2':['490','不安全'],'a3':['491','或']},
 {'k':'chipsv','title':'同事','chips':['比你晚進公司','比你優秀','讓主管看重'],'tag':'妒忌？','at':[['499','比你'],['500','優秀'],['503','主管'],['505','妒忌']]},
 {'k':'chipsv','title':'愛損人的後果','chips':['靠打擊換優越感','嘴巴壞','破壞人際關係'],'tag':'能量場\n變低頻','at':[['553','打擊'],['563','嘴巴'],['565','破壞'],['573','能量場']]},
 {'k':'virtue3','l1':'欣賞','l2':'建設性\n表達','l3':'看他的優點','tag':'不帶情緒・講客觀事實','q1':['581','欣賞'],'q2':['582','建設'],'a1':['594','優點'],'a2':['599','情緒']},
 {'k':'love','a1':['631','接納'],'a2':['636','自私'],'a3':['638','慈悲']},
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
    for key in ('arrow','hi','gap','mk','lo','a1','a2','a3','a4','apart','anx','q1','q2'):
        val=v.get(key)
        if val is None or val=='': continue
        v[key]=round(trig(val)-sc['o'],3)
HOLD=0.8
scenes[-1]['e']=TOTAL+HOLD
data={'total':round(TOTAL+HOLD,3),'pieces':[{'s':round(p['s'],3),'e':round(p['e'],3),'hold':p.get('hold',0)} for p in pieces],
      'subs':[{'o':round(c['o'],3),'e':round(c['e'],3),'text':c['t']} for c in cards],
      'scenes':[{'o':round(s['o'],3),'e':round(s['e'],3),'vis':s['vis']} for s in scenes]}
json.dump(data,open('/home/user/VideoStudio/remotion/src/clip3.json','w'),ensure_ascii=False,indent=1)
json.dump(data,open(S+'clip3_plan.json','w'),ensure_ascii=False,indent=1)
print('pieces',len(pieces),'total %.1fs'%TOTAL,'cards',len(cards))
for c in cards: print('%.1f-%.1f %s'%(c['o'],c['e'],c['t'].replace('\n','/')))
