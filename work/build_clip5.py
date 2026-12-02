import json, re, difflib, subprocess, sys
S='/tmp/claude-0/-home-user-VideoStudio/f41d6d9c-d2c8-5258-a83d-f961c4607f8b/scratchpad/'
W='/home/user/VideoStudio/work/'
small=json.load(open(W+'transcript_五種行為.json'))[955:1211]
words=json.load(open(S+'words5_medium.json'))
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
for k,(c0,c1) in enumerate(bounds,835):
    if c1<=c0: idw['%03d'%k]=[];continue
    m0,m1=amap[c0],amap[c1-1]
    idw['%03d'%k]=sorted(set(Bidx[m0:m1+1]))
def trim_tail(k,chars):
    ws=idw[k];out=list(ws);n=0
    while out and n<chars:
        n+=len(norm(words[out[-1]]['w']));out.pop()
    idw[k]=out
KEEP=[872,873,874,857,858,859,860,861,862,863,864,865,889,890,891,892,893,894,895,897,898,899,900,903,904,906,912,913,914,915,916,917,918,919,920,921,956,958,960,961,963,964,965,966,967,968,1021,1022,1023,1024,1025,1026,1030,1031,1035,1036,1055,1056,1057,1058,1059,1064,1068,1069,1079,1080,1081,1083,1084,1085,1086]
KEEPS=['%03d'%k for k in KEEP]
corr={'872':'在跟人家相處的時候，','873':'你會覺得','874':'好像隔著一層玻璃，','857':'疑心，','858':'他主要是由恐懼，','859':'約 100 分，','860':'以及我們的內在','861':'是一種','862':'焦慮','863':'跟慾望控制的','864':'一個狀態','865':'所驅動的。','889':'你會發現這種人，','890':'很會去','891':'解讀','892':'或觀察別人的眼神、','893':'言語、','894':'行為、','895':'背後的潛台詞。','897':'這句話，','898':'可能人家講','899':'沒那個意思，','900':'可是他可能會','903':'有可能他講這句話，','904':'有可能他對我的','906':'有意見。','912':'他會把','913':'注意力','914':'都放在','915':'觀察別人','916':'跟','917':'防衛別人的','918':'這種幻想當中。','919':'所以這樣的人，','920':'其實內在','921':'也是非常辛苦的。','956':'對應這項狀態是什麼？','958':'我們可以試著從','960':'注意力將從別人','961':'會不會害我，','963':'轉化成','964':'我如何創造','965':'價值與','966':'和諧的關係。','967':'我覺得這兩者的心態','968':'是完全不一樣的。','1021':'我用真心','1022':'誠意的方式','1023':'去跟他','1024':'維持這個','1025':'和諧的','1026':'愛人關係，','1030':'他珍惜我，','1031':'我也珍惜他。','1035':'他還會想害你嗎？','1036':'他還會想偷吃嗎？','1055':'用更真心，','1056':'更真誠，','1057':'更善良，','1058':'包容的角度','1059':'去對待他，','1064':'他一定可以感受到，','1068':'我們這段關係','1069':'只會更和諧。','1079':'你的內在就會變得','1080':'非常地輕鬆，','1081':'以平靜，','1083':'他相對應的','1084':'能量是在','1085':'200','1086':'至 350 分。'}
# --- 以字幕文字直接在精準字詞裡搜尋，覆蓋對齊結果（避免機器轉寫聽錯造成錯位） ---
_Bc=[];_Bi=[]
for _i,_w in enumerate(words):
    for _ch in norm(_w['w']): _Bc.append(_ch);_Bi.append(_i)
_BS=''.join(_Bc)
_seg_start={('%d'%(835+i)):sg['start'] for i,sg in enumerate(small)}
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
WINDOWS={872: (1741.0, 1742.4), 873: (1742.4, 1743.2), 874: (1743.2, 1745.0), 857: (1725.3, 1725.9), 858: (1725.9, 1727.55), 859: (1727.55, 1728.6), 860: (1728.9, 1730.4), 861: (1730.4, 1730.85), 862: (1730.85, 1731.5), 863: (1731.5, 1733.7), 864: (1733.7, 1734.4), 865: (1734.4, 1736.9), 889: (1760.2, 1761.9), 890: (1762.2, 1763.6), 891: (1763.6, 1764.3), 892: (1764.3, 1766.5), 893: (1766.5, 1767.0), 894: (1767.0, 1767.35), 895: (1767.35, 1768.8), 897: (1770.2, 1771.0), 898: (1771.0, 1772.1), 899: (1772.1, 1773.1), 900: (1773.1, 1774.4), 903: (1775.0, 1776.75), 904: (1776.75, 1778.1), 906: (1779.1, 1780.7), 912: (1785.0, 1785.9), 913: (1785.9, 1787.0), 914: (1787.0, 1788.4), 915: (1789.1, 1790.4), 916: (1790.4, 1790.9), 917: (1791.1, 1792.7), 918: (1792.7, 1794.5), 919: (1794.5, 1795.7), 920: (1795.7, 1796.7), 921: (1796.7, 1798.2), 956: (1833.0, 1835.0), 958: (1836.9, 1838.8), 960: (1839.4, 1841.6), 961: (1841.6, 1843.0), 963: (1843.7, 1844.9), 964: (1844.9, 1847.0), 965: (1847.0, 1848.2), 966: (1848.2, 1849.3), 967: (1849.3, 1851.1), 968: (1851.1, 1853.0), 1021: (1901.1, 1902.2), 1022: (1902.2, 1903.1), 1023: (1903.1, 1903.8), 1024: (1903.8, 1904.6), 1025: (1904.6, 1905.3), 1026: (1905.6, 1906.7), 1030: (1913.6, 1914.4), 1031: (1914.4, 1915.4), 1035: (1920.6, 1922.9), 1036: (1924.1, 1926.1), 1055: (1944.2, 1945.5), 1056: (1945.5, 1946.5), 1057: (1946.5, 1947.25), 1058: (1947.25, 1948.1), 1059: (1948.1, 1949.0), 1064: (1952.1, 1954.2), 1068: (1957.3, 1958.3), 1069: (1958.3, 1959.8), 1079: (1970.0, 1972.3), 1080: (1972.3, 1973.8), 1081: (1973.9, 1975.4), 1083: (1976.8, 1978.3), 1084: (1978.3, 1979.2), 1085: (1979.2, 1979.7), 1086: (1979.7, 1981.6)}
for _k,(_a,_b) in WINDOWS.items(): idw['%04d'%_k if _k>=1000 else '%03d'%_k]=[i for i,_w in enumerate(words) if _a<=_w['s']<_b]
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
_r=subprocess.run(['ffmpeg','-nostdin','-ss','1690','-t','300','-i',S+'audio.wav','-af','silencedetect=noise=-30dB:d=0.28','-f','null','-'],capture_output=True,text=True).stderr
sil=[];_st=None
for l in _r.split('\n'):
    m=re.search(r'silence_start: ([\d.]+)',l)
    if m:_st=float(m.group(1))+1690
    m=re.search(r'silence_end: ([\d.]+)',l)
    if m and _st is not None: sil.append((_st,float(m.group(1))+1690));_st=None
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
_r2=subprocess.run(['ffmpeg','-nostdin','-ss','1690','-t','300','-i',S+'audio.wav','-af','silencedetect=noise=-38dB:d=0.04','-f','null','-'],capture_output=True,text=True).stderr
_dips=[];_st2=None
for _l in _r2.split('\n'):
    _m=re.search(r'silence_start: ([\d.]+)',_l)
    if _m:_st2=float(_m.group(1))+1690
    _m=re.search(r'silence_end: ([\d.]+)',_l)
    if _m and _st2 is not None: _dips.append((_st2,float(_m.group(1))+1690));_st2=None
for p in pieces:
    cand=[b for a_,b in _dips if p['s']-0.30<=b<=p['s']+0.25]
    if cand:
        b=min(cand,key=lambda x:abs(x-p['s']));p['s']=b-0.03          # 起點對準「開口」
    cand=[a_ for a_,b in _dips if p['e']-0.25<=a_<=p['e']+0.30]
    if cand:
        a_=min(cand,key=lambda x:abs(x-p['e']));p['e']=max(p['s']+0.1,a_+0.03)   # 終點對準「收尾」
# 句尾後面的靜音也剪掉：片段結尾落在（或幾乎貼著）靜音裡 → 收在說完話處
_r3=subprocess.run(['ffmpeg','-nostdin','-ss','1690','-t','300','-i',S+'audio.wav','-af','silencedetect=noise=-30dB:d=0.1','-f','null','-'],capture_output=True,text=True).stderr
sil3=[];_s3=None
for _l in _r3.split('\n'):
    _m=re.search(r'silence_start: ([\d.]+)',_l)
    if _m:_s3=float(_m.group(1))+1690
    _m=re.search(r'silence_end: ([\d.]+)',_l)
    if _m and _s3 is not None: sil3.append((_s3,float(_m.group(1))+1690));_s3=None
for p in pieces:
    for a_,b_ in sil3:
        if a_>p['s']+0.25 and b_>=p['e']-0.25 and a_<p['e']-0.1:
            p['e']=a_+0.10;break
# 句尾／句首不要切到字：片段邊界後（前）面聲音還沒結束，就順著聲音延伸到說完（再多留一點點尾音）
import numpy as np
_pcm=np.frombuffer(subprocess.run(['ffmpeg','-nostdin','-loglevel','error','-ss','1690','-t','300','-i',S+'audio.wav','-ac','1','-ar','16000','-f','s16le','-'],capture_output=True).stdout,dtype=np.int16).astype(float)
def _rms(t0,t1):
    i0=max(0,int((t0-1690)*16000));i1=int((t1-1690)*16000)
    x=_pcm[i0:i1]
    return float(np.sqrt((x**2).mean())/100) if len(x) else 0.0
THR=3.0
ext_log=[]
for p in pieces:
    e0=p['e'];t=p['e']
    while t-e0<0.3 and _rms(t,t+0.07)>THR: t+=0.02
    _nx=[w_ for i_,w_ in enumerate(words) if w_['s']>=e0-0.05 and i_ not in kset]
    _cap=(_nx[0]['s']-0.02) if _nx else t+0.06
    if t>e0+0.019: p['e']=max(e0,min(t+0.06,_cap));ext_log.append(('end',round(e0,2),round(p['e'],2)))
print('延伸邊界',ext_log)
for p in pieces:
    if 1744.7<p['e']<1746.0: p['e']=1744.95   # 玻璃之後的「在跟人家」不要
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
SCENE_GROUPS=[[872,873,874],[857,858,859,860,861,862,863,864,865],[889,890,891,892,893,894,895,897,898,899,900,903,904,906],[912,913,914,915,916,917,918,919,920,921],[956,958,960,961,963,964,965,966,967,968],[1021,1022,1023,1024,1025,1026,1030,1031,1035,1036],[1055,1056,1057,1058,1059,1064,1068,1069],[1079,1080,1081,1083,1084,1085,1086]]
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
 ('在跟人家相處的時候，',['872']),('你會覺得好像隔著一層玻璃。',['873','874']),
 ('疑心，',['857']),('他主要是有恐懼，',['858']),('約 100 分，',['859']),
 ('以及我們的內在是一種焦慮',['860','861','862']),('跟慾望控制的一個狀態',['863','864']),('所驅動的。',['865']),
 ('你會發現這種人，',['889']),('很會去解讀',['890','891']),('或觀察別人的眼神、言語、行為、',['892','893','894']),('背後的潛台詞。',['895']),
 ('這句話，',['897']),('可能人家講沒那個意思，',['898','899']),('可是他可能會',['900']),('有可能他講這句話，',['903']),('有可能他對我的有意見。',['904','906']),
 ('他會把注意力都放在',['912','913','914']),('觀察別人跟防衛別人的',['915','916','917']),('這種幻想當中。',['918']),
 ('所以這樣的人，',['919']),('其實內在也是非常辛苦的。',['920','921']),
 ('對應這項狀態是什麼？',['956']),('我們可以試著從',['958']),('注意力將從別人會不會害我，',['960','961']),
 ('轉化成我如何創造',['963','964']),('價值與和諧的關係。',['965','966']),('我覺得這兩者的心態是完全不一樣的。',['967','968']),
 ('我用真心誠意的方式',['1021','1022']),('去跟他維持這個和諧的愛人關係，',['1023','1024','1025','1026']),
 ('他珍惜我，我也珍惜他。',['1030','1031']),('他還會想害你嗎？',['1035']),('他還會想偷吃嗎？',['1036']),
 ('用更真心，更真誠，更善良，',['1055','1056','1057']),('包容的角度去對待他，',['1058','1059']),('他一定可以感受到，',['1064']),('我們這段關係只會更和諧。',['1068','1069']),
 ('你的內在就會變得非常地輕鬆，',['1079','1080']),('以平靜，',['1081']),('他相對應的能量是在 200 至 350 分。',['1083','1084','1085','1086']),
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
 {'k':'glass','a1':['874','玻璃']},
 {'k':'meter','mv':100,'t1':'疑心','a1':['858','恐懼'],'chips':['焦慮','慾望控制'],'a4':['862','焦慮'],'a5':['863','慾望']},
 {'k':'subtext','a1':['899','沒'],'a2':['904','有可能']},
 {'k':'focus','a1':['913','注意力'],'a2':['917','防衛'],'a3':['921','辛苦']},
 {'k':'shift','a1':['960','別人'],'a2':['963','轉化'],'a3':['964','創造'],'a4':['968','完全']},
 {'k':'pair','a1':['1021','真心'],'a2':['1030','珍惜'],'a3':['1035','害你']},
 {'k':'chipsv','icon':'check','title':'對待他','chips':['更真心','更真誠','更善良・包容'],'tag':'關係\n更和諧','at':[['1055','真心'],['1056','真誠'],['1057','善良'],['1069','和諧']]},
 {'k':'meter','mv':100,'t1':'疑心','hv':350,'l1':'輕鬆・平靜','l2':'200 至 350','a1':['1080','非常',-0.05],'a2':['1085','200'],'a3':['1085','200']},
]
scenes=[]
for i,g in enumerate(SCENE_GROUPS):
    firstk=next(k for k in KEEPS if int(k) in g)
    o=0 if i==0 else first(firstk)
    # 場景切換與字幕卡同步（不提早進場）
    START={1:lambda:wtime('858','恐')-0.2,4:lambda:first('960')-0.05,7:lambda:first('1080')-0.05}
    _sc={'o':o,'vis':json.loads(json.dumps(VIS[i]))}
    if i in START: _sc['o']=START[i]();_sc['nosnap']=True   # 前一個動畫多停一下，等講者說到這裡再換
    scenes.append(_sc)
for i,sc in enumerate(scenes): sc['e']=scenes[i+1]['o'] if i+1<len(scenes) else TOTAL
for sc in scenes:
    v=sc['vis']
    if 'at' in v: v['at']=[round(trig(x)-sc['o'],3) for x in v['at']]
    for key in ('arrow','hi','gap','mk','lo','a1','a2','a3','a4','a5','apart','anx','q1','q2'):
        val=v.get(key)
        if val is None or val=='': continue
        v[key]=round(trig(val)-sc['o'],3)
HOLD=0.8
scenes[-1]['e']=TOTAL+HOLD
data={'total':round(TOTAL+HOLD,3),'pieces':[{'s':round(p['s'],3),'e':round(p['e'],3),'hold':p.get('hold',0)} for p in pieces],
      'subs':[{'o':round(c['o'],3),'e':round(c['e'],3),'text':c['t']} for c in cards],
      'scenes':[dict({'o':round(s['o'],3),'e':round(s['e'],3),'vis':s['vis']},**({'nosnap':True} if s.get('nosnap') else {})) for s in scenes]}
json.dump(data,open('/home/user/VideoStudio/remotion/src/clip5.json','w'),ensure_ascii=False,indent=1)
json.dump(data,open(S+'clip5_plan.json','w'),ensure_ascii=False,indent=1)
print('pieces',len(pieces),'total %.1fs'%TOTAL,'cards',len(cards))
for c in cards: print('%.1f-%.1f %s'%(c['o'],c['e'],c['t'].replace('\n','/')))
if len(sys.argv)>1:
    for k in KEEPS: print(k,corr[k],'|',' '.join('%s@%.1f'%(words[i]['w'],words[i]['s']) for i in idw[k]))
