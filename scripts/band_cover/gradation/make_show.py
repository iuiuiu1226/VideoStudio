"""Write show.json for the ぐらでーしょん cover (shots, panels, lyric times). Usage: make_show.py WORKDIR
WORKDIR holds near.mp4 (main camera and sound), wide.mp4 (fixed camera, 0.586 s later), op.mp4 and sc.mp4 (anime, cropped, 30 fps),
Huninn.ttf, logo.png (from make_logo.py) and lyr.txt (one "Chinese|Japanese" pair per line)."""
import json, os, sys; G = os.path.abspath(sys.argv[1]) + "/"; HERE = os.path.dirname(os.path.abspath(__file__)) + "/"
b=json.load(open(HERE + "beats.json")); B=lambda n:round(.17+n*60/145,3)      # beat n on the fixed grid
near=lambda n,top,z=(1.06,1.09),cx=(.53,.53),**k:dict(t0=B(n) if n else 0,src="near",zoom=list(z),cx=list(cx),top=top,**k)
wide=lambda n,top,z,cx,**k:dict(t0=B(n) if n else 0,src="wide",zoom=list(z),cx=list(cx),top=top,**k)
J=lambda s,t,row=0,**k:dict(s=s,t=t,row=row,**k)
def L(t0,t1,zh,*ja,size=(92,100),**k):                                     # Instagram safe area: x 160-920, y 210-1600
    two=max(j["row"] for j in ja); return dict(t0=t0,t1=t1,y=[1262,1372] if two else [1350],size=list(size) if two else size[0],zy=1468 if two else 1446,zh=[zh],ja=list(ja),stroke=10,**k)
def pan(t0,t1,src,st,sp,crop,box=(190,268,700,350),**k): return dict(t0=t0,t1=t1,box=list(box),crop=crop,segs=[[src,st,99,sp]],**k)
show=dict(end=56.9,offset=dict(near=0,wide=.586),font=G+"Huninn.ttf",beats=[x for x in b if x<53.6],
 sources=dict(near=G+"near.mp4",wide=G+"wide.mp4",op=G+"op.mp4",sc=G+"sc.mp4"),
 glow=[[0,13,28.3,37.6,39.9,53],[.04,.2,.42,.55,1,1]], flashes=[B(68),B(96)],
 title=dict(t0=-1,t1=3.86,rows=[["ぐらでーしょん",108,335,12],["KANA-BOON feat. 北澤ゆうほ",50,452,8],["一小節樂團 cover",50,526,8]]),
 shots=[wide(0,[.09,.095],(1.24,1.28),(.5,.5),floor=[1520,1660]),wide(9,[.155,.16],(1.5,1.55),(.34,.35),floor=[1600,1740]),wide(16,[.145,.155],(1.4,1.45),(.66,.68),floor=[1570,1710]),
  near(25,[.02,-.015]),wide(38,[.09,.095],(1.24,1.28),(.5,.5),floor=[1520,1660]),near(45,[.1,.1],(1.25,1.3),(.68,.68),floor=[1690,1850]),near(51,[-.04,-.04],floor=[1650,1800]),
  near(68,[.04,0],(1.06,1.08)),wide(76,[.09,.1],(1.24,1.29),(.52,.5),floor=[1520,1660]),wide(85,[.145,.155],(1.4,1.46),(.38,.4),floor=[1570,1710]),
  near(96,[[39.9,.03],[41.6,0],[42.4,-.03],[46.9,-.035],[48.0,.05],[48.6,.055]],(1.06,1.08),(.56,.56),floor=[1600,1760],floor_op=[[42.6,.86],[43.4,0],[48.1,0],[48.58,.5]]),near(117,[.02,.02]),wide(123,[.09,.1],(1.24,1.32),(.5,.5),floor=[1520,1660])],
 panels=[
  pan(3.92,6.84,"op",13.75,.7,[60,20,450,225],hold=15.85,rot=-1.5),
  pan(7.04,10.42,"op",21.9,.85,[10,50,500,250],rot=1.5),
  pan(10.56,12.98,"op",64.53,.32,[30,8,480,240],hold=65.28,rot=-1.5),
  pan(13.2,15.98,"op",17.5,.16,[20,2,490,245],hold=17.96,rot=1.5),
  pan(16.05,18.92,"op",67.0,1.2,[12,70,500,250],rot=-1.5),
  pan(19.0,21.25,"op",10.86,.16,[10,4,500,250],hold=11.22,rot=1.5),
  dict(t0=22.22,t1=B(68),tin=.28,tout=0,box=[120,204,840,536],crop=[14,62,500,319],segs=[["sc",2.4,99,1]],hold=5.5,cut=[[0,0],[1,0],[1,1],[0,.87]],**{"from":[-1100,0]}),
  dict(t0=24.5,t1=B(68),tin=.28,tout=0,box=[120,690,840,536],crop=[14,62,500,319],segs=[["sc",6.65,99,1]],hold=9.27,cut=[[0,0],[1,.13],[1,1],[0,1]],**{"from":[1100,0]}),
  pan(B(69),32.0,"op",36.15,.75,[40,78,248,190],(100,268,440,337),drift=[29.7,31.6,-190],**{"from":[-700,0]}),
  pan(B(69),32.0,"op",36.15,.75,[268,78,248,190],(540,268,440,337),drift=[29.7,31.6,190],**{"from":[700,0]}),
  pan(32.05,35.35,"op",28.62,.47,[70,10,440,248],(230,268,620,350),hold=30.1,grow=1.1,rot=-2),
  pan(35.4,B(96),"sc",22.2,.75,[40,30,450,225],colour=[37.6,38.7],rot=1.5),
  pan(B(96)+.05,42.15,"op",55.24,.32,[80,100,424,212],hold=55.84,rot=-2),
  pan(42.25,44.3,"op",74.6,.34,[10,4,500,250],hold=75.28,rot=1.5),
  pan(48.68,51.0,"op",43.4,.8,[40,78,248,190],(100,268,440,337),snap=[49.36,-150],**{"from":[-700,0]}),
  pan(48.68,51.0,"op",43.4,.8,[268,78,248,190],(540,268,440,337),snap=[49.36,150],**{"from":[700,0]}),
  pan(B(123)+.03,55,"sc",20.62,.42,[60,32,440,220],hold=21.7,rot=-1.5)],
 lyrics=[
  L(-1,3.78,"今天的戀愛氣息也在街道上飛舞著",J("今日だって",-1),J("恋愛が",1.28,1),J("街に",2.5,1),J("舞ってる",3.1,1,fx="wave",step=.08),size=(92,84)),
  L(3.82,6.9,"在這戀愛氛圍中浮現出了一個人的身影",J("浮かんでる",3.88,fx="wave",step=.12),J("影が",4.7),J("ひとりです",5.24,1)),
  L(6.98,10.45,"明天將會有偶然正在等待著你",J("明日には",7.04),J("偶然が",7.78),J("君を",9.08,1),J("待ってる",9.74,1)),
  L(10.5,13.1,"朝著你射去的箭頭如同透明一般",J("向かってる",10.56),J("矢印は",11.32),J("透明",12.36,1,fx="ghost"),size=(92,120)),
  L(13.24,16.0,"話語什麼的之後再補上",J("言葉なら",13.32),J("後付け",14.86)),
  L(16.04,18.98,"因為要替這無法理清的心意",J("片付けきれない",16.1,fx="mess",step=.12),J("気持ちに",17.46,1)),
  L(19.02,21.38,"取上名字這件事情",J("名前を",19.06),J("付ける",19.92),J("のには",20.48),size=(84,84)),
  L(21.42,24.45,"需要有一點勇氣這點，",J("少しの",21.46),J("勇気がいる",22.22)),
  L(24.46,28.2,"我都很清楚",J("わかってるよ",24.5),size=(108,108)),
  L(28.5,32.05,"每當兩人的距離逐漸靠近",J("ふたり",28.72),J("　だんだん",29.8),J("近づく",30.66,1,fx="close"),J("たびに",31.46,1),size=(88,104)),
  L(32.06,35.3,"心中無可取代的情感也在不斷地膨脹",J("代わりない",32.1),J("感情が",32.98),J("ふんだんに",33.72,1,fx="swell",step=.05),size=(88,108)),
  L(35.36,39.5,"為這遲鈍的內心填上色彩，",J("鈍い",35.45),J("心に",36.4),J("色付く",37.7,1),size=(92,120),grey=[37.6,38.7]),
  L(39.86,42.12,"戀愛就如同漸層色般",J("恋は",39.94),J("グラデーション",40.52,1,fx="wave",step=.19),size=(96,106)),
  L(42.16,46.4,"兩人都被曖昧又單純的事物",J("ふたり",42.2),J("　曖昧に",43.16),J("して",43.95),J("単純な",44.28,1),J("ものに",45.46,1),size=(84,104)),
  L(46.42,48.66,"彼此吸引、拉近",J("惹かれ",46.46,fx="gather"),J("寄せられて",47.36,1,fx="close"),size=(104,112)),
  L(48.7,53.45,"兩人也逐漸地變成像磁鐵一般",J("磁石",48.74),J("みたいに",49.36),J("なって",50.42,1),J("ゆくよ",52.16,1),size=(100,108))],
 level=dict(show=[[7.04,22.2],[28.72,54.6]],xy=[100,212],scale=.86,t=[7,10.5,13.4,28.3,28.9,39.9,40.5,48.9,53.2],v=[1,101,150,300,520,640,800,900,999]),
 card=dict(t0=B(129),tin=.83,logo=G+"logo.png",width=730))
json.dump(show,open(G + "show.json", "w", encoding="utf-8"),ensure_ascii=False,indent=1); print("cuts",[round(s["t0"],2) for s in show["shots"]],"card",B(129))
want=[l.strip().split("|") for l in open(G + "lyr.txt",encoding="utf-8") if l.strip()]; f=lambda x:x.replace("　","").replace(" ","").replace("，","")
print("Japanese as supplied:",f("".join(j["s"] for l in show["lyrics"] for j in l["ja"]))==f("".join(w[1] for w in want)),"| Chinese as supplied:",f("".join(l["zh"][0] for l in show["lyrics"]))==f("".join(w[0] for w in want)))
