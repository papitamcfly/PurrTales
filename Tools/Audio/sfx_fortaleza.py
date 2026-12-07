"""
Efectos del Nivel 3 (Fortaleza) y del Jefe Final, en tres estilos como los demás:
  A = magia oscura (base)   B = indie moderno (capas + eco de salón)   C = arcade 8-bit.

Uso (desde la raíz del repo):
    python Tools/Audio/sfx_fortaleza.py                  # escribe al juego el estilo elegido (por ahora A)
    python Tools/Audio/sfx_fortaleza.py --todos <dir>    # escribe los 3 estilos para escucharlos
La entrada del jefe y la fanfarria de victoria están en musica_jefe.py (son música).
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generar_sfx as g  # noqa: E402
from generar_sfx import SR, at, bandpass, bell, env, expdecay, finish, highpass, lowpass, mix, noise, note, osc, sweep, t_axis, write  # noqa: E402
from estilos_sfx import air, arp, crush, sfxr  # noqa: E402
import sfx_torre as tw  # noqa: E402
from sfx_torre import chorus, clank, hall, nes_noise, thud  # noqa: E402

rng = np.random.default_rng(3333)

ESTILO_FORTALEZA = {
    "boss_teleport": "B", "boss_defeat": "B", "gate_dissolve": "B", "skull_defeat": "B", "conduit_zap": "B",
}

IDS = ["boss_hit", "boss_teleport", "boss_defeat", "gate_dissolve", "skull_defeat", "conduit_zap"]


# ============================================================================= A · magia oscura

def boss_hit_A():
    zap = mix(*[at(osc("square", sweep(900, 300, 0.06), 0.25) * expdecay(SR * 0.06, 2), k * 0.07) for k in range(3)])
    crack = highpass(noise(0.08), 2000) * expdecay(SR * 0.08, 4)
    return finish(mix(thud(180, 60, 0.25) * 0.8, crack * 0.6, lowpass(zap, 4000) * 0.5), 0.75)


def boss_teleport_A():
    t = t_axis(0.42)
    f = 300 * 2 ** (2.5 * t / 0.42) * (1 + 0.06 * np.sin(2 * np.pi * 30 * t))
    warble = osc("tri", f) * np.sin(np.pi * t / 0.42) ** 1.5
    shimmer = air(0.42, 1500, 8000, 0.5) * 0.3
    return finish(mix(warble, shimmer), 0.45)


def boss_defeat_A():
    out = np.zeros(1)
    for k in range(7):
        s = k * 0.13
        boom = mix(thud(rng.uniform(90, 160), 35, 0.3, 4), lowpass(noise(0.25), 1800) * expdecay(SR * 0.25, 5) * 0.7)
        out = mix(out, at(boom * (0.6 + 0.4 * (k % 2)), s))
    fall = osc("square", sweep(800, 60, 1.6), 0.5) * env(SR * 1.6, 0.01, None) * 0.25
    big = mix(thud(120, 25, 1.2, 3), lowpass(noise(1.2), 900) * expdecay(SR * 1.2, 3) * 0.8)
    return finish(mix(out, fall, at(big, 0.95)), 0.85, fade_out=0.1)


def gate_dissolve_A():
    d = 1.3
    out = np.zeros(int(SR * d))
    for k in range(16):
        f = note("E7") * 2 ** (-k / 10)
        out = mix(out, at(bell(f, 0.4, 0.7) * (1 - k / 20) * 0.35, k * 0.06))
    fizz = highpass(noise(d), 3000) * env(SR * d, 0.05, None) * 0.15
    return finish(mix(out, fizz)[: int(SR * d)], 0.5, fade_out=0.1)


def skull_defeat_A():
    bones = mix(*[at(tw.click(1500, 6000, 0.015, rng.uniform(0.5, 1)), s) for s in (0, 0.03, 0.07, 0.1, 0.16)])
    ghost = osc("sine", sweep(700, 250, 0.4)) * (1 + 0.3 * np.sin(2 * np.pi * 9 * t_axis(0.4))) * env(SR * 0.4, 0.02, None) * 0.4
    return finish(mix(thud(300, 120, 0.1) * 0.6, bones, at(ghost, 0.03)), 0.55)


def conduit_zap_A():
    d = 0.45
    t = t_axis(d)
    buzz = osc("saw", 110 + 8 * np.sin(2 * np.pi * 50 * t)) * (0.5 + 0.5 * (rng.random(len(t)) > 0.15))
    arc = bandpass(noise(d), 2000, 9000) * (np.abs(np.sin(2 * np.pi * 23 * t)) ** 4)
    return finish(mix(lowpass(buzz, 2500) * 0.6, arc * 0.6) * env(SR * d, 0.01, 0.05, 0.8, 0.1), 0.38)


# ============================================================================= B · indie moderno

def boss_hit_B():
    impact = mix(thud(160, 45, 0.4, 3.5), g._shatter(0.4, 10, 2000, 6000, 1200) * 0.5)
    magic = chorus(osc("tri", sweep(1200, 300, 0.25))) * expdecay(SR * 0.25, 3) * 0.4
    return finish(hall(mix(impact, magic), 1.2, 0.25), 0.78)


def boss_teleport_B():
    whoosh = air(0.55, 300, 9000, 0.5) * np.sin(np.linspace(0, np.pi, int(SR * 0.55))) ** 2
    t = t_axis(0.55)
    shimmer = sum(np.sin(2 * np.pi * f * t) for f in (880, 1318, 1760, 2637)) * np.sin(np.pi * t / 0.55) * 0.12
    return finish(hall(mix(whoosh, chorus(shimmer)), 1.0, 0.3), 0.45)


def boss_defeat_B():
    out = np.zeros(1)
    for k in range(6):
        out = mix(out, at(mix(thud(rng.uniform(80, 140), 30, 0.4, 3.5), g._crumble(0.3, 5, 1500) * 0.5), k * 0.15))
    big = mix(thud(100, 22, 1.6, 2.5), lowpass(noise(1.6), 1200) * expdecay(SR * 1.6, 2.5) * 0.9)
    sparkle = mix(*[at(bell(rng.uniform(1500, 4000), 0.6, 0.8) * 0.15, 1.0 + rng.uniform(0, 1.2)) for _ in range(14)])
    return finish(hall(tw.sat(mix(out, at(big, 0.9), sparkle), 1.5), 2.2, 0.3), 0.85, fade_out=0.15)


def gate_dissolve_B():
    d = 1.6
    out = np.zeros(int(SR * d))
    for k in range(20):
        f = note("E7") * 2 ** (-k / 12)
        out = mix(out, at(chorus(bell(f, 0.5, 0.8)) * (1 - k / 24) * 0.3, k * 0.055))
    swell = lowpass(noise(d), 1200) * env(SR * d, 0.3, None) * 0.2
    return finish(hall(mix(out, swell)[: int(SR * d)], 1.6, 0.32), 0.5, fade_out=0.15)


def skull_defeat_B():
    bones = mix(*[at(clank(rng.uniform(1800, 3200), 0.05, 8) * rng.uniform(0.4, 0.8), s) for s in (0, 0.025, 0.06, 0.1, 0.15, 0.2)])
    t = t_axis(0.6)
    wail = chorus(osc("sine", sweep(800, 220, 0.6)) * (1 + 0.35 * np.sin(2 * np.pi * 7 * t))) * env(SR * 0.6, 0.03, None) * 0.35
    return finish(hall(mix(thud(260, 90, 0.15) * 0.6, bones, at(wail, 0.03)), 1.1, 0.28), 0.55)


def conduit_zap_B():
    d = 0.55
    t = t_axis(d)
    hum = mix(osc("saw", np.full(len(t), 98.0)), osc("saw", np.full(len(t), 98.0 * 1.01))) * 0.5
    crackle = np.zeros(len(t))
    for _ in range(30):
        crackle = mix(crackle, at(tw.click(3000, 10000, 0.004, rng.uniform(0.3, 1)), rng.uniform(0, d - 0.01)))[: len(t)]
    return finish(hall(mix(lowpass(hum, 1800) * 0.7, crackle * 0.6) * env(SR * d, 0.01, 0.05, 0.8, 0.12), 0.6, 0.18), 0.38)


# ============================================================================= C · arcade 8-bit

def boss_hit_C():
    return finish(mix(*[at(mix(sfxr("square", 1000, 250, 0.06, 0.5, k=2), crush(nes_noise(0.06, 4, 3), 8) * 0.6), k * 0.07) for k in range(3)]), 0.7)


def boss_teleport_C():
    return finish(arp("square", ["D5", "A5", "D6", "A6", "D7", "A6", "D6"], 0.04, 0.1, 0.125), 0.42)


def boss_defeat_C():
    out = np.zeros(1)
    for k in range(10):
        out = mix(out, at(crush(nes_noise(0.25, rng.integers(12, 40), 3), 8) * (1 - k * 0.05), k * 0.12))
    return finish(mix(out, sfxr("square", 600, 50, 1.4, 0.5, k=1.5) * 0.3), 0.8, fade_out=0.08)


def gate_dissolve_C():
    return finish(arp("square", ["E7", "B6", "G#6", "E6", "B5", "G#5", "E5", "B4"], 0.07, 0.25, 0.125), 0.38)


def skull_defeat_C():
    return finish(mix(crush(nes_noise(0.12, 6, 4), 8) * 0.6, sfxr("tri", 700, 150, 0.35, vib=0.1, vib_rate=12, k=2)), 0.5)


def conduit_zap_C():
    d = 0.4
    x = sfxr("square", 120, 100, d, 0.5, vib=0.3, vib_rate=40, k=1)
    return finish(mix(x, crush(nes_noise(d, 2, 1), 8) * 0.4), 0.35)


def render(sid, style):
    """El efecto en ese estilo, con el mismo volumen percibido que su versión A."""
    x = globals()[f"{sid}_{style}"]()
    if style == "A":
        return x
    x = x * tw.loudness(globals()[f"{sid}_A"]()) / (tw.loudness(x) + 1e-9)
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
        for sid in sys.argv[1:] or IDS:
            st = ESTILO_FORTALEZA.get(sid, "A")
            write(sid, render(sid, st))
            print("ok", sid, f"(estilo {st})")
