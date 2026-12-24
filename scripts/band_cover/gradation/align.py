"""Several time estimates per phrase from whisper forced alignment over long windows. Usage: align.py show.json VOICE.wav OUT.json"""
# whisper alignment over long windows with several lines each, on the voice and on the full recording; every phrase gets several estimates
import json,sys,numpy as np,soundfile as sf
from scipy.signal import resample_poly
from faster_whisper import WhisperModel; from faster_whisper.tokenizer import Tokenizer
plan=json.load(open(sys.argv[1])); L=[[(j["s"].replace("　",""),max(0,j["t"])) for j in l["ja"]] for l in plan["lyrics"]]; b0=[max(0,l["t0"]) for l in plan["lyrics"]]; b1=[l["t1"] for l in plan["lyrics"]]
m=WhisperModel("medium",device="cpu",compute_type="int8",local_files_only=True,cpu_threads=2); tk=Tokenizer(m.hf_tokenizer,True,task="transcribe",language="ja"); R={}
f0=sys.argv[2]; x,sr=sf.read(f0,dtype="float32"); y=resample_poly(x.mean(1),160,441).astype(np.float32)
for a,b in ((0,3),(0,5),(1,4),(2,6),(3,8),(5,9),(8,11),(7,12),(9,13),(11,16),(12,16),(13,16)):
    s=max(0,b0[a]-1.0); e=min(53.9,b1[b-1]+.8); z=y[int(s*16000):int(e*16000)]; z=z/np.abs(z).max(); f=m.feature_extractor(z); nf=min(f.shape[-1],3000); f=np.pad(f[:,:3000],((0,0),(0,max(0,3000-f.shape[-1]))))
    own=[(i,k) for i in range(a,b) for k,p in enumerate(L[i]) for _ in p[0]]; al=m.find_alignment(tk,[tk.encode("".join(p[0] for i in range(a,b) for p in L[i]))],m.encode(f),nf)[0]; c=0; seen=set()
    for w in al:
        for ch in w["word"]:
            if c<len(own) and own[c] not in seen:
                seen.add(own[c])
                if c>0: R.setdefault("%d,%d"%own[c],[]).append(round(s+float(w["start"]),2))
            c+=1
json.dump(R,open(sys.argv[3],"w"))
