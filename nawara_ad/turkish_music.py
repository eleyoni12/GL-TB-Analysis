"""Synthesised Turkish-style track: Hicaz makam on D, 9/8 karsilama groove,
ney lead, saglama (Karplus-Strong) ostinato, darbuka + davul, string drone."""
import math, wave
import numpy as np

SR = 44100
D4 = 62

def hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)

def ks(freq, dur, bright=0.5, decay=0.9965, rng=None):
    n = int(dur * SR)
    N = max(2, int(SR / freq))
    buf = (rng.uniform(-1, 1, N) if rng is not None else np.random.uniform(-1, 1, N))
    buf = buf - buf.mean()
    out = np.empty(n)
    b = list(buf)
    k = 0
    prev = 0.0
    for i in range(n):
        cur = b[k]
        out[i] = cur
        b[k] = decay * (bright * cur + (1 - bright) * b[(k + 1) % N])
        k = (k + 1) % N
    return out * np.minimum(1, np.arange(n) / 80.0)

def ney(m, dur, vib=0.0045, rng=None, vel=1.0):
    n = int(dur * SR)
    t = np.arange(n) / SR
    f = hz(m) * (1 + vib * np.sin(2 * np.pi * 5.3 * t) * np.minimum(1, t / 0.25))
    ph = 2 * np.pi * np.cumsum(f) / SR
    s = np.sin(ph) + 0.32 * np.sin(2 * ph) + 0.14 * np.sin(3 * ph) + 0.05 * np.sin(4 * ph)
    breath = (rng.standard_normal(n) if rng is not None else np.random.randn(n))
    breath = np.convolve(breath, np.ones(6) / 6, mode="same") * 0.10
    env = np.minimum(1, t / 0.045) * np.minimum(1, np.maximum(0, (dur - t)) / 0.09)
    return (s * 0.55 + breath) * env * vel

def pad(m, dur):
    n = int(dur * SR)
    t = np.arange(n) / SR
    s = 0
    for det in (-0.004, 0.0, 0.004):
        ph = 2 * np.pi * hz(m) * (1 + det) * t
        s = s + (np.sin(ph) + 0.5 * np.sin(2 * ph) + 0.3 * np.sin(3 * ph) + 0.2 * np.sin(4 * ph) * np.sin(0.7 * t))
    env = np.minimum(1, t / 0.6) * np.minimum(1, np.maximum(0, dur - t) / 0.6)
    return s / 3 * env

def darbuka(kind, rng):
    if kind == "dum":
        n = int(0.28 * SR); t = np.arange(n) / SR
        f = 70 + 85 * np.exp(-t * 26)
        s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 11)
        s += 0.25 * rng.standard_normal(n) * np.exp(-t * 90)
        return s
    if kind == "tek":
        n = int(0.12 * SR); t = np.arange(n) / SR
        ns = np.diff(rng.standard_normal(n + 1))
        return ns * np.exp(-t * 55) * 0.8 + 0.35 * np.sin(2 * np.pi * 540 * t) * np.exp(-t * 60)
    n = int(0.08 * SR); t = np.arange(n) / SR      # ka
    return np.diff(rng.standard_normal(n + 1)) * np.exp(-t * 80) * 0.45

def davul(rng):
    n = int(0.4 * SR); t = np.arange(n) / SR
    f = 52 + 60 * np.exp(-t * 20)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7) + 0.3 * rng.standard_normal(n) * np.exp(-t * 120)

# Hicaz phrases: (midi, eighths). 18 eighths = 2 bars of 9/8
PH1 = [(69, 3), (70, 1), (69, 1), (67, 2), (66, 2), (67, 1), (69, 3), (67, 1), (66, 1), (63, 3)]
PH2 = [(74, 3), (72, 1), (70, 1), (69, 2), (67, 2), (66, 1), (67, 3), (66, 1), (63, 1), (62, 3)]
OSTI = [62, 66, 67, 69, 67, 66, 63, 66, 62]            # saz ostinato, one note per eighth (D F# G A G F# Eb F# D)

def make_music_turkish(path, dur, drop, seed=7):
    rng = np.random.default_rng(seed)
    N = int(SR * (dur + 1.0))
    L = np.zeros(N); R = np.zeros(N)
    def add(sig, start, gl=1.0, gr=None, pan=0.0):
        i = int(start * SR)
        if i < 0 or i >= N: return
        j = min(N, i + len(sig))
        gr = gl if gr is None else gr
        L[i:j] += sig[:j - i] * gl * (1 - max(0, pan)); R[i:j] += sig[:j - i] * gr * (1 + min(0, pan))
    e_in, e = 0.27, 0.165                                # eighth length: free intro / groove
    # ---- intro: ney solo over a drone (before the drop)
    t = 0.0; phr = [PH1, PH2]; pi_ = 0
    while t < drop - 0.1:
        for (m, ne) in phr[pi_ % 2]:
            d = ne * e_in
            if t + 0.05 >= drop: break
            d = min(d, drop - t)
            add(ney(m, d + 0.05, rng=rng), t, 0.34, 0.34)
            if ne >= 2:                                    # grace note
                add(ney(m + 2 if m not in (66, 63) else m + 1, 0.07, rng=rng), t - 0.06, 0.18, 0.18)
            t += d
        pi_ += 1
    for k in range(int(drop / 1.6) + 1):                   # saz drone tremolo D-A
        s0 = k * 1.6
        if s0 >= drop: break
        for m in (50, 57):
            add(ks(hz(m), 1.6, rng=rng), s0, 0.16)
    add(pad(50, drop + 0.5), 0.0, 0.10)
    add(pad(57, drop + 0.5), 0.0, 0.07)
    # riser
    rl = min(1.8, drop)
    tt = np.arange(int(rl * SR)) / SR
    add(np.diff(rng.standard_normal(len(tt) + 1)) * (tt / rl) ** 2 * 0.5, drop - rl, 0.25)
    # ---- groove (after the drop)
    bar = 9 * e
    nbars = int((dur - drop) / bar) + 2
    pat = {0: "dum", 2: "tek", 4: "dum", 6: "tek", 7: "ka", 8: "ka"}
    for b in range(nbars):
        t0 = drop + b * bar
        for i in range(9):
            ts = t0 + i * e
            if ts >= dur: break
            if i in pat:
                add(darbuka(pat[i], rng), ts, 0.55 if pat[i] == "dum" else 0.33)
            if i in (0, 4):
                add(davul(rng), ts, 0.38)
            if i in (1, 3, 5):
                add(darbuka("ka", rng), ts + 0.0, 0.12)
            # saz ostinato (two strings, light pan)
            add(ks(hz(OSTI[i] + 12), 0.34, bright=0.55, rng=rng), ts, 0.20, 0.14)
            if i in (0, 3, 6):
                add(ks(hz(50 if i != 3 else 57), 0.55, bright=0.5, rng=rng), ts, 0.22)
    # string pad + ney melody over the groove
    t = drop; k = 0
    total_bars = (dur - drop) / bar
    for b in range(0, int(total_bars) + 1):
        root = 50 if (b // 2) % 2 == 0 else 55
        add(pad(root, bar * 1.15), drop + b * bar - 0.05, 0.075)
        add(pad(root + 7, bar * 1.15), drop + b * bar - 0.05, 0.05)
    t = drop
    while t < dur - 0.3:
        for (m, ne) in phr[k % 2]:
            d = ne * e
            if t >= dur - 0.2: break
            add(ney(m + 12 * (1 if m < 66 else 0), d + 0.04, rng=rng, vel=1.0), t, 0.30, 0.30)
            if ne >= 2:
                add(ney(m + 12 * (1 if m < 66 else 0) + 2, 0.05, rng=rng), t - 0.045, 0.14, 0.14)
            t += d
        k += 1
    out = np.stack([L, R], 1)[: int(SR * (dur + 0.5))]
    tm = np.arange(len(out)) / SR
    out *= np.minimum(1, tm / 0.5)[:, None] * np.minimum(1, np.maximum(0, (dur + 0.4 - tm)) / 1.6)[:, None]
    out = np.tanh(out * 1.6) / np.tanh(1.6)                # soft clip glue
    out = out / max(1e-6, np.abs(out).max()) * 0.9
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((np.clip(out, -1, 1) * 32767).astype("<i2").tobytes())

if __name__ == "__main__":
    import sys
    make_music_turkish(sys.argv[1], float(sys.argv[2]), float(sys.argv[3]))
