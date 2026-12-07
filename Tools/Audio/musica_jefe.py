"""
Música del Jefe Final (El Villano, Nivel 3 · Sala 19) y sus jingles. Melodías originales.

  jefe       tema de la pelea, en bucle sin corte. Re menor, energía de jefe de NES.
             A = chiptune (2 pulsos + triángulo + ruido)   B = rock (guitarras de sierra + batería)
             C = órgano oscuro con campanas
  rescate    después de vencerlo: lo mismo pero en Re MAYOR, tranquilo, hasta salir del nivel.
  boss_appear   entrada de ~2 s al entrar a la sala (la barra de vida del jefe se llena)   [efecto]
  boss_victory  fanfarria al derrotarlo                                                    [efecto]

Uso (desde la raíz del repo):
    python Tools/Audio/musica_jefe.py                  # escribe al juego el estilo elegido
    python Tools/Audio/musica_jefe.py --todos <dir>    # escribe todas las versiones para escucharlas
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generar_musica as gm  # noqa: E402
from generar_musica import SR, adsr, kick, pulse, snare, tri, write  # noqa: E402
from generar_musica2 import Track2, mhz, scale  # noqa: E402
from generar_sfx import lowpass as lowpass_var  # noqa: E402  (acepta corte variable)

rng = np.random.default_rng(1717)
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MUSIC = os.path.join(ROOT, "Assets", "_Juego", "Resources", "Audio", "Music")
SFX = os.path.join(ROOT, "Assets", "_Juego", "Resources", "Audio", "SFX")

# Estilo elegido para el juego (votación pendiente: por ahora A).
ESTILO_JEFE = {"jefe": "A", "boss_appear": "A", "boss_victory": "A"}

gm.CHORDS.update({"F#m": ["F#", "A", "C#"], "Gm": ["G", "A#", "D"], "A7": ["A", "C#", "E", "G"]})


# ----------------------------------------------------------------------------- timbres extra

def saw_lead(f, n, vib=0.008):
    t = np.arange(n) / SR
    fv = f * (1 + vib * np.sin(2 * np.pi * 5.8 * t) * np.clip((t - 0.15) / 0.2, 0, 1))
    out = np.zeros(n)
    for c in (-7, 0, 7):
        ph = np.cumsum(fv * 2 ** (c / 1200) / SR) % 1.0
        out += 2 * ph - 1
    x = np.tanh(out / 3 * 2.2)
    return gm.lowpass(x, 3800) * adsr(n, 0.01, 0.2, 0.75, 0.05)


def organ(f, n):
    t = np.arange(n) / SR
    x = sum(a * np.sin(2 * np.pi * f * r * t) for r, a in ((0.5, 0.5), (1, 1), (2, 0.6), (3, 0.3), (4, 0.25), (6, 0.1)))
    trem = 1 + 0.06 * np.sin(2 * np.pi * 6.5 * t)
    return x / 2.2 * trem * adsr(n, 0.02, 0.1, 0.85, 0.06)


def chug(f, dur, level=1.0):
    """Guitarra distorsionada con palm mute: quinta + octava."""
    n = int(SR * dur)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for r in (1.0, 1.5, 2.0):
        for c in (-6, 6):
            ph = (t * f * r * 2 ** (c / 1200)) % 1.0
            out += 2 * ph - 1
    x = np.tanh(out * 0.9)
    x = gm.lowpass(x, 1900) * np.exp(-t * 14) * level
    return x


def crash(level=1.0, d=1.2):
    t = np.arange(int(SR * d)) / SR
    nz = rng.uniform(-1, 1, len(t))
    nz = nz - np.concatenate([[0], nz[:-1]])
    return nz * np.exp(-t * 3.2) * level


class TrackJefe(Track2):
    def play2(self, ev, start_bar=0, inst="saw", level=0.3, ch="lead", semis=0, legato=0.96, vib=0.008):
        base = start_bar * self.bar
        step = self.beat / 2
        for i, ln, m in ev:
            f = mhz(m + semis)
            n = int(SR * ln * step * legato)
            x = saw_lead(f, n, vib) if inst == "saw" else organ(f, n)
            self.put(ch, x * level, base + self.t8(i))

    def chugs(self, chords, octave=2, pattern="x.x.x.xxx.x.x.xx", level=0.2, start_bar=0):
        st = self.beat / 4
        for b, sym in enumerate(chords):
            root = gm.chord_hz(sym, octave)[0]
            for s, c in enumerate(pattern[: self.bpb * 4]):
                if c == "x":
                    self.put("arp", chug(root, st * 1.6, level), (start_bar + b) * self.bar + s * st)

    def organ_chords(self, chords, octave=3, level=0.08):
        for b, sym in enumerate(chords):
            n = int(SR * self.bar * 0.98)
            x = sum(organ(f, n) for f in gm.chord_hz(sym, octave))
            self.put("pad", x * level, b * self.bar)

    def crashes(self, bars, level=0.35):
        for b in bars:
            self.put("drums", crash(level), b * self.bar)


# ----------------------------------------------------------------------------- tema del jefe

CH_A = ["Dm", "Bb", "C", "Dm", "Dm", "Bb", "C", "A"]
CH_A2 = ["Dm", "Bb", "C", "Dm", "Dm", "Bb", "A", "Dm"]
CH_B = ["Gm", "A", "Dm", "Bb", "Gm", "C", "F", "A"]
CH_P = ["Bb", "C", "A", "A"]
CHORDS = CH_A + CH_A2 + CH_B + CH_P            # 28 compases

MEL_A = """D5 - A4 D5 - F5 - E5 | D5 - C5 - A4 - - - | G4 - C5 - E5 - G5 - | F5 - E5 - D5 - E5 F5 |
           D5 - A4 D5 - F5 - A5 | Bb5 - A5 - G5 - F5 - | E5 - G5 - C6 - Bb5 - | A5 - - - - - . . |"""
MEL_A2 = """D5 - A4 D5 - F5 - E5 | D5 - C5 - A4 - - - | G4 - C5 - E5 - G5 - | F5 - E5 - D5 - E5 F5 |
            D5 - A4 D5 - F5 - A5 | Bb5 - - - D6 - C6 Bb5 | A5 - G5 - F5 - E5 - | D5 - - - - - . . |"""
MEL_B = """G5 - - - Bb5 - - - | A5 - - - C#6 - - - | D6 - - - A5 - F5 - | Bb5 - - - - - D6 - |
           C6 - Bb5 - G5 - Bb5 - | C6 - - - E6 - - - | F6 - - - C6 - A5 - | A5 - - - C#6 - E6 - |"""
MEL_P = """F5 D5 Bb4 D5 F5 D5 Bb5 F5 | G5 E5 C5 E5 G5 E5 C6 G5 | A5 - - - E5 - - - | C#5 - E5 - A5 - C#6 - |"""

DRUMS = {"k": "x.......x.x.....", "s": "....x.......x...", "h": "x.x.x.x.x.x.x.x."}
FILL = {"k": "x.......x.x.....", "s": "....x...x.xxxxxx", "h": "x.x.x.x........."}


def jefe_A():
    """Chiptune de jefe: pulso 25 % con vibrato, armonía en terceras, bajo en octavas, ruido de NES."""
    t = TrackJefe(170, len(CHORDS))
    dm = scale("D", minor=True, harmonic=True)
    a, a2, b, p = t.parse(MEL_A), t.parse(MEL_A2), t.parse(MEL_B), t.parse(MEL_P)
    t.play(a, 0, duty=0.25, vib=0.012, level=0.3)
    t.play(a2, 8, duty=0.25, vib=0.012, level=0.3)
    t.play(t.harmonize(a2, dm, -2), 8, duty=0.125, level=0.17, ch="harm")
    t.play(b, 16, duty=0.5, vib=0.014, level=0.28)
    t.play(t.harmonize(b, dm, -2), 16, duty=0.25, level=0.17, ch="harm")
    t.play(p, 24, duty=0.25, vib=0.0, level=0.28)
    t.arps2(CHORDS, octave=4, pattern=(0, 2, 1, 3), sub=4, level=0.06)
    t.bass2(CHORDS, octave=2, rhythm="root8", level=0.5)
    t.drums2(DRUMS, fill=FILL, every=8, level=0.85)
    return t.render2(echo=(0.75, 0.18, 2), lp=7000, verb=(0.9, 0.1))


def jefe_B():
    """Versión rock: guitarras con palm mute, lead de sierra, crash en cada sección."""
    t = TrackJefe(170, len(CHORDS))
    dm = scale("D", minor=True, harmonic=True)
    a, a2, b, p = t.parse(MEL_A), t.parse(MEL_A2), t.parse(MEL_B), t.parse(MEL_P)
    t.play2(a, 0, level=0.26)
    t.play2(a2, 8, level=0.26)
    t.play2(t.harmonize(a2, dm, -2), 8, level=0.14, ch="harm")
    t.play2(b, 16, level=0.26, vib=0.012)
    t.play2(t.harmonize(b, dm, -2), 16, level=0.14, ch="harm")
    t.play2(p, 24, level=0.24, vib=0.0)
    t.chugs(CHORDS, octave=2, level=0.13)
    t.bass2(CHORDS, octave=1, rhythm="root8", level=0.5)
    t.drums2({"k": "x.x.....x.x.x...", "s": "....x.......x...", "h": "x.x.x.x.x.x.x.x."},
             fill={"k": "x.x.....x.x.....", "s": "....x...xxxxxxxx", "h": "x.x.x.x........."}, every=8, level=1.0)
    t.crashes([0, 8, 16, 24], 0.3)
    return t.render2(echo=(0.75, 0.15, 2), lp=8000, verb=(1.0, 0.12))


def jefe_C():
    """Órgano del Salón del Trono: más grave y solemne, campanas en el puente, mismo tempo."""
    t = TrackJefe(170, len(CHORDS))
    dm = scale("D", minor=True, harmonic=True)
    a, a2, b, p = t.parse(MEL_A), t.parse(MEL_A2), t.parse(MEL_B), t.parse(MEL_P)
    t.play2(a, 0, inst="organ", level=0.3, semis=-12)
    t.play2(a2, 8, inst="organ", level=0.3, semis=-12)
    t.play2(t.harmonize(a2, dm, -2), 8, inst="organ", level=0.16, ch="harm", semis=-12)
    t.play2(b, 16, inst="organ", level=0.3, semis=-12)
    t.play(b, 16, inst="bell", level=0.12)
    t.play2(p, 24, inst="organ", level=0.28, semis=-12)
    t.play(p, 24, inst="bell", level=0.12)
    t.organ_chords(CHORDS, octave=3, level=0.05)
    t.bass2(CHORDS, octave=1, rhythm="drive16", level=0.42)
    t.drums2({"k": "x.......x.......", "s": "....x.......x...", "h": "..x...x...x...x."},
             fill={"k": "x.......x.x.x.x.", "s": "....x...x.x.xxxx", "h": "..x...x........."}, every=8, level=0.8)
    return t.render2(echo=(0.75, 0.2, 2), lp=6000, verb=(2.0, 0.24))


# ----------------------------------------------------------------------------- rescate (Re mayor)

def rescate():
    """El mismo motivo del jefe, ahora en Re mayor, lento y cálido: la Hechicera es libre."""
    chords = ["D", "G", "A", "D", "Bm", "G", "A", "A", "D", "G", "A", "Bm", "G", "A", "D", "D"]
    t = TrackJefe(88, len(chords))
    mel = t.parse("""D5 - - A4 D5 - F#5 E5 | D5 - - - B4 - - - | C#5 - E5 - A5 - G5 - | F#5 - - - - - . . |
                     D5 - - A4 D5 - F#5 A5 | B5 - A5 - G5 - F#5 - | E5 - - - G5 - - - | A5 - - - - - . . |
                     F#5 - - - A5 - - - | G5 - - - B5 - - - | A5 - - - E5 - C#5 - | D5 - - - F#5 - - - |
                     B5 - - - A5 - G5 - | E5 - - - C#5 - E5 - | D5 - - - - - - - | . . . . . . . . |""")
    t.play(mel, 0, inst="soft", level=0.26, vib=0.006)
    t.play([e for e in mel if e[0] >= 64], 0, inst="bell", level=0.08, semis=12)  # campanas en la 2a mitad
    t.arps2(chords, octave=4, pattern=(0, 1, 2, 3), sub=2, level=0.08, inst="bell")
    t.pad(chords, octave=3, level=0.07)
    for b2, sym in enumerate(chords):
        root = gm.chord_hz(sym, 2)[0]
        n = int(SR * t.bar * 0.98)
        t.put("bass", tri(root, n / SR, adsr(n, 0.05, 0.5, 0.7, 0.4)) * 0.4, b2 * t.bar)
    return t.render2(echo=(0.75, 0.35, 3), lp=5200, verb=(2.6, 0.32))


# ----------------------------------------------------------------------------- jingles (efectos estéreo)

def oneshot(t, used_bars, peak=0.62, **kw):
    """Renderiza un jingle sin bucle: deja compases vacíos al final y recorta el silencio."""
    st = t.render2(**kw)
    keep = int(SR * (used_bars * t.bar + 1.6))
    st = st[:keep]
    env = np.max(np.abs(st), axis=1)
    idx = np.where(env > 0.004)[0]
    st = st[: idx[-1] + int(SR * 0.05)] if len(idx) else st
    fo = int(SR * 0.08)
    st[-fo:] *= np.linspace(1, 0, fo)[:, None]
    return st / (np.max(np.abs(st)) + 1e-9) * peak


def _hp_bar(t, step_s, count, f0, f1, level=0.16, duty=0.5):
    """Barra de vida llenándose: blips que suben."""
    for k in range(count):
        f = f0 * (f1 / f0) ** (k / max(1, count - 1))
        n = int(SR * step_s * 0.7)
        t.put("arp", pulse(f, n / SR, duty, 0, adsr(n, 0.002, 0.03, 0.4, 0.01)) * level, k * step_s)


def boss_appear_A():
    t = TrackJefe(170, 4)
    _hp_bar(t, 0.07, 20, 300, 1200)
    hit = 20 * 0.07 + 0.05
    for f in (mhz(50), mhz(53), mhz(57), mhz(62)):          # D3 F3 A3 D4
        n = int(SR * 0.9)
        t.put("lead", pulse(f, 0.9, 0.5, 0.01, adsr(n, 0.005, 0.3, 0.5, 0.3)) * 0.12, hit)
    t.put("bass", tri(mhz(38), 0.9, adsr(int(SR * 0.9), 0.005, 0.3, 0.6, 0.3)) * 0.5, hit)
    t.put("drums", crash(0.5, 1.0), hit)
    t.put("drums", kick(0.8), hit)
    return oneshot(t, 2, echo=(0.75, 0.2, 2), lp=7000, verb=(1.0, 0.15))


def boss_appear_B():
    t = TrackJefe(170, 4)
    d = 1.5
    tt = np.arange(int(SR * d)) / SR
    riser = rng.uniform(-1, 1, len(tt)) * (tt / d) ** 2
    t.put("pad", lowpass_var(riser, 300 + 6000 * (tt / d) ** 2) * 0.35, 0)
    t.put("bass", np.sin(2 * np.pi * np.cumsum(40 + 20 * tt / d) / SR) * (tt / d) * 0.5, 0)
    for f in (mhz(38), mhz(45), mhz(50)):
        t.put("arp", chug(f, 1.2, 0.35) * 1.0, d)
    t.put("lead", saw_lead(mhz(62), int(SR * 0.9)) * 0.18, d)
    t.put("drums", crash(0.6, 1.4), d)
    t.put("drums", kick(1.0), d)
    return oneshot(t, 2, echo=(0.75, 0.2, 2), lp=8000, verb=(1.6, 0.25))


def boss_appear_C():
    from generar_musica2 import bell_tone
    t = TrackJefe(170, 4)
    for k, m in enumerate((50, 53, 56, 59)):                # disminuido que sube
        n = int(SR * 1.8)
        t.put("pad", organ(mhz(m), n) * np.linspace(0.2, 1, n) * 0.12, k * 0.28)
    t.put("bell", bell_tone(mhz(38) * 2, 2.0) * 0.5, 1.4)
    t.put("bell", bell_tone(mhz(50), 1.6) * 0.3, 1.4)
    t.put("drums", kick(1.0), 1.4)
    return oneshot(t, 2, echo=(0.75, 0.2, 2), lp=6000, verb=(2.4, 0.3))


FANFARE = """D5 D5 D5 - D5 - Bb4 - | C5 - D5 - - - - - | F#5 - A5 - D6 - - - | - - - - . . . . |"""


def boss_victory_A():
    t = TrackJefe(150, 6)
    ev = t.parse(FANFARE)
    t.play(ev, 0, duty=0.5, vib=0.01, level=0.3, legato=0.8)
    t.play(t.harmonize(ev, scale("D"), -2), 0, duty=0.25, level=0.18, ch="harm", legato=0.8)
    t.bass2(["D", "C", "D"], octave=2, rhythm="march", level=0.45)
    t.put("drums", crash(0.4, 1.5), 2 * t.bar)
    return oneshot(t, 3, peak=0.6, echo=(0.75, 0.2, 2), lp=7000, verb=(1.2, 0.15))


def boss_victory_B():
    t = TrackJefe(150, 6)
    ev = t.parse(FANFARE)
    t.play2(ev, 0, level=0.28, legato=0.85)
    t.play2(t.harmonize(ev, scale("D"), -2), 0, level=0.15, ch="harm", legato=0.85)
    for b, sym in enumerate(["D", "C", "D"]):
        t.put("arp", chug(gm.chord_hz(sym, 2)[0], 0.5, 0.25), b * t.bar)
    t.put("arp", chug(gm.chord_hz("D", 2)[0], 2.0, 0.3), 2 * t.bar)
    t.bass2(["D", "C", "D"], octave=1, rhythm="march", level=0.45)
    t.put("drums", crash(0.6, 2.0), 2 * t.bar)
    t.put("drums", kick(1.0), 2 * t.bar)
    return oneshot(t, 3, peak=0.6, echo=(0.75, 0.2, 2), lp=8000, verb=(1.8, 0.22))


def boss_victory_C():
    from generar_musica2 import bell_tone
    t = TrackJefe(150, 6)
    ev = t.parse(FANFARE)
    t.play2(ev, 0, inst="organ", level=0.3, legato=0.85)
    t.play(ev, 0, inst="bell", level=0.14, semis=12)
    t.organ_chords(["D", "C", "D"], octave=3, level=0.06)
    for k, m in enumerate((62, 66, 69, 74)):
        t.put("bell", bell_tone(mhz(m + 12), 2.2) * 0.12, 2 * t.bar + k * 0.12)
    return oneshot(t, 3, peak=0.6, echo=(0.75, 0.25, 2), lp=6500, verb=(2.4, 0.3))


def write_game_music(path, st, sr2=32000):
    """Remuestreo por FFT (trata la pista como periódica: ideal para un bucle sin corte)."""
    import wave
    n = len(st)
    m = int(round(n * sr2 / SR))
    y = np.stack([np.fft.irfft(np.fft.rfft(st[:, c])[: m // 2 + 1], m) * (m / n) for c in range(2)], axis=1)
    data = (np.clip(y, -1, 1) * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(sr2)
        w.writeframes(data.tobytes())


TRACKS = {"jefe": "ABC"}
JINGLES = {"boss_appear": "ABC", "boss_victory": "ABC"}


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--todos":
        out = sys.argv[2]
        os.makedirs(out, exist_ok=True)
        for st in "ABC":
            write(os.path.join(out, f"jefe_{st.lower()}.wav"), globals()[f"jefe_{st}"]())
            print("ok jefe", st, flush=True)
        write(os.path.join(out, "rescate.wav"), rescate())
        print("ok rescate", flush=True)
        for jid in JINGLES:
            for st in "ABC":
                write(os.path.join(out, f"{jid}__{st}.wav"), globals()[f"{jid}_{st}"]())
        print("ok jingles", flush=True)
    else:
        os.makedirs(MUSIC, exist_ok=True)
        write_game_music(os.path.join(MUSIC, "jefe.wav"), globals()["jefe_" + ESTILO_JEFE["jefe"]]())
        write_game_music(os.path.join(MUSIC, "rescate.wav"), rescate())
        for jid in JINGLES:
            write(os.path.join(SFX, jid + ".wav"), globals()[f"{jid}_{ESTILO_JEFE[jid]}"]())
        print("ok música del jefe en el juego")
