"""Genera la cama de sonido de un Short (efectos + pulso de tensión) sin licencias.
Uso: python short_sfx.py carpeta_del_short   (lee timeline.json y sfx.json, escribe sfx.wav)
sfx.json: {"whoosh_cuts": true, "events": [{"t": 7.5, "type": "click"}, {"t": 23, "type": "boom"},
           {"t": 23, "type": "planes", "d": 4}, {"t": 0, "type": "fire", "d": 5}], "music": true}
"""
import json, sys, wave
import numpy as np
from scipy.signal import lfilter

SR = 48000
rng = np.random.default_rng(7)
lp = lambda x, a: lfilter([a], [1, a - 1], x)

def whoosh(d=0.6):
    n = int(d * SR); x = rng.standard_normal(n); out = np.zeros(n)
    for k in range(8):
        s0, s1 = k * n // 8, (k + 1) * n // 8
        out[s0:s1] = lp(x[s0:s1], 0.01 + 0.24 * k / 8)
    return out * np.sin(np.pi * np.arange(n) / n) ** 2

def boom(d=1.6):
    n = int(d * SR); tt = np.arange(n) / SR
    f = 55 * np.exp(-tt * 1.5) + 30
    body = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 3)
    noise = lp(rng.standard_normal(n), 0.05) * np.exp(-tt * 4)
    return body * 1.0 + noise * 2.5

def click(d=0.25):
    n = int(d * SR); tt = np.arange(n) / SR
    a = rng.standard_normal(n) * np.exp(-tt * 120)
    b = np.zeros(n); k = int(0.07 * SR); b[k:] = rng.standard_normal(n - k) * np.exp(-tt[: n - k] * 90) * 0.8
    return lp(a + b, 0.5)

def fire(d):
    n = int(d * SR); base = lp(rng.standard_normal(n), 0.05) * 0.35; cr = np.zeros(n)
    for _ in range(int(d * 14)):
        p = rng.integers(0, max(1, n - 400)); ln = int(rng.integers(40, 300))
        cr[p:p + ln] += rng.standard_normal(ln) * np.exp(-np.arange(ln) / (ln / 4)) * rng.uniform(0.3, 0.9)
    return base + cr * 0.5

def planes(d):
    n = int(d * SR); tt = np.arange(n) / SR
    f = 92 + 4 * np.sin(2 * np.pi * 0.3 * tt); ph = 2 * np.pi * np.cumsum(f) / SR
    x = (np.sign(np.sin(ph)) * 0.25 + np.sin(2 * ph) * 0.2)
    return lp(x + 0.15 * rng.standard_normal(n), 0.08)

def pop(d=0.12):
    n = int(d * SR); tt = np.arange(n) / SR
    return np.sin(2 * np.pi * (900 - 4000 * tt) * tt) * np.exp(-tt * 40)

def mg(d=0.7):
    """Ráfaga de ametralladora: disparos cortos a ~16 por segundo."""
    n = int(d * SR); out = np.zeros(n); shot_n = int(0.05 * SR); st = np.arange(shot_n) / SR
    shot = lp(rng.standard_normal(shot_n), 0.35) * np.exp(-st * 70) + np.sin(2 * np.pi * 120 * st) * np.exp(-st * 50) * 0.6
    t = 0.0
    while t < d - 0.05:
        p = int(t * SR); out[p:p + shot_n] += shot[: n - p] * rng.uniform(0.7, 1.0); t += 1 / 16
    return out

def creak(d=1.2):
    """Chirrido metálico de una válvula al girar."""
    n = int(d * SR); tt = np.arange(n) / SR
    f = 180 + 60 * np.sin(2 * np.pi * 1.3 * tt)
    saw = 2 * ((np.cumsum(f) / SR) % 1) - 1
    am = (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 22 * tt))) * np.sin(np.pi * tt / d)
    return lp(saw * am, 0.25)

def music(total, bpm=100):
    """Pulso grave de tensión: bombo suave en cada tiempo + drone en Re menor."""
    n = int(total * SR); tt = np.arange(n) / SR; out = np.zeros(n)
    drone = (np.sin(2 * np.pi * 73.4 * tt) + 0.5 * np.sin(2 * np.pi * 110 * tt) + 0.35 * np.sin(2 * np.pi * 87.3 * tt))
    drone *= 0.55 + 0.45 * np.sin(2 * np.pi * tt / 8) ** 2
    out += lp(drone, 0.03) * 0.5
    beat = 60 / bpm; k = 0
    kick_n = int(0.35 * SR); kt = np.arange(kick_n) / SR
    kick = np.sin(2 * np.pi * np.cumsum(60 * np.exp(-kt * 8) + 40) / SR) * np.exp(-kt * 9)
    while k * beat < total:
        p = int(k * beat * SR); amp = 1.0 if k % 4 == 0 else 0.55
        out[p:p + kick_n] += kick[: n - p] * amp
        k += 1
    fade = np.minimum(1, np.minimum(tt / 1.0, (total - tt) / 1.5))
    return out * fade

def rotor(d):
    """helicóptero: golpes de aspa (~11 por segundo) con ruido brillante + zumbido de turbina, audible en el móvil."""
    n = int(d * SR); tt = np.arange(n) / SR
    rate = 11 + 0.6 * np.sin(2 * np.pi * 0.2 * tt); ph = np.cumsum(rate) / SR % 1
    env = np.exp(-ph * 9)
    chop = env * (lp(rng.standard_normal(n), 0.25) * 0.9 + np.sin(2 * np.pi * 70 * tt) * 0.8)
    turb = np.sin(2 * np.pi * (1800 + 30 * np.sin(2 * np.pi * 0.5 * tt)) * tt) * 0.05
    return chop + turb

def jet(d):
    """avión de pasajeros: silbido de turbina que sube."""
    n = int(d * SR); tt = np.arange(n) / SR
    return lp(rng.standard_normal(n), 0.12) * 0.7 + np.sin(2 * np.pi * (600 + 500 * tt / d) * tt) * 0.12

def thud(d=.55):
    n=int(d*SR); tt=np.arange(n)/SR
    return np.sin(2*np.pi*(78*tt-18*tt*tt))*np.exp(-tt*15)+lp(rng.standard_normal(n),.045)*np.exp(-tt*24)*.6

def beep(d=.14):
    tt=np.arange(int(d*SR))/SR
    return np.sin(2*np.pi*560*tt)*np.sin(np.pi*tt/d)**2

def alarm(d):
    tt=np.arange(int(d*SR))/SR
    return (np.sin(2*np.pi*120*tt)+.25*np.sin(2*np.pi*240*tt))*(.6+.4*np.sin(2*np.pi*.8*tt)**2)

def norm(x, v): return x / (np.abs(x).max() + 1e-9) * v

def main():
    d = sys.argv[1]
    tl = json.load(open(f"{d}/timeline.json", encoding="utf-8"))
    cfg = json.load(open(f"{d}/sfx.json", encoding="utf-8"))
    total = cfg.get("total_duration", tl["total"] + 3.0); N = int(total * SR); bed = np.zeros(N)
    def put(x, t):
        p = max(0, int(t * SR)); bed[p:p + len(x)] += x[: N - p]
    if cfg.get("music"): bed += norm(music(total, cfg.get("bpm", 100)), cfg.get("music_vol", 0.09))[:N]
    if cfg.get("whoosh_cuts"):
        for s in tl["timeline"][1:]:
            put(norm(whoosh(), 0.10), s["start"] - 0.3)
    gen = {"thud": (thud, 0.14), "beep": (beep, 0.035), "whoosh": (whoosh, 0.08), "boom": (boom, 0.32), "click": (click, 0.22), "pop": (pop, 0.08), "mg": (mg, 0.13), "creak": (creak, 0.10)}
    longg = {"alarm": (alarm, 0.038), "fire": (fire, 0.10), "planes": (planes, 0.10), "rotor": (rotor, 0.4), "jet": (jet, 0.3)}
    for e in cfg.get("events", []):
        if e["type"] in gen:
            f, v = gen[e["type"]]; put(norm(f(), e.get("vol", v)), e["t"])
        else:
            f, v = longg[e["type"]]; x = norm(f(e["d"]), e.get("vol", v))
            fd = np.minimum(1, np.minimum(np.arange(len(x)), np.arange(len(x))[::-1]) / (0.4 * SR)); put(x * fd, e["t"])
    bed = np.clip(bed, -1, 1)
    with wave.open(f"{d}/sfx.wav", "wb") as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR)
        wf.writeframes((bed * 32767).astype(np.int16).tobytes())
    print("sfx.wav", round(total, 2), "s")

main()
