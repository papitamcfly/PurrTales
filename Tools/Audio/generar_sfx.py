"""
Generador de efectos de sonido de Purr-tales (síntesis procedural estilo sfxr / chiptune suave).

Uso (desde la raíz del repo):
    python Tools/Audio/generar_sfx.py            # genera todos los .wav
    python Tools/Audio/generar_sfx.py jump gem   # genera solo esos

Salida: Assets/_Juego/Resources/Audio/SFX/<id>.wav
Variantes: <id>__1.wav, <id>__2.wav ... (GameAudio elige una al azar).

Solo necesita numpy. Cada sonido es una función corta: cambia sus números y vuelve a correr el script.
Todo es sintetizado desde cero (no usa muestras de terceros), así que no hay temas de licencia.
"""
import os
import sys
import wave

import numpy as np

SR = 44100
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(ROOT, "Assets", "_Juego", "Resources", "Audio", "SFX")

rng = np.random.default_rng(511)  # semilla fija: el resultado es el mismo en cualquier máquina


# ----------------------------------------------------------------------------- utilidades

def t_axis(dur):
    return np.arange(int(SR * dur)) / SR


def note(name):
    """'A4' -> 440 Hz. Acepta sostenidos: 'C#5'."""
    names = {"C": -9, "D": -7, "E": -5, "F": -4, "G": -2, "A": 0, "B": 2}
    n = names[name[0]]
    rest = name[1:]
    if rest.startswith("#"):
        n += 1
        rest = rest[1:]
    elif rest.startswith("b"):
        n -= 1
        rest = rest[1:]
    octave = int(rest)
    return 440.0 * 2 ** ((n + (octave - 4) * 12) / 12)


def sweep(f0, f1, dur, curve="exp"):
    t = t_axis(dur)
    x = t / max(dur, 1e-9)
    if curve == "exp" and f0 > 0 and f1 > 0:
        return f0 * (f1 / f0) ** x
    return f0 + (f1 - f0) * x


def phase(freq):
    return np.cumsum(2 * np.pi * np.asarray(freq) / SR)


def osc(kind, freq, duty=0.5):
    ph = phase(freq)
    if kind == "sine":
        return np.sin(ph)
    if kind == "square":
        return np.where((ph / (2 * np.pi)) % 1.0 < duty, 1.0, -1.0)
    if kind == "tri":
        return 2 * np.abs(2 * ((ph / (2 * np.pi)) % 1.0) - 1) - 1
    if kind == "saw":
        return 2 * ((ph / (2 * np.pi)) % 1.0) - 1
    raise ValueError(kind)


def noise(dur):
    return rng.uniform(-1, 1, int(SR * dur))


def brown(dur):
    w = rng.uniform(-1, 1, int(SR * dur))
    b = np.cumsum(w)
    b -= np.convolve(b, np.ones(400) / 400, mode="same")  # quita la deriva
    return b / (np.max(np.abs(b)) + 1e-9)


def env(n, attack=0.005, decay=None, sustain=1.0, release=0.02, total=None):
    """Envolvente AD(S)R en muestras. decay=None -> decaimiento exponencial hasta el final."""
    n = int(n)
    e = np.ones(n)
    a = min(n, int(SR * attack))
    if a > 0:
        e[:a] = np.linspace(0, 1, a)
    if decay is None:
        rest = n - a
        if rest > 0:
            e[a:] = np.exp(-np.linspace(0, 5, rest))
    else:
        d = min(n - a, int(SR * decay))
        if d > 0:
            e[a:a + d] = np.linspace(1, sustain, d)
        e[a + d:] = sustain
        r = min(n, int(SR * release))
        if r > 0:
            e[-r:] *= np.linspace(1, 0, r)
    return e


def expdecay(n, k=5.0):
    return np.exp(-np.linspace(0, k, int(n)))


def lowpass(x, cutoff):
    """Filtro de un polo con corte fijo o variable (array del mismo largo)."""
    cutoff = np.broadcast_to(np.asarray(cutoff, dtype=float), x.shape)
    a = 1 - np.exp(-2 * np.pi * cutoff / SR)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(len(x)):
        acc += a[i] * (x[i] - acc)
        y[i] = acc
    return y


def highpass(x, cutoff):
    return x - lowpass(x, cutoff)


def bandpass(x, lo, hi):
    return lowpass(highpass(x, lo), hi)


def mix(*parts):
    n = max(len(p) for p in parts)
    out = np.zeros(n)
    for p in parts:
        out[:len(p)] += p
    return out


def at(x, start, total=None):
    """Desplaza x 'start' segundos (para secuenciar notas)."""
    pad = np.zeros(int(SR * start))
    y = np.concatenate([pad, x])
    if total is not None:
        n = int(SR * total)
        y = y[:n] if len(y) >= n else np.concatenate([y, np.zeros(n - len(y))])
    return y


def bitcrush(x, levels=24):
    return np.round(x * levels) / levels


def finish(x, peak=0.85, fade_in=0.002, fade_out=0.01):
    x = np.asarray(x, dtype=float)
    x = x - np.mean(x)
    m = np.max(np.abs(x)) + 1e-9
    x = x / m * peak
    fi = int(SR * fade_in)
    fo = int(SR * fade_out)
    if fi > 0:
        x[:fi] *= np.linspace(0, 1, fi)
    if fo > 0:
        x[-fo:] *= np.linspace(1, 0, fo)
    return x


def loopify(x, xfade=0.15):
    """Cruza el final con el inicio para que el bucle no tenga corte."""
    n = int(SR * xfade)
    head, body, tail = x[:n], x[n:-n], x[-n:]
    ramp = np.linspace(0, 1, n)
    joined = tail * (1 - ramp) + head * ramp
    return np.concatenate([body, joined])


def bell(freq, dur, bright=1.0):
    """Campana: parciales inarmónicos con decaimiento distinto."""
    t = t_axis(dur)
    partials = [(1.0, 1.0, 3), (2.76, 0.5 * bright, 6), (5.40, 0.25 * bright, 9), (8.93, 0.12 * bright, 12)]
    out = np.zeros(len(t))
    for ratio, amp, k in partials:
        out += amp * np.sin(2 * np.pi * freq * ratio * t) * np.exp(-k * t / dur * 1.5)
    return out


def blip(kind, freq, dur, duty=0.5, k=4.0):
    f = np.full(int(SR * dur), float(freq))
    return osc(kind, f, duty) * expdecay(len(f), k) * env(len(f), 0.002, None)


def write(name, x):
    os.makedirs(OUT, exist_ok=True)
    data = (np.clip(x, -1, 1) * 32767).astype("<i2")
    path = os.path.join(OUT, name + ".wav")
    with wave.open(path, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())
    return path


# ----------------------------------------------------------------------------- GATO

def jump(v=0):
    p = [1.0, 1.06, 0.95][v]
    d = 0.13
    f = sweep(280 * p, 640 * p, d)
    tone = osc("square", f, 0.25) * expdecay(len(f), 3.5)
    tone = lowpass(tone, 3500)
    puff = lowpass(noise(0.05), 1800) * expdecay(SR * 0.05, 6) * 0.35
    return finish(mix(tone * 0.8, puff), 0.6)


def wall_jump(v=0):
    p = [1.0, 1.05][v]
    d = 0.14
    f = sweep(340 * p, 760 * p, d)
    tone = lowpass(osc("square", f, 0.25) * expdecay(len(f), 3.5), 3800)
    # raspón de garras: ruido agudo con modulación rápida
    n = noise(0.09)
    am = 0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 55 * t_axis(0.09)))
    scratch = bandpass(n, 2500, 7000) * am * expdecay(len(n), 4) * 0.7
    return finish(mix(scratch, at(tone * 0.8, 0.02)), 0.62)


def land(v=0):
    p = [1.0, 0.92, 1.08][v]
    d = 0.09
    f = sweep(150 * p, 55 * p, d)
    thump = osc("sine", f) * expdecay(len(f), 5)
    dust = lowpass(noise(0.07), 1200 * p) * expdecay(SR * 0.07, 6) * 0.6
    return finish(mix(thump, dust), 0.45)


def land_heavy():
    d = 0.2
    f = sweep(130, 40, d)
    thump = osc("sine", f) * expdecay(len(f), 4)
    dust = lowpass(noise(0.18), sweep(2200, 500, 0.18)) * expdecay(SR * 0.18, 4) * 0.8
    return finish(mix(thump, dust), 0.62)


def dash(v=0):
    p = [1.0, 1.05, 0.96][v]
    d = 0.26
    n = noise(d)
    cut = np.concatenate([sweep(500, 6000 * p, 0.05), sweep(6000 * p, 700, d - 0.05)])
    whoosh = lowpass(lowpass(n, cut), cut * 1.2) * env(len(n), 0.008, None)
    zap = osc("square", sweep(1100 * p, 380 * p, 0.07), 0.3) * expdecay(SR * 0.07, 4) * 0.35
    zap = lowpass(zap, 4000)
    return finish(mix(whoosh, zap), 0.72)


def dash_recharge():
    a = osc("tri", np.full(int(SR * 0.09), note("E6"))) * expdecay(SR * 0.09, 3)
    b = osc("tri", np.full(int(SR * 0.22), note("B6"))) * expdecay(SR * 0.22, 4)
    sparkle = bell(note("E7"), 0.25, 0.6) * 0.25
    return finish(mix(a * 0.7, at(b, 0.06), at(sparkle, 0.06)), 0.5)


def wavedash():
    d = 0.22
    n = noise(d)
    cut = sweep(4500, 800, d)
    whoosh = lowpass(n, cut) * env(len(n), 0.004, None)
    zip_ = lowpass(osc("square", sweep(380, 1500, 0.12), 0.25) * expdecay(SR * 0.12, 2.5), 5000) * 0.5
    return finish(mix(whoosh, zip_), 0.7)


def wall_bounce():
    d = 0.3
    t = t_axis(d)
    f = sweep(180, 820, d) * (1 + 0.08 * np.sin(2 * np.pi * 28 * t))
    boing = lowpass(osc("square", f, 0.35), 3000) * expdecay(len(t), 3.5)
    hit = lowpass(noise(0.04), 2500) * expdecay(SR * 0.04, 6) * 0.6
    return finish(mix(hit, boing), 0.66)


def wall_slide():
    d = 1.2
    n = noise(d)
    t = t_axis(d)
    grain = 0.55 + 0.45 * np.abs(np.sin(2 * np.pi * 13 * t + 2 * np.sin(2 * np.pi * 3 * t)))
    x = bandpass(n, 1500, 5000) * grain
    return finish(loopify(x, 0.2), 0.32, 0, 0)


def death():
    d = 0.42
    poof = lowpass(noise(d), sweep(5000, 400, d)) * expdecay(SR * d, 5)
    drop = lowpass(osc("square", sweep(720, 110, 0.32), 0.5), 2500) * expdecay(SR * 0.32, 2.5) * 0.55
    pop = osc("sine", sweep(300, 60, 0.06)) * expdecay(SR * 0.06, 4)
    return finish(mix(pop, poof * 0.9, drop), 0.75)


def respawn():
    notes = ["C5", "E5", "G5", "C6"]
    parts = []
    for i, nm in enumerate(notes):
        b = osc("tri", np.full(int(SR * 0.12), note(nm))) * expdecay(SR * 0.12, 3.5)
        parts.append(at(b, i * 0.035))
    shimmer = lowpass(noise(0.2), 6000) * env(SR * 0.2, 0.15, None) * 0.08
    return finish(mix(*parts, shimmer), 0.42)


# ----------------------------------------------------------------------------- PORTALES

def _portal_shot(base, wob):
    d = 0.24
    t = t_axis(d)
    f = sweep(base * 2.6, base, d) * (1 + 0.04 * np.sin(2 * np.pi * wob * t))
    mod = np.sin(phase(f * 2.01)) * 2.2
    fm = np.sin(phase(f) + mod)
    body = fm * expdecay(len(t), 3.2)
    sq = lowpass(osc("square", f * 0.5, 0.25), 2500) * expdecay(len(t), 5) * 0.3
    return finish(mix(body, sq), 0.6)


def portal_blue():
    return _portal_shot(520, 32)


def portal_orange():
    return _portal_shot(390, 24)


def portal_fail():
    a = lowpass(osc("square", np.full(int(SR * 0.06), 140.0), 0.5), 1600) * env(SR * 0.06, 0.002, 0.04, 0.7, 0.01)
    b = lowpass(osc("square", np.full(int(SR * 0.08), 110.0), 0.5), 1600) * env(SR * 0.08, 0.002, 0.05, 0.7, 0.02)
    return finish(mix(a, at(b, 0.075)), 0.3)


def portal_enter():
    d = 0.32
    t = t_axis(d)
    f = sweep(220, 1700, d)
    tone = np.sin(phase(f) + 1.5 * np.sin(phase(f * 1.5))) * env(len(t), 0.03, None) * 0.6
    air = lowpass(noise(d), sweep(800, 7000, d)) * env(len(t), 0.05, None) * 0.7
    return finish(mix(air, tone), 0.62)


def portals_clear():
    d = 0.32
    t = t_axis(d)
    f = sweep(900, 200, d)
    trem = 0.6 + 0.4 * np.sin(2 * np.pi * 22 * t)
    x = np.sin(phase(f) + 1.2 * np.sin(phase(f * 2))) * trem * expdecay(len(t), 3)
    return finish(x, 0.35)


# ----------------------------------------------------------------------------- OBJETOS

def gem():
    a = osc("square", np.full(int(SR * 0.07), note("B5")), 0.5) * env(SR * 0.07, 0.002, 0.05, 0.8, 0.01)
    b = osc("square", np.full(int(SR * 0.3), note("E6")), 0.5) * expdecay(SR * 0.3, 4)
    sparkle = bell(note("E7"), 0.3, 0.8) * 0.2
    x = lowpass(mix(a, at(b, 0.065)), 6000)
    return finish(mix(x * 0.7, at(sparkle, 0.065)), 0.55)


def checkpoint():
    d = 0.25
    fwoosh = lowpass(noise(d), sweep(300, 3000, d)) * env(SR * d, 0.12, None) * 0.6
    chord = []
    for i, nm in enumerate(["C5", "E5", "G5", "C6"]):
        b = osc("tri", np.full(int(SR * 0.7), note(nm))) * expdecay(SR * 0.7, 3.2)
        chord.append(at(b * 0.5, 0.12 + i * 0.05))
    glow = bell(note("G6"), 0.8, 0.5) * 0.15
    return finish(mix(fwoosh, *chord, at(glow, 0.3)), 0.55)


def bell_pickup():
    """Cascabel Arcano: momento especial (arpegio de campanas + destellos)."""
    parts = []
    seq = ["G5", "B5", "D6", "F#6", "G6"]
    for i, nm in enumerate(seq):
        parts.append(at(bell(note(nm), 1.4 if i == len(seq) - 1 else 0.6, 1.0) * (0.6 if i < len(seq) - 1 else 0.9), i * 0.11))
    jingle = np.zeros(int(SR * 1.8))
    for k in range(14):  # cascabeleo
        s = 0.5 + k * 0.07 + rng.uniform(-0.01, 0.01)
        ping = bell(rng.uniform(3500, 5200), 0.12, 0.3) * 0.12 * (1 - k / 16)
        jingle = mix(jingle, at(ping, s))
    pad = osc("tri", np.full(int(SR * 1.6), note("G4"))) * env(SR * 1.6, 0.3, None) * 0.2
    return finish(mix(*parts, jingle, pad), 0.7, fade_out=0.15)


def goal():
    """Fanfarria de nivel completado (melodía original)."""
    bpm = 150
    beat = 60 / bpm
    lead = [("G5", 0, 0.5), ("C6", 0.5, 0.5), ("E6", 1, 0.5), ("G6", 1.5, 1.0),
            ("E6", 2.5, 0.5), ("G6", 3, 2.5)]
    bass = [("C3", 0, 1.5), ("G3", 1.5, 1), ("C4", 2.5, 3)]
    harm = [("E5", 1.5, 1.0), ("C5", 3, 2.5), ("E5", 3, 2.5)]
    total = 6 * beat
    out = np.zeros(int(SR * total))
    for nm, st, ln in lead:
        d = ln * beat
        tone = osc("square", np.full(int(SR * d), note(nm)), 0.25)
        t = t_axis(d)
        vib = 1 + 0.004 * np.sin(2 * np.pi * 6 * t) * np.clip(t / 0.25, 0, 1)
        tone = osc("square", note(nm) * vib, 0.25) * env(len(t), 0.005, 0.08, 0.6, min(0.08, d * 0.3))
        out = mix(out, at(lowpass(tone, 5000) * 0.45, st * beat))
    for nm, st, ln in harm:
        d = ln * beat
        tone = osc("square", np.full(int(SR * d), note(nm)), 0.5) * env(SR * d, 0.01, 0.1, 0.5, min(0.1, d * 0.3))
        out = mix(out, at(lowpass(tone, 3000) * 0.2, st * beat))
    for nm, st, ln in bass:
        d = ln * beat
        tone = osc("tri", np.full(int(SR * d), note(nm))) * env(SR * d, 0.005, 0.1, 0.8, 0.05)
        out = mix(out, at(tone * 0.55, st * beat))
    kick_t = [0, 1.5, 2.5]
    for st in kick_t:
        k = osc("sine", sweep(160, 45, 0.12)) * expdecay(SR * 0.12, 5) * 0.6
        out = mix(out, at(k, st * beat))
    return finish(out, 0.75, fade_out=0.2)


# ----------------------------------------------------------------------------- ENEMIGOS

def enemy_hit():
    d = 0.18
    crack = lowpass(noise(0.05), 5000) * expdecay(SR * 0.05, 5)
    drop = osc("square", sweep(900, 90, d), 0.5) * expdecay(SR * d, 3)
    thud = osc("sine", sweep(200, 50, 0.1)) * expdecay(SR * 0.1, 4)
    return finish(mix(crack, lowpass(drop, 3000) * 0.5, thud * 0.8), 0.7)


def bat_defeat():
    squeak = osc("sine", sweep(3200, 1900, 0.09)) * env(SR * 0.09, 0.004, None) * 0.4
    return finish(mix(enemy_hit() * 0.9, at(squeak, 0.01)), 0.7)


def bat_bump():
    d = 0.18
    f = sweep(260, 520, d)
    boing = lowpass(osc("square", f, 0.4), 1800) * expdecay(SR * d, 4)
    squeak = osc("sine", sweep(2600, 2200, 0.05)) * expdecay(SR * 0.05, 3) * 0.25
    return finish(mix(boing, squeak), 0.45)


def slime_squash():
    d = 0.3
    t = t_axis(d)
    f = sweep(320, 110, d) * (1 + 0.15 * np.sin(2 * np.pi * 18 * t))
    goo = np.sin(phase(f) + 2 * np.sin(phase(f * 0.5))) * expdecay(len(t), 3.5)
    wet = lowpass(noise(d), sweep(2500, 300, d)) * expdecay(len(t), 6) * 0.5
    spring = lowpass(osc("square", sweep(200, 600, 0.15), 0.3), 2000) * expdecay(SR * 0.15, 3) * 0.3
    return finish(mix(goo, wet, at(spring, 0.08)), 0.65)


def slime_spit():
    d = 0.14
    p = osc("sine", sweep(550, 180, d)) * expdecay(SR * d, 4)
    puff = bandpass(noise(0.06), 600, 3000) * expdecay(SR * 0.06, 5) * 0.6
    return finish(mix(puff, p), 0.45)


def slime_splash():
    out = bandpass(noise(0.12), 400, 3000) * expdecay(SR * 0.12, 6)
    for i in range(3):
        b = osc("sine", sweep(rng.uniform(500, 900), rng.uniform(1200, 1800), 0.04)) * expdecay(SR * 0.04, 3) * 0.4
        out = mix(out, at(b, 0.02 + i * 0.03))
    return finish(out, 0.4)


def spider_drop():
    d = 0.16
    zip_ = lowpass(osc("saw", sweep(1800, 350, d)), 3500) * env(SR * d, 0.005, None)
    hiss = bandpass(noise(d), 3000, 8000) * env(SR * d, 0.005, None) * 0.3
    return finish(mix(zip_, hiss), 0.35)


def spider_defeat():
    chitter = np.zeros(int(SR * 0.12))
    for i in range(4):
        c = bandpass(noise(0.015), 3000, 9000) * expdecay(SR * 0.015, 4)
        chitter = mix(chitter, at(c, i * 0.025))
    return finish(mix(enemy_hit(), chitter * 0.5), 0.7)


def beetle_defeat():
    crunch = np.zeros(int(SR * 0.15))
    for i in range(5):
        c = bandpass(noise(0.02), 1500, 6000) * expdecay(SR * 0.02, 5) * rng.uniform(0.5, 1)
        crunch = mix(crunch, at(c, i * 0.022 + rng.uniform(0, 0.006)))
    shell = osc("sine", sweep(700, 400, 0.08)) * expdecay(SR * 0.08, 5) * 0.4
    return finish(mix(enemy_hit() * 0.8, crunch * 0.9, shell), 0.7)


def worm_rumble():
    d = 0.75
    t = t_axis(d)
    r = lowpass(brown(d), 180) * (0.7 + 0.3 * np.sin(2 * np.pi * 9 * t))
    grit = lowpass(noise(d), 800) * 0.15
    return finish(mix(r, grit) * env(len(t), 0.15, None) ** 0.4, 0.6, fade_out=0.08)


def worm_bite():
    out = np.zeros(int(SR * 0.2))
    for s in (0.0, 0.08):
        snap = bandpass(noise(0.03), 800, 5000) * expdecay(SR * 0.03, 5)
        thunk = osc("sine", sweep(240, 80, 0.07)) * expdecay(SR * 0.07, 4) * 0.8
        out = mix(out, at(mix(snap, thunk), s))
    return finish(out, 0.6)


def stalactite_shake():
    d = 0.5
    out = np.zeros(int(SR * d))
    s = 0.0
    while s < d - 0.03:
        c = bandpass(noise(0.018), 1200, 6000) * expdecay(SR * 0.018, 5) * rng.uniform(0.4, 1)
        out = mix(out, at(c, s))
        s += rng.uniform(0.025, 0.06)
    tink = bell(2400, 0.2, 0.4) * 0.15
    return finish(mix(out, tink), 0.4)


def _shatter(d, n_pings, lo, hi, body_lp):
    out = bandpass(noise(d * 0.5), 2000, 10000) * expdecay(SR * d * 0.5, 6) * 0.6
    for _ in range(n_pings):
        s = rng.uniform(0, d * 0.5)
        p = bell(rng.uniform(lo, hi), rng.uniform(0.08, 0.25), 0.7) * rng.uniform(0.15, 0.4)
        out = mix(out, at(p, s))
    thud = lowpass(noise(0.08), body_lp) * expdecay(SR * 0.08, 5) * 0.5
    return mix(thud, out)


def stalactite_break():
    return finish(_shatter(0.5, 14, 1800, 5500, 900), 0.6)


def crystal_break():
    return finish(_shatter(0.55, 20, 2200, 6500, 1500), 0.62)


def crystal_bounce():
    d = 0.32
    f = sweep(420, 1400, 0.18)
    boing = osc("tri", f) * expdecay(len(f), 2.5)
    chime = bell(note("E6"), 0.4, 0.9) * 0.5
    return finish(mix(boing, at(chime, 0.03)), 0.6)


def _rumble(d, cutoff, trem):
    t = t_axis(d)
    r = lowpass(brown(d), cutoff) * (0.75 + 0.25 * np.sin(2 * np.pi * trem * t))
    return r


def boulder_rumble():
    d = 0.9
    x = mix(_rumble(d, 140, 7), lowpass(noise(d), 600) * 0.2)
    return finish(x * env(SR * d, 0.1, None) ** 0.35, 0.7, fade_out=0.1)


def _crumble(d, chunks, lp):
    out = lowpass(noise(d), lp) * expdecay(SR * d, 4) * 0.7
    for _ in range(chunks):
        s = rng.uniform(0, d * 0.6)
        c = lowpass(noise(0.04), rng.uniform(600, 2200)) * expdecay(SR * 0.04, 5) * rng.uniform(0.3, 0.9)
        out = mix(out, at(c, s))
    return out


def boulder_break():
    thump = osc("sine", sweep(110, 35, 0.25)) * expdecay(SR * 0.25, 3.5)
    return finish(mix(thump, _crumble(0.6, 14, 1200)), 0.75)


def crumble_crack():
    out = np.zeros(int(SR * 0.3))
    for s in (0.0, 0.07, 0.16):
        c = bandpass(noise(0.025), 1500, 6000) * expdecay(SR * 0.025, 5) * rng.uniform(0.6, 1)
        out = mix(out, at(c, s + rng.uniform(0, 0.01)))
    creak = lowpass(osc("saw", sweep(180, 140, 0.25)), 900) * env(SR * 0.25, 0.03, None) * 0.25
    return finish(mix(out, creak), 0.45)


def crumble_break():
    thump = osc("sine", sweep(160, 60, 0.12)) * expdecay(SR * 0.12, 4) * 0.7
    return finish(mix(thump, _crumble(0.4, 9, 1800)), 0.55)


def crumble_restore():
    pop = osc("sine", sweep(300, 700, 0.08)) * expdecay(SR * 0.08, 3)
    dust = lowpass(noise(0.1), 2000) * env(SR * 0.1, 0.04, None) * 0.3
    return finish(mix(dust, pop), 0.3)


def _bubbles(d, count, lo, hi, size):
    out = np.zeros(int(SR * d))
    for _ in range(count):
        s = rng.uniform(0, d - size)
        f0 = rng.uniform(lo, hi)
        b = osc("sine", sweep(f0, f0 * 2.2, size)) * expdecay(SR * size, 3) * rng.uniform(0.3, 1)
        out = mix(out, at(b, s))
    return out[:int(SR * d)]


def geyser_warn():
    d = 0.6
    b = _bubbles(d, 16, 250, 700, 0.05)
    hiss = bandpass(noise(d), 1500, 6000) * env(SR * d, 0.4, None) ** 0.3 * 0.15
    return finish(mix(b, hiss) * np.linspace(0.5, 1, int(SR * d)), 0.5)


def geyser_erupt():
    d = 0.9
    t = t_axis(d)
    shape = np.minimum(1, t / 0.05) * np.exp(-2.2 * t)
    hiss = bandpass(noise(d), sweep(500, 300, d), sweep(9000, 3000, d)) * shape
    whump = osc("sine", sweep(120, 50, 0.2)) * expdecay(SR * 0.2, 4) * 0.8
    splat = _bubbles(d, 10, 300, 800, 0.04) * 0.3
    return finish(mix(hiss, whump, splat), 0.7)


def tide_warn():
    d = 1.0
    b = _bubbles(d, 26, 150, 450, 0.07)
    t = t_axis(d)
    tone = np.sin(phase(sweep(70, 110, d))) * (t / d) * 0.4
    return finish(mix(b, tone) * np.linspace(0.4, 1, int(SR * d)), 0.55, fade_out=0.08)


def tide_rise():
    d = 1.6
    t = t_axis(d)
    swell = lowpass(brown(d), 300) * (t / d) ** 0.5
    hiss = bandpass(noise(d), 800, 4000) * (t / d) * 0.25
    b = _bubbles(d, 20, 200, 500, 0.06) * 0.5
    x = mix(swell, hiss, b) * np.minimum(1, (d - t) / 0.3)
    return finish(x, 0.6, fade_out=0.05)


# ----------------------------------------------------------------------------- AMBIENTE

def drip(v=0):
    p = [1.0, 1.15, 0.88][v]
    plip = osc("sine", sweep(900 * p, 1900 * p, 0.035)) * expdecay(SR * 0.035, 2.5)
    tail = osc("sine", np.full(int(SR * 0.12), 1500 * p)) * expdecay(SR * 0.12, 6) * 0.25
    return finish(mix(plip, at(tail, 0.03)), 0.3)


def acid_bubble(v=0):
    return finish(_bubbles(0.18, 3 + v, 180, 420, 0.05), 0.22)


def crystal_sparkle(v=0):
    f = [note("E7"), note("B6"), note("G#7")][v]
    return finish(bell(f, 0.35, 0.6), 0.14)


# ----------------------------------------------------------------------------- UI / MENÚ / MAPA

def ui_move():
    x = lowpass(osc("square", np.full(int(SR * 0.035), 1050.0), 0.5), 5000) * env(SR * 0.035, 0.001, 0.02, 0.6, 0.01)
    return finish(x, 0.2)


def ui_confirm():
    a = osc("square", np.full(int(SR * 0.06), note("G5")), 0.25) * env(SR * 0.06, 0.002, 0.03, 0.7, 0.01)
    b = osc("square", np.full(int(SR * 0.18), note("D6")), 0.25) * expdecay(SR * 0.18, 4)
    return finish(lowpass(mix(a, at(b, 0.055)), 5000), 0.42)


def ui_back():
    a = osc("square", np.full(int(SR * 0.06), note("D6")), 0.25) * env(SR * 0.06, 0.002, 0.03, 0.7, 0.01)
    b = osc("square", np.full(int(SR * 0.14), note("G5")), 0.25) * expdecay(SR * 0.14, 4)
    return finish(lowpass(mix(a, at(b, 0.055)), 4000), 0.36)


def ui_tick():
    x = osc("tri", np.full(int(SR * 0.03), 1400.0)) * expdecay(SR * 0.03, 4)
    return finish(x, 0.3)


def map_step(v=0):
    p = [1.0, 1.12][v]
    tap = lowpass(noise(0.03), 1400 * p) * expdecay(SR * 0.03, 6)
    tone = osc("sine", sweep(260 * p, 180 * p, 0.03)) * expdecay(SR * 0.03, 5) * 0.6
    return finish(mix(tap, tone), 0.22)


def map_enter():
    parts = []
    for i, nm in enumerate(["C5", "G5", "C6", "E6"]):
        b = osc("square", np.full(int(SR * 0.1), note(nm)), 0.25) * expdecay(SR * 0.1, 3)
        parts.append(at(b, i * 0.05))
    swish = lowpass(noise(0.35), sweep(600, 5000, 0.35)) * env(SR * 0.35, 0.1, None) * 0.4
    return finish(lowpass(mix(*parts, at(swish, 0.1)), 6000), 0.5)


def map_locked():
    a = osc("square", np.full(int(SR * 0.08), note("E4")), 0.5) * env(SR * 0.08, 0.002, 0.04, 0.6, 0.01)
    b = osc("square", np.full(int(SR * 0.14), note("C4")), 0.5) * env(SR * 0.14, 0.002, 0.06, 0.5, 0.05)
    return finish(lowpass(mix(a, at(b, 0.09)), 1800), 0.3)


def transition():
    d = 0.45
    swipe = lowpass(noise(d), np.concatenate([sweep(400, 4000, d * 0.4), sweep(4000, 500, d - int(SR * d * 0.4) / SR)])[:int(SR * d)])
    swipe *= np.sin(np.linspace(0, np.pi, int(SR * d))) ** 1.5
    return finish(swipe, 0.35, 0.01, 0.03)


def tactical_in():
    d = 0.22
    x = lowpass(noise(d), sweep(300, 2500, d)) * env(SR * d, 0.05, None) * 0.6
    tone = osc("sine", sweep(300, 600, d)) * env(SR * d, 0.05, None) * 0.3
    return finish(mix(x, tone), 0.25)


def tactical_out():
    d = 0.2
    x = lowpass(noise(d), sweep(2500, 300, d)) * env(SR * d, 0.01, None) * 0.6
    tone = osc("sine", sweep(600, 300, d)) * env(SR * d, 0.01, None) * 0.3
    return finish(mix(x, tone), 0.22)


def toast():
    a = osc("tri", np.full(int(SR * 0.12), note("A5"))) * expdecay(SR * 0.12, 3.5)
    b = osc("tri", np.full(int(SR * 0.25), note("E6"))) * expdecay(SR * 0.25, 4)
    return finish(mix(a, at(b, 0.08)), 0.3)


# ----------------------------------------------------------------------------- registro

# id -> (función, número de variantes). Con variantes se escriben id__1.wav, id__2.wav...
SOUNDS = {
    # gato
    "jump": (jump, 3), "wall_jump": (wall_jump, 2), "land": (land, 3), "land_heavy": (land_heavy, 0),
    "dash": (dash, 3), "dash_recharge": (dash_recharge, 0), "wavedash": (wavedash, 0),
    "wall_bounce": (wall_bounce, 0), "wall_slide": (wall_slide, 0), "death": (death, 0), "respawn": (respawn, 0),
    # portales
    "portal_blue": (portal_blue, 0), "portal_orange": (portal_orange, 0), "portal_fail": (portal_fail, 0),
    "portal_enter": (portal_enter, 0), "portals_clear": (portals_clear, 0),
    # objetos
    "gem": (gem, 0), "checkpoint": (checkpoint, 0), "bell_pickup": (bell_pickup, 0), "goal": (goal, 0),
    # enemigos y peligros
    "enemy_hit": (enemy_hit, 0), "bat_defeat": (bat_defeat, 0), "bat_bump": (bat_bump, 0),
    "slime_squash": (slime_squash, 0), "slime_spit": (slime_spit, 0), "slime_splash": (slime_splash, 0),
    "spider_drop": (spider_drop, 0), "spider_defeat": (spider_defeat, 0), "beetle_defeat": (beetle_defeat, 0),
    "worm_rumble": (worm_rumble, 0), "worm_bite": (worm_bite, 0),
    "stalactite_shake": (stalactite_shake, 0), "stalactite_break": (stalactite_break, 0),
    "crystal_bounce": (crystal_bounce, 0), "crystal_break": (crystal_break, 0),
    "boulder_rumble": (boulder_rumble, 0), "boulder_break": (boulder_break, 0),
    "crumble_crack": (crumble_crack, 0), "crumble_break": (crumble_break, 0), "crumble_restore": (crumble_restore, 0),
    "geyser_warn": (geyser_warn, 0), "geyser_erupt": (geyser_erupt, 0),
    "tide_warn": (tide_warn, 0), "tide_rise": (tide_rise, 0),
    # ambiente
    "drip": (drip, 3), "acid_bubble": (acid_bubble, 2), "crystal_sparkle": (crystal_sparkle, 3),
    # UI
    "ui_move": (ui_move, 0), "ui_confirm": (ui_confirm, 0), "ui_back": (ui_back, 0), "ui_tick": (ui_tick, 0),
    "map_step": (map_step, 2), "map_enter": (map_enter, 0), "map_locked": (map_locked, 0),
    "transition": (transition, 0), "tactical_in": (tactical_in, 0), "tactical_out": (tactical_out, 0),
    "toast": (toast, 0),
}


# Estilo elegido por el equipo para cada efecto (votación del sound test). Lo que no aparece aquí usa el estilo A
# de este archivo. B = indie moderno, C = arcade 8-bit; sus funciones están en estilos_sfx.py.
ESTILO_ELEGIDO = {
    "land": "C", "dash_recharge": "B", "death": "C", "portal_enter": "B", "portal_fail": "C",
    "gem": "B", "checkpoint": "B", "bell_pickup": "B", "goal": "B", "bat_defeat": "B", "crystal_break": "B",
    "ui_confirm": "B", "ui_back": "B", "map_enter": "B", "transition": "B",
}


def remove_old(name, keep):
    """Borra versiones anteriores de un efecto que ya no se van a escribir (y su .meta de Unity)."""
    if not os.path.isdir(OUT):
        return
    for f in os.listdir(OUT):
        base = f[:-5] if f.endswith(".meta") else f
        if not base.endswith(".wav") or base in keep:
            continue
        stem = base[:-4]
        if stem == name or stem.startswith(name + "__"):
            os.remove(os.path.join(OUT, f))


def main(names):
    todo = names or list(SOUNDS)
    for name in todo:
        if name not in SOUNDS:
            print("No existe:", name)
            continue
        style = ESTILO_ELEGIDO.get(name, "A")
        variants = SOUNDS[name][1] if style == "A" else 0
        keep = {f"{name}__{v + 1}.wav" for v in range(variants)} if variants else {name + ".wav"}
        remove_old(name, keep)
        if style != "A":
            import estilos_sfx  # aquí y no arriba: estilos_sfx también importa este archivo
            write(name, getattr(estilos_sfx, f"{name}_{style}")())
            print("ok", name, f"(estilo {style})")
            continue
        fn, variants = SOUNDS[name]
        if variants:
            for v in range(variants):
                write(f"{name}__{v + 1}", fn(v))
        else:
            write(name, fn())
        print("ok", name, f"({variants} variantes)" if variants else "")


if __name__ == "__main__":
    main(sys.argv[1:])
