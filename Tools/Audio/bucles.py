"""
Bucles de ambiente de Purr-tales: suenan mientras el gato está cerca y su volumen lo pone el juego
(GameAudio.RequestLoop), así que aquí van a volumen completo y sin principio ni final marcados.

  saw_loop       sierra en riel (Torre)
  fog_loop       niebla maldita (Torre)
  wind_loop      corriente de viento (Torre)
  dark_orb_loop  orbe oscuro (Fortaleza)
  lava_loop      lava arcana (Fortaleza)

Uso (desde la raíz del repo):
    python Tools/Audio/bucles.py            # escribe los bucles al juego
    python Tools/Audio/bucles.py <dir>      # o a otra carpeta
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generar_sfx as g  # noqa: E402
from generar_sfx import SR, at, bandpass, finish, highpass, loopify, lowpass, mix, noise, osc, t_axis, write  # noqa: E402

rng = np.random.default_rng(808)
XF = 0.5   # cruce del final con el inicio (s)


def lfo(t, cycles, length, phase=0.0):
    """Oscilador lento con un número entero de ciclos en la duración final: el bucle cierra exacto."""
    return np.sin(2 * np.pi * cycles * t / length + phase)


def saw_loop():
    L = 2.0
    t = t_axis(L + XF)
    whine = sum(a * osc("saw", np.full(len(t), f)) for f, a in ((392.0, 1.0), (588.0, 0.35), (1176.0, 0.15)))
    teeth = 0.6 + 0.4 * np.sign(np.sin(2 * np.pi * 64 * t))           # dientes que golpean el aire
    grind = bandpass(noise(L + XF), 2500, 9000) * (0.5 + 0.5 * lfo(t, 6, L)) * 0.35
    x = mix(lowpass(whine * teeth, 3500) * 0.5, grind)
    return finish(loopify(x, XF), 0.5, fade_in=0, fade_out=0)


def fog_loop():
    L = 6.0
    t = t_axis(L + XF)
    drone = (np.sin(2 * np.pi * 55 * t) + 0.7 * np.sin(2 * np.pi * 55.6 * t) + 0.3 * np.sin(2 * np.pi * 82.4 * t)) * 0.35
    whoosh = lowpass(g.brown(L + XF), 300 + 250 * (1 + lfo(t, 2, L)))
    whisper = bandpass(noise(L + XF), 1200, 3000) * (0.5 + 0.5 * lfo(t, 3, L, 1.3)) ** 3 * 0.25
    return finish(loopify(mix(drone, whoosh * 0.8, whisper), XF), 0.5, fade_in=0, fade_out=0)


def wind_loop():
    L = 5.0
    t = t_axis(L + XF)
    center = 700 + 500 * (1 + lfo(t, 2, L)) + 200 * lfo(t, 5, L, 0.7)
    body = lowpass(highpass(noise(L + XF), center * 0.5), center * 1.6)
    gust = 0.55 + 0.45 * (0.5 + 0.5 * lfo(t, 2, L)) ** 2
    whistle = osc("sine", 1400 + 300 * lfo(t, 3, L)) * (0.5 + 0.5 * lfo(t, 2, L, 2.0)) ** 4 * 0.08
    return finish(loopify(body * gust + whistle, XF), 0.5, fade_in=0, fade_out=0)


def dark_orb_loop():
    L = 3.0
    t = t_axis(L + XF)
    trem = 0.75 + 0.25 * lfo(t, 12, L)                                 # 4 pulsos por segundo
    hum = (np.sin(2 * np.pi * 82.4 * t) + 0.6 * np.sin(2 * np.pi * 164.8 * t) + 0.3 * np.sin(2 * np.pi * 123.5 * t)) * trem
    shimmer = sum(np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) for f in (1318.5, 1567.98, 1975.5)) * (0.5 + 0.5 * lfo(t, 1, L)) * 0.05
    return finish(loopify(mix(hum * 0.4, shimmer), XF), 0.45, fade_in=0, fade_out=0)


def lava_loop():
    L = 5.0
    d = L + XF
    t = t_axis(d)
    rumble = lowpass(g.brown(d), 160) * (0.8 + 0.2 * lfo(t, 3, L))
    bubbles = g._bubbles(d, 26, 90, 260, 0.12) * 0.6
    pops = np.zeros(len(t))
    for _ in range(7):
        s = rng.uniform(0, d - 0.1)
        pop = lowpass(noise(0.05), 1500) * np.exp(-np.linspace(0, 6, int(SR * 0.05)))
        pops = mix(pops, at(pop * rng.uniform(0.3, 0.7), s))[: len(t)]
    sizzle = highpass(noise(d), 5000) * 0.04
    return finish(loopify(mix(rumble, bubbles, pops, sizzle), XF), 0.5, fade_in=0, fade_out=0)


IDS = ["saw_loop", "fog_loop", "wind_loop", "dark_orb_loop", "lava_loop"]


if __name__ == "__main__":
    if len(sys.argv) > 1:
        g.OUT = sys.argv[1]
    for sid in IDS:
        write(sid, globals()[sid]())
        print("ok", sid)
