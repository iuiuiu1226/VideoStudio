import json,sys
d=json.load(open(sys.argv[1])); d["crf"]=15; L=lambda a,b,*t:{"at":a,"to":b,"style":"lyric","text":list(t),"y":.705}
d["words"]=[{"at":0,"to":3.3,"style":"title","text":["SPYAIR","オレンジ","一小節樂團 cover"],"y":.205,"x":.4},
 L(7.6,9.98,"あと1秒だけ","再一秒就好"),L(9.98,12.25,"もう1秒だけ","再多一秒就好"),L(12.35,17.3,"なんて　惜しみながら行くよ","即使如此不捨，也要繼續前行"),
 {"at":19.5,"to":20.87,"style":"crowd","text":["你這樣還敢打？"],"y":.462,"x":.52},
 {"at":20.9,"to":21.75,"style":"singer","text":["打！"],"y":.27,"x":.56},{"at":21.87,"to":23.2,"style":"singer","text":["打！"],"y":.27,"x":.56},
 {"at":23.4,"to":24.45,"style":"singer","text":["哪次不打！"],"y":.27,"x":.56},{"at":24.55,"to":25.7,"style":"singer","text":["哪次不打！"],"y":.27,"x":.56},
 L(31.4,35.8,"きっと","一定……")]
json.dump(d,open(sys.argv[2],"w"),ensure_ascii=False,indent=1)
