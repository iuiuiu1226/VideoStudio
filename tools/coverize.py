"""把已經剪好的成片前面接 1 秒封面（無聲），整支轉成 1080x1920、30 格、20 MB 以內（下載頁／存雲端用），再把封面嵌進 MP4。
原片不動、另存新檔。用在使用者自己後製好的成片（例如雲端「BK課程成片」），我們自己剪的片子在 gen_epXX 裡就會放封面。

用法：python3 tools/coverize.py 成片.mp4 封面.jpg 輸出_封面版.mp4 [--limit 19.2]
"""
import argparse, os, subprocess

ap = argparse.ArgumentParser()
ap.add_argument("src"); ap.add_argument("cover"); ap.add_argument("out")
ap.add_argument("--limit", type=float, default=19.2, help="檔案上限 MB（下載頁每檔 20 MB）")
a = ap.parse_args()

dur = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", a.src],
                           capture_output=True, text=True, check=True).stdout) + 1.0
vk = int((a.limit * 1e6 - 300e3) * 8 / dur / 1000) - 128          # 預留嵌入封面約 0.3 MB、聲音 128k
flt = ("[1:v]scale=1080:1920:flags=lanczos,fps=30,format=yuv420p,setsar=1,trim=duration=1,setpts=PTS-STARTPTS[cv];"
       "[2:a]atrim=duration=1,asetpts=PTS-STARTPTS[ca];"
       "[0:v]scale=1080:1920:flags=lanczos,fps=30,format=yuv420p,setsar=1,setpts=PTS-STARTPTS[mv];"
       "[0:a]aresample=48000,asetpts=PTS-STARTPTS[ma];"
       "[cv][ca][mv][ma]concat=n=2:v=1:a=1[v][a]")
ins = ["-i", a.src, "-loop", "1", "-framerate", "30", "-t", "1", "-i", a.cover,
       "-f", "lavfi", "-t", "1", "-i", "anullsrc=r=48000:cl=stereo"]
common = ["-filter_complex", flt, "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "slow", "-b:v", f"{vk}k",
          "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"]
log, tmp, emb = a.out + ".pass", a.out + ".tmp.mp4", a.out + ".emb.jpg"
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, *common, "-pass", "1", "-passlogfile", log, "-an", "-f", "null", "/dev/null"], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", *ins, *common, "-pass", "2", "-passlogfile", log, "-c:a", "aac", "-b:a", "128k", tmp], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", a.cover, "-q:v", "4", emb], check=True)
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", tmp, "-i", emb, "-map", "0", "-map", "1", "-c", "copy",
                "-disposition:v:1", "attached_pic", "-movflags", "+faststart", a.out], check=True)
for f in [tmp, emb] + [os.path.join(os.path.dirname(a.out) or ".", x) for x in os.listdir(os.path.dirname(a.out) or ".")
                       if x.startswith(os.path.basename(log))]:
    if os.path.exists(f): os.remove(f)
print("DONE", a.out, round(os.path.getsize(a.out) / 1e6, 1), "MB", vk, "k", round(dur, 1), "s")
