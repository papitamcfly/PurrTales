# -*- coding: utf-8 -*-
"""Superficie de la marea de ácido (AcidTide.cs) en función del tiempo de sala. Compartido por peligros.py (colisión)
y por las soluciones (salas.py), que ESPERAN a que la marea esté baja antes de cada tramo comprometido."""
import objetos


def params(o, H):
    d = {}
    d["low"] = H - o["low"]
    d["high"] = H - o["high"]
    d["floor"] = H - (o.get("floor") or H)
    d["chase"] = o.get("mode") == "chase"
    d["idle"] = o.get("idle") or 3.0
    d["warn"] = o.get("warn") or 1.0
    d["rise"] = o.get("rise") or 0.6
    d["hold"] = o.get("hold") or 2.0
    d["fall"] = o.get("fall") or 2.5
    d["offset"] = o.get("offset") or 0.0
    d["speed"] = o.get("speed") or 0.5
    d["delay"] = o.get("delay") or 0.5
    return d


def surface(p, t):
    """Altura (mundo, y hacia arriba) de la superficie en el instante t."""
    low, high = p["low"], p["high"]
    if p["chase"]:
        tt = t - p["delay"] - p["warn"]
        if tt <= 0:
            return low
        return min(high, low + p["speed"] * tt)
    cyc = p["idle"] + p["warn"] + p["rise"] + p["hold"] + p["fall"]
    u = (t + p["offset"]) % cyc
    if u < p["idle"] + p["warn"]:
        return low
    u -= p["idle"] + p["warn"]
    if u < p["rise"]:
        k = u / p["rise"]
        return low + (high - low) * (1 - (1 - k) ** 2)
    u -= p["rise"]
    if u < p["hold"]:
        return high
    u -= p["hold"]
    f = min(1.0, u / p["fall"])
    return high + (low - high) * (f * f * (3 - 2 * f))


def geiser_activo(o, t, margen=0.25):
    """True si el géiser o (dict de objetos.py) está avisando/erupcionando en t (con un margen de seguridad en s)."""
    idle, warn, hold = o.get("idle") or 2.0, o.get("warn") or 0.5, o.get("hold") or 1.1
    cyc = idle + warn + hold
    u = (t + (o.get("offset") or 0.0)) % cyc
    return u >= idle + warn - margen or u < 0.15


def geiseres_libres(rid, pasos, margen=0.25):
    """Devuelve libre(t0): ningún géiser indicado está activo cuando el jugador pasa por él. pasos = [(indice_de_géiser, segundos_tras_t0)]."""
    gs = [o for o in objetos.OBJETOS.get(rid, []) if o["type"] == "Geyser"]

    def libre(t0):
        return all(not geiser_activo(gs[i], t0 + dt, margen) for i, dt in pasos)
    return libre


def esperar(s, rid, dur, y_max=None, idx=0, H=None, paso=0.04, libre=None):
    """Generador TAS: espera quieto hasta que la superficie se mantenga <= y_max (mundo) durante los próximos `dur` s.
    Por defecto y_max = nivel bajo (reposo). Úsalo antes de un tramo comprometido sobre ácido."""
    H = H or s.room.h
    tides = [o for o in objetos.OBJETOS.get(rid, []) if o["type"] == "AcidTide"]
    p = params(tides[idx], H) if tides else None
    lim = (p["low"] + 0.02 if y_max is None else y_max) if p else None
    n = int(dur / paso) + 1
    guard = 0
    while True:
        ok = p is None or all(surface(p, s.t + k * paso) <= lim for k in range(n + 1))
        if ok and libre is not None:
            ok = libre(s.t)
        if ok:
            return
        s.inp.mx = 0
        s.inp.my = 0
        guard += 1
        if guard > 1500:
            raise RuntimeError("esperar_marea: nunca hay ventana libre de %.1f s" % dur)
        yield
