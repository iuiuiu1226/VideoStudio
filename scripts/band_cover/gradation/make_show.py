"""Write show.json for the ぐらでーしょん cover (shots, panels, lyric times). Usage: make_show.py WORKDIR
WORKDIR holds near.mp4 (main camera and sound), wide.mp4 (fixed camera, 0.586 s later), op.mp4 and sc.mp4 (anime, cropped, 30 fps), Huninn.ttf."""
import json, os, sys; G = os.path.abspath(sys.argv[1]) + "/"; HERE = os.path.dirname(os.path.abspath(__file__)) + "/"
b=json.load(open(HERE + "beats.json")); B=lambda n:round(.17+n*60/145,3)      # beat n on the fixed grid
near=dict(zoom=[1.06,1.1],cx=[.52,.52],top=[.085,.09]); wide=dict(zoom=[1.24,1.28],cx=[.5,.5],top=[.137,.142])
J=lambda s,t,row=0,**k:dict(s=s,t=t,row=row,**k)
show=dict(end=56.6,offset=dict(near=0,wide=.586),font=G+"Huninn.ttf",beats=b,
 sources=dict(near=G+"near.mp4",wide=G+"wide.mp4",op=G+"op.mp4",sc=G+"sc.mp4"),
 glow=[[0,13,28.3,37.6,39.9,53],[.0,.18,.42,.55,1,1]], flashes=[B(68),B(96)],
 shots=[dict(t0=0,src="wide",**wide),dict(t0=B(25),src="near",**near),
  dict(t0=B(68),src="near",zoom=[1.06,1.08],cx=[.53,.53],top=[.07,.02]),dict(t0=B(76),src="wide",zoom=[1.24,1.29],cx=[.52,.5],top=[.135,.145],floor=[1330,1500]),
  dict(t0=B(85),src="wide",zoom=[1.4,1.46],cx=[.38,.4],top=[.172,.182],floor=[1400,1560]),dict(t0=B(96),src="near",zoom=[1.06,1.08],cx=[.56,.56],top=[.06,.03])],
 panels=[
  dict(t0=22.22,t1=B(68),tin=.28,tout=0,box=[0,90,1080,690],crop=[14,62,500,319],segs=[["sc",2.4,99,1]],hold=5.5,cut=[[0,0],[1,0],[1,.87],[0,1]],**{"from":[-1100,0]}),
  dict(t0=24.5,t1=B(68),tin=.28,tout=0,box=[0,724,1080,690],crop=[14,62,500,319],segs=[["sc",6.65,99,1]],hold=9.27,cut=[[0,.115],[1,0],[1,1],[0,1]],**{"from":[1100,0]}),
  dict(t0=B(69),t1=32.0,box=[44,338,496,380],crop=[40,78,248,190],segs=[["op",36.15,99,.75]],drift=[29.7,31.6,-190],rot=0,**{"from":[-700,0]}),
  dict(t0=B(69),t1=32.0,box=[540,338,496,380],crop=[268,78,248,190],segs=[["op",36.15,99,.75]],drift=[29.7,31.6,190],rot=0,**{"from":[700,0]}),
  dict(t0=32.05,t1=35.35,box=[230,350,620,366],crop=[70,10,440,260],segs=[["op",28.62,99,.47]],hold=30.1,grow=1.16,rot=-2),
  dict(t0=35.4,t1=B(96),box=[180,340,720,384],crop=[40,20,450,240],segs=[["sc",22.2,99,.75]],colour=[37.6,38.7],rot=1.5),
  dict(t0=B(96)+.05,t1=42.2,box=[170,338,740,384],crop=[80,96,424,220],segs=[["op",55.24,99,.32]],hold=55.84,rot=-2)],
 lyrics=[
  dict(t0=21.42,t1=24.45,y=[1500],size=118,zy=1610,zh=["需要有一點勇氣這點，"],ja=[J("少しの",21.46),J("勇気がいる",22.22)]),
  dict(t0=24.46,t1=28.2,y=[1500],size=130,zy=1610,zh=["我都很清楚"],ja=[J("わかってるよ",24.5)]),
  dict(t0=28.5,t1=32.05,y=[1345,1475],size=[104,140],zy=1590,zh=["每當兩人的距離逐漸靠近"],ja=[J("ふたり",28.72),J("　だんだん",29.8),J("近づく",30.66,1,fx="close"),J("たびに",31.46,1)]),
  dict(t0=32.06,t1=35.3,y=[1350,1480],size=[104,142],zy=1590,zh=["心中無可取代的情感也在不斷地膨脹"],zsize=48,ja=[J("代わりない",32.1),J("感情が",32.98),J("ふんだんに",33.72,1,fx="swell",step=.05)]),
  dict(t0=35.36,t1=39.5,y=[1350,1480],size=[112,136],zy=1590,zh=["為這遲鈍的內心填上色彩，"],grey=[37.6,38.7],ja=[J("鈍い",35.45),J("心に",36.4),J("色付く",37.7,1)]),
  dict(t0=39.86,t1=42.15,y=[1310,1465],size=[118,142],zy=1590,zh=["戀愛就如同漸層色般"],ja=[J("恋は",39.94),J("グラデーション",40.52,1,fx="wave",step=.19)])],
 level=dict(show=[[7.04,22.2],[28.72,53.3]],t=[7,10.5,13.4,28.3,28.9,39.9,40.5,48.9,53],v=[1,101,150,300,520,640,800,900,999]))
json.dump(show,open(G + "show.json", "w", encoding="utf-8"),ensure_ascii=False,indent=1); print("bars: chorus",B(68),"wide",B(76),B(85),"near",B(96))
