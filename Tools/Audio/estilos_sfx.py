"""
Estilos alternativos de efectos de Purr-tales:
  B = indie moderno (capas, aire, reverb)   C = arcade 8-bit puro.
generar_sfx.py usa de aquí los que el equipo eligió (ver ESTILO_ELEGIDO en ese archivo).
Para escuchar todos los estilos sin tocar el juego:
    python Tools/Audio/estilos_sfx.py <carpeta_salida>
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generar_sfx as g  # noqa: E402
from generar_sfx import (SR, at, bandpass, bell, env, expdecay, finish, highpass, lowpass, mix, noise,  # noqa: E402
                         note, osc, phase, sweep, t_axis, write)

rng = np.random.default_rng(2024)


# ----------------------------------------------------------------------------- herramientas extra

def reverb(x, time=0.9, mix_=0.25, tone=5000, pre=0.012):
    """Reverb por convolución con respuesta de ruido que decae (rápida con FFT)."""
    n_ir = int(SR * time)
    t = np.arange(n_ir) / SR
    ir = rng.standard_normal(n_ir) * np.exp(-6.9 * t / time)
    ir = lowpass(ir, tone)
    ir[:int(SR * pre)] = 0
    ir /= np.sqrt(np.sum(ir ** 2)) + 1e-9
    size = 1 << int(np.ceil(np.log2(len(x) + n_ir)))
    wet = np.fft.irfft(np.fft.rfft(x, size) * np.fft.rfft(ir, size), size)[:len(x) + n_ir]
    dry = np.concatenate([x, np.zeros(n_ir)])
    wet *= np.max(np.abs(x)) / (np.max(np.abs(wet)) + 1e-9)
    return dry * (1 - mix_ * 0.5) + wet * mix_


def trim(x, thr=0.0008):
    idx = np.where(np.abs(x) > thr * np.max(np.abs(x)))[0]
    return x[:idx[-1] + int(SR * 0.02)] if len(idx) else x


def detuned(kind, f, dur, cents=(-8, 0, 8), duty=0.5):
    n = int(SR * dur)
    f = np.broadcast_to(np.asarray(f, dtype=float), (n,))
    return sum(osc(kind, f * 2 ** (c / 1200), duty) for c in cents) / len(cents)


def air(dur, c0, c1, curve_peak=0.3):
    """Soplido: ruido con filtro que sube y baja."""
    n = int(SR * dur)
    k = int(n * curve_peak)
    cut = np.concatenate([np.geomspace(c0, c1, k), np.geomspace(c1, c0, n - k)])
    return lowpass(lowpass(noise(dur), cut), cut * 1.3)


def sat(x, drive=1.5):
    return np.tanh(x * drive) / np.tanh(drive)


def crush(x, levels=12, hold=2):
    y = np.round(x * levels) / levels
    return np.repeat(y[::hold], hold)[:len(x)]


def sfxr(kind, f0, f1, dur, duty=0.5, vib=0.0, vib_rate=0.0, curve="exp", k=3.0, attack=0.002):
    """Estilo NES/sfxr: una onda, barrido de tono, decaimiento, cuantizado."""
    f = sweep(f0, f1, dur, curve)
    if vib:
        f = f * (1 + vib * np.sin(2 * np.pi * vib_rate * t_axis(dur)))
    x = osc(kind, f, duty) * expdecay(len(f), k) * env(len(f), attack, None)
    return crush(x, 14, 2)


def arp(kind, names, step, tail=0.0, duty=0.5, k=2.0):
    out = np.zeros(1)
    for i, nm in enumerate(names):
        last = i == len(names) - 1
        d = step + (tail if last else 0)
        b = osc(kind, np.full(int(SR * d), note(nm)), duty) * (expdecay(SR * d, k + 1) if last else env(SR * d, 0.002, 0.02, 0.8, 0.005))
        out = mix(out, at(b, i * step))
    return out


# ============================================================================= ESTILO B · indie moderno

def jump_B():
    body = osc("sine", sweep(240, 520, 0.12)) * expdecay(SR * 0.12, 4)
    tone = lowpass(detuned("square", sweep(330, 700, 0.1), 0.1, duty=0.3), 2600) * expdecay(SR * 0.1, 3.5) * 0.45
    whoosh = air(0.14, 400, 5000, 0.2) * env(SR * 0.14, 0.004, None) * 0.5
    return finish(trim(reverb(mix(body, tone, whoosh), 0.35, 0.15)), 0.62)


def wall_jump_B():
    scrape = bandpass(noise(0.08), 2200, 8000) * (0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 70 * t_axis(0.08)))) * expdecay(SR * 0.08, 4)
    return finish(trim(reverb(mix(scrape * 0.8, at(jump_B() * 0.9, 0.015)), 0.35, 0.12)), 0.65)


def land_B():
    thud = osc("sine", sweep(120, 45, 0.12)) * expdecay(SR * 0.12, 4.5)
    dust = air(0.12, 300, 2200, 0.1) * expdecay(SR * 0.12, 4) * 0.7
    pad = bandpass(noise(0.03), 800, 3000) * expdecay(SR * 0.03, 6) * 0.3
    return finish(trim(reverb(mix(thud, dust, pad), 0.25, 0.1)), 0.5)


def dash_B():
    d = 0.32
    rush = air(d, 500, 9000, 0.12) * env(SR * d, 0.006, None)
    sub = osc("sine", sweep(180, 60, 0.15)) * expdecay(SR * 0.15, 4) * 0.7
    shimmer = lowpass(detuned("saw", sweep(1400, 500, 0.12), 0.12), 5000) * expdecay(SR * 0.12, 4) * 0.25
    crack = highpass(noise(0.015), 3000) * expdecay(SR * 0.015, 4) * 0.5
    return finish(trim(reverb(sat(mix(crack, rush, sub, shimmer), 1.3), 0.6, 0.2)), 0.75)


def dash_recharge_B():
    chime = mix(bell(note("B6"), 0.5, 0.7), at(bell(note("E7"), 0.6, 0.7) * 0.8, 0.05))
    swell = air(0.15, 2000, 9000, 0.9) * env(SR * 0.15, 0.12, None) * 0.25
    return finish(trim(reverb(mix(swell, at(chime, 0.04)), 1.0, 0.3, 7000)), 0.5)


def wavedash_B():
    d = 0.26
    rush = air(d, 3000, 9000, 0.05) * env(SR * d, 0.003, None)
    zip_ = lowpass(detuned("square", sweep(300, 1800, 0.14), 0.14, duty=0.25), 4500) * expdecay(SR * 0.14, 2.5) * 0.4
    return finish(trim(reverb(mix(rush, zip_), 0.5, 0.2)), 0.72)


def wall_bounce_B():
    d = 0.4
    t = t_axis(d)
    f = sweep(160, 900, d) * (1 + 0.06 * np.sin(2 * np.pi * 24 * t))
    spring = lowpass(detuned("square", f, d, duty=0.35), 3200) * expdecay(SR * d, 3.5)
    hit = osc("sine", sweep(200, 70, 0.08)) * expdecay(SR * 0.08, 4)
    return finish(trim(reverb(mix(hit, spring * 0.8, air(0.2, 600, 6000, 0.1) * 0.3), 0.5, 0.18)), 0.68)


def death_B():
    d = 0.6
    implode = air(0.12, 9000, 800, 0.05)[::-1] * 0.5
    burst = air(d, 6000, 300, 0.02) * expdecay(SR * d, 5)
    sub = osc("sine", sweep(160, 35, 0.4)) * expdecay(SR * 0.4, 3)
    fall = lowpass(detuned("tri", sweep(900, 150, 0.45), 0.45), 3000) * expdecay(SR * 0.45, 2.5) * 0.5
    x = mix(implode, at(mix(burst, sub, fall), 0.1))
    return finish(trim(reverb(sat(x, 1.4), 0.9, 0.28)), 0.78)


def respawn_B():
    notes = ["G5", "C6", "E6", "G6"]
    parts = [at(bell(note(nm), 0.5, 0.6) * (0.5 + 0.15 * i), i * 0.04) for i, nm in enumerate(notes)]
    rise = air(0.25, 500, 8000, 0.95) * env(SR * 0.25, 0.2, None) * 0.25
    return finish(trim(reverb(mix(rise, *parts), 1.1, 0.35, 7000)), 0.45)


def _portal_B(base):
    d = 0.4
    t = t_axis(d)
    f = sweep(base * 3, base, d)
    fm = np.sin(phase(f) + 2.5 * np.sin(phase(f * 1.5)) * np.exp(-t * 6))
    whirl = bandpass(noise(d), base, base * 8) * (0.6 + 0.4 * np.sin(2 * np.pi * 30 * t)) * 0.35
    zap = highpass(noise(0.02), 4000) * expdecay(SR * 0.02, 4) * 0.4
    return finish(trim(reverb(mix(zap, (fm + whirl) * expdecay(SR * d, 3)), 0.8, 0.3)), 0.62)


def portal_blue_B():
    return _portal_B(560)


def portal_orange_B():
    return _portal_B(400)


def portal_enter_B():
    d = 0.45
    t = t_axis(d)
    suck = air(d, 300, 9000, 0.7) * env(SR * d, 0.3, None)
    tone = np.sin(phase(sweep(150, 2400, d)) + 2 * np.sin(phase(sweep(75, 1200, d)))) * env(SR * d, 0.25, None) * 0.4
    pop = osc("sine", sweep(900, 200, 0.06)) * expdecay(SR * 0.06, 4) * 0.6
    return finish(trim(reverb(mix(suck, tone, at(pop, d * 0.7)), 0.8, 0.25)), 0.66)


def portal_fail_B():
    fizz = bandpass(noise(0.18), 300, 2500) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 45 * t_axis(0.18)))) * expdecay(SR * 0.18, 4)
    thunk = osc("sine", sweep(180, 90, 0.1)) * expdecay(SR * 0.1, 4)
    return finish(trim(reverb(mix(thunk, fizz * 0.7), 0.3, 0.12)), 0.4)


def gem_B():
    a = bell(note("E6"), 0.4, 0.9)
    b = bell(note("B6"), 0.8, 0.9)
    plink = osc("tri", np.full(int(SR * 0.05), note("E7"))) * expdecay(SR * 0.05, 4) * 0.4
    return finish(trim(reverb(mix(a * 0.8, at(b, 0.07), at(plink, 0.07)), 1.2, 0.35, 8000)), 0.55)


def checkpoint_B():
    flame = air(0.5, 200, 3500, 0.35) * env(SR * 0.5, 0.15, None) * 0.7
    chord = [at(bell(note(nm), 1.2, 0.6) * 0.5, 0.15 + i * 0.07) for i, nm in enumerate(["C5", "G5", "E6", "G6"])]
    warm = osc("tri", np.full(int(SR * 1.2), note("C4"))) * env(SR * 1.2, 0.2, None) * 0.25
    return finish(trim(reverb(mix(flame, warm, *chord), 1.6, 0.35, 6000)), 0.58)


def bell_pickup_B():
    seq = ["D6", "A5", "F#6", "D7"]
    parts = [at(bell(note(nm), 1.6, 1.0) * (0.55 + 0.1 * i), i * 0.13) for i, nm in enumerate(seq)]
    jingle = np.zeros(1)
    for k in range(24):
        s = 0.45 + k * 0.045 + rng.uniform(-0.008, 0.008)
        jingle = mix(jingle, at(bell(rng.uniform(4200, 6800), 0.1, 0.3) * 0.09 * (1 - k / 26), s))
    choir = sum(detuned("tri", note(nm), 2.2, (-6, 6)) for nm in ("D4", "A4", "F#5")) * env(SR * 2.2, 0.6, None) * 0.18
    return finish(trim(reverb(mix(choir, *parts, jingle), 2.2, 0.4, 7000)), 0.72, fade_out=0.3)


def goal_B():
    # Fanfarria brillante con campanas, más corta y cinemática (melodía original)
    steps = [("C5", 0.0), ("E5", 0.11), ("G5", 0.22), ("C6", 0.33), ("E6", 0.55), ("G6", 0.66)]
    lead = [at(lowpass(detuned("square", note(nm), 0.5 if i < 5 else 1.8, duty=0.25), 5000)
               * env(SR * (0.5 if i < 5 else 1.8), 0.005, 0.1, 0.6, 0.3) * 0.4, s) for i, (nm, s) in enumerate(steps)]
    bells = [at(bell(note(nm), 2.0, 0.8) * 0.35, 0.66) for nm in ("C6", "G6", "C7")]
    bass = at(osc("tri", np.full(int(SR * 2.2), note("C3"))) * env(SR * 2.2, 0.01, 0.2, 0.7, 0.6) * 0.6, 0.0)
    timp = [at(osc("sine", sweep(110, 55, 0.3)) * expdecay(SR * 0.3, 4) * 0.6, s) for s in (0.0, 0.66)]
    swell = at(air(0.6, 400, 8000, 0.95) * env(SR * 0.6, 0.5, None) * 0.25, 0.1)
    return finish(trim(reverb(mix(bass, swell, *lead, *bells, *timp), 2.0, 0.32)), 0.78, fade_out=0.3)


def bat_defeat_B():
    crunch = bandpass(noise(0.05), 1000, 7000) * expdecay(SR * 0.05, 5)
    sub = osc("sine", sweep(220, 50, 0.16)) * expdecay(SR * 0.16, 3.5)
    squeak = osc("sine", sweep(3400, 1800, 0.12) * (1 + 0.03 * np.sin(2 * np.pi * 40 * t_axis(0.12)))) * expdecay(SR * 0.12, 3) * 0.35
    flap = mix(*[at(bandpass(noise(0.03), 400, 2500) * expdecay(SR * 0.03, 4) * 0.3, s) for s in (0.05, 0.11)])
    return finish(trim(reverb(sat(mix(crunch, sub, squeak, flap), 1.5), 0.5, 0.2)), 0.72)


def slime_squash_B():
    d = 0.38
    t = t_axis(d)
    f = sweep(380, 90, d) * (1 + 0.2 * np.sin(2 * np.pi * 14 * t) * np.exp(-t * 6))
    goo = np.sin(phase(f) + 2.5 * np.sin(phase(f * 0.5))) * expdecay(SR * d, 3.2)
    wet = bandpass(noise(d), 250, 2200) * expdecay(SR * d, 5) * 0.6
    bubbles = g._bubbles(0.3, 5, 300, 700, 0.05) * 0.3
    boing = osc("sine", sweep(250, 650, 0.18)) * expdecay(SR * 0.18, 3) * 0.35
    return finish(trim(reverb(mix(goo, wet, at(bubbles, 0.08), at(boing, 0.1)), 0.4, 0.15)), 0.66)


def crystal_bounce_B():
    boing = osc("tri", sweep(380, 1600, 0.2)) * expdecay(SR * 0.2, 2.5) * 0.6
    chord = [at(bell(note(nm), 0.8, 1.0) * 0.4, 0.02 + i * 0.025) for i, nm in enumerate(["E6", "G#6", "B6"])]
    return finish(trim(reverb(mix(boing, *chord), 1.2, 0.35, 8000)), 0.62)


def crystal_break_B():
    base = g._shatter(0.7, 30, 2500, 8000, 1500)
    sub = osc("sine", sweep(140, 50, 0.15)) * expdecay(SR * 0.15, 4) * 0.5
    return finish(trim(reverb(mix(base, sub), 1.4, 0.35, 9000)), 0.65)


def ui_move_B():
    x = mix(bell(note("A6"), 0.08, 0.3) * 0.6, bandpass(noise(0.01), 2000, 6000) * expdecay(SR * 0.01, 5) * 0.2)
    return finish(trim(reverb(x, 0.3, 0.12)), 0.25)


def ui_confirm_B():
    x = mix(bell(note("E6"), 0.25, 0.6) * 0.7, at(bell(note("B6"), 0.5, 0.6), 0.06))
    return finish(trim(reverb(x, 0.7, 0.25, 7000)), 0.42)


def ui_back_B():
    x = mix(bell(note("B5"), 0.2, 0.5) * 0.7, at(bell(note("E5"), 0.4, 0.5), 0.06))
    return finish(trim(reverb(x, 0.6, 0.22, 6000)), 0.36)


def map_enter_B():
    parts = [at(bell(note(nm), 0.6, 0.7) * 0.5, i * 0.06) for i, nm in enumerate(["C5", "G5", "C6", "E6", "G6"])]
    swish = at(air(0.5, 400, 8000, 0.8) * env(SR * 0.5, 0.3, None) * 0.4, 0.15)
    return finish(trim(reverb(mix(swish, *parts), 1.2, 0.3)), 0.52)


def transition_B():
    d = 0.6
    swipe = air(d, 250, 7000, 0.45) * np.sin(np.linspace(0, np.pi, int(SR * d))) ** 1.2
    paw = at(osc("sine", sweep(240, 90, 0.08)) * expdecay(SR * 0.08, 4) * 0.4, d * 0.45)
    return finish(trim(reverb(mix(swipe, paw), 0.8, 0.25)), 0.4, 0.01, 0.05)


# ============================================================================= ESTILO C · arcade 8-bit

def jump_C():
    return finish(sfxr("square", 260, 820, 0.16, 0.5, curve="lin", k=2.5), 0.5)


def wall_jump_C():
    tick = crush(highpass(noise(0.03), 3000) * expdecay(SR * 0.03, 4), 8, 4) * 0.5
    return finish(mix(tick, at(sfxr("square", 360, 980, 0.15, 0.25, curve="lin", k=2.5), 0.02)), 0.5)


def land_C():
    return finish(crush(lowpass(noise(0.07), 900) * expdecay(SR * 0.07, 5), 10, 6), 0.4)


def dash_C():
    n = crush(lowpass(noise(0.25), sweep(6000, 800, 0.25)) * expdecay(SR * 0.25, 3), 10, 3)
    tone = sfxr("square", 1200, 200, 0.12, 0.5, k=3)
    return finish(mix(n, tone * 0.5), 0.6)


def dash_recharge_C():
    return finish(arp("square", ["E6", "G#6", "B6", "E7"], 0.035, 0.12, 0.25), 0.4)


def wavedash_C():
    return finish(mix(sfxr("square", 300, 1600, 0.14, 0.125, curve="lin", k=2), crush(lowpass(noise(0.2), 4000) * expdecay(SR * 0.2, 4), 10, 3) * 0.5), 0.6)


def wall_bounce_C():
    return finish(sfxr("square", 200, 1000, 0.3, 0.5, vib=0.12, vib_rate=22, k=2.5), 0.55)


def death_C():
    drop = sfxr("square", 900, 80, 0.5, 0.5, vib=0.05, vib_rate=16, k=2)
    boom = crush(lowpass(noise(0.4), 2500) * expdecay(SR * 0.4, 4), 8, 6) * 0.7
    return finish(mix(boom, drop * 0.7), 0.65)


def respawn_C():
    return finish(arp("square", ["C5", "E5", "G5", "C6", "E6"], 0.03, 0.1, 0.25), 0.4)


def portal_blue_C():
    return finish(sfxr("square", 1500, 500, 0.2, 0.25, vib=0.08, vib_rate=40, k=3), 0.5)


def portal_orange_C():
    return finish(sfxr("square", 1100, 350, 0.22, 0.5, vib=0.08, vib_rate=30, k=3), 0.5)


def portal_enter_C():
    return finish(sfxr("square", 180, 2000, 0.25, 0.25, vib=0.1, vib_rate=35, curve="exp", k=1.5), 0.5)


def portal_fail_C():
    return finish(mix(sfxr("square", 120, 100, 0.08, 0.5, k=1), at(sfxr("square", 100, 85, 0.1, 0.5, k=1), 0.1)), 0.3)


def gem_C():
    return finish(arp("square", ["B5", "E6"], 0.07, 0.25, 0.5), 0.45)


def checkpoint_C():
    return finish(arp("square", ["C5", "E5", "G5", "C6", "G5", "C6"], 0.06, 0.3, 0.25), 0.45)


def bell_pickup_C():
    a = arp("square", ["G5", "A5", "B5", "D6", "G6", "B6", "D7"], 0.07, 0.5, 0.25)
    b = arp("tri", ["G4", "G4", "B4", "D5", "G5", "G5", "G5"], 0.07, 0.5)
    return finish(mix(a, b * 0.6), 0.6)


def goal_C():
    lead = arp("square", ["C5", "E5", "G5", "C6", "G5", "C6", "E6", "G6"], 0.1, 0.9, 0.5)
    bass = arp("tri", ["C3", "C3", "G3", "G3", "C4", "C4", "C4", "C4"], 0.1, 0.9)
    return finish(mix(lead * 0.7, bass * 0.8), 0.7, fade_out=0.2)


def bat_defeat_C():
    return finish(mix(crush(lowpass(noise(0.15), 4000) * expdecay(SR * 0.15, 4), 8, 4), sfxr("square", 1800, 300, 0.12, 0.25, k=3) * 0.5), 0.6)


def slime_squash_C():
    return finish(sfxr("square", 500, 90, 0.25, 0.5, vib=0.2, vib_rate=18, k=2.5), 0.5)


def crystal_bounce_C():
    return finish(mix(sfxr("tri", 400, 1600, 0.18, k=2), at(arp("square", ["E6", "B6"], 0.05, 0.15, 0.125), 0.05) * 0.6), 0.55)


def crystal_break_C():
    out = np.zeros(1)
    for i in range(6):
        out = mix(out, at(sfxr("square", rng.uniform(1800, 3500), rng.uniform(900, 1500), 0.08, 0.5, k=4) * 0.6, i * 0.03))
    return finish(mix(out, crush(highpass(noise(0.2), 2500) * expdecay(SR * 0.2, 4), 8, 3) * 0.5), 0.55)


def ui_move_C():
    return finish(sfxr("square", 880, 880, 0.04, 0.5, k=1.5), 0.2)


def ui_confirm_C():
    return finish(arp("square", ["C6", "G6"], 0.05, 0.1, 0.5), 0.35)


def ui_back_C():
    return finish(arp("square", ["G5", "C5"], 0.05, 0.08, 0.5), 0.3)


def map_enter_C():
    return finish(arp("square", ["C5", "E5", "G5", "C6", "E6", "G6", "C7"], 0.035, 0.15, 0.25), 0.4)


def transition_C():
    return finish(sfxr("square", 120, 1200, 0.35, 0.125, curve="lin", k=0.8) * np.sin(np.linspace(0, np.pi, int(SR * 0.35))), 0.3)


IDS = ["jump", "wall_jump", "land", "dash", "dash_recharge", "wavedash", "wall_bounce", "death", "respawn",
       "portal_blue", "portal_orange", "portal_enter", "portal_fail", "gem", "checkpoint", "bell_pickup", "goal",
       "bat_defeat", "slime_squash", "crystal_bounce", "crystal_break", "ui_move", "ui_confirm", "ui_back",
       "map_enter", "transition"]

if __name__ == "__main__":
    g.OUT = sys.argv[1] if len(sys.argv) > 1 else "estilos_sfx"
    os.makedirs(g.OUT, exist_ok=True)
    for sid in IDS:
        for style in "BC":
            write(f"{sid}__{style}", globals()[f"{sid}_{style}"]())
    print("ok", len(IDS) * 2, "variaciones en", g.OUT)
