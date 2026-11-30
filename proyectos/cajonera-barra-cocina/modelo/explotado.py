"""Vista explotada de montaje, leída del modelo FreeCAD (geometría y medidas, nada escrito a mano).

Uso (Windows):
  "C:\\Program Files\\FreeCAD 1.1\\bin\\freecadcmd.exe" explotado.py
Lee cajonera-barra-cocina.FCStd y escribe en ../salidas/:
  explotado.pdf          4 hojas A3: conjunto, casco MD, casco MI, cajón tipo (CAJ-04)
  explotado-<n>.png      las mismas hojas en PNG

Las direcciones de despiece se aprobaron con el usuario el 2026-11-29 (diseno.md §8):
los módulos se alejan de la pata (MD hacia la pared, MI hacia el extremo libre); costados hacia afuera,
techos arriba, pisos y niveladores abajo; cajones, frentes, manijas y tapas REL hacia la cocina (-Y);
trasera FON-01 hacia la sala (+Y); separador SEP hacia el muro (-X).
Las distancias de separación son solo de dibujo (no son medidas del mueble).

Se dibuja con matplotlib (proyección isométrica propia y pintado por profundidad): TechDraw necesita la
interfaz gráfica para exportar PDF, y aquí se corre sin interfaz.
"""
import datetime
import math
import os
import textwrap

import FreeCAD as App
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.backends.backend_pdf import PdfPages  # noqa: E402
from matplotlib.collections import PolyCollection  # noqa: E402
from matplotlib.colors import to_rgba  # noqa: E402

AQUI = os.path.dirname(os.path.abspath(__file__))
ID = "cajonera-barra-cocina"
SAL = os.path.join(AQUI, "..", "salidas")
os.makedirs(SAL, exist_ok=True)
HOY = datetime.date.today().isoformat()
PROYECTO = "Cajonera bajo barra de cocina"
REV = "B"

doc = App.openDocument(os.path.join(AQUI, f"{ID}.FCStd"))
S = {o.Label: o for o in doc.Objects if o.isDerivedFrom("Part::Feature")}

COLOR = {"FRE": "#b98b5e", "REL": "#b98b5e", "LAT": "#d9b98f", "TEC": "#d9b98f", "PIS": "#d9b98f",
         "FON": "#cfae84", "DIV": "#d9b98f", "TAC": "#8d6e4c", "CAJ": "#e6cfa9", "SEP": "#9ccc65",
         "COR": "#9e9e9e", "MAN": "#616161", "NIV": "#424242", "PAT": "#b0bec5"}

# Cámara: igual que la isométrica "desde la cocina" de vista_previa.py (elev 22, azim -120: frente y lado pared).
ELEV, AZIM = math.radians(24), math.radians(-120)
C = App.Vector(math.cos(ELEV) * math.cos(AZIM), math.cos(ELEV) * math.sin(AZIM), math.sin(ELEV))
R = App.Vector(0, 0, 1).cross(C).normalize()
U = C.cross(R).normalize()
LUZ = App.Vector(-0.35, -0.8, 0.9).normalize()


def proy(p):
    return (p.dot(R), p.dot(U))


# ------------------------------------------------------------------ datos de piezas (del modelo)
def bb(lbl):
    return S[lbl].Shape.BoundBox


def medida(lbl):
    b = bb(lbl)
    d = sorted((round(b.XLength, 1), round(b.YLength, 1), round(b.ZLength, 1)), reverse=True)
    return " × ".join(f"{v:g}".replace(".", ",") for v in d)


def prop(lbl, nombre):
    return getattr(S[lbl], nombre, "") if hasattr(S[lbl], nombre) else ""


def fila_tabla(lbls, desc=None):
    """Una fila de tabla para piezas iguales (misma medida)."""
    l0 = lbls[0]
    cod = l0 if len(lbls) == 1 else (" + ".join(lbls) if len(lbls) == 2 else f"{l0}..{lbls[-1].split('-')[-1]}")
    cat = prop(l0, "CodigoCatalogo")
    mat = cat if cat else ("MDP-RH-OLMO-15" if prop(l0, "Categoria") == "pieza" else prop(l0, "Material"))
    return [cod, desc or prop(l0, "Nota"), str(len(lbls)), medida(l0), mat]


# ------------------------------------------------------------------ dibujo
def caras(shape, off, tile=40.0):
    """(polígono 3D, normal, segmentos de borde) por tesela, ya desplazado."""
    out = []
    for f in shape.Faces:
        if f.Surface.__class__.__name__ == "Plane":
            u0, u1, v0, v1 = f.ParameterRange
            n = f.normalAt((u0 + u1) / 2, (v0 + v1) / 2)
            vs = f.OuterWire.OrderedVertexes
            if len(vs) == 4 and len(f.Wires) == 1 and all(e.Curve.__class__.__name__ == "Line" for e in f.Edges):
                a, b, c, d = [v.Point + off for v in vs]
                nu = max(1, math.ceil((b - a).Length / tile)); nv = max(1, math.ceil((d - a).Length / tile))
                for i in range(nu):
                    for j in range(nv):
                        def q(s_, t_):
                            return a + (b - a) * s_ + (d - a) * t_
                        s0, s1, t0, t1 = i / nu, (i + 1) / nu, j / nv, (j + 1) / nv
                        pol = [q(s0, t0), q(s1, t0), q(s1, t1), q(s0, t1)]
                        bordes = []
                        if j == 0: bordes.append((pol[0], pol[1]))
                        if i == nu - 1: bordes.append((pol[1], pol[2]))
                        if j == nv - 1: bordes.append((pol[2], pol[3]))
                        if i == 0: bordes.append((pol[3], pol[0]))
                        out.append((pol, n, bordes))
                continue
            pts = [p + off for p in f.OuterWire.discretize(Deflection=0.5)]
            out.append((pts, n, list(zip(pts, pts[1:] + pts[:1]))))
        else:
            pts, tris = f.tessellate(1.0)
            for t in tris:
                a, b, c = (pts[i] + off for i in t)
                nn = (b - a).cross(c - a)
                nn = nn.normalize() if nn.Length > 1e-9 else App.Vector(0, 0, 1)
                out.append(([a, b, c], nn, []))
    return out


def dibujar(ax, piezas):
    """piezas: lista de (label, desplazamiento Vector). Pintado por profundidad de cada tesela."""
    items = []
    for lbl, off in piezas:
        col = COLOR.get(lbl[:3], "#cccccc")
        for pol, n, bordes in caras(S[lbl].Shape, off):
            if n.dot(C) <= 1e-6 and len(pol) > 3:
                continue
            cen = sum(pol, App.Vector()) * (1.0 / len(pol))
            items.append((cen.dot(C), pol, n, bordes, col))
    items.sort(key=lambda t: t[0])
    verts, fcs, ecs, lws = [], [], [], []
    for _, pol, n, bordes, col in items:
        k = 0.62 + 0.38 * abs(n.dot(LUZ))
        r, g, b, _a = to_rgba(col)
        fc = (min(1, r * k), min(1, g * k), min(1, b * k), 1)
        verts.append([proy(p) for p in pol]); fcs.append(fc); ecs.append(fc); lws.append(0.25)
        for a, b2 in bordes:
            verts.append([proy(a), proy(b2)]); fcs.append((0, 0, 0, 0)); ecs.append((0.15, 0.12, 0.1, 1)); lws.append(0.5)
    ax.add_collection(PolyCollection(verts, facecolors=fcs, edgecolors=ecs, linewidths=lws, closed=False))
    xs = [p[0] for v in verts for p in v]; ys = [p[1] for v in verts for p in v]
    return min(xs), max(xs), min(ys), max(ys)


def centro_visible(lbl, off, f=(0.5, 0.5, 0.5)):
    """Punto de la pieza (fracciones de su caja envolvente) donde apoya la línea del globo."""
    b = bb(lbl)
    return proy(App.Vector(b.XMin + f[0] * b.XLength, b.YMin + f[1] * b.YLength, b.ZMin + f[2] * b.ZLength) + off)


def globos(ax, marcas, lim, radio=None):
    """marcas: lista de (texto, label, desplazamiento, (dx, dy) en fracción del ancho del dibujo).
    Globo ISO: círculo con el código y línea de referencia con punto en la pieza."""
    x0, x1, y0, y1 = lim
    w = x1 - x0
    for texto, lbl, off, (dx, dy), *f in marcas:
        px, py = centro_visible(lbl, off, *f)
        gx, gy = px + dx * w, py + dy * w
        ax.plot([px, gx], [py, gy], color="#222", lw=0.6, zorder=5)
        ax.plot([px], [py], "o", color="#222", ms=2.2, zorder=6)
        ax.text(gx, gy, texto, ha="center", va="center", fontsize=7.2, zorder=7, fontweight="bold",
                bbox=dict(boxstyle="circle,pad=0.32" if len(texto) <= 6 else "round,pad=0.35",
                          fc="white", ec="#222", lw=0.8))


COLS = [("Código", 24), ("Pieza", 60), ("Cant.", 11), ("Medida (mm)", 27), ("Material / ref.", 26)]


def tabla(ax, x0, y0, filas, titulo="Tabla de piezas"):
    """Tabla dibujada en coordenadas de hoja (mm), con ajuste de línea en la columna Pieza."""
    ax.text(x0, y0 + 2, titulo, fontsize=8.5, fontweight="bold", va="bottom")
    ancho = sum(w for _, w in COLS)
    lh = 3.3
    y = y0

    def fila(celdas, negrita=False, fondo=None):
        nonlocal y
        partes = [textwrap.wrap(str(c), 40 if i == 1 else 18) or [""] for i, c in enumerate(celdas)]
        h = lh * max(len(pp) for pp in partes) + 1.6
        if fondo:
            ax.add_patch(plt.Rectangle((x0, y - h), ancho, h, fc=fondo, ec="none"))
        x = x0
        for (_, w), pp in zip(COLS, partes):
            ax.text(x + 1, y - 1.2, "\n".join(pp), fontsize=5.8, va="top", linespacing=1.15,
                    fontweight="bold" if negrita else "normal")
            ax.plot([x, x], [y, y - h], lw=0.4, color="k")
            x += w
        ax.plot([x, x], [y, y - h], lw=0.4, color="k")
        ax.plot([x0, x0 + ancho], [y, y], lw=0.4, color="k")
        y -= h
        ax.plot([x0, x0 + ancho], [y, y], lw=0.4, color="k")
    fila([c for c, _ in COLS], True, "#eeeeee")
    for f in filas:
        fila(f)
    return y


def rotulo(fig, n, total, titulo, notas, filas):
    ax = fig.add_axes([0.0, 0.0, 1, 1], zorder=-1); ax.axis("off")
    ax.set_xlim(0, 420); ax.set_ylim(0, 297)
    ax.add_patch(plt.Rectangle((10, 10), 400, 277, fill=False, lw=1.0))
    ax.add_patch(plt.Rectangle((250, 10), 160, 26, fill=False, lw=0.8))
    for y in (19, 27.5):
        ax.plot([250, 410], [y, y], lw=0.5, color="k")
    ax.plot([340, 340], [10, 36], lw=0.5, color="k")
    ax.text(252, 31, PROYECTO + f" ({ID})", fontsize=8, va="center", fontweight="bold")
    ax.text(252, 23, f"Vista explotada — {titulo}", fontsize=7.5, va="center")
    ax.text(252, 14.5, "Isométrica sin escala · ISO 128 · medidas en mm", fontsize=6.5, va="center")
    ax.text(342, 31, f"Hoja {n} de {total}", fontsize=7.5, va="center")
    ax.text(342, 23, f"Rev. {REV} · {HOY}", fontsize=7.5, va="center")
    ax.text(342, 14.5, "Origen: modelo FCStd", fontsize=6.5, va="center")
    lineas = []
    for t in notas:
        lineas += textwrap.wrap(t, 150) or [""]
    ax.text(14, 34, "\n".join(lineas), fontsize=6.0, va="top", linespacing=1.3)
    ax.text(14, 281, f"Hoja {n}: {titulo}", fontsize=12, fontweight="bold", va="top")
    tabla(ax, 260, 278, filas)


def hoja(pdf, n, total, titulo, piezas, marcas, filas, notas, rect_dib=(14 / 420, 40 / 297, 240 / 420, 232 / 297)):
    fig = plt.figure(figsize=(420 / 25.4, 297 / 25.4))
    rotulo(fig, n, total, titulo, notas, filas)
    ax = fig.add_axes(rect_dib); ax.set_aspect("equal"); ax.axis("off")
    lim = dibujar(ax, piezas)
    globos(ax, marcas, lim)
    x0, x1, y0, y1 = lim
    m = 0.09 * (x1 - x0)
    ax.set_xlim(x0 - m, x1 + m); ax.set_ylim(y0 - m, y1 + m)
    pdf.savefig(fig)
    fig.savefig(os.path.join(SAL, f"explotado-{n}.png"), dpi=130)
    plt.close(fig)


V = App.Vector
O = V(0, 0, 0)


def labels(prefijo, nums):
    return [f"{prefijo}-{k:02d}" for k in nums]


# Módulos y su contenido
CAJ_MD, CAJ_MI = range(1, 7), range(7, 10)


def contenido_modulo(mod):
    if mod == "MD":
        casco = ["LAT-03", "LAT-04", "TEC-02", "PIS-02", "DIV-01"]
        cajs, nivs = CAJ_MD, labels("NIV", range(5, 11))
    else:
        casco = ["LAT-01", "LAT-02", "TEC-01", "PIS-01"]
        cajs, nivs = CAJ_MI, labels("NIV", range(1, 5))
    resto = []
    for n in cajs:
        resto += [f"CAJ-{n:02d}-{p}" for p in ("CI", "CD", "DE", "TR", "PI")]
        resto += [f"FRE-{n:02d}", f"MAN-{n:02d}", f"COR-{n:02d}-I", f"COR-{n:02d}-D"]
    return casco, resto, nivs


def cor_lado(cor, casco):
    """Costado (LAT o DIV) contra el que va atornillada la corredera (por cercanía en X)."""
    b = bb(cor)
    return min(casco, key=lambda l: min(abs(bb(l).XMax - b.XMin), abs(bb(l).XMin - b.XMax)))


SUP = ("SUPUESTOS Y PENDIENTES: las separaciones del despiece son de dibujo. Tornillería, chazos, calza (tiras de MDF 15 "
       "cortadas en obra), TUE-516 y TAP-OLMO-12 no están modelados: ver lista de materiales y guía de montaje. "
       "Correderas, manijas y niveladores se dibujan como envolventes (forma real no publicada).")


def main():
    total = 4
    pdf = PdfPages(os.path.join(SAL, "explotado.pdf"))

    # ---------------- Hoja 1: conjunto
    cMD, rMD, nMD = contenido_modulo("MD")
    cMI, rMI, nMI = contenido_modulo("MI")
    dMD, dMI = V(-260, 0, 0), V(420, 0, 0)
    dN = V(0, 0, -230)
    visibles = lambda ls: [l for l in ls if not l.startswith(("CAJ", "COR", "DIV"))]  # interiores: hojas 2-4
    piezas = [("PATA-REF", O)]
    piezas += [(l, dMD) for l in visibles(cMD + rMD)] + [(l, dMD + dN) for l in nMD]
    piezas += [(l, dMI) for l in visibles(cMI + rMI)] + [(l, dMI + dN) for l in nMI]
    piezas += [("FON-01", V(0, 600, 0))]
    # Tacos: se alejan del costado al que van atornillados (cara exterior); tapas REL hacia la cocina.
    piezas += [("REL-01", V(0, -300, 0)), ("TAC-01", dMD + V(90, 0, 0)), ("TAC-02", dMI + V(-90, 0, 0))]
    piezas += [("TAC-04", dMD + V(150, 0, 0)), ("TAC-05", dMI + V(-150, 0, 0))]   # segunda capa (taco doble)
    piezas += [("REL-03", dMD + V(-170, -300, 0)), ("TAC-03", dMD + V(-60, 0, 0)), ("TAC-06", dMD + V(-110, 0, 0))]
    sep = labels("SEP", range(1, 6))
    piezas += [(l, V(-520 - 45 * (5 - k), 0, 0)) for k, l in enumerate(sep, 1)]
    off = dict(piezas)
    marcas = [
        ("Módulo MD\n(hoja 2)", "TEC-02", off["TEC-02"], (-0.05, 0.13)),
        ("Módulo MI\n(hoja 3)", "TEC-01", off["TEC-01"], (0.02, 0.12)),
        ("FON-01", "FON-01", off["FON-01"], (-0.10, 0.06), (0.7, 0.5, 0.95)),
        ("REL-01", "REL-01", off["REL-01"], (0.02, -0.12), (0.5, 0, 0.15)),
        ("REL-03", "REL-03", off["REL-03"], (-0.05, -0.08), (0.5, 0, 0.2)),
        ("TAC-01+04", "TAC-04", off["TAC-04"], (0.0, 0.17), (0.5, 0, 0.9)),
        ("TAC-02+05", "TAC-05", off["TAC-05"], (0.02, 0.15), (0.5, 0, 0.9)),
        ("TAC-03+06", "TAC-06", off["TAC-06"], (-0.06, 0.06), (0, 0.5, 0.85)),
        ("SEP-01..05", "SEP-03", off["SEP-03"], (-0.03, 0.12)),
        ("NIV-05..10", "NIV-05", off["NIV-05"], (-0.06, -0.06)),
        ("NIV-01..04", "NIV-02", off["NIV-02"], (0.06, -0.05)),
        ("Pata existente", "PATA-REF", O, (0.0, 0.2), (0.5, 0.5, 0.97)),
    ]
    filas = [
        ["Módulo MD", "casco + 6 cajones (MD-B y MD-A); despiece en hoja 2", "1", "", ""],
        ["Módulo MI", "casco + 3 cajones; despiece en hoja 3", "1", "", ""],
        fila_tabla(["FON-01"], "trasera única a la vista (lado sala); se atornilla al final"),
        fila_tabla(["REL-01"], "tapa de la zona de la pata (lado cocina)"),
        fila_tabla(["REL-03"], "tapa del hueco junto a la pared (lado cocina)"),
        fila_tabla(["TAC-01", "TAC-04"], "taco doble (2 capas pegadas) en LAT-03 para REL-01"),
        fila_tabla(["TAC-02", "TAC-05"], "taco doble (2 capas pegadas) en LAT-02 para REL-01"),
        fila_tabla(["TAC-03", "TAC-06"], "taco doble (2 capas pegadas) en LAT-04 para REL-03"),
        fila_tabla(sep, "separador de anclaje al muro (capas pegadas y atornilladas)"),
        fila_tabla(sorted(nMD + nMI), "nivelador (envolvente) en tuerca TUE-516"),
    ]
    notas = ["Vista desde la cocina (pared a la izquierda, pata a la derecha del MD).",
             "Orden: tacos dobles atornillados a sus costados ANTES de meter los módulos (instalados no cabe el taladro) →",
             "anclar SEP al muro → meter MD y MI desde la cocina a cada lado de la pata → nivelar y acuñar contra el granito →",
             "calzar y atornillar LAT-04 → SEP → REL-01/REL-03 a los tacos → FON-01 al final.", "", SUP]
    hoja(pdf, 1, total, "conjunto e instalación", piezas, marcas, filas, notas)

    # ---------------- Hoja 2 y 3: cascos
    for n_hoja, mod in ((2, "MD"), (3, "MI")):
        casco, resto, nivs = contenido_modulo(mod)
        if mod == "MD":
            ext_izq, ext_der, tec, pis = "LAT-04", "LAT-03", "TEC-02", "PIS-02"
        else:
            ext_izq, ext_der, tec, pis = "LAT-02", "LAT-01", "TEC-01", "PIS-01"
        d = {ext_izq: V(-330, 0, 0), ext_der: V(330, 0, 0), tec: V(0, 0, 330), pis: V(0, 0, -230)}
        lados = [l for l in casco if l.startswith(("LAT", "DIV"))]
        cors = [l for l in resto if l.startswith("COR")]
        piezas = [(l, d.get(l, O)) for l in casco]
        def d_cor(c):
            lado = cor_lado(c, lados)
            if lado in d:
                return d[lado] * 0.55
            return V(120 if bb(c).XMin >= bb(lado).XMax - 1e-6 else -120, 0, 0)   # a cada lado del divisor
        piezas += [(c, d_cor(c)) for c in cors]
        piezas += [(l, V(0, 0, -470)) for l in nivs]
        off = dict(piezas)
        marcas = [(l, l, off[l], dx) for l, dx in (
            (ext_izq, (-0.06, 0.10)), (ext_der, (0.06, 0.10)), (tec, (0.02, 0.10)), (pis, (0.07, -0.05)))]
        if mod == "MD":
            marcas.append(("DIV-01", "DIV-01", O, (0.0, 0.17)))
        marcas.append((f"{nivs[0]}..{nivs[-1].split('-')[1]}", nivs[0], off[nivs[0]], (-0.06, -0.06)))
        c0 = cors[-1]   # una corredera del costado de la derecha (libre de otros globos)
        marcas.append(("COR (pares)", c0, off[c0], (0.07, -0.04)))
        filas = [fila_tabla([l]) for l in casco]
        filas.append([f"{cors[0]} … {cors[-1]}", "corredera cierre lento, par por cajón (envolvente)",
                      f"{len(cors) // 2} pares", medida(cors[0]), "COR-350-CL"])
        filas.append(fila_tabla(nivs, "nivelador (envolvente) en tuerca TUE-516 del piso"))
        notas = [f"Casco {mod}: los costados se atornillan a techo, piso{' y divisor' if mod == 'MD' else ''} con TOR-AGL-7x158.",
                 "Las correderas se atornillan a los costados" + (" y al divisor" if mod == "MD" else "") + " antes de cerrar el casco.",
                 "Las tuercas TUE-516 van en el piso antes de armar; los niveladores se enroscan desde abajo.", "", SUP]
        hoja(pdf, n_hoja, total, f"casco {mod}", piezas, marcas, filas, notas)

    # ---------------- Hoja 4: cajón tipo (CAJ-04)
    n = 4
    p = {f"CAJ-{n:02d}-CI": V(-230, 0, 0), f"CAJ-{n:02d}-CD": V(230, 0, 0),
         f"COR-{n:02d}-I": V(-420, 0, 0), f"COR-{n:02d}-D": V(420, 0, 0),
         f"CAJ-{n:02d}-DE": V(0, -280, 0), f"CAJ-{n:02d}-TR": V(0, 280, 0), f"CAJ-{n:02d}-PI": V(0, 0, -330),
         f"FRE-{n:02d}": V(0, -1000, 0), f"MAN-{n:02d}": V(0, -1200, 0)}
    piezas = list(p.items())
    marcas = [(l, l, o, dx) for (l, o), dx in zip(piezas, (
        (-0.04, 0.10), (0.05, 0.10), (-0.06, -0.07), (0.07, -0.05), (-0.08, 0.03), (0.06, 0.08),
        (0.07, -0.07), (-0.07, 0.10), (-0.08, -0.04)))]
    desc = {f"COR-{n:02d}-I": "corredera izquierda (envolvente)", f"COR-{n:02d}-D": "corredera derecha (envolvente)",
            f"FRE-{n:02d}": "frente del cajón, sobrepuesto", f"MAN-{n:02d}": "manija (largo total no publicado)"}
    filas = [fila_tabla([l], desc.get(l)) for l, _ in piezas]
    filas = [f[:3] + ["PENDIENTE (envolvente visual)"] + f[4:] if f[0] == f"MAN-{n:02d}" else f for f in filas]
    for k in range(1, 10):
        filas.append([f"CAJ-{k:02d}", f"cajón ({prop(f'FRE-{k:02d}', 'Nota')})", "1",
                      f"{bb(f'CAJ-{k:02d}-PI').XLength:g} × {bb(f'CAJ-{k:02d}-PI').YLength:g} × "
                      f"{bb(f'CAJ-{k:02d}-CI').ZLength + bb(f'CAJ-{k:02d}-PI').ZLength:g}".replace(".", ","),
                      "FRE " + f"{bb(f'FRE-{k:02d}').XLength:g} × {bb(f'FRE-{k:02d}').ZLength:g}".replace(".", ",")])
    notas = ["Cajón tipo CAJ-04 (MD-A fila 1, el de la olla). Los 9 cajones se arman igual; medidas en la tabla",
             "(ancho × largo × alto exterior de la caja). Costados a delantera y trasera con TOR-AGL-7x158;",
             "fondo atornillado por debajo; frente FRE desde dentro del cajón con TOR-AGL-6x1; manija MAN-192.", "", SUP]
    hoja(pdf, 4, total, "cajón tipo (CAJ-04)", piezas, marcas, filas, notas)
    pdf.close()
    print("ok: explotado.pdf y explotado-1..4.png")


import builtins  # noqa: E402
if not getattr(builtins, "_SOLO_IMPORTAR", False):   # planos.py importa las funciones de dibujo
    main()
