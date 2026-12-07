"""
Música de Purr-tales, segunda tanda (melodías originales, bucles sin corte):
nivel2 (Torre), nivel3 (Fortaleza), créditos y versiones alternativas de menú, mapa y grutas.
Motor ampliado: reverb, armonía diatónica automática, swing, redobles, timbre de campana.
Uso: python generar_musica2.py <carpeta_salida>
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import generar_musica as gm  # noqa: E402
from generar_musica import SR, Track, adsr, hz, kick, pulse, snare, tri, write  # noqa: E402

rng = np.random.default_rng(99)

gm.CHORDS.update({
    "B": ["B", "D#", "F#"], "E": ["E", "G#", "B"], "Cm": ["C", "Eb", "G"], "Ab": ["Ab", "C", "Eb"],
    "Fm": ["F", "Ab", "C"], "Fmaj7": ["F", "A", "C", "E"], "Em7": ["E", "G", "B", "D"],
    "Dm7": ["D", "F", "A", "C"], "Cmaj7": ["C", "E", "G", "B"], "Bm": ["B", "D", "F#"],
    "Eb": ["Eb", "G", "Bb"],
})

PC = {"C": 0, "D": 2, "E": 4, "F": 5, "G": 7, "A": 9, "B": 11}


def midi(tok):
    n = PC[tok[0]]
    rest = tok[1:]
    if rest[0] == "#":
        n += 1
        rest = rest[1:]
    elif rest[0] == "b":
        n -= 1
        rest = rest[1:]
    return n + (int(rest) + 1) * 12


def mhz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def scale(root, minor=False, harmonic=False):
    steps = [0, 2, 3, 5, 7, 8, 10] if minor else [0, 2, 4, 5, 7, 9, 11]
    if harmonic:
        steps = [0, 2, 3, 5, 7, 8, 11]
    r = PC[root[0]] + (1 if root[1:2] == "#" else -1 if root[1:2] == "b" else 0)
    return sorted({(r + s) % 12 for s in steps})


def bell_tone(f, dur):
    n = int(SR * dur)
    t = np.arange(n) / SR
    out = np.zeros(n)
    for ratio, amp, k in ((1.0, 1.0, 2.2), (2.0, 0.35, 3.5), (3.0, 0.18, 5), (4.2, 0.1, 7)):
        out += amp * np.sin(2 * np.pi * f * ratio * t) * np.exp(-k * t)
    att = min(n, int(SR * 0.004))
    out[:att] *= np.linspace(0, 1, att)
    rel = min(n, int(SR * 0.03))
    out[-rel:] *= np.linspace(1, 0, rel)
    return out


def reverb_st(L, R, time=1.8, mix_=0.25, tone=4500):
    out = []
    for c, seed in ((L, 1), (R, 2)):
        r = np.random.default_rng(seed)
        n_ir = int(SR * time)
        t = np.arange(n_ir) / SR
        ir = r.standard_normal(n_ir) * np.exp(-6.9 * t / time)
        a = 1 - np.exp(-2 * np.pi * tone / SR)
        # filtro paso bajo simple a la respuesta (vectorizado con lfilter casero vía cumsum no es exacto; usamos FFT)
        spec = np.fft.rfft(ir)
        freqs = np.fft.rfftfreq(n_ir, 1 / SR)
        spec /= np.sqrt(1 + (freqs / tone) ** 2)
        ir = np.fft.irfft(spec, n_ir)
        ir[:int(SR * 0.02)] = 0
        ir /= np.sqrt(np.sum(ir ** 2)) + 1e-9
        size = 1 << int(np.ceil(np.log2(len(c) + n_ir)))
        wet = np.fft.irfft(np.fft.rfft(c, size) * np.fft.rfft(ir, size), size)[:len(c)]
        wet *= (np.sqrt(np.mean(c ** 2)) + 1e-9) / (np.sqrt(np.mean(wet ** 2)) + 1e-9)
        out.append(c + wet * mix_)
    return out[0], out[1]


class Track2(Track):
    def __init__(self, bpm, bars, beats_per_bar=4, swing=0.0):
        super().__init__(bpm, bars, beats_per_bar)
        self.bpb = beats_per_bar
        self.swing = swing
        self.ch["harm"] = np.zeros_like(self.ch["lead"])
        self.ch["bell"] = np.zeros_like(self.ch["lead"])

    def t8(self, i):
        """Tiempo de la corchea i (con swing en las corcheas a contratiempo)."""
        step = self.beat / 2
        return i * step + (self.swing * step if i % 2 else 0.0)

    @staticmethod
    def parse(text):
        toks = [t for t in text.split() if t != "|"]
        ev = []
        i = 0
        while i < len(toks):
            tok = toks[i]
            if tok in ("-", "."):
                i += 1
                continue
            j = i + 1
            while j < len(toks) and toks[j] == "-":
                j += 1
            ev.append((i, j - i, midi(tok)))
            i = j
        return ev

    @staticmethod
    def harmonize(ev, pcs, degrees=-2):
        notes = [m for m in range(24, 110) if m % 12 in pcs]
        out = []
        for i, ln, m in ev:
            below = [k for k, n in enumerate(notes) if n <= m]
            k = below[-1] if below else 0
            target = notes[max(0, k + degrees)] if notes[k] == m else m - 3
            out.append((i, ln, target))
        return out

    def play(self, ev, start_bar=0, inst="pulse", duty=0.25, vib=0.006, level=0.3, ch="lead", semis=0, legato=0.96):
        base = start_bar * self.bar
        step = self.beat / 2
        for i, ln, m in ev:
            f = mhz(m + semis)
            start = base + self.t8(i)
            dur = ln * step * legato
            n = int(SR * dur)
            if inst == "pulse":
                x = pulse(f, n / SR, duty, vib, adsr(n, 0.008, 0.18, 0.55, 0.05))
            elif inst == "soft":
                e = adsr(n, 0.02, 0.25, 0.6, 0.08)
                x = 0.6 * tri(f, n / SR, e) + 0.4 * pulse(f, n / SR, 0.5, vib, e)
            elif inst == "bell":
                x = bell_tone(f, max(dur, 0.9))
                ch = "bell"
            self.put(ch, x * level, start)

    def arps2(self, chords, octave=4, pattern=(0, 1, 2, 3), sub=4, level=0.11, duty=0.125, start_bar=0, inst="pulse"):
        step = self.beat / sub
        for b, sym in enumerate(chords):
            notes = gm.chord_hz(sym, octave)
            notes = notes + [notes[0] * 2]
            steps = int(round(self.bar / step))
            for s in range(steps):
                f = notes[pattern[s % len(pattern)] % len(notes)]
                n = int(SR * step * 0.9)
                if inst == "bell":
                    x = bell_tone(f, 0.6) * 0.8
                    self.put("bell", x * level, (start_bar + b) * self.bar + s * step)
                    continue
                off = (self.swing * step if (sub == 2 and s % 2) else 0.0)
                x = pulse(f, n / SR, duty, 0, adsr(n, 0.003, 0.05, 0.35, 0.02)) * level
                self.put("arp", x, (start_bar + b) * self.bar + s * step + off)

    def bass2(self, chords, octave=2, rhythm="root8", level=0.42, start_bar=0):
        for b, sym in enumerate(chords):
            ch = gm.chord_hz(sym, octave)
            root, fifth = ch[0], ch[2]
            t0 = (start_bar + b) * self.bar
            if rhythm == "drive16":
                st = self.beat / 4
                for s in range(self.bpb * 4):
                    f = root * (2 if s % 4 == 2 else 1)
                    self.put("bass", tri(f, st * 0.8) * level * (1 if s % 4 == 0 else 0.75), t0 + s * st)
            elif rhythm == "waltz":
                self.put("bass", tri(root, self.beat * 0.9) * level, t0)
                for s in (1, 2):
                    self.put("bass", tri(fifth, self.beat * 0.6) * level * 0.6, t0 + s * self.beat)
            elif rhythm == "walk":  # negras raíz-quinta-octava-quinta
                for s, f in enumerate((root, fifth, root * 2, fifth)):
                    self.put("bass", tri(f, self.beat * 0.85) * level, t0 + s * self.beat)
            else:
                for s in range(8):
                    f = root * (2 if s % 2 else 1)
                    self.put("bass", tri(f, self.beat / 2 * 0.9) * level, t0 + s * self.beat / 2)

    def drums2(self, pattern, fill=None, every=8, level=1.0, bars=None):
        inst = {"k": kick, "s": snare, "h": gm.hat, "z": gm.shaker}
        step = self.beat / 4
        for b in range(bars or self.bars):
            pat = fill if (fill and (b + 1) % every == 0) else pattern
            for key, row in pat.items():
                for s, c in enumerate(row):
                    if c in "xo":
                        lv = (1.0 if c == "x" else 0.5) * level
                        self.put("drums", inst[key](lv * 0.5), b * self.bar + s * step)

    def render2(self, echo=(0.75, 0.3, 3), lp=5500, verb=(1.6, 0.22), crackle=0.0, lv=None):
        lv = dict({"lead": 1, "harm": 0.6, "arp": 1, "bass": 1, "pad": 1, "drums": 1, "bell": 1}, **(lv or {}))
        melodic = self.ch["lead"] * lv["lead"] + self.ch["harm"] * lv["harm"] + self.ch["arp"] * lv["arp"]
        d_beats, gn, reps = echo
        d = int(SR * self.beat * d_beats)
        wetL = np.zeros_like(melodic)
        wetR = np.zeros_like(melodic)
        for k in range(1, reps + 1):
            sh = d * k
            if sh >= len(melodic):
                break
            a, b2 = (1.0, 0.6) if k % 2 else (0.6, 1.0)
            wetL[sh:] += melodic[:-sh] * gn ** k * a
            wetR[sh:] += melodic[:-sh] * gn ** k * b2
        # paneo: armonía un poco a la derecha, arpegio un poco a la izquierda
        L = melodic + wetL + self.ch["arp"] * 0.15 * lv["arp"] - self.ch["harm"] * 0.15 * lv["harm"]
        R = melodic + wetR - self.ch["arp"] * 0.15 * lv["arp"] + self.ch["harm"] * 0.15 * lv["harm"]
        L, R = gm.lowpass(L, lp), gm.lowpass(R, lp)
        bellc = self.ch["bell"] * lv["bell"]
        dry = self.ch["bass"] * lv["bass"] + self.ch["pad"] * lv["pad"] + self.ch["drums"] * lv["drums"]
        L, R = L + dry + bellc * 0.9, R + dry + bellc * 1.1
        if verb:
            L, R = reverb_st(L, R, verb[0], verb[1])
        if crackle:
            pops = (rng.random(len(L)) < 0.00025) * rng.uniform(-1, 1, len(L))
            hiss = rng.uniform(-1, 1, len(L)) * 0.03
            L = L + (pops + hiss) * crackle
            R = R + (np.roll(pops, 7) + hiss) * crackle
        n = int(round(self.length * SR))
        out = []
        for c in (L, R):
            body = c[:n].copy()
            tail = c[n:]
            body[:len(tail)] += tail[:n]
            out.append(body)
        st = np.stack(out, axis=1)
        st = np.tanh(st / (np.max(np.abs(st)) + 1e-9) * 1.6)
        st /= np.max(np.abs(st)) + 1e-9
        return st * 0.85


# ============================================================================= pistas

def nivel2():
    """La Torre: ascenso heroico. Mi menor, 140 bpm. A · B · A con armonía."""
    A = ["Em", "C", "G", "D", "Em", "C", "D", "D"]
    B = ["C", "D", "Em", "Em", "C", "D", "B", "B"]
    chords = A + B + A
    t = Track2(140, len(chords))
    melA = t.parse("""
        E5 - - - B4 - E5 F#5 | G5 - - - E5 - C5 - | D5 - G5 - B5 - A5 G5 | F#5 - - - D5 - - - |
        E5 - - - B4 - E5 F#5 | G5 - - - A5 - B5 - | C6 - B5 - A5 - F#5 - | D5 - - - - - . . |""")
    melB = t.parse("""
        E5 - G5 - C6 - B5 - | A5 - F#5 - D5 - A5 - | B5 - - - G5 - E5 - | B4 - - - E5 - G5 - |
        C6 - - - B5 - A5 - | D6 - - - C6 - A5 - | B5 - - - D#6 - F#6 - | F#5 - - - D#5 - B4 - |""")
    em = scale("E", minor=True)
    t.play(melA, 0)
    t.play(melB, 8)
    t.play(melA, 16, duty=0.5)
    t.play(t.harmonize(melA, em, -2), 16, duty=0.25, level=0.22, ch="harm")
    t.play(t.harmonize(melB, em, -2), 8, duty=0.125, level=0.16, ch="harm")
    t.arps2(chords, octave=4, pattern=(0, 1, 2, 1), sub=4, level=0.08)
    t.bass2(chords, octave=2, rhythm="root8", level=0.45)
    t.pad(chords, octave=3, level=0.035)
    t.drums2({"k": "x.....x.x.......", "s": "....x.......x...", "h": "x.x.x.x.x.x.x.x."},
             fill={"k": "x.....x.x.......", "s": "....x...x.xxxxxx", "h": "x.x.x.x........."}, level=0.8)
    return t.render2(echo=(0.5, 0.25, 2), lp=6500, verb=(1.4, 0.18))


def nivel3():
    """La Fortaleza: oscura e intensa. Do menor armónico, 150 bpm, bajo en semicorcheas. A · B · A con armonía."""
    A = ["Cm", "Ab", "Fm", "G", "Cm", "Ab", "Bb", "G"]
    B = ["Ab", "Bb", "Cm", "Cm", "Fm", "G", "Cm", "G"]
    chords = A + B + A
    t = Track2(150, len(chords))
    melA = t.parse("""
        C5 - - C5 Eb5 - D5 C5 | Eb5 - - - C5 - - - | F5 - - F5 Ab5 - G5 F5 | D5 - - - B4 - - - |
        C5 - - C5 Eb5 - G5 - | Ab5 - - G5 Eb5 - C5 - | D5 - F5 - Bb5 - Ab5 - | G5 - - - F5 - D5 B4 |""")
    melB = t.parse("""
        C6 - - - Bb5 - Ab5 - | Bb5 - - - F5 - D5 - | Eb5 - G5 - C6 - Eb6 - | D6 - C6 - G5 - Eb5 - |
        F5 - Ab5 - C6 - F6 - | D6 - - - B5 - G5 - | C6 - - - G5 - Eb5 - | B4 - D5 - F5 - G5 - |""")
    cm = scale("C", minor=True, harmonic=True)
    t.play(melA, 0, duty=0.5, vib=0.004)
    t.play(melB, 8, duty=0.25, vib=0.004)
    t.play(melA, 16, duty=0.25, vib=0.004)
    t.play(t.harmonize(melA, cm, -2), 16, duty=0.5, level=0.2, ch="harm")
    t.play(melB, 8, semis=-12, duty=0.5, level=0.14, ch="harm")
    t.arps2(chords, octave=4, pattern=(0, 2, 1, 2), sub=4, level=0.07)
    t.bass2(chords, octave=2, rhythm="drive16", level=0.42)
    t.drums2({"k": "x...x...x...x...", "s": "....x.......x...", "h": "..x...x...x...x."},
             fill={"k": "x...x...x.x.x.x.", "s": "....x..xx.xxxxxx", "h": "..x...x........."}, level=0.85)
    return t.render2(echo=(0.75, 0.2, 2), lp=6000, verb=(1.2, 0.16))


def creditos():
    """Créditos: el tema del menú, lento y nostálgico, en Fa mayor (reprise), con intro de colchón."""
    menu_chords = ["C", "Am", "F", "G", "C", "Am", "F", "G", "F", "G", "Em", "Am", "F", "G", "C", "C"]
    up = {"C": "F", "Am": "Dm", "F": "Bb", "G": "C", "Em": "Am"}
    chords = ["F", "Bb", "F", "C"] + [up[c] for c in menu_chords]
    t = Track2(84, len(chords))
    mel = t.parse("""
        E5 - G5 - C6 - B5 C6 | A5 - - - E5 - G5 - | F5 - A5 - C6 - A5 - | G5 - - - - - . . |
        E5 - G5 - C6 - D6 E6 | D6 - C6 - A5 - C6 - | C6 - A5 - F5 - G5 - | G5 - - - D5 - - - |
        A5 - - G5 F5 - E5 F5 | G5 - - - D5 - - - | G5 - - F5 E5 - D5 E5 | C5 - - - . . A4 B4 |
        C5 - F5 - A5 - C6 - | B5 - - A5 G5 - D6 - | C6 - - - G5 - E5 - | C5 - - - . . . . |""")
    t.play(mel, 4, inst="soft", semis=-7, level=0.34, legato=1.0)
    t.play(t.harmonize(mel, scale("C"), -2), 4, inst="soft", semis=-7, level=0.2, ch="harm")
    t.play([(0, 4, midi("F5")), (8, 4, midi("D5")), (16, 4, midi("A4")), (24, 6, midi("C5"))], 0, inst="bell", level=0.25)
    t.arps2(chords, octave=4, pattern=(0, 1, 2, 3, 2, 1), sub=4, level=0.06)
    t.bass2(chords, octave=2, rhythm="walk", level=0.36)
    t.pad(chords, octave=3, level=0.05)
    t.drums2({"k": "x.........x.....", "z": "....o.......o..."}, level=0.6)
    return t.render2(echo=(0.75, 0.3, 3), lp=4500, verb=(2.4, 0.3))


def menu_b():
    """Menú (versión B): chill lofi con swing y acordes de séptima, crujido de vinil suave. 84 bpm."""
    half = ["Fmaj7", "Em7", "Dm7", "Cmaj7", "Fmaj7", "Em7", "Dm7", "G"]
    chords = half + half
    t = Track2(84, len(chords), swing=0.33)
    mel = t.parse("""
        A5 - - G5 E5 - - - | G5 - - E5 D5 - - - | F5 - E5 D5 C5 - - - | E5 - - - - - . . |
        A5 - - G5 E5 - C6 - | B5 - - G5 E5 - - - | F5 - A5 - D6 - C6 - | B5 - - - - - . . |
        C6 - - B5 A5 - - - | G5 - - B5 E5 - - - | F5 - - A5 C6 - D6 - | E6 - - - C6 - - - |
        A5 - C6 - B5 - A5 - | G5 - - E5 - - D5 - | D5 - F5 - A5 - C6 - | B5 - - - D6 - - - |""")
    t.play(mel, 0, inst="soft", level=0.33)
    t.arps2(chords, octave=4, pattern=(0, 1, 2, 3), sub=2, level=0.1, duty=0.25)
    t.bass2(chords, octave=2, rhythm="walk", level=0.38)
    t.pad(chords, octave=3, level=0.04)
    t.drums2({"k": "x.........x.....", "s": "....o.......o...", "z": "..o...o...o...o."}, level=0.7)
    return t.render2(echo=(0.75, 0.22, 2), lp=3200, verb=(1.6, 0.22), crackle=0.05)


def mapa_b():
    """Mapa (versión B): vals de viaje en Re mayor, 3/4, 132 bpm. A · B · A con armonía."""
    A = ["D", "A", "Bm", "G", "D", "A", "G", "A"]
    B = ["Bm", "G", "D", "A", "G", "A", "D", "D"]
    chords = A + B + A
    t = Track2(132, len(chords), beats_per_bar=3)
    melA = t.parse("""
        F#5 - A5 - D6 - | E5 - - - C#5 - | D5 - F#5 - B5 - | G5 - - - B4 - |
        A4 - D5 - F#5 - | E5 - A5 - C#6 - | B5 - A5 - G5 - | A5 - - - - - |""")
    melB = t.parse("""
        B5 - - - A5 - | G5 - B5 - D6 - | A5 - - - F#5 - | E5 - - - A5 - |
        B5 - - - G5 - | A5 - C#6 - E6 - | D6 - - - - - | D6 - - - . . |""")
    dm = scale("D")
    t.play(melA, 0, duty=0.5)
    t.play(melB, 8, duty=0.25)
    t.play(melA, 16, duty=0.25)
    t.play(t.harmonize(melA, dm, -2), 16, duty=0.5, level=0.2, ch="harm")
    t.arps2(chords, octave=4, pattern=(0, 1, 2, 1, 2, 1), sub=2, level=0.08)
    t.bass2(chords, octave=2, rhythm="waltz", level=0.42)
    t.drums2({"k": "x...........", "z": "....o...o...", "h": "..o...o...o."},
             fill={"k": "x...........", "s": "....x...x.xx", "h": "..o........."}, level=0.7)
    return t.render2(echo=(0.5, 0.25, 2), lp=6000, verb=(1.3, 0.18))


def nivel1_b():
    """Grutas (versión B): ambiente cristalino con campanas, 80 bpm, La menor. Gotas en vez de batería."""
    chords = ["Am", "F", "C", "G", "Am", "F", "Dm", "E", "F", "G", "Am", "Am", "Dm", "E", "Am", "E"]
    t = Track2(80, len(chords))
    mel = t.parse("""
        E5 - - - - - - - | C5 - - - - - A4 - | G5 - - - E5 - - - | D5 - - - - - - - |
        E5 - - - A5 - - - | C6 - - - A5 - - - | F5 - - - A5 - D6 - | B5 - - - G#5 - - - |
        A5 - - - C6 - - - | B5 - - - D6 - - - | E6 - - - C6 - A5 - | E5 - - - - - - - |
        F5 - - - A5 - D6 - | E6 - - - B5 - G#5 - | A5 - - - - - - - | . . . . . . . . |""")
    t.play(mel, 0, inst="bell", level=0.32)
    t.arps2(chords, octave=4, pattern=(0, 2, 1, 3, 2, 1), sub=2, level=0.09, duty=0.5)
    for b, sym in enumerate(chords):  # bajo largo
        root = gm.chord_hz(sym, 2)[0]
        n = int(SR * t.bar * 0.98)
        t.put("bass", tri(root, n / SR, adsr(n, 0.05, 0.5, 0.7, 0.4)) * 0.45, b * t.bar)
    t.pad(chords, octave=3, level=0.07)
    # gotas: "plip" agudos al azar, en el compás
    for b in range(t.bars):
        for s in rng.choice(16, size=2, replace=False):
            f = rng.uniform(1300, 2200)
            d = 0.05
            tt = np.arange(int(SR * d)) / SR
            drop = np.sin(2 * np.pi * np.cumsum(f * (1 + tt / d)) / SR) * np.exp(-tt * 60) * 0.12
            t.put("drums", drop, b * t.bar + s * t.beat / 4)
    return t.render2(echo=(0.75, 0.4, 4), lp=5000, verb=(3.0, 0.38))


if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "."
    os.makedirs(out, exist_ok=True)
    for name, fn in (("nivel2", nivel2), ("nivel3", nivel3), ("creditos", creditos),
                     ("menu_b", menu_b), ("mapa_b", mapa_b), ("nivel1_b", nivel1_b)):
        st = fn()
        write(os.path.join(out, name + ".wav"), st)
        print(f"ok {name}: {len(st) / SR:.1f} s", flush=True)
