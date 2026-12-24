"""Write show.json for the ぐらでーしょん cover (shots, panels, lyric times). Usage: make_show.py WORKDIR
WORKDIR holds near.mp4 (main camera and sound), wide.mp4 (fixed camera, 0.586 s later), op.mp4 and sc.mp4 (anime, cropped, 30 fps),
Huninn.ttf, logo.png (from make_logo.py) and lyr.txt (one "Chinese|Japanese" pair per line)."""
import json, os, sys; G = os.path.abspath(sys.argv[1]) + "/"
B=lambda n:round(.17+n*60/145,3)                                           # beat n of the song, used for cuts only
near=lambda n,top,z=1.06,cx=.53,**k:dict(t0=B(n) if n else 0,src="near",zoom=[z,z],cx=[cx,cx],top=top,**k)
wide=lambda n,top,z,cx,**k:dict(t0=B(n) if n else 0,src="wide",zoom=[z,z],cx=[cx,cx],top=[top,top],floor_op=1,**k)
def J(s,t,row=0,**k): return dict(s=s,t=t[0],ts=t,row=row,**k) if isinstance(t,list) else dict(s=s,t=t,row=row,**k)
def L(t0,t1,zh,*ja,size=(92,100),**k):                                     # Instagram safe area: x 160-920, y 210-1600
    two=max(j["row"] for j in ja); return dict(t0=t0,t1=t1,y=[1262,1372] if two else [1350],size=list(size) if two else size[0],zy=1468 if two else 1446,zh=[zh],ja=list(ja),stroke=10,**k)
def pan(t0,t1,src,st,sp,crop,box=(190,268,700,350),**k): return dict(t0=t0,t1=t1,box=list(box),crop=crop,segs=[[src,st,99,sp]],**k)
crowd=dict(floor=[1660,1830])
show=dict(end=56.9,lead=.07,offset=dict(near=0,wide=.586),font=G+"Huninn.ttf",
 sources=dict(near=G+"near.mp4",wide=G+"wide.mp4",op=G+"op.mp4",sc=G+"sc.mp4"),
 glow=[[0,13,28.3,37.6,39.9,53],[.04,.2,.42,.55,1,1]],
 title=dict(t0=-1,t1=3.72,rows=[["ぐらでーしょん",108,300,12],["KANA-BOON feat. 北澤ゆうほ",50,412,8],["一小節樂團 cover",50,482,8]]),
 shots=[near(0,[-.06,-.06],**crowd),wide(16,.225,1.8,.77,floor=[1500,1600]),near(22,[[9.27,0],[10.5,.02],[15.9,-.015]]),
  near(45,[.1,.1],1.25,.68,floor=[1690,1850]),near(51,[-.04,-.04],floor=[1650,1800]),near(68,[.04,0]),
  wide(76,.215,1.8,.29,floor=[1500,1600]),near(80,[[33.2,0],[35.3,0],[36.4,.07],[39.0,.07],[40.6,0],[42.4,-.03],[46.9,-.035],[48.0,.05],[48.6,.055]],1.06,.54,floor=[1620,1780],floor_op=[[42.6,.86],[43.4,0],[48.1,0],[48.58,.5]]),
  near(117,[.02,.02])],
 panels=[
  pan(6.9,10.3,"op",21.8,.85,[10,50,500,250],rot=1.5),
  pan(10.5,13.0,"op",64.53,.32,[30,8,480,240],hold=65.28,rot=-1.5),
  pan(15.9,18.72,"op",67.0,1.2,[12,70,500,250],rot=-1.5),
  dict(t0=22.22,t1=B(68),tin=.4,tout=0,box=[120,204,840,536],crop=[14,62,500,319],segs=[["sc",2.4,99,1]],hold=5.5,cut=[[0,0],[1,0],[1,1],[0,.87]],**{"from":[-90,0]}),
  dict(t0=24.4,t1=B(68),tin=.4,tout=0,box=[120,690,840,536],crop=[14,62,500,319],segs=[["sc",6.65,99,1]],hold=9.27,cut=[[0,0],[1,.13],[1,1],[0,1]],**{"from":[90,0]}),
  pan(28.75,B(76),"op",36.15,.75,[40,78,248,190],(100,268,440,337),drift=[29.5,31.4,-190],**{"from":[0,0],"to":[0,0]}),
  pan(28.75,B(76),"op",36.15,.75,[268,78,248,190],(540,268,440,337),drift=[29.5,31.4,190],**{"from":[0,0],"to":[0,0]}),
  pan(35.5,39.3,"sc",22.2,.75,[40,30,450,225],colour=[37.5,38.6],rot=1.5),
  pan(39.9,42.1,"op",55.24,.32,[80,100,424,212],hold=55.84,rot=-2),
  pan(42.3,44.3,"op",74.6,.34,[10,4,500,250],hold=75.28,rot=1.5),
  pan(48.68,51.0,"op",43.4,.8,[40,78,248,190],(100,268,440,337),snap=[49.3,-150],**{"from":[0,0],"to":[0,0]}),
  pan(48.68,51.0,"op",43.4,.8,[268,78,248,190],(540,268,440,337),snap=[49.3,150],**{"from":[0,0],"to":[0,0]}),
  pan(51.05,55,"sc",20.62,.42,[60,32,440,220],hold=21.7,rot=-1.5)],
 lyrics=[                                                                  # times read from the voice: aligner, onsets and spectrogram
  L(-1,3.74,"今天的戀愛氣息也在街道上飛舞著",J("今日だって",-1),J("恋愛が",1.24,1),J("街に",2.42,1),J("舞ってる",[2.98,3.3,3.43,3.6],1,fx="wave"),size=(92,84)),
  L(3.76,6.5,"在這戀愛氛圍中浮現出了一個人的身影",J("浮かんでる",[3.86,4.23,4.36,4.46,4.56],fx="wave"),J("影が",4.65),J("ひとりです",5.18,1)),
  L(6.6,10.34,"明天將會有偶然正在等待著你",J("明日には",6.74),J("偶然が",7.72),J("君を",9.04,1),J("待ってる",9.6,1)),
  L(10.36,13.15,"朝著你射去的箭頭如同透明一般",J("向かってる",10.48),J("矢印は",11.26),J("透明",12.34,1,fx="ghost"),size=(92,120)),
  L(13.22,15.72,"話語什麼的之後再補上",J("言葉なら",13.38),J("後付け",14.4)),
  L(15.74,18.78,"因為要替這無法理清的心意",J("片付けきれない",[15.86,16.2,16.46,16.72,16.86,17.0,17.12],fx="mess"),J("気持ちに",17.28,1)),
  L(18.8,21.26,"取上名字這件事情",J("名前を",18.92),J("付ける",19.68),J("のには",20.33),size=(84,84)),
  L(21.28,24.3,"需要有一點勇氣這點，",J("少しの",21.4),J("勇気がいる",22.24)),
  L(24.32,28.2,"我都很清楚",J("わかってるよ",24.47),size=(108,108)),
  L(28.7,31.98,"每當兩人的距離逐漸靠近",J("ふたり",28.9),J("　だんだん",29.56),J("近づく",[30.53,30.8,31.0],1,fx="close"),J("たびに",31.38,1),size=(88,104)),
  L(32.0,35.36,"心中無可取代的情感也在不斷地膨脹",J("代わりない",32.19),J("感情が",33.22),J("ふんだんに",[34.18,34.4,34.63,34.83,35.02],1,fx="swell"),size=(88,108)),
  L(35.38,39.1,"為這遲鈍的內心填上色彩，",J("鈍い",35.54),J("心に",36.17),J("色付く",37.5,1),size=(92,120),grey=[37.5,38.6]),
  L(39.3,42.06,"戀愛就如同漸層色般",J("恋は",39.45),J("グラデーション",[40.44,40.96,41.32,41.5,41.72,41.8,41.9],1,fx="wave"),size=(96,106)),
  L(42.08,46.3,"兩人都被曖昧又單純的事物",J("ふたり",42.16),J("　曖昧に",42.78),J("して",43.72),J("単純な",44.21,1),J("ものに",45.46,1),size=(84,104)),
  L(46.32,48.56,"彼此吸引、拉近",J("惹かれ",[46.46,46.68,46.9],fx="gather"),J("寄せられて",[47.14,47.46,47.7,47.92,48.34],1,fx="close"),size=(104,112)),
  L(48.6,53.45,"兩人也逐漸地變成像磁鐵一般",J("磁石",48.75),J("みたいに",49.36),J("なって",50.6,1),J("ゆくよ",52.08,1),size=(100,108))],
 level=dict(show=[[7.04,22.2],[28.75,54.6]],xy=[100,212],scale=.86,t=[7,10.5,13.4,28.3,28.9,39.9,40.5,48.9,53.2],v=[1,101,150,300,520,640,800,900,999]),
 card=dict(t0=B(129),tin=.83,logo=G+"logo.png",width=730))
json.dump(show,open(G + "show.json", "w", encoding="utf-8"),ensure_ascii=False,indent=1); sh=show["shots"]+[dict(t0=B(129))]
print("fixed camera on screen: %.1f s of %.1f"%(sum(b["t0"]-a["t0"] for a,b in zip(sh,sh[1:]) if a["src"]=="wide"),B(129)))
want=[l.strip().split("|") for l in open(G + "lyr.txt",encoding="utf-8") if l.strip()]; f=lambda x:x.replace("　","").replace(" ","").replace("，","")
print("Japanese as supplied:",f("".join(j["s"] for l in show["lyrics"] for j in l["ja"]))==f("".join(w[1] for w in want)),"| Chinese as supplied:",f("".join(l["zh"][0] for l in show["lyrics"]))==f("".join(w[0] for w in want)))
