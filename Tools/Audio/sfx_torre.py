"""
Efectos del Nivel 2 (Torre): campanas de bronce, mecanismos de relojería, trampas y magia rúnica.
Cada efecto tiene tres estilos, igual que los del Nivel 1:
  A = bronce y mecanismo (base)   B = indie moderno (capas + eco de torre)   C = arcade 8-bit.

Uso (desde la raíz del repo):
    python Tools/Audio/sfx_torre.py                  # escribe el estilo elegido de cada efecto al juego
    python Tools/Audio/sfx_torre.py --todos <dir>    # escribe los 3 estilos (<id>__A/B/C.wav) para escucharlos

El estilo que usa el juego está en ESTILO_TORRE (lo que no aparece usa A).
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generar_sfx as g  # noqa: E402
from generar_sfx import (SR, at, bandpass, bell, env, expdecay, finish, highpass, lowpass, mix, noise,  # noqa: E402
                         note, osc, sweep, t_axis, write)
from estilos_sfx import air, arp, crush, detuned, reverb, sat, sfxr, trim  # noqa: E402

rng = np.random.default_rng(2525)

# Estilo elegido en la votación del sound test (lo que no aparece usa A).
ESTILO_TORRE = {
    "gate_open": "B", "bell_block": "B", "crusher_tell": "B", "brazier_flame": "B", "armor_defeat": "B",
    "spring": "B", "bubble_catch": "B", "bubble_pop": "B", "orb_break": "B", "echo_slide": "B",
    "key_pickup": "B", "rush_chime": "B", "rush_done": "B", "spikes_out": "C", "bolt_stick": "C",
}


# ----------------------------------------------------------------------------- piezas

def bronze(f, dur, bright=1.0, k=1.0):
    """Campana de bronce de torre: hum, prime, tercera menor, quinta, nominal... con batido leve."""
    t = t_axis(dur)
    parts = [(0.5, 0.45, 1.0), (1.0, 1.0, 2.2), (1.19, 0.5, 3.5), (1.5, 0.3, 4.5), (2.0, 0.6, 5.5),
             (2.51, 0.28 * bright, 7.5), (2.99, 0.22 * bright, 9), (4.17, 0.14 * bright, 13), (5.43, 0.08 * bright, 17)]
    out = np.zeros(len(t))
    for r, a, d in parts:
        out += a * (np.sin(2 * np.pi * f * r * t) + 0.6 * np.sin(2 * np.pi * f * r * 1.0025 * t)) * np.exp(-d * k * t / dur * 1.3)
    strike = bandpass(noise(0.012), 1500, 9000) * expdecay(SR * 0.012, 4) * 0.8
    return mix(out / 1.6, strike)


def clank(f, dur, k=6.0):
    """Golpe de metal: parciales inarmónicos cortos + chasquido."""
    t = t_axis(dur)
    out = np.zeros(len(t))
    for r, a in ((1.0, 1.0), (1.47, 0.7), (2.09, 0.55), (2.56, 0.4), (3.4, 0.3), (4.7, 0.2)):
        out += a * np.sin(2 * np.pi * f * r * t + rng.uniform(0, 6.28)) * np.exp(-k * (1 + r * 0.4) * t / dur)
    click = highpass(noise(0.006), 2500) * expdecay(SR * 0.006, 3)
    return mix(out / 2.5, click * 0.7)


def thud(f0, f1, dur, k=4.0):
    return osc("sine", sweep(f0, f1, dur)) * expdecay(SR * dur, k)


def click(lo=1500, hi=7000, dur=0.012, amp=1.0):
    return bandpass(noise(dur), lo, hi) * expdecay(SR * dur, 4) * amp


def grind(dur, cutoff=500, rate=23):
    """Piedra arrastrándose: ruido grave con aspereza."""
    t = t_axis(dur)
    rough = 0.6 + 0.4 * np.abs(np.sin(2 * np.pi * rate * t + rng.uniform(0, 3) * np.sin(2 * np.pi * 3.1 * t)))
    return lowpass(g.brown(dur), cutoff) * rough


def pluck(f, dur, damp=0.996):
    """Cuerda (Karplus-Strong): la ballesta."""
    n = int(SR * dur)
    p = int(SR / f)
    buf = rng.uniform(-1, 1, p)
    out = np.empty(n)
    for i in range(n):
        out[i] = buf[i % p]
        buf[i % p] = damp * 0.5 * (buf[i % p] + buf[(i + 1) % p])
    return out


def echo(x, delay, fb=0.45, taps=4, lp=3000):
    out = x.copy()
    y = x
    for i in range(1, taps + 1):
        y = lowpass(y, lp) * fb
        out = mix(out, at(y, delay * i))
    return out


def repitch(x, r):
    idx = np.arange(0, len(x) - 1, r)
    return np.interp(idx, np.arange(len(x)), x)


def chorus(x):
    return mix(x, repitch(x, 1.006) * 0.6, repitch(x, 0.994) * 0.6)[:len(x)]


def nes_noise(dur, hold=8, k=4.0):
    """Ruido de NES: muestra-y-retiene (más 'hold' = más grave)."""
    n = int(SR * dur)
    v = rng.choice([-1.0, 1.0], n // hold + 1)
    return np.repeat(v, hold)[:n] * expdecay(n, k)


def hall(x, time=1.4, wet=0.32, tone=4200):
    """Eco de torre de piedra."""
    return trim(reverb(x, time, wet, tone, pre=0.02))


# ============================================================================= ESTILO A · bronce y mecanismo

def gong_A():
    body = bronze(110, 2.4, 1.0)
    swell = lowpass(noise(2.4), 300) * env(SR * 2.4, 0.08, None) * 0.25
    return finish(mix(thud(90, 55, 0.4) * 0.6, body, swell), 0.85, fade_out=0.1)


def gate_open_A():
    rune = arp("sine", ["E5", "G#5", "B5", "E6"], 0.06, 0.35, k=3) * 0.5
    stone = grind(0.45, 450) * env(SR * 0.45, 0.05, None) * 0.7
    return finish(mix(stone, at(rune, 0.05)), 0.6)


def gate_close_A():
    stone = grind(0.3, 400) * env(SR * 0.3, 0.02, None) * 0.6
    shut = mix(thud(150, 60, 0.25), clank(220, 0.25) * 0.5)
    tone = arp("sine", ["B5", "E5"], 0.07, 0.25, k=3) * 0.35
    return finish(mix(stone, at(shut, 0.22), at(tone, 0.2)), 0.6)


def cannon_load_A():
    lock = clank(320, 0.2) * 0.8
    hum = osc("sine", sweep(180, 360, 0.5)) * env(SR * 0.5, 0.05, None) ** 0.6 * (0.7 + 0.3 * np.sin(2 * np.pi * 18 * t_axis(0.5))) * 0.5
    ring = bronze(440, 0.6, 0.6, 1.4) * 0.3
    return finish(mix(lock, at(hum, 0.03), at(ring, 0.02)), 0.6)


def cannon_fire_A():
    boom = thud(130, 38, 0.5, 3.5)
    blast = lowpass(noise(0.35), sweep(3500, 300, 0.35)) * expdecay(SR * 0.35, 4) * 0.8
    ring = bronze(220, 1.0, 0.8, 1.2) * 0.45
    return finish(sat(mix(boom, blast, ring), 1.6), 0.85, fade_out=0.06)


def spikes_out_A():
    shing = highpass(noise(0.09), 3500) * env(SR * 0.09, 0.002, None) * 0.6
    metal = clank(1700, 0.14, 7) * 0.6
    return finish(mix(shing, metal), 0.32)


def bell_block_A():
    ding = bell(note("E5"), 0.35, 0.6)
    under = osc("sine", np.full(int(SR * 0.3), note("E4"))) * expdecay(SR * 0.3, 5) * 0.4
    return finish(mix(ding, under), 0.32)


def crossbow_fire_A():
    twang = pluck(160, 0.35, 0.993) * expdecay(SR * 0.35, 3)
    snap = click(800, 5000, 0.02, 1.2)
    whoosh = air(0.18, 600, 4000, 0.15) * env(SR * 0.18, 0.003, None) * 0.5
    return finish(mix(snap, twang * 0.8, at(whoosh, 0.02)), 0.45)


def bolt_stick_A():
    hit = mix(lowpass(noise(0.05), 1800) * expdecay(SR * 0.05, 5), thud(260, 120, 0.08, 5) * 0.8)
    t = t_axis(0.3)
    wobble = osc("tri", 95 + 10 * np.sin(2 * np.pi * 22 * t)) * np.exp(-9 * t) * (0.6 + 0.4 * np.sin(2 * np.pi * 22 * t)) * 0.5
    return finish(mix(hit, at(wobble, 0.01)), 0.5)


def crusher_tell_A():
    out = np.zeros(int(SR * 0.4))
    for i in range(7):
        out = mix(out, at(clank(rng.uniform(900, 1400), 0.06, 8) * rng.uniform(0.4, 0.8), i * 0.05))
    creak = lowpass(osc("saw", sweep(120, 95, 0.4)), 700) * env(SR * 0.4, 0.05, None) * 0.35
    return finish(mix(out, creak), 0.45)


def crusher_slam_A():
    boom = thud(95, 30, 0.45, 3.5)
    debris = g._crumble(0.45, 10, 1500) * 0.6
    metal = clank(140, 0.4, 5) * 0.7
    return finish(sat(mix(boom, debris, metal), 1.8), 0.85)


def brazier_flame_A():
    d = 0.55
    roar = lowpass(noise(d), sweep(400, 2600, d, "lin")) * env(SR * d, 0.04, 0.2, 0.6, 0.2)
    crackle = np.zeros(int(SR * d))
    for _ in range(14):
        crackle = mix(crackle, at(click(2000, 8000, 0.004, rng.uniform(0.3, 1)), rng.uniform(0, d - 0.01)))
    return finish(mix(roar, crackle * 0.5)[:int(SR * d)], 0.42, fade_out=0.08)


def spring_A():
    t = t_axis(0.4)
    f = 220 * (1 + 1.6 * (1 - np.exp(-12 * t))) * (1 + 0.08 * np.sin(2 * np.pi * 28 * t) * np.exp(-6 * t))
    boing = osc("tri", f) * expdecay(len(f), 4)
    return finish(mix(clank(600, 0.12, 8) * 0.5, boing), 0.55)


def bubble_catch_A():
    t = t_axis(0.25)
    blub = osc("sine", 300 + 500 * (1 - np.exp(-20 * t)) + 40 * np.sin(2 * np.pi * 30 * t)) * env(SR * 0.25, 0.01, None)
    shimmer = bell(note("A6"), 0.25, 0.4) * 0.2
    return finish(mix(blub, shimmer), 0.4)


def bubble_pop_A():
    pop = osc("sine", sweep(900, 220, 0.06)) * expdecay(SR * 0.06, 3)
    launch = air(0.3, 500, 6000, 0.15) * env(SR * 0.3, 0.004, None) * 0.7
    return finish(mix(pop, at(launch, 0.02)), 0.55)


def orb_break_A():
    glass = g._shatter(0.3, 8, 2500, 6000, 1500) * 0.5
    zap = osc("sine", sweep(500, 1500, 0.15)) * expdecay(SR * 0.15, 3) * 0.6
    chime = bell(note("B6"), 0.35, 0.8) * 0.4
    return finish(mix(glass, zap, at(chime, 0.05)), 0.55)


def orb_restore_A():
    sw = bell(note("E6"), 0.35, 0.8)[::-1] * 0.7
    return finish(mix(sw, at(bell(note("E6"), 0.12, 0.5) * 0.3, 0.33)), 0.22, fade_in=0.05)


def gear_start_A():
    out = np.zeros(int(SR * 0.55))
    s, gap = 0.0, 0.07
    while s < 0.4:
        out = mix(out, at(click(1200, 6000, 0.01, 0.9), s))
        s += gap
        gap = max(0.018, gap * 0.78)
    clunk = clank(260, 0.2) * 0.8
    whirr = lowpass(osc("saw", sweep(60, 160, 0.4)), 900) * env(SR * 0.4, 0.1, None) * 0.3
    return finish(mix(clunk, at(out, 0.03), at(whirr, 0.12)), 0.5)


def echo_slide_A():
    slide = grind(0.22, 700, 31) * env(SR * 0.22, 0.01, None) * 0.8
    tone = bell(note("D5"), 0.2, 0.4) * 0.3
    return finish(echo(mix(slide, tone), 0.12, 0.4, 3, 2500), 0.48)


def key_pickup_A():
    jingle = np.zeros(1)
    for i, f in enumerate((2600, 3300, 2900, 3700)):
        jingle = mix(jingle, at(clank(f, 0.12, 6) * 0.5, i * 0.035 + rng.uniform(0, 0.01)))
    ding = bronze(note("E6") / 2, 0.8, 0.7, 1.5) * 0.6
    return finish(mix(jingle, at(ding, 0.05)), 0.6)


def lock_open_A():
    c1 = clank(700, 0.08, 7)
    c2 = mix(clank(350, 0.2, 6), thud(200, 90, 0.15) * 0.7)
    chime = arp("sine", ["E5", "B5", "E6"], 0.07, 0.4, k=3) * 0.4
    stone = grind(0.3, 400) * env(SR * 0.3, 0.03, None) * 0.4
    return finish(mix(c1, at(c2, 0.12), at(stone, 0.2), at(chime, 0.24)), 0.62)


def rush_chime_A():
    return finish(mix(bell(note("A6"), 0.25, 0.9), bell(note("E7"), 0.18, 0.5) * 0.3), 0.45)


def rush_fail_A():
    a = osc("square", np.full(int(SR * 0.12), note("E4")), 0.25) * env(SR * 0.12, 0.003, 0.02, 0.6, 0.02)
    b = osc("square", np.full(int(SR * 0.22), note("C4")), 0.25) * expdecay(SR * 0.22, 3)
    return finish(lowpass(mix(a, at(b, 0.12)), 1800), 0.32)


def rush_done_A():
    run = mix(*[at(bell(note(n), 0.5, 0.8) * 0.5, i * 0.05) for i, n in enumerate(["E6", "G#6", "B6", "E7", "G#7"])])
    return finish(mix(run, at(bronze(note("E5"), 1.0, 0.7, 1.4) * 0.5, 0.2)), 0.6)


def veil_pass_A():
    whoosh = air(0.35, 300, 7000, 0.35) * env(SR * 0.35, 0.02, None) ** 0.5
    t = t_axis(0.35)
    shimmer = sum(np.sin(2 * np.pi * f * t) for f in (1975, 2489, 2960)) * np.exp(-6 * t) * 0.15
    return finish(mix(whoosh, shimmer), 0.4)


def armor_defeat_A():
    out = thud(140, 60, 0.2) * 0.6
    for i, (s, f) in enumerate(((0.0, 260), (0.09, 410), (0.2, 330), (0.32, 520), (0.45, 300))):
        out = mix(out, at(clank(f, 0.25, 6) * (1 - i * 0.12), s))
    out = mix(out, at(thud(110, 45, 0.25) * 0.8, 0.45))
    return finish(out, 0.7)


def pendulum_swish_A():
    return finish(air(0.32, 250, 2600, 0.5) * np.sin(np.linspace(0, np.pi, int(SR * 0.32))) ** 2, 0.3, fade_out=0.03)


def pause_open_A():
    a = bell(note("E6"), 0.15, 0.4)
    b = bell(note("B5"), 0.3, 0.4)
    return finish(lowpass(mix(a, at(b, 0.06)), 4000), 0.35)


def pause_close_A():
    a = bell(note("B5"), 0.15, 0.4)
    b = bell(note("E6"), 0.3, 0.4)
    return finish(lowpass(mix(a, at(b, 0.06)), 4000), 0.35)


# ============================================================================= ESTILO B · indie moderno (capas + eco de torre)

def gong_B():
    body = mix(bronze(110, 2.6, 1.2), bronze(165, 2.0, 0.6) * 0.25)
    sub = thud(70, 40, 1.0, 2.5)
    return finish(hall(sat(mix(sub, body), 1.3), 2.2, 0.35), 0.85, fade_out=0.15)


def gate_open_B():
    rune = chorus(arp("tri", ["E5", "G#5", "B5", "E6", "G#6"], 0.05, 0.5, k=3)) * 0.4
    stone = grind(0.5, 500) * env(SR * 0.5, 0.06, None) * 0.6
    sparkle = air(0.5, 3000, 9000, 0.6) * env(SR * 0.5, 0.2, None) * 0.25
    return finish(hall(mix(stone, at(rune, 0.05), sparkle), 1.2, 0.3), 0.6)


def gate_close_B():
    shut = mix(thud(120, 45, 0.35, 3), clank(200, 0.35) * 0.5, grind(0.25, 400) * 0.4)
    tone = chorus(arp("tri", ["B5", "E5"], 0.08, 0.3, k=3)) * 0.3
    return finish(hall(mix(at(shut, 0.05), tone), 1.3, 0.3), 0.62)


def cannon_load_B():
    t = t_axis(0.6)
    charge = detuned("saw", sweep(110, 330, 0.6), 0.6) * env(SR * 0.6, 0.1, None) ** 0.5 * (0.6 + 0.4 * np.sin(2 * np.pi * 14 * t))
    return finish(hall(mix(clank(300, 0.25), lowpass(charge, 1600) * 0.5, bronze(440, 0.6, 0.6, 1.4) * 0.3), 0.9, 0.25), 0.6)


def cannon_fire_B():
    boom = thud(150, 32, 0.7, 3)
    blast = lowpass(noise(0.5), sweep(6000, 300, 0.5)) * expdecay(SR * 0.5, 3.5) * 0.7
    whoosh = air(0.45, 600, 8000, 0.15) * env(SR * 0.45, 0.01, None) * 0.4
    return finish(hall(sat(mix(boom, blast, whoosh, bronze(220, 1.2, 1.0, 1.1) * 0.4), 2.0), 1.6, 0.3), 0.88, fade_out=0.08)


def spikes_out_B():
    shing = mix(highpass(noise(0.12), 4000) * env(SR * 0.12, 0.002, None), clank(1500, 0.18, 6) * 0.7, clank(2300, 0.12, 7) * 0.4)
    return finish(hall(shing, 0.6, 0.2), 0.32)


def bell_block_B():
    ding = chorus(mix(bell(note("E5"), 0.5, 0.8), bell(note("B5"), 0.4, 0.5) * 0.3))
    return finish(hall(ding, 0.9, 0.3), 0.32)


def crossbow_fire_B():
    twang = mix(pluck(150, 0.4, 0.994), pluck(225, 0.3, 0.99) * 0.4) * expdecay(SR * 0.4, 3)
    whoosh = air(0.25, 500, 6000, 0.12) * env(SR * 0.25, 0.003, None) * 0.6
    return finish(hall(mix(click(600, 5000, 0.02, 1.2), twang * 0.8, at(whoosh, 0.02)), 0.7, 0.2), 0.45)


def bolt_stick_B():
    hit = mix(lowpass(noise(0.06), 2200) * expdecay(SR * 0.06, 5), thud(220, 90, 0.12, 4))
    t = t_axis(0.4)
    wobble = osc("tri", 90 + 12 * np.sin(2 * np.pi * 20 * t)) * np.exp(-7 * t) * (0.55 + 0.45 * np.sin(2 * np.pi * 20 * t)) * 0.6
    return finish(hall(mix(hit, at(wobble, 0.01)), 0.6, 0.2), 0.5)


def crusher_tell_B():
    out = np.zeros(int(SR * 0.45))
    for i in range(8):
        out = mix(out, at(clank(rng.uniform(800, 1500), 0.08, 7) * rng.uniform(0.4, 0.8), i * 0.045))
    dust = lowpass(noise(0.45), 1200) * env(SR * 0.45, 0.2, None) * 0.25
    groan = lowpass(detuned("saw", sweep(90, 70, 0.45), 0.45), 600) * env(SR * 0.45, 0.08, None) * 0.4
    return finish(hall(mix(out, dust, groan), 0.9, 0.25), 0.45)


def crusher_slam_B():
    boom = thud(110, 28, 0.7, 3)
    debris = g._crumble(0.6, 14, 1800) * 0.6
    return finish(hall(sat(mix(boom, debris, clank(120, 0.5, 4) * 0.7, clank(190, 0.3, 6) * 0.4), 2.2), 1.5, 0.3), 0.88)


def brazier_flame_B():
    d = 0.7
    roar = lowpass(noise(d), sweep(300, 3500, d, "lin")) * env(SR * d, 0.03, 0.2, 0.6, 0.3)
    body = lowpass(g.brown(d), 250) * env(SR * d, 0.03, None) * 0.6
    crackle = np.zeros(int(SR * d))
    for _ in range(22):
        crackle = mix(crackle, at(click(2000, 9000, 0.005, rng.uniform(0.3, 1)), rng.uniform(0, d - 0.01)))
    return finish(hall(mix(roar, body, crackle * 0.5)[:int(SR * d)], 0.7, 0.18), 0.42, fade_out=0.08)


def spring_B():
    t = t_axis(0.5)
    f = 200 * (1 + 1.8 * (1 - np.exp(-11 * t))) * (1 + 0.1 * np.sin(2 * np.pi * 26 * t) * np.exp(-5 * t))
    boing = mix(osc("tri", f), osc("sine", f * 0.5) * 0.5) * expdecay(len(f), 3.5)
    lift = air(0.25, 600, 6000, 0.2) * env(SR * 0.25, 0.003, None) * 0.35
    return finish(hall(mix(clank(520, 0.15, 7) * 0.5, boing, lift), 0.6, 0.18), 0.55)


def bubble_catch_B():
    t = t_axis(0.35)
    blub = chorus(osc("sine", 280 + 520 * (1 - np.exp(-18 * t)) + 50 * np.sin(2 * np.pi * 26 * t))) * env(SR * 0.35, 0.01, None)
    return finish(hall(mix(blub, bell(note("A6"), 0.3, 0.5) * 0.25, bell(note("E7"), 0.25, 0.4) * 0.15), 0.9, 0.3), 0.4)


def bubble_pop_B():
    pop = osc("sine", sweep(1100, 200, 0.07)) * expdecay(SR * 0.07, 3)
    launch = air(0.4, 400, 9000, 0.1) * env(SR * 0.4, 0.004, None) * 0.8
    sub = thud(120, 60, 0.2) * 0.5
    return finish(hall(mix(pop, sub, at(launch, 0.015)), 0.6, 0.2), 0.55)


def orb_break_B():
    glass = g._shatter(0.4, 12, 2500, 7000, 1500) * 0.5
    zap = chorus(osc("tri", sweep(400, 1600, 0.2))) * expdecay(SR * 0.2, 3) * 0.5
    chime = mix(bell(note("B6"), 0.5, 0.9), bell(note("E7"), 0.4, 0.6) * 0.5) * 0.4
    return finish(hall(mix(glass, zap, at(chime, 0.05)), 1.0, 0.3), 0.55)


def orb_restore_B():
    sw = chorus(mix(bell(note("E6"), 0.5, 0.9), bell(note("B6"), 0.4, 0.6) * 0.5)[::-1])
    return finish(hall(sw, 0.8, 0.3), 0.22, fade_in=0.05)


def gear_start_B():
    out = np.zeros(int(SR * 0.6))
    s, gap = 0.0, 0.075
    while s < 0.45:
        out = mix(out, at(clank(rng.uniform(1800, 2600), 0.03, 6) * 0.8, s))
        s += gap
        gap = max(0.016, gap * 0.77)
    whirr = lowpass(detuned("saw", sweep(50, 180, 0.5), 0.5), 1100) * env(SR * 0.5, 0.1, None) * 0.35
    return finish(hall(mix(clank(240, 0.25) * 0.8, thud(150, 70, 0.15) * 0.5, at(out, 0.03), at(whirr, 0.1)), 0.8, 0.2), 0.5)


def echo_slide_B():
    slide = grind(0.25, 800, 29) * env(SR * 0.25, 0.01, None) * 0.7
    tone = chorus(mix(bell(note("D5"), 0.3, 0.6), bell(note("A5"), 0.25, 0.4) * 0.4)) * 0.35
    return finish(hall(echo(mix(slide, thud(160, 80, 0.1) * 0.5, tone), 0.13, 0.45, 4, 2800), 0.8, 0.2), 0.48)


def key_pickup_B():
    jingle = np.zeros(1)
    for i, f in enumerate((2600, 3400, 3000, 3900, 3200)):
        jingle = mix(jingle, at(clank(f, 0.15, 6) * 0.45, i * 0.03 + rng.uniform(0, 0.01)))
    shine = chorus(arp("sine", ["E6", "G#6", "B6"], 0.06, 0.5, k=3)) * 0.35
    return finish(hall(mix(jingle, at(shine, 0.08), at(bronze(note("E5"), 0.9, 0.7, 1.5) * 0.4, 0.05)), 1.1, 0.3), 0.6)


def lock_open_B():
    mech = mix(clank(700, 0.1, 7), at(mix(clank(330, 0.25, 5), thud(180, 70, 0.2) * 0.7), 0.11))
    chime = chorus(arp("tri", ["E5", "B5", "E6", "G#6"], 0.065, 0.6, k=3)) * 0.35
    return finish(hall(mix(mech, at(grind(0.35, 450) * 0.35, 0.18), at(chime, 0.22)), 1.3, 0.3), 0.62)


def rush_chime_B():
    return finish(hall(chorus(mix(bell(note("A6"), 0.3, 1.0), bell(note("E7"), 0.25, 0.6) * 0.4)), 0.8, 0.3), 0.45)


def rush_fail_B():
    a = lowpass(detuned("saw", np.full(int(SR * 0.4), note("E4")), 0.4), sweep(2500, 400, 0.4)) * expdecay(SR * 0.4, 3)
    b = lowpass(detuned("saw", np.full(int(SR * 0.4), note("Bb3")), 0.4), sweep(2000, 300, 0.4)) * expdecay(SR * 0.4, 3)
    return finish(hall(mix(a * 0.6, at(b * 0.6, 0.1)), 0.8, 0.25), 0.32)


def rush_done_B():
    run = mix(*[at(chorus(bell(note(n), 0.6, 0.9)) * 0.45, i * 0.045) for i, n in enumerate(["E6", "G#6", "B6", "E7", "G#7", "B7"])])
    pad = lowpass(detuned("saw", np.full(int(SR * 1.0), note("E4")), 1.0), 1500) * env(SR * 1.0, 0.1, None) * 0.25
    return finish(hall(mix(run, at(pad, 0.15), at(bronze(note("E5"), 1.2, 0.8, 1.3) * 0.4, 0.22)), 1.6, 0.32), 0.62)


def veil_pass_B():
    whoosh = air(0.45, 250, 9000, 0.3) * env(SR * 0.45, 0.02, None) ** 0.5
    t = t_axis(0.45)
    shimmer = sum(np.sin(2 * np.pi * f * t) for f in (1975, 2489, 2960, 3951)) * np.exp(-5 * t) * 0.12
    return finish(hall(mix(whoosh, chorus(shimmer)), 0.9, 0.3), 0.4)


def armor_defeat_B():
    out = thud(150, 55, 0.25) * 0.6
    for i, (s, f) in enumerate(((0.0, 250), (0.08, 420), (0.18, 340), (0.3, 540), (0.42, 290), (0.5, 610))):
        out = mix(out, at(clank(f, 0.3, 5) * (1 - i * 0.1), s))
    out = mix(out, at(mix(thud(110, 40, 0.35) * 0.9, g._crumble(0.3, 6, 1200) * 0.4), 0.5))
    return finish(hall(out, 1.2, 0.25), 0.7)


def pendulum_swish_B():
    d = 0.4
    w = air(d, 200, 3500, 0.5) * np.sin(np.linspace(0, np.pi, int(SR * d))) ** 2
    blade = highpass(noise(d), 5000) * np.sin(np.linspace(0, np.pi, int(SR * d))) ** 6 * 0.25
    return finish(hall(mix(w, blade), 0.6, 0.15), 0.3, fade_out=0.03)


def pause_open_B():
    x = chorus(mix(bell(note("E6"), 0.25, 0.6), at(bell(note("B5"), 0.4, 0.6), 0.06)))
    return finish(hall(lowpass(x, 5000), 0.7, 0.25), 0.35)


def pause_close_B():
    x = chorus(mix(bell(note("B5"), 0.25, 0.6), at(bell(note("E6"), 0.4, 0.6), 0.06)))
    return finish(hall(lowpass(x, 5000), 0.7, 0.25), 0.35)


# ============================================================================= ESTILO C · arcade 8-bit

def gong_C():
    x = mix(sfxr("square", 220, 200, 1.4, 0.5, 0.01, 6, k=3), sfxr("square", 330, 300, 1.2, 0.25, 0.01, 6, k=3.5) * 0.5,
            crush(nes_noise(0.3, 30, 5), 8) * 0.6, sfxr("tri", 110, 105, 1.4, k=2.5))
    return finish(x, 0.75, fade_out=0.08)


def gate_open_C():
    return finish(mix(arp("square", ["E4", "B4", "E5", "G#5", "B5"], 0.045, 0.15, 0.25), crush(nes_noise(0.25, 40, 3), 8) * 0.4), 0.45)


def gate_close_C():
    return finish(mix(arp("square", ["B4", "E4"], 0.06, 0.1, 0.25), at(crush(nes_noise(0.2, 60, 5), 8) * 0.7, 0.1)), 0.45)


def cannon_load_C():
    return finish(mix(crush(nes_noise(0.05, 10, 5), 8), sfxr("square", 150, 600, 0.45, 0.5, 0.05, 20, "lin", k=1.5) * 0.6), 0.5)


def cannon_fire_C():
    return finish(mix(crush(nes_noise(0.5, 24, 3), 8), sfxr("square", 500, 60, 0.35, 0.5, k=3) * 0.6), 0.75)


def spikes_out_C():
    return finish(mix(crush(nes_noise(0.06, 2, 5), 8), sfxr("square", 1400, 1800, 0.06, 0.125, k=4) * 0.4), 0.3)


def bell_block_C():
    return finish(sfxr("square", note("E5"), note("E5"), 0.18, 0.25, k=4), 0.28)


def crossbow_fire_C():
    return finish(mix(sfxr("square", 900, 200, 0.12, 0.25, k=3), crush(nes_noise(0.08, 3, 4), 8) * 0.5), 0.42)


def bolt_stick_C():
    return finish(mix(crush(nes_noise(0.05, 20, 5), 8), sfxr("tri", 180, 120, 0.2, vib=0.15, vib_rate=25, k=3)), 0.45)


def crusher_tell_C():
    out = np.zeros(1)
    for i in range(6):
        out = mix(out, at(crush(nes_noise(0.03, 3, 5), 8) * 0.6, i * 0.055))
    return finish(mix(out, sfxr("square", 110, 90, 0.35, 0.5, k=1.5) * 0.3), 0.4)


def crusher_slam_C():
    return finish(mix(crush(nes_noise(0.5, 40, 3), 8), sfxr("tri", 160, 40, 0.3, k=2.5)), 0.8)


def brazier_flame_C():
    d = 0.45
    holds = np.linspace(30, 6, int(SR * d)).astype(int)
    v = rng.choice([-1.0, 1.0], int(SR * d))
    x = np.empty(len(v))
    i = 0
    while i < len(v):
        h = holds[i]
        x[i:i + h] = v[i]
        i += h
    return finish(crush(x * env(SR * d, 0.03, 0.15, 0.6, 0.15), 8), 0.4)


def spring_C():
    return finish(sfxr("square", 180, 900, 0.3, 0.25, vib=0.12, vib_rate=30, curve="lin", k=2), 0.45)


def bubble_catch_C():
    return finish(sfxr("tri", 300, 900, 0.18, vib=0.08, vib_rate=35, k=2.5), 0.4)


def bubble_pop_C():
    return finish(mix(sfxr("square", 1200, 300, 0.06, 0.5, k=3), at(sfxr("square", 400, 1600, 0.2, 0.125, curve="lin", k=2.5) * 0.6, 0.04)), 0.45)


def orb_break_C():
    return finish(mix(crush(nes_noise(0.15, 2, 4), 8) * 0.5, arp("square", ["B5", "E6", "B6"], 0.04, 0.1, 0.125)), 0.45)


def orb_restore_C():
    return finish(sfxr("square", 800, 1600, 0.12, 0.125, curve="lin", k=0.5) * np.linspace(0.2, 1, int(SR * 0.12)), 0.2)


def gear_start_C():
    out = np.zeros(1)
    s, gap = 0.0, 0.07
    while s < 0.4:
        out = mix(out, at(crush(nes_noise(0.012, 2, 5), 8), s))
        s += gap
        gap = max(0.02, gap * 0.78)
    return finish(mix(out, sfxr("square", 80, 220, 0.45, 0.5, curve="lin", k=1) * 0.3), 0.45)


def echo_slide_C():
    return finish(echo(mix(crush(nes_noise(0.15, 30, 2), 8) * 0.6, sfxr("square", note("D5"), note("D5"), 0.08, 0.25)), 0.11, 0.5, 3, 6000), 0.45)


def key_pickup_C():
    return finish(arp("square", ["B5", "E6", "G#6", "B6", "E7"], 0.04, 0.12, 0.25), 0.45)


def lock_open_C():
    return finish(mix(crush(nes_noise(0.04, 8, 5), 8), at(crush(nes_noise(0.06, 20, 5), 8), 0.1),
                      at(arp("square", ["E5", "G#5", "B5", "E6"], 0.06, 0.2, 0.5), 0.18)), 0.5)


def rush_chime_C():
    return finish(arp("square", ["A6", "E7"], 0.035, 0.06, 0.25), 0.38)


def rush_fail_C():
    return finish(arp("square", ["E4", "C4"], 0.1, 0.12, 0.5), 0.3)


def rush_done_C():
    return finish(arp("square", ["E5", "G#5", "B5", "E6", "G#6", "B6", "E7"], 0.045, 0.3, 0.25), 0.5)


def veil_pass_C():
    return finish(mix(crush(nes_noise(0.25, 3, 2), 8) * np.sin(np.linspace(0, np.pi, int(SR * 0.25))) * 0.6,
                      sfxr("square", 2000, 3000, 0.15, 0.125, k=3) * 0.3), 0.38)


def armor_defeat_C():
    out = np.zeros(1)
    for i, f in enumerate((400, 300, 500, 250)):
        out = mix(out, at(mix(crush(nes_noise(0.05, 4, 5), 8) * 0.5, sfxr("square", f, f * 0.8, 0.08, 0.25)), i * 0.09))
    return finish(mix(out, at(sfxr("tri", 150, 40, 0.3, k=2.5), 0.36)), 0.6)


def pendulum_swish_C():
    d = 0.3
    return finish(crush(nes_noise(d, 5, 0) * np.sin(np.linspace(0, np.pi, int(SR * d))) ** 2, 8), 0.25, fade_out=0.02)


def pause_open_C():
    return finish(arp("square", ["E6", "B5"], 0.05, 0.08, 0.5), 0.3)


def pause_close_C():
    return finish(arp("square", ["B5", "E6"], 0.05, 0.08, 0.5), 0.3)


IDS = ["gong", "gate_open", "gate_close", "cannon_load", "cannon_fire", "spikes_out", "bell_block", "crossbow_fire",
       "bolt_stick", "crusher_tell", "crusher_slam", "brazier_flame", "spring", "bubble_catch", "bubble_pop",
       "orb_break", "orb_restore", "gear_start", "echo_slide", "key_pickup", "lock_open", "rush_chime", "rush_fail",
       "rush_done", "veil_pass", "armor_defeat", "pendulum_swish", "pause_open", "pause_close"]


def loudness(x):
    """Volumen percibido aproximado: el RMS más alto en ventanas de 50 ms."""
    w = int(SR * 0.05)
    if len(x) <= w:
        return float(np.sqrt(np.mean(x ** 2)))
    c = np.cumsum(np.concatenate([[0.0], x ** 2]))
    return float(np.sqrt(np.max(c[w:] - c[:-w]) / w))


def render(sid, style):
    """El efecto en ese estilo, con el mismo volumen percibido que su versión A (para comparar parejo)."""
    x = globals()[f"{sid}_{style}"]()
    if style == "A":
        return x
    ref = loudness(globals()[f"{sid}_A"]())
    x = x * ref / (loudness(x) + 1e-9)
    peak = np.max(np.abs(x))
    return x * (0.95 / peak) if peak > 0.95 else x


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--todos":
        g.OUT = sys.argv[2]
        for sid in IDS:
            for st in "ABC":
                write(f"{sid}__{st}", render(sid, st))
        print("ok", len(IDS) * 3, "efectos en", g.OUT)
    else:
        only = sys.argv[1:] or IDS
        for sid in only:
            st = ESTILO_TORRE.get(sid, "A")
            write(sid, render(sid, st))
            print("ok", sid, f"(estilo {st})")
