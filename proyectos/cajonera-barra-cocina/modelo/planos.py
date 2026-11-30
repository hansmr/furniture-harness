"""Planos técnicos A3 (ISO 128, primer diedro) leídos del modelo FreeCAD.

Uso (Windows):
  "C:\\Program Files\\FreeCAD 1.1\\bin\\freecadcmd.exe" planos.py
Lee cajonera-barra-cocina.FCStd y escribe en ../salidas/:
  planos.pdf            hoja 1: conjunto (frontal, planta, lateral izquierda, isométrica) con cotas generales;
                        hojas 2..n: piezas (o grupos de piezas iguales) con cotas de corte, perforaciones y canteado
  planos-<n>.png        las mismas hojas en PNG
  planos-perforaciones.csv   todas las perforaciones (pieza, tipo, coordenadas locales) para revisión

Todas las cotas salen de las cajas envolventes de los sólidos del modelo. Las perforaciones se deducen de los
contactos entre tableros del modelo con las reglas de diseno.md §9 (aprobadas por el usuario el 2026-11-29):
  - canto contra cara: tornillo pasante por el tablero de cara, sobre el eje del tablero que recibe; uno a 50 mm
    de cada extremo de la unión e intermedios a no más de 200 mm;
  - cara contra cara: misma regla (frentes: 4 tornillos a 50 mm de las esquinas de la delantera).
Canteado (diseno.md §9): cantos vistos.

Se dibuja con matplotlib a escala real sobre la hoja (TechDraw necesita la interfaz gráfica para exportar PDF).
"""
import builtins
import csv
import math
import os
import re
import textwrap

builtins._SOLO_IMPORTAR = True
import explotado as EX  # noqa: E402  (mismo documento abierto, funciones de dibujo isométrico)

import FreeCAD as App  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402
from matplotlib.patches import Circle, Rectangle  # noqa: E402

S, SAL, ID, HOY, REV, PROYECTO = EX.S, EX.SAL, EX.ID, EX.HOY, EX.REV, EX.PROYECTO
V = App.Vector
EPS = 0.01
MATERIAL = "MDP-RH-OLMO-15"

# ------------------------------------------------------------------ geometría básica
def caja(l):
    b = S[l].Shape.BoundBox
    return (b.XMin, b.YMin, b.ZMin), (b.XMax, b.YMax, b.ZMax)


def dims(l):
    lo, hi = caja(l)
    return [hi[i] - lo[i] for i in range(3)]


def eje_esp(l):
    d = dims(l)
    return d.index(min(d))


TABLEROS = sorted(l for l, o in S.items() if getattr(o, "Categoria", "") == "pieza")


def f(v):
    """Número con coma decimal y sin ceros sobrantes."""
    v = round(v, 1)
    return (f"{v:g}").replace(".", ",")


def reparto(lo, hi):
    """Regla diseno §9: uno a 50 de cada extremo, intermedios a no más de 200."""
    L = hi - lo
    if L <= 100:
        return [(lo + hi) / 2]
    n = max(2, math.ceil((L - 100) / 200) + 1)
    paso = (L - 100) / (n - 1)
    return [lo + 50 + i * paso for i in range(n)]


# ------------------------------------------------------------------ perforaciones (deducidas del modelo)
TOR7, TOR6 = "TOR-AGL-7x158", "TOR-AGL-6x1"
PERF = {l: [] for l in TABLEROS}       # pieza -> [(tipo, punto 3D, nota)]
HUELLAS = {l: [] for l in TABLEROS}    # pieza -> [(lo, hi) 3D de la corredera apoyada]
AVISOS = []


def contacto(a, b):
    la, ha = caja(a); lb, hb = caja(b)
    for k in range(3):
        if abs(ha[k] - lb[k]) < EPS or abs(hb[k] - la[k]) < EPS:
            ov = []
            for i in range(3):
                if i == k:
                    continue
                lo, hi = max(la[i], lb[i]), min(ha[i], hb[i])
                if hi - lo < 0.5:
                    break
                ov.append((i, lo, hi))
            else:
                plano = ha[k] if abs(ha[k] - lb[k]) < EPS else la[k]
                return k, plano, ov
    return None


def punto(k, plano, coords):
    p = [0, 0, 0]
    p[k] = plano
    for i, v in coords.items():
        p[i] = v
    return V(*p)


# Huellas de correderas primero: se usan para que los tornillos de los tacos no caigan bajo un riel.
def _huellas():
    for l, o in S.items():
        if l.startswith("COR-"):
            bc = o.Shape.BoundBox
            for t in TABLEROS:
                lo, hi = caja(t)
                if t[:3] in ("LAT", "DIV", "CAJ") and (abs(bc.XMin - hi[0]) < EPS or abs(bc.XMax - lo[0]) < EPS) \
                        and bc.YMax > lo[1] and bc.YMin < hi[1] and bc.ZMax > lo[2] and bc.ZMin < hi[2]:
                    cara = "+X" if abs(bc.XMin - hi[0]) < EPS else "-X"
                    # se recorta a la pieza (el riel modelado arranca 2 mm por delante del costado: PROPUESTA)
                    HUELLAS[t].append(((max(bc.XMin, lo[0]), max(bc.YMin, lo[1]), max(bc.ZMin, lo[2])),
                                       (min(bc.XMax, hi[0]), min(bc.YMax, hi[1]), min(bc.ZMax, hi[2])), cara))


_huellas()
PAR_TACO = {"TAC-01": "TAC-04", "TAC-02": "TAC-05", "TAC-03": "TAC-06"}
PAR_TACO.update({v: k for k, v in list(PAR_TACO.items())})
# Patrones de tornillos del separador (usuario 2026-11-29, revisión de planos A1): 3 patrones desfasados >= 25 mm
# que se alternan, porque cada tornillo cruza casi 3 capas. Coordenadas locales (h desde Y mín., v desde Z mín.).
PATRON_SEP = {"A": [(35, 60), (115, 60), (35, 140), (115, 140)],
              "B": [(75, 80), (75, 120), (20, 100), (130, 100)],
              "C": [(35, 20), (115, 20), (35, 180), (115, 180)]}
CAPA_SEP = {"SEP-02": "A", "SEP-03": "B", "SEP-04": "C", "SEP-05": "A", "LAT-04": "B"}
_VISTOS = set()


def agregar(host, tipo, p3, nota, cara):
    clave = (host, tipo, round(p3.x, 1), round(p3.y, 1), round(p3.z, 1))
    if clave in _VISTOS:
        return
    _VISTOS.add(clave)
    PERF[host].append((tipo, p3, nota, cara))


def cara_entrada(host, k, plano):
    """El tornillo entra por la cara opuesta a la pieza que recibe."""
    eje = "XYZ"[k]
    return ("-" if abs(plano - caja(host)[1][k]) < EPS else "+") + eje


def fuera_de_rieles(lat, z):
    """Sube un tornillo de taco que caiga en la franja de una corredera del costado (con 10 mm de margen)."""
    for lo, hi, _ in HUELLAS.get(lat, []):
        if lo[2] - 10 <= z <= hi[2] + 10:
            return hi[2] + 15
    return z


def anfitrion_cara_cara(a, b):
    """Tablero por el que pasa el tornillo en una unión cara contra cara (diseno §9 y notas del modelo)."""
    pa, pb = a[:3], b[:3]
    if pa == "FRE" and b.endswith("-DE"):
        return b, TOR6, "frente FRE desde dentro del cajón"
    if pb == "FRE" and a.endswith("-DE"):
        return a, TOR6, "frente FRE desde dentro del cajón"
    if {pa, pb} == {"TAC", "LAT"}:
        # desde el taco hacia el costado, antes de meter el módulo: así no queda bajo las correderas
        return (a if pa == "TAC" else b), TOR6, "taco al costado, desde la cara del taco, antes de instalar"
    if pa == pb == "TAC":
        return max(a, b), TOR6, "segunda capa del taco a la primera (además pegada)"
    if pa == pb == "SEP":
        alto = max(a, b)
        return alto, (TOR6 if alto == "SEP-02" else TOR7), "capa de SEP a la anterior (además pegada)"
    return None, None, None


for i, a in enumerate(TABLEROS):
    for b in TABLEROS[i + 1:]:
        c = contacto(a, b)
        if not c:
            continue
        k, plano, ov = c
        ta, tb = eje_esp(a), eje_esp(b)
        if k == ta and k == tb:                                  # cara contra cara
            host, tipo, nota = anfitrion_cara_cara(a, b)
            if host is None:
                AVISOS.append(f"contacto cara contra cara sin regla: {a} / {b}")
                continue
            (i1, lo1, hi1), (i2, lo2, hi2) = ov
            if host.endswith("-DE"):                             # 4 a 50 de las esquinas de la delantera
                pts = [{i1: x, i2: z} for x in (lo1 + 50, hi1 - 50) for z in (lo2 + 50, hi2 - 50)]
            elif host[:3] == "SEP":                              # patrón alterno por capa
                lo, _ = caja(host)
                pts = [{1: lo[1] + h, 2: lo[2] + v} for h, v in PATRON_SEP[CAPA_SEP[host]]]
            else:                                                # tira larga (tacos): una fila sobre su eje
                (il, lol, hil), (ic, loc, hic) = sorted(ov, key=lambda t: -(t[2] - t[1]))
                vs = reparto(lol, hil)
                if {a[:3], b[:3]} == {"TAC"}:                     # entre las del taco al costado
                    vs = [(u + w) / 2 for u, w in zip(vs, vs[1:])]
                elif "LAT" in (a[:3], b[:3]):
                    lat = a if a[:3] == "LAT" else b
                    vs = [fuera_de_rieles(lat, v) if il == 2 else v for v in vs]
                pts = [{il: v, ic: (loc + hic) / 2} for v in vs]
            for p in pts:
                agregar(host, tipo, punto(k, plano, p), nota, cara_entrada(host, k, plano))
        elif k == ta or k == tb:                                 # canto contra cara
            cara, canto = (a, b) if k == ta else (b, a)
            if cara[:3] == "FRE":
                continue                                         # los frentes no se perforan pasante
            tc = eje_esp(canto)
            linea = [t for t in ov if t[0] != tc][0]
            if canto in PAR_TACO:                                # taco doble: eje de las dos capas juntas
                l1, h1 = caja(canto); l2, h2 = caja(PAR_TACO[canto])
                centro = (min(l1[tc], l2[tc]) + max(h1[tc], h2[tc])) / 2
                receptor = f"{min(canto, PAR_TACO[canto])}+{max(canto, PAR_TACO[canto])}"
            else:
                centro = (caja(canto)[0][tc] + caja(canto)[1][tc]) / 2
                receptor = canto
            lo_c, hi_c = caja(cara)
            if not (lo_c[tc] - EPS <= centro <= hi_c[tc] + EPS):
                AVISOS.append(f"eje de {canto} fuera de {cara}")
                continue
            for v in reparto(linea[1], linea[2]):
                agregar(cara, TOR7, punto(k, plano, {linea[0]: v, tc: centro}), f"pasante hacia el canto de {receptor}",
                        cara_entrada(cara, k, plano))

# LAT-04 -> SEP-05 (con calza; no hay contacto en el modelo): patrón B, desde dentro del cajón MD-B
lo5, hi5 = caja("SEP-05")
x_lat4 = caja("LAT-04")[0][0]
for h, v in PATRON_SEP[CAPA_SEP["LAT-04"]]:
    agregar("LAT-04", TOR7, V(x_lat4, lo5[1] + h, lo5[2] + v), "hacia SEP-05, con calza (desde dentro del cajón MD-B)",
            "+X")
# SEP-01: 2 anclajes al muro, uno sobre otro (PROPUESTA del modelo: ~130 entre ejes, centrados)
lo1, hi1 = caja("SEP-01")
yc, zc = (lo1[1] + hi1[1]) / 2, (lo1[2] + hi1[2]) / 2
for z in (zc - 65, zc + 65):
    agregar("SEP-01", "ANCLAJE", V(lo1[0], yc, z), "CHZ-COL-516x2 + TOR-MAD-12x312 (hueco) o CHZ-14x278 (concreto)",
            "+X")
# Manijas: 2 tornillos por manija, en los ejes de los postes de MAN-192 (cc 192); atraviesan delantera y frente
for n in range(1, 10):
    m = S[f"MAN-{n:02d}"].Shape.BoundBox
    for pz in (f"FRE-{n:02d}", f"CAJ-{n:02d}-DE"):
        for dx in (-96, 96):
            agregar(pz, "MAN-192", V(m.Center.x + dx, caja(pz)[0][1], m.Center.z),
                    "manija, cc 192: el tornillo cruza delantera + frente (30 mm)", "+Y")
# Tuercas TUE-516 en los pisos, en el eje de cada nivelador
for k in range(1, 11):
    nb = S[f"NIV-{k:02d}"].Shape.BoundBox
    for pis in ("PIS-01", "PIS-02"):
        lo, hi = caja(pis)
        if lo[0] < nb.Center.x < hi[0] and lo[1] < nb.Center.y < hi[1]:
            agregar(pis, "TUE-516", V(nb.Center.x, nb.Center.y, lo[2]), f"tuerca para NIV-{k:02d}", "-Z")

# ------------------------------------------------------------------ vista de cada pieza
VISTA = {0: (1, 2, "vista desde +X; cotas desde el canto delantero y el inferior"),
         1: (0, 2, "vista desde la cocina; cotas desde el canto izquierdo y el inferior"),
         2: (0, 1, "vista desde arriba (cocina abajo); cotas desde el canto izquierdo y el delantero")}


def canteado(l):
    """Cantos con CAN-OLMO-22 (diseno §9) como lista de ('h'|'v', 'min'|'max')."""
    p = l[:3]
    t = eje_esp(l)
    ih, iv, _ = VISTA[t]
    todos = [("h", "min"), ("h", "max"), ("v", "min"), ("v", "max")]
    if p in ("FRE", "REL", "FON"):
        return todos
    if p in ("LAT", "TEC", "PIS", "DIV"):                         # canto delantero (Y mínima)
        return [("h", "min")] if ih == 1 else [("v", "min")]
    if p == "CAJ" and l[-2:] in ("CI", "CD", "DE", "TR"):          # canto superior (Z máxima)
        return [("v", "max")]
    if l in ("TAC-01", "TAC-02", "TAC-03"):                        # canto delantero: se ve por la junta (revisión B6)
        return [("h", "min")]
    return []


def local(l, p3):
    ih, iv, _ = VISTA[eje_esp(l)]
    lo, _ = caja(l)
    return (round(p3[ih] - lo[ih], 1), round(p3[iv] - lo[iv], 1))


def ficha(l):
    t = eje_esp(l)
    ih, iv, txt = VISTA[t]
    d = dims(l)
    cara_vista = {0: "+X", 1: "-Y", 2: "+Z"}[t]
    perf = sorted({(tp, local(l, p), nota, "vista" if cara == cara_vista else "oculta")
                   for tp, p, nota, cara in PERF[l]})
    hu = sorted({(local(l, lo), local(l, hi), "vista" if cara == cara_vista else "oculta")
                 for lo, hi, cara in HUELLAS[l]})
    hu = [((min(a[0], b[0]), min(a[1], b[1])), (max(a[0], b[0]), max(a[1], b[1])), c) for a, b, c in hu]
    return dict(H=round(d[ih], 1), Vv=round(d[iv], 1), E=round(d[t], 1), vista=txt, perf=perf,
                huellas=hu, canto=canteado(l))


def firma(fi):
    return (fi["H"], fi["Vv"], fi["E"], tuple((a, b, c) for a, b, _, c in fi["perf"]), tuple(fi["huellas"]),
            tuple(fi["canto"]))


def comprimir(codigos):
    """['CAJ-01-CI', 'CAJ-02-CI'] -> 'CAJ-01-CI, CAJ-02-CI' (lista corta) o rango."""
    return ", ".join(codigos)


ORDEN = ["LAT", "TEC", "PIS", "DIV", "FON", "REL", "TAC", "SEP", "FRE", "CAJ"]
grupos = {}
for l in TABLEROS:
    fi = ficha(l)
    grupos.setdefault((l[:3] if l[:3] != "CAJ" else "CAJ-" + l[-2:], firma(fi)), (fi, []))[1].append(l)
GRUPOS = sorted(grupos.values(), key=lambda g: (ORDEN.index(g[1][0][:3]), g[1][0][-2:] if g[1][0][:3] == "CAJ" else "",
                                                 g[1][0]))

# ------------------------------------------------------------------ hoja, cajetín, cotas
A3 = (420, 297)
TIPOS = {TOR7: ("#c62828", "o", "TOR-AGL-7x158, pasante; broca piloto PENDIENTE"),
         TOR6: ("#1565c0", "o", "TOR-AGL-6x1, pasante; broca piloto PENDIENTE"),
         "MAN-192": ("#2e7d32", "s", "tornillo de manija MAN-192; broca PENDIENTE (ficha no la publica)"),
         "TUE-516": ("#6a1b9a", "D", "tuerca TUE-516 para nivelador; broca PENDIENTE (catálogo)"),
         "ANCLAJE": ("#ef6c00", "D", "anclaje a muro; broca del chazo PENDIENTE (empaque)")}


def nueva_hoja(n, total, titulo, escala):
    fig = plt.figure(figsize=(A3[0] / 25.4, A3[1] / 25.4))
    ax = fig.add_axes([0, 0, 1, 1]); ax.axis("off"); ax.set_xlim(0, A3[0]); ax.set_ylim(0, A3[1])
    ax.add_patch(Rectangle((10, 10), 400, 277, fill=False, lw=1.0))
    x0 = 250
    ax.add_patch(Rectangle((x0, 10), 160, 30, fill=False, lw=0.8))
    for y in (17.5, 25, 32.5):
        ax.plot([x0, 410], [y, y], lw=0.5, color="k")
    ax.plot([350, 350], [10, 40], lw=0.5, color="k")
    ax.text(x0 + 2, 36.2, f"{PROYECTO} ({ID})", fontsize=7.5, va="center", fontweight="bold")
    ax.text(x0 + 2, 28.7, titulo, fontsize=7.2, va="center")
    ax.text(x0 + 2, 21.2, f"Material: {MATERIAL} (salvo indicación) · medidas en mm", fontsize=6.3, va="center")
    ax.text(x0 + 2, 13.7, "ISO 128 · primer diedro (ISO 5456-2)", fontsize=6.3, va="center")
    ax.text(352, 36.2, f"Hoja {n} de {total}", fontsize=7.2, va="center")
    ax.text(352, 28.7, f"Escala: {escala}", fontsize=7.2, va="center")
    ax.text(352, 21.2, f"Rev. {REV} · {HOY}", fontsize=7.2, va="center")
    ax.text(352, 13.7, f"Tol. general ±1 · Plano CBC-{n:02d}", fontsize=6.0, va="center")
    ax.add_patch(Rectangle((x0, 40), 160, 7.5, fill=False, lw=0.8))
    ax.text(x0 + 2, 43.7, "Dibujó: Claude (harness, desde el modelo FCStd) · Aprobó: PENDIENTE (usuario)", fontsize=6.0,
            va="center")
    # símbolo de primer diedro (ISO 5456-2): tronco de cono con extremo angosto = círculo interior
    sx, sy = 393, 21
    ax.add_patch(plt.Polygon([(sx - 10, sy - 4), (sx - 3, sy - 2), (sx - 3, sy + 2), (sx - 10, sy + 4)],
                             fill=False, lw=0.5))
    ax.add_patch(Circle((sx + 5, sy), 4, fill=False, lw=0.5)); ax.add_patch(Circle((sx + 5, sy), 2, fill=False, lw=0.5))
    return fig, ax


class Vista:
    """Transforma coordenadas del modelo (h, v en mm) a la hoja (mm) a una escala dada."""
    def __init__(self, ax, ox, oy, esc, h0=0.0, v0=0.0, signo_h=1):
        self.ax, self.ox, self.oy, self.esc, self.h0, self.v0, self.sh = ax, ox, oy, esc, h0, v0, signo_h

    def p(self, h, v):
        return self.ox + self.sh * (h - self.h0) * self.esc, self.oy + (v - self.v0) * self.esc

    def rect(self, h1, v1, h2, v2, **kw):
        (a, b), (c, d) = self.p(h1, v1), self.p(h2, v2)
        self.ax.add_patch(Rectangle((min(a, c), min(b, d)), abs(c - a), abs(d - b), **kw))


def cota(ax, p1, p2, desp, texto, fs=7.0, ext=True):
    """Cota lineal (hoja en mm). desp: desplazamiento perpendicular de la línea de cota."""
    (x1, y1), (x2, y2) = p1, p2
    horiz = abs(y2 - y1) < abs(x2 - x1)
    if horiz:
        y = y1 + desp
        if ext:
            ax.plot([x1, x1], [y1, y + math.copysign(1.2, desp)], lw=0.3, color="k")
            ax.plot([x2, x2], [y2, y + math.copysign(1.2, desp)], lw=0.3, color="k")
        ax.annotate("", (x1, y), (x2, y), arrowprops=dict(arrowstyle="<|-|>", lw=0.4, mutation_scale=4.5,
                                                           shrinkA=0, shrinkB=0))
        ax.text((x1 + x2) / 2, y + (0.6 if desp >= 0 else -0.6), texto, fontsize=fs, ha="center",
                va="bottom" if desp >= 0 else "top")
    else:
        x = x1 + desp
        if ext:
            ax.plot([x1, x + math.copysign(1.2, desp)], [y1, y1], lw=0.3, color="k")
            ax.plot([x2, x + math.copysign(1.2, desp)], [y2, y2], lw=0.3, color="k")
        ax.annotate("", (x, y1), (x, y2), arrowprops=dict(arrowstyle="<|-|>", lw=0.4, mutation_scale=4.5,
                                                           shrinkA=0, shrinkB=0))
        ax.text(x + (0.6 if desp >= 0 else -0.6), (y1 + y2) / 2, texto, fontsize=fs, rotation=90,
                ha="left" if desp >= 0 else "right", va="center")


def notas_hoja(ax, lineas, x=14, y=40, ancho=150):
    out = []
    for t in lineas:
        out += textwrap.wrap(t, ancho) or [""]
    ax.text(x, y, "\n".join(out), fontsize=6.4, va="top", linespacing=1.3)


SUP = ("SUPUESTOS Y PENDIENTES: brocas piloto de TOR-AGL, broca de TUE-516, de los tornillos de MAN-192 y de los chazos "
       "sin publicar (empaque/ficha). Largo del tornillo de MAN-192: debe cruzar delantera + frente (30 mm) más la rosca; "
       "verificar el incluido. Correderas: perforar según la plantilla del fabricante; la huella dibujada es PROPUESTA "
       "(riel a ras de la base del cajón; retranquearlo del canto según la plantilla). Rosca de NIV-516: puede asomar "
       "~7–10 mm sobre el piso bajo los cajones de la fila 3 (holgura 10): verificar con la pieza y cortarla si hace falta. "
       "Rango de NIV-516 estimado (15–38). Valores PROPUESTA del modelo: nivelador a 40 del canto delantero/trasero, "
       "taco de 50, eje de manija a 40 del borde, REL-03 a 3 del muro, holgura de cajón 10, anclajes a ~130 entre ejes. "
       "Tolerancia ±1 por confirmar con el proveedor. Calza LAT-04 → SEP: tiras de MDF 15 cortadas en obra.")

# ------------------------------------------------------------------ hoja 1: conjunto
def ortho(vista, eje_h, eje_v, eje_prof, cerca_menor, excluir=(), signo_h=1):
    """Pinta los sólidos como rectángulos (cajas envolventes) del más lejano al más cercano."""
    objs = [l for l, o in S.items() if l not in excluir and getattr(o, "Categoria", "") in ("pieza", "herraje", "referencia")
            and l not in ("GRANITO-REF", "OLLA-REF")]
    def prof(l):
        lo, hi = caja(l)
        return lo[eje_prof] if cerca_menor else -hi[eje_prof]
    for l in sorted(objs, key=prof, reverse=True):
        lo, hi = caja(l)
        es_cil = l.startswith(("NIV", "PATA")) and eje_prof == 2
        col = {"herraje": "#eeeeee", "referencia": "#e3eaee"}.get(S[l].Categoria, "white")
        if es_cil:
            (cx, cy) = vista.p((lo[eje_h] + hi[eje_h]) / 2, (lo[eje_v] + hi[eje_v]) / 2)
            vista.ax.add_patch(Circle((cx, cy), (hi[eje_h] - lo[eje_h]) / 2 * vista.esc, fc=col, ec="k", lw=0.35))
        else:
            vista.rect(lo[eje_h], lo[eje_v], hi[eje_h], hi[eje_v], fc=col, ec="k", lw=0.35)


def hoja_conjunto(pdf, total):
    esc = 1 / 10
    fig, ax = nueva_hoja(1, total, "Plano de conjunto", "1:10 (isométrica sin escala)")
    ax.text(14, 281, "Hoja 1: plano de conjunto", fontsize=11, fontweight="bold", va="top")
    g_lo, g_hi = caja("GRANITO-REF")
    # --- alzado frontal (desde la cocina): h = X, v = Z
    fr = Vista(ax, 40, 160, esc)
    ortho(fr, 0, 2, 1, True)
    fr.rect(g_lo[0], g_lo[2], g_hi[0], g_lo[2] + 30, fill=False, ec="#607d8b", lw=0.5, ls="--")
    ax.plot(*zip(fr.p(0, -20), fr.p(0, 900)), color="k", lw=1.0)
    for z in range(-20, 900, 40):
        ax.plot(*zip(fr.p(0, z), fr.p(-25, z - 25)), color="k", lw=0.3)
    ax.plot(*zip(fr.p(-60, 0), fr.p(1600, 0)), color="k", lw=0.6)
    ax.text(*fr.p(-40, 450), "pared", rotation=90, fontsize=6, ha="center", va="center")
    ax.text(*fr.p(800, -45), "ALZADO FRONTAL (desde la cocina)", fontsize=6.8, ha="center", fontweight="bold", va="top")
    # cotas horizontales (arriba)
    md0, md1 = caja("LAT-04")[0][0], caja("LAT-03")[1][0]
    mi0, mi1 = caja("LAT-02")[0][0], caja("LAT-01")[1][0]
    pa_lo, pa_hi = caja("PATA-REF")
    f1 = caja("FRE-01")[0][0]
    ztop = g_hi[2] + 30
    cota(ax, fr.p(0, ztop), fr.p(md0, ztop), 4, f(md0))
    cota(ax, fr.p(md0, ztop), fr.p(md1, ztop), 4, f"{f(md1 - md0)} (módulo MD)")
    cota(ax, fr.p(pa_lo[0], ztop), fr.p(pa_hi[0], ztop), 4, f"Ø{f(pa_hi[0] - pa_lo[0])} pata")
    cota(ax, fr.p(mi0, ztop), fr.p(mi1, ztop), 4, f"{f(mi1 - mi0)} (MI)")
    cota(ax, fr.p(0, ztop), fr.p(f1, ztop), 9, f"{f(f1)} pared → FRE-01")
    cota(ax, fr.p(md1, ztop), fr.p(pa_lo[0], ztop), 9, f(pa_lo[0] - md1), fs=5)
    cota(ax, fr.p(pa_hi[0], ztop), fr.p(mi0, ztop), 9, f(mi0 - pa_hi[0]), fs=5)
    cota(ax, fr.p(0, ztop), fr.p(g_hi[0], ztop), 14, f"{f(g_hi[0])} (hueco bajo la barra)")
    # cotas verticales (izquierda)
    z0c, z1c = caja("LAT-04")[0][2], caja("LAT-04")[1][2]
    cota(ax, fr.p(-60, 0), fr.p(-60, z0c), -6, f(z0c), fs=5)
    cota(ax, fr.p(-60, z0c), fr.p(-60, z1c), -6, f"{f(z1c - z0c)} casco")
    cota(ax, fr.p(-60, 0), fr.p(-60, g_lo[2]), -12, f"{f(g_lo[2])} piso → granito")
    # filas de frentes (derecha)
    xr = g_hi[0] + 20
    for n in (1, 2, 3):
        lo, hi = caja(f"FRE-{n:02d}")
        cota(ax, fr.p(xr, lo[2]), fr.p(xr, hi[2]), 3, f(hi[2] - lo[2]), fs=5)
    ax.text(*fr.p(xr + 40, caja("FRE-01")[1][2] + 15), "frentes\n(juntas 3)", fontsize=5, va="bottom")
    # --- planta (debajo, primer diedro): h = X, v = Y (cocina abajo)
    pl = Vista(ax, 40, 62, esc)
    ortho(pl, 0, 1, 2, False, excluir=())
    pl.rect(g_lo[0], g_lo[1], g_hi[0], g_hi[1], fill=False, ec="#607d8b", lw=0.5, ls="--")
    ax.plot(*zip(pl.p(0, -40), pl.p(0, 440)), color="k", lw=1.0)
    for y in range(-40, 440, 40):
        ax.plot(*zip(pl.p(0, y), pl.p(-25, y - 25)), color="k", lw=0.3)
    ax.text(*pl.p(800, -60), "PLANTA (desde arriba, sin granito; cocina abajo)", fontsize=6.8, ha="center",
            fontweight="bold", va="top")
    s_lo, s_hi = caja("SEP-01")[0], caja("SEP-05")[1]
    cota(ax, pl.p(0, g_hi[1]), pl.p(s_hi[0], g_hi[1]), 3, f"{f(s_hi[0])} SEP", fs=5)
    cota(ax, pl.p(s_hi[0], g_hi[1]), pl.p(md0, g_hi[1]), 3, "", fs=5)
    ax.text(*pl.p(md0 + 10, g_hi[1] + 60), f"calza {f(md0 - s_hi[0])}", fontsize=5)
    fy0, fy1 = caja("FRE-01")[0][1], caja("FON-01")[1][1]
    xr = g_hi[0] + 20
    cota(ax, pl.p(xr, 0), pl.p(xr, fy0), 3, f(fy0), fs=5)
    cota(ax, pl.p(xr, fy0), pl.p(xr, fy1), 3, f"{f(fy1 - fy0)} fondo", fs=5)
    cota(ax, pl.p(xr, 0), pl.p(xr, g_hi[1]), 13, f"{f(g_hi[1])} granito", fs=5)
    cota(ax, pl.p(pa_hi[0] + 30, 0), pl.p(pa_hi[0] + 30, pa_lo[1]), 2, f"{f(pa_lo[1])} granito → pata", fs=5.5)
    cota(ax, pl.p(0, -15), pl.p(s_lo[0], -15), 0, "", fs=5, ext=False) if False else None
    ax.text(*pl.p(s_hi[0] + 5, (s_lo[1] + s_hi[1]) / 2), f"SEP Y {f(s_lo[1])}–{f(s_hi[1])}", fontsize=4.8, va="center")
    # --- lateral izquierda (vista desde la pared, a la derecha del alzado, primer diedro): h = -Y, v = Z
    la = Vista(ax, 238, 160, esc, h0=g_hi[1], signo_h=-1)
    ortho(la, 1, 2, 0, True, signo_h=-1)
    la.rect(g_lo[1], g_lo[2], g_hi[1], g_lo[2] + 30, fill=False, ec="#607d8b", lw=0.5, ls="--")
    ax.plot(*zip(la.p(-40, 0), la.p(440, 0)), color="k", lw=0.6)
    ax.text(*la.p(200, -45), "LATERAL IZQUIERDA\n(desde la pared; cocina a la derecha)", fontsize=6.3, ha="center",
            fontweight="bold", va="top")
    cota(ax, la.p(s_hi[1], s_hi[2]), la.p(s_hi[1], s_lo[2]), -4, f"SEP {f(s_hi[2] - s_lo[2])}", fs=4.8)
    cota(ax, la.p(0, s_lo[2]), la.p(0, 0), 4, f"{f(s_lo[2])}", fs=4.8)
    cota(ax, la.p(g_hi[1], g_hi[2] + 30), la.p(0, g_hi[2] + 30), 4, f(g_hi[1]), fs=5)
    # --- isométrica
    axi = fig.add_axes([290 / 420, 165 / 297, 115 / 420, 110 / 297]); axi.set_aspect("equal"); axi.axis("off")
    piezas = [(l, V(0, 0, 0)) for l, o in S.items() if getattr(o, "Categoria", "") in ("pieza", "herraje")
              and not l.startswith(("CAJ", "COR"))] + [("PATA-REF", V(0, 0, 0))]
    x0, x1, y0, y1 = EX.dibujar(axi, piezas)
    axi.set_xlim(x0 - 50, x1 + 50); axi.set_ylim(y0 - 50, y1 + 50)
    ax.text(347, 162, "ISOMÉTRICA (desde la cocina)", fontsize=6.8, ha="center", fontweight="bold")
    # lista de planos
    yl = 150
    ax.text(290, yl, "Lista de hojas", fontsize=7.5, fontweight="bold")
    return fig, ax


# ------------------------------------------------------------------ hojas de piezas
def dibujar_pieza(ax, x, y, w, h, fi, codigos):
    """Celda de pieza: título, dibujo a escala, cotas, perforaciones, canto, lista de coordenadas."""
    l0 = codigos[0]
    notas = {getattr(S[c], "Nota", "") for c in codigos}
    if len(notas) == 1:
        nota = notas.pop()
    elif l0[:3] == "CAJ":
        nota = re.sub(r" cajón .*", " de cajón (ver códigos)", getattr(S[l0], "Nota", ""))
    else:
        nota = " / ".join(f"{c}: {getattr(S[c], 'Nota', '')}" for c in codigos)
    ax.add_patch(Rectangle((x, y), w, h, fill=False, lw=0.4, ec="#999"))
    tit = comprimir(codigos)
    ax.text(x + 2, y + h - 2, tit, fontsize=7 if len(tit) < 40 else 5.4, fontweight="bold", va="top")
    linea = f"Cant. {len(codigos)} · {f(fi['H'])} × {f(fi['Vv'])} × {f(fi['E'])} · {nota}"
    ax.text(x + 2, y + h - 6.2, "\n".join(textwrap.wrap(linea, int(w / 1.15))[:2]), fontsize=5.0, va="top",
            linespacing=1.1)
    # escala
    zona_w, zona_h = w * 0.55, h - 22
    esc = max(e for e in (1 / 2, 1 / 5, 1 / 10, 1 / 20) if fi["H"] * e <= zona_w - 14 and fi["Vv"] * e <= zona_h - 10)
    ax.text(x + 2, y + h - 11.2, f"Escala 1:{round(1 / esc)} · {fi['vista']}", fontsize=4.8, va="top", color="#444")
    ox = x + 12
    oy = y + 8 + (zona_h - 10 - fi["Vv"] * esc) / 2
    vi = Vista(ax, ox, oy, esc)
    vi.rect(0, 0, fi["H"], fi["Vv"], fc="#fbf6ee", ec="k", lw=1.4)
    for (lo, hi, _c) in fi["huellas"]:
        vi.rect(lo[0], lo[1], hi[0], hi[1], fill=False, ec="#757575", lw=0.7, ls="--")
    # canto: línea gruesa por fuera del borde
    off = 0.9
    for eje, lado in fi["canto"]:
        (a, b), (c, d) = vi.p(0, 0), vi.p(fi["H"], fi["Vv"])
        if eje == "h":
            xx = a - off if lado == "min" else c + off
            ax.plot([xx, xx], [b, d], color="#e65100", lw=1.6, solid_capstyle="butt")
        else:
            yy = b - off if lado == "min" else d + off
            ax.plot([a, c], [yy, yy], color="#e65100", lw=1.6, solid_capstyle="butt")
    for tp, (ph, pv), _, cara in fi["perf"]:
        col, mk, _ = TIPOS[tp]
        px, py = vi.p(ph, pv)
        ax.plot([px], [py], marker=mk, ms=2.6 if tp in (TOR7, TOR6) else 3.2, mfc="white" if cara == "vista" else col,
                mec=col, mew=0.8)
    cota(ax, vi.p(0, 0), vi.p(fi["H"], 0), -4.5, f(fi["H"]))
    cota(ax, vi.p(0, 0), vi.p(0, fi["Vv"]), -4.5, f(fi["Vv"]))
    # lista de perforaciones (agrupadas por fila v)
    tx = x + w * 0.58
    lineas = []
    if fi["canto"]:
        nombres = {("h", "min"): "izq.", ("h", "max"): "der.", ("v", "min"): "inf.", ("v", "max"): "sup."}
        lineas.append(("Canto CAN-OLMO-22: " + ("perímetro" if len(fi["canto"]) == 4 else
                       ", ".join(nombres[c] for c in fi["canto"])), "#e65100"))
    else:
        lineas.append(("Sin canto", "#444"))
    por_tipo = {}
    for tp, (ph, pv), _, cara in fi["perf"]:
        por_tipo.setdefault((tp, cara), {}).setdefault(pv, []).append(ph)
    for (tp, cara), filas in por_tipo.items():
        col = TIPOS[tp][0]
        n = sum(len(v) for v in filas.values())
        lineas.append((f"{tp} ×{n}, entra por la cara {'vista' if cara == 'vista' else 'OCULTA'} (h; v):", col))
        for pv in sorted(filas):
            hs = "; ".join(f(v) for v in sorted(filas[pv]))
            for parte in textwrap.wrap(f"v={f(pv)}: h={hs}", 44):
                lineas.append(("  " + parte, "#222"))
    if fi["huellas"]:
        vs = sorted({f"{f(lo[1])}–{f(hi[1])}" for lo, hi, _c in fi["huellas"]})
        caras = {c for *_x, c in fi["huellas"]}
        donde = "AMBAS CARAS" if len(caras) == 2 else f"cara {caras.pop()}"
        for parte in textwrap.wrap(f"Corredera COR-350-CL ({donde}): huella PROPUESTA en v {', '.join(vs)}; "
                                   "perforar según plantilla del fabricante", 44):
            lineas.append((parte, "#616161"))
    yy = y + h - 15
    for t, col in lineas[:30]:
        ax.text(tx, yy, t, fontsize=5.6, color=col, va="top")
        yy -= 2.9
    if len(lineas) > 30:
        ax.text(tx, yy, f"… {len(lineas) - 30} líneas más en planos-perforaciones.csv", fontsize=5.4, va="top")


def paginar():
    """Celdas: 3 columnas × 2 filas en el área útil; piezas largas (> 900) ocupan 2 columnas."""
    hojas, actual, col, fila = [], [], 0, 0
    for fi, cod in GRUPOS:
        span = 2 if fi["H"] > 900 else 1
        if col + span > 3:
            col, fila = 0, fila + 1
        if fila > 1:
            hojas.append(actual); actual, col, fila = [], 0, 0
        actual.append((fi, cod, col, fila, span))
        col += span
    if actual:
        hojas.append(actual)
    return hojas


def main():
    hojas = paginar()
    total = 1 + len(hojas)
    pdf = PdfPages(os.path.join(SAL, "planos.pdf"))
    fig, ax = hoja_conjunto(pdf, total)
    lista = ["1 · Conjunto: alzado, planta, lateral, isométrica"]
    for i, h in enumerate(hojas, 2):
        cods = [c for _, cc, *_ in h for c in cc]
        pref = sorted({c[:3] for c in cods}, key=ORDEN.index)
        lista.append(f"{i} · Piezas: {', '.join(pref)} ({len(h)} grupo{'s' if len(h) > 1 else ''}, {len(cods)} piezas)")
    ax.text(290, 146, "\n".join(lista), fontsize=5.6, va="top", linespacing=1.35)
    leyenda(ax, 290, 100)
    notas_hoja(ax, ["Cotas generales leídas del modelo. Las cotas de cada pieza están en las hojas siguientes.",
                    "Primer diedro: planta debajo del alzado; lateral izquierda a la derecha del alzado.", "", SUP])
    pdf.savefig(fig); fig.savefig(os.path.join(SAL, "planos-1.png"), dpi=130); plt.close(fig)

    filas_csv = []
    for i, h in enumerate(hojas, 2):
        fig, ax = nueva_hoja(i, total, "Planos de piezas: cotas de corte, perforaciones y canteado", "indicada en cada pieza")
        ax.text(14, 281, f"Hoja {i}: piezas", fontsize=11, fontweight="bold", va="top")
        cw, ch, x0, ytop = 132, 104, 14, 274
        for fi, cod, col, fila, span in h:
            dibujar_pieza(ax, x0 + col * cw, ytop - (fila + 1) * ch, cw * span - 2, ch - 2, fi, cod)
            for c in cod:
                for tp, (ph, pv), nota, cara in ficha(c)["perf"]:   # nota propia de cada pieza
                    filas_csv.append([c, tp, f(ph), f(pv), fi["vista"], cara, nota])
        leyenda(ax, 14, 64, compacta=True)
        notas_hoja(ax, ["Medidas de corte = medidas finales (el canto de 0,45 no se descuenta). h: horizontal, v: "
                        "vertical, desde la esquina inferior izquierda de la vista indicada. Perforaciones de tornillo "
                        "pasantes. Marca hueca: entra por la cara dibujada; rellena: por la cara oculta. Avellanar en caras vistas y tapar con "
                        "TAP-OLMO-12 (no en la cara superior de TEC: va contra el granito; ahí solo avellanar a ras).", SUP],
                       y=50.5, ancho=165)
        pdf.savefig(fig); fig.savefig(os.path.join(SAL, f"planos-{i}.png"), dpi=130); plt.close(fig)
    pdf.close()
    with open(os.path.join(SAL, "planos-perforaciones.csv"), "w", newline="", encoding="utf-8-sig") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(["pieza", "tipo", "h_mm", "v_mm", "vista", "cara_de_entrada", "nota"])
        w.writerows(filas_csv)
    n_perf = sum(len(v) for v in PERF.values())
    print(f"ok: planos.pdf ({total} hojas), {len(GRUPOS)} grupos de piezas, {n_perf} perforaciones")
    for a in AVISOS:
        print("AVISO", a)


def leyenda(ax, x, y, compacta=False):
    items = [(TIPOS[t][0], TIPOS[t][1], TIPOS[t][2]) for t in TIPOS]
    items.append(("#e65100", "_", "canto CAN-OLMO-22 (línea gruesa junto al borde)"))
    items.append(("#757575", "_", "huella de corredera COR-350-CL (discontinua)"))
    if compacta:
        cols = 2
        for k, (col, mk, txt) in enumerate(items):
            xx, yy = x + (k % cols) * 115, y - (k // cols) * 3.3
            ax.plot([xx], [yy], marker=mk if mk != "_" else "s", ms=2.6, mfc="white" if mk != "_" else col, mec=col)
            ax.text(xx + 2.5, yy, txt, fontsize=5, va="center")
        return
    ax.text(x, y + 4, "Leyenda", fontsize=7, fontweight="bold")
    for k, (col, mk, txt) in enumerate(items):
        yy = y - k * 3.4
        ax.plot([x + 1], [yy], marker=mk if mk != "_" else "s", ms=2.6, mfc="white" if mk != "_" else col, mec=col)
        ax.text(x + 3.5, yy, txt, fontsize=5.2, va="center")


main()
