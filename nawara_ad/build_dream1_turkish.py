import subprocess
src = open("/tmp/claude-0/s/426492720693/scratchpad/build_ad_v2.py").read().rsplit("\nmain()", 1)[0]
exec(compile(src, "v2", "exec"))
WORK = "/tmp/claude-0/s/426492720693/scratchpad/work_d1"
os.makedirs(WORK, exist_ok=True)
RET = "/tmp/claude-0/s/426492720693/scratchpad/dream1/gemini_generated_video_7172ceec.mp4"

# (name, frames, dur, audio source (path, ss) or None, transition-in)
ov = Overlay("01", "Paco Rabanne", "Fame", ["مانجا", "ياسمين", "فانيليا"])
SEGS = [
    ("logo", lambda: logo_frames(1.7, cta=False), 1.7, None, None),
    ("S1", lambda: clip_frames(CLIP1, 0.0, 2.5), 2.5, (CLIP1, 0.0), ("fade", .3)),
    ("S2", lambda: clip_frames(CLIP2, 3.2, 2.0), 2.0, (CLIP2, 3.2), ("fade", .15)),
    ("S3", lambda: clip_frames(CLIP3, 3.5, 2.5), 2.5, (CLIP3, 3.5), ("fade", .15)),
    ("S4", lambda: clip_frames(CLIP4, 5.2, 2.0), 2.0, (CLIP4, 5.2), ("fade", .15)),
    ("D1", lambda: clip_frames(CLIP5, 2.6, 5.0), 5.0, (CLIP5, 2.6), ("fadewhite", .55)),
    ("RET", lambda: clip_frames(RET, 0.0, 7.6), 7.6, (RET, 0.0), ("fadewhite", .5)),
    ("end", lambda: logo_frames(4.4, cta=True), 4.4, None, ("fade", .45)),
]
paths = []
for name, gen, dur, aud, tr in SEGS:
    p = f"{WORK}/{name}.mp4"
    if not os.path.exists(p):
        encode(gen(), p, ov.apply if name == "D1" else None)
    paths.append(p); print("built", name, flush=True)
    if aud:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(aud[1]), "-i", aud[0], "-t", str(dur), "-vn", "-ac", "2", "-ar", "48000", f"{WORK}/{name}.wav"], check=True)
    else:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", str(dur), f"{WORK}/{name}.wav"], check=True)

fc, acc, vprev, aprev, d1 = [], SEGS[0][2], "v0", "a0", None
for i, (name, _, dur, _, tr) in enumerate(SEGS):
    fc.append(f"[{i}:v]format=yuv420p,setsar=1[v{i}]")
    fc.append(f"[{len(SEGS)+i}:a]aresample=48000,aformat=channel_layouts=stereo[a{i}]")
for i in range(1, len(SEGS)):
    name, _, dur, _, (t, d) = SEGS[i]
    off = acc - d
    if name == "D1": d1 = off
    fc.append(f"[{vprev}][v{i}]xfade=transition={t}:duration={d}:offset={off:.3f}[x{i}]")
    fc.append(f"[{aprev}][a{i}]acrossfade=d={d}[ax{i}]")
    vprev, aprev, acc = f"x{i}", f"ax{i}", off + dur
total = acc
music = f"{WORK}/music.wav"
import sys; sys.path.insert(0, "/tmp/claude-0/s/426492720693/scratchpad")
from turkish_music import make_music_turkish
make_music_turkish(music, total, d1)
fc.append(f"[{aprev}]loudnorm=I=-23:TP=-3[orig]")
fc.append(f"[{2*len(SEGS)}:a]loudnorm=I=-17:TP=-2,aecho=0.8:0.5:80|160:0.18|0.1[mus]")
fc.append(f"[orig][mus]amix=inputs=2:duration=first:normalize=0,loudnorm=I=-15:TP=-1.5,alimiter=limit=0.89,atrim=0:{total:.2f}[a]")
cmd = ["ffmpeg", "-v", "error", "-y"]
for p in paths: cmd += ["-i", p]
for name, *_ in SEGS: cmd += ["-i", f"{WORK}/{name}.wav"]
cmd += ["-i", music, "-filter_complex", ";".join(fc), "-map", f"[{vprev}]", "-map", "[a]", "-c:v", "libx264", "-crf", "17",
        "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", f"{OUT}/Nawara_Dream1_Ad_Turkish.mp4"]
subprocess.run(cmd, check=True)
print("total", total)
