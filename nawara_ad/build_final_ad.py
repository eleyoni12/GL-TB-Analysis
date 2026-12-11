import subprocess, sys
src = open("/tmp/claude-0/s/426492720693/scratchpad/build_ad_v2.py").read().rsplit("\nmain()", 1)[0]
exec(compile(src, "v2", "exec"))
sys.path.insert(0, "/tmp/claude-0/s/426492720693/scratchpad")
from turkish_music import make_music_turkish
WORK = "/tmp/claude-0/s/426492720693/scratchpad/work_final"
os.makedirs(WORK, exist_ok=True)
UP = "/root/.claude/uploads/c73aed51-6c00-5add-9e8d-c5a68654b1dc"
A = f"{UP}/32bd66fd-gemini_generated_video_9bd50015.mp4"   # wake-up / closing with the bottle
B = f"{UP}/467ad1f5-gemini_generated_video_62463688.mp4"   # pick, spray, sniff, mango dream
def bd_fn(frame, t):
    if t < 5.0:
        return frame
    lt = t - 5.0
    return Image.blend(frame, ov.apply(frame, lt), ease(lt / 0.4))
ov = Overlay("01", "Paco Rabanne", "Fame", ["مانجا", "ياسمين", "فانيليا"])
SEGS = [
    ("logo", lambda: logo_frames(1.7, cta=False), 1.7, None, None, False),
    ("S1", lambda: clip_frames(CLIP1, 0.0, 2.5), 2.5, (CLIP1, 0.0), ("fade", .3), False),
    ("S2", lambda: clip_frames(CLIP2, 3.2, 2.0), 2.0, (CLIP2, 3.2), ("fade", .15), False),
    ("BD", lambda: clip_frames(B, 0.0, 8.8), 8.8, (B, 0.0), ("fade", .15), True),
    ("A", lambda: clip_frames(A, 0.0, 6.5), 6.5, (A, 0.0), ("fadewhite", .5), False),
    ("end", lambda: logo_frames(4.4, cta=True), 4.4, None, ("fade", .45), False),
]
paths = []
for name, gen, dur, aud, tr, overlay in SEGS:
    p = f"{WORK}/{name}.mp4"
    if not os.path.exists(p):
        encode(gen(), p, bd_fn if overlay else None)
    paths.append(p)
    if aud:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", str(aud[1]), "-i", aud[0], "-t", str(dur), "-vn", "-ac", "2", "-ar", "48000", f"{WORK}/{name}.wav"], check=True)
    else:
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=stereo", "-t", str(dur), f"{WORK}/{name}.wav"], check=True)
fc, acc, vprev, aprev, b1 = [], SEGS[0][2], "v0", "a0", None
n = len(SEGS)
for i in range(n):
    fc.append(f"[{i}:v]format=yuv420p,setsar=1[v{i}]")
    fc.append(f"[{n+i}:a]aresample=48000,aformat=channel_layouts=stereo[a{i}]")
for i in range(1, n):
    name, _, dur, _, (t, d), _ = SEGS[i]
    off = acc - d
    if name == "BD": b1 = off
    fc.append(f"[{vprev}][v{i}]xfade=transition={t}:duration={d}:offset={off:.3f}[x{i}]")
    fc.append(f"[{aprev}][a{i}]acrossfade=d={d}[ax{i}]")
    vprev, aprev, acc = f"x{i}", f"ax{i}", off + dur
total = acc
music = f"{WORK}/music.wav"
make_music_turkish(music, total, b1 - 0.4)
fc.append(f"[{aprev}]aresample=48000,loudnorm=I=-30:TP=-4,aresample=48000,apad[orig]")
fc.append(f"[{2*n}:a]aresample=48000,loudnorm=I=-13:TP=-1.5,aresample=48000,aecho=0.8:0.4:70|140:0.12|0.07[mus]")
fc.append(f"[orig][mus]amix=inputs=2:duration=longest:normalize=0,atrim=0:{total:.2f},loudnorm=I=-13:TP=-1.0,alimiter=limit=0.9,atrim=0:{total:.2f}[a]")
cmd = ["ffmpeg", "-v", "error", "-y"]
for p in paths: cmd += ["-i", p]
for name, *_ in SEGS: cmd += ["-i", f"{WORK}/{name}.wav"]
cmd += ["-i", music, "-filter_complex", ";".join(fc), "-map", f"[{vprev}]", "-map", "[a]", "-c:v", "libx264", "-crf", "17",
        "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", f"{OUT}/Nawara_Final_Turkish.mp4"]
subprocess.run(cmd, check=True)
print("total", total, "music drop", b1 - 0.4)
