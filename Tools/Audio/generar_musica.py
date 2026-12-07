"""
Música chiptune de prueba para Purr-tales (melodías originales, bucles sin corte).
Canales: melodía (pulso 25%), arpegio (pulso 12.5%), bajo (triángulo), colchón (triángulo suave) y batería (ruido).
Uso: python generar_musica.py <carpeta_salida>
"""
import os
import sys
import wave

import numpy as np

SR = 44100
rng = np.random.default_rng(7)

NOTE = {"C": -9, "D": -7, "E": -5, "F": -4, "G": -2, "A": 0, "B": 2}


def hz(name):
    n = NOTE[name[0]]
    rest = name[1:]
    if rest[0] == "#":
        n += 1
        rest = rest[1:]
    elif rest[0] == "b":
        n -= 1
        rest = rest[1:]
    return 440.0 * 2 ** ((n + (int(rest) - 4) * 12) / 12)


CHORDS = {
    "C": ["C", "E", "G"], "Am": ["A", "C", "E"], "F": ["F", "A", "C"], "G": ["G", "B", "D"],
    "Em": ["E", "G", "B"], "D": ["D", "F#", "A"], "Dm": ["D", "F", "A"], "Bb": ["A#", "D", "F"],
    "Gm": ["G", "A#", "D"], "A": ["A", "C#", "E"], "G7": ["G", "B", "F"],
}


def chord_hz(sym, octave):
    """Notas del acorde en posición cerrada empezando en la fundamental de 'octave'."""
    names = CHORDS[sym]
    base = hz(names[0] + str(octave))
    out = []
    for nm in names:
        f = hz(nm + str(octave))
        while f < base * 0.999:
            f *= 2
        out.append(f)
    return sorted(out)


# ----------------------------------------------------------------------------- instrumentos

def lowpass(x, cutoff):
    a = 1 - np.exp(-2 * np.pi * cutoff / SR)
    # filtro de un polo vectorizado por bloques (suficiente y rápido)
    y = np.empty_like(x)
    acc = 0.0
    for i in range(0, len(x), 1):
        acc += a * (x[i] - acc)
        y[i] = acc
    return y


def adsr(n, a=0.01, d=0.12, s=0.6, r=0.04):
    e = np.full(n, s)
    na, nd, nr = int(SR * a), int(SR * d), int(SR * r)
    na = min(na, n)
    e[:na] = np.linspace(0, 1, na) if na else e[:na]
    nd = min(nd, n - na)
    if nd > 0:
        e[na:na + nd] = np.linspace(1, s, nd)
    nr = min(nr, n)
    if nr > 0:
        e[-nr:] *= np.linspace(1, 0, nr)
    return e


def pulse(f, dur, duty=0.25, vib=0.0, env=None):
    n = len(env) if env is not None else int(SR * dur)
    t = np.arange(n) / SR
    fv = f * (1 + vib * np.sin(2 * np.pi * 5.5 * t) * np.clip((t - 0.18) / 0.2, 0, 1))
    ph = np.cumsum(fv / SR) % 1.0
    x = np.where(ph < duty, 1.0, -1.0)
    return x * (env if env is not None else adsr(n))


def tri(f, dur, env=None):
    n = len(env) if env is not None else int(SR * dur)
    ph = (np.arange(n) * f / SR) % 1.0
    x = 2 * np.abs(2 * ph - 1) - 1
    return x * (env if env is not None else adsr(n, 0.005, 0.05, 0.9, 0.03))


def kick(level=1.0):
    d = 0.14
    t = np.arange(int(SR * d)) / SR
    f = 150 * (45 / 150) ** (t / d)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 28) * level


def snare(level=1.0):
    d = 0.12
    t = np.arange(int(SR * d)) / SR
    n = rng.uniform(-1, 1, len(t))
    body = np.sin(2 * np.pi * 190 * t) * np.exp(-t * 40) * 0.5
    return (n * np.exp(-t * 30) * 0.6 + body) * level


def hat(level=1.0):
    d = 0.04
    t = np.arange(int(SR * d)) / SR
    n = rng.uniform(-1, 1, len(t))
    n = n - np.concatenate([[0], n[:-1]])  # agudo
    return n * np.exp(-t * 90) * level


def shaker(level=1.0):
    d = 0.07
    t = np.arange(int(SR * d)) / SR
    n = rng.uniform(-1, 1, len(t))
    n = n - np.concatenate([[0], n[:-1]])
    return n * np.sin(np.pi * t / d) ** 2 * level


# ----------------------------------------------------------------------------- secuenciador

class Track:
    def __init__(self, bpm, bars, beats_per_bar=4):
        self.bpm = bpm
        self.beat = 60.0 / bpm
        self.bars = bars
        self.bar = self.beat * beats_per_bar
        self.length = self.bar * bars
        n = int(SR * (self.length + 4.0))  # cola para eco
        self.ch = {k: np.zeros(n) for k in ("lead", "arp", "bass", "pad", "drums")}

    def put(self, ch, x, start):
        i = int(round(start * SR))
        buf = self.ch[ch]
        end = min(len(buf), i + len(x))
        buf[i:end] += x[:end - i]

    def melody(self, text, octave_shift=0, duty=0.25, vib=0.006, level=0.32, ch="lead"):
        """Tokens de corcheas: nota (E5), '-' alarga, '.' silencio, '|' se ignora."""
        toks = [t for t in text.split() if t != "|"]
        step = self.beat / 2
        i = 0
        while i < len(toks):
            tok = toks[i]
            if tok in ("-", "."):
                i += 1
                continue
            j = i + 1
            while j < len(toks) and toks[j] == "-":
                j += 1
            dur = (j - i) * step
            f = hz(tok) * 2 ** octave_shift
            n = int(SR * dur * 0.96)
            x = pulse(f, n / SR, duty, vib, adsr(n, 0.008, 0.18, 0.55, 0.05)) * level
            self.put(ch, x, i * step)
            i = j

    def arps(self, chords, octave=4, pattern=(0, 1, 2, 3, 2, 1, 0, 1), sub=4, level=0.12, duty=0.125):
        step = self.beat / sub
        for b, sym in enumerate(chords):
            notes = chord_hz(sym, octave)
            notes = notes + [notes[0] * 2]
            steps = int(round(self.bar / step))
            for s in range(steps):
                f = notes[pattern[s % len(pattern)] % len(notes)]
                n = int(SR * step * 0.9)
                x = pulse(f, n / SR, duty, 0, adsr(n, 0.003, 0.05, 0.35, 0.02)) * level
                self.put("arp", x, b * self.bar + s * step)

    def bass(self, chords, octave=2, rhythm="root8", level=0.42):
        for b, sym in enumerate(chords):
            root = chord_hz(sym, octave)[0]
            fifth = chord_hz(sym, octave)[2]
            t0 = b * self.bar
            if rhythm == "root8":  # corcheas raíz/octava
                for s in range(8):
                    f = root * (2 if s % 2 else 1)
                    self.put("bass", tri(f, self.beat / 2 * 0.9) * level, t0 + s * self.beat / 2)
            elif rhythm == "march":  # raíz-quinta en negras
                for s in range(4):
                    f = root if s % 2 == 0 else fifth
                    self.put("bass", tri(f, self.beat * 0.8) * level, t0 + s * self.beat)
            elif rhythm == "long":  # blancas
                for s in range(2):
                    d = self.beat * 2
                    n = int(SR * d * 0.97)
                    self.put("bass", tri(root, n / SR, adsr(n, 0.02, 0.3, 0.7, 0.15)) * level, t0 + s * d)

    def pad(self, chords, octave=4, level=0.07):
        for b, sym in enumerate(chords):
            n = int(SR * self.bar)
            env = adsr(n, 0.35, 0.4, 0.8, 0.4)
            x = sum(tri(f, self.bar, env) for f in chord_hz(sym, octave))
            self.put("pad", x * level, b * self.bar)

    def drums(self, pattern, bars=None, level=1.0):
        """pattern: dict instrumento -> cadena de 16 semicorcheas ('x' golpe, 'o' suave)."""
        inst = {"k": kick, "s": snare, "h": hat, "z": shaker}
        step = self.beat / 4
        for b in range(bars or self.bars):
            for key, row in pattern.items():
                for s, c in enumerate(row):
                    if c in "xo":
                        lv = (1.0 if c == "x" else 0.5) * level
                        self.put("drums", inst[key](lv * 0.5), b * self.bar + s * step)

    def render(self, echo=(0.375, 0.35, 4), lp=6000, mix_levels=None):
        lv = {"lead": 1, "arp": 1, "bass": 1, "pad": 1, "drums": 1}
        lv.update(mix_levels or {})
        melodic = self.ch["lead"] * lv["lead"] + self.ch["arp"] * lv["arp"]
        # eco (beats, ganancia, repeticiones) con ligero desfase estéreo
        d_beats, g, reps = echo
        d = int(SR * self.beat * d_beats)
        wetL = np.zeros_like(melodic)
        wetR = np.zeros_like(melodic)
        for k in range(1, reps + 1):
            amp = g ** k
            sh = d * k
            if sh >= len(melodic):
                break
            if k % 2:
                wetL[sh:] += melodic[:-sh] * amp
                wetR[sh:] += melodic[:-sh] * amp * 0.6
            else:
                wetL[sh:] += melodic[:-sh] * amp * 0.6
                wetR[sh:] += melodic[:-sh] * amp
        dry = self.ch["bass"] * lv["bass"] + self.ch["pad"] * lv["pad"] + self.ch["drums"] * lv["drums"]
        L = lowpass(melodic * 0.95 + self.ch["arp"] * 0.05 * lv["arp"] + wetL, lp) + dry
        R = lowpass(melodic * 0.95 - self.ch["arp"] * 0.05 * lv["arp"] + wetR, lp) + dry
        # bucle sin corte: la cola (eco y notas que sobresalen) se suma al inicio
        n = int(round(self.length * SR))
        out = []
        for c in (L, R):
            body = c[:n].copy()
            tail = c[n:]
            body[:len(tail)] += tail[:n]
            out.append(body)
        st = np.stack(out, axis=1)
        st = np.tanh(st * 1.1)
        st /= np.max(np.abs(st)) + 1e-9
        return st * 0.85


def write(path, st):
    data = (np.clip(st, -1, 1) * 32767).astype("<i2")
    with wave.open(path, "wb") as w:
        w.setnchannels(2)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())


# ----------------------------------------------------------------------------- pistas

def menu():
    """Tema principal: acogedor, caprichoso, de gato curioso. Do mayor, 100 bpm."""
    chords = ["C", "Am", "F", "G", "C", "Am", "F", "G",
              "F", "G", "Em", "Am", "F", "G", "C", "C"]
    t = Track(100, len(chords))
    t.melody("""
        E5 - G5 - C6 - B5 C6 | A5 - - - E5 - G5 - | F5 - A5 - C6 - A5 - | G5 - - - - - . . |
        E5 - G5 - C6 - D6 E6 | D6 - C6 - A5 - C6 - | C6 - A5 - F5 - G5 - | G5 - - - D5 - - - |
        A5 - - G5 F5 - E5 F5 | G5 - - - D5 - - - | G5 - - F5 E5 - D5 E5 | C5 - - - . . A4 B4 |
        C5 - F5 - A5 - C6 - | B5 - - A5 G5 - D6 - | C6 - - - G5 - E5 - | C5 - - - . . . . |
    """)
    t.arps(chords, octave=4, pattern=(0, 1, 2, 1), sub=2, level=0.11)
    t.bass(chords, octave=2, rhythm="march", level=0.4)
    t.pad(chords, octave=4, level=0.05)
    t.drums({"k": "x.......x.......", "z": "..o...o...o...o.", "h": "................"}, level=0.8)
    return t.render(echo=(0.75, 0.3, 3), lp=5200)


def mapa():
    """Mapa de la montaña: marcha alegre de aventura. Sol mayor, 120 bpm."""
    chords = ["G", "D", "Em", "C", "G", "D", "C", "D",
              "Em", "C", "G", "D", "C", "D", "G", "G"]
    t = Track(120, len(chords))
    t.melody("""
        D5 - G5 - B5 - A5 G5 | F#5 - A5 - D5 - . . | E5 - G5 - B5 - G5 E5 | C5 - E5 - G5 - - - |
        B4 - D5 - G5 - B5 - | A5 - F#5 - D5 - E5 F#5 | G5 - E5 - C5 - E5 - | D5 - - - - - . . |
        B5 - - A5 G5 - E5 - | C6 - - B5 A5 - E5 - | D5 - G5 - B5 - D6 - | C6 - B5 - A5 - F#5 - |
        E5 - G5 - C6 - E5 - | F#5 - A5 - D6 - C6 - | B5 - - - G5 - - - | G5 - - - . . . . |
    """)
    t.arps(chords, octave=4, pattern=(0, 2, 1, 2), sub=4, level=0.08)
    t.bass(chords, octave=2, rhythm="march", level=0.45)
    t.drums({"k": "x.......x.......", "s": "....x.......x...", "h": "x.x.x.x.x.x.x.x."}, level=0.75)
    return t.render(echo=(0.5, 0.22, 2), lp=6000)


def nivel1():
    """Grutas: misterio, cristales y eco de cueva. Re menor, 96 bpm. Intro de 4 compases sin melodía."""
    chords = ["Dm", "Bb", "C", "Am", "Dm", "Bb", "Gm", "A",
              "Bb", "C", "Dm", "Dm", "Gm", "A", "Dm", "A"]
    t = Track(96, len(chords))
    t.melody("""
        . . . . . . . . | . . . . . . . . | . . . . . . . . | . . . . . . . . |
        A5 - - - - - G5 F5 | F5 - - - D5 - - - | G5 - - - A#5 - A5 G5 | A5 - - - - - - - |
        D6 - - - C6 - A#5 - | C6 - - - G5 - - - | A5 - - - F5 - E5 F5 | D5 - - - - - - - |
        A#5 - - - A5 - G5 - | A5 - - - C#6 - E6 - | D6 - - - - - - - | . . . . E5 - - - |
    """, duty=0.5, vib=0.008, level=0.24)
    t.arps(chords, octave=4, pattern=(0, 1, 2, 3, 2, 1), sub=4, level=0.12)
    t.bass(chords, octave=2, rhythm="long", level=0.5)
    t.pad(chords, octave=3, level=0.06)
    t.drums({"k": "x.........x.....", "h": "....o.......o..o"}, level=0.7)
    return t.render(echo=(0.75, 0.42, 5), lp=4200, mix_levels={"lead": 1.0})


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    for name, fn in (("menu", menu), ("mapa", mapa), ("nivel1", nivel1)):
        st = fn()
        write(os.path.join(out, name + ".wav"), st)
        print(f"ok {name}: {len(st) / SR:.1f} s")
