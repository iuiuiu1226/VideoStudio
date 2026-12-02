import json,subprocess
S='/tmp/claude-0/-home-user-VideoStudio/f41d6d9c-d2c8-5258-a83d-f961c4607f8b/scratchpad/'
d=json.load(open(S+'clip5_plan.json'));O=1690.0;F=0.012
v=[];a=[];n=0
for i,p in enumerate(d['pieces']):
    s,e=p['s']-O,p['e']-O;du=e-s
    v.append(f"[0:v]trim=start={s:.3f}:end={e:.3f},setpts=PTS-STARTPTS[v{i}];")
    a.append(f"[0:a]atrim=start={s:.3f}:end={e:.3f},asetpts=PTS-STARTPTS,afade=t=in:d={F},afade=t=out:st={max(0,du-F):.3f}:d={F}[a{i}];")
n=len(d['pieces'])
cat=''.join(f"[v{i}][a{i}]" for i in range(n))+f"concat=n={n}:v=1:a=1[vc][ac];[vc]tpad=stop_mode=clone:stop_duration=0.8[vo];[ac]apad=pad_dur=0.8[ao]"
open(S+'filter5.txt','w').write('\n'.join(v+a)+'\n'+cat)
out=S+'clip5_src_v1.mp4'
subprocess.run(['ffmpeg','-nostdin','-y','-loglevel','error','-ss','1690','-t','300','-i',S+'src/src.mp4','-filter_complex_script',S+'filter5.txt','-map','[vo]','-map','[ao]','-c:v','libx264','-preset','medium','-crf','24','-pix_fmt','yuv420p','-r','30','-c:a','aac','-b:a','128k','-ar','48000',out],check=True)
print(out)
