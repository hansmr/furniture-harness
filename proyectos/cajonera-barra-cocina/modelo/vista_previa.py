"""Vistas previas PNG leídas del modelo FreeCAD (no de valores escritos a mano).

Uso (Windows):
  "C:\\Program Files\\FreeCAD 1.1\\bin\\freecadcmd.exe" vista_previa.py
Lee cajonera-barra-cocina.FCStd y escribe en ../salidas/:
  vista-cocina.png  isométrica desde la cocina + alzado frontal con códigos
  vista-sala.png    isométrica desde la sala + alzado trasero con códigos
El granito se dibuja solo en alambre; la olla (OLLA-REF) en rojo discontinuo en el alzado frontal.
"""
import math
import os
import sys

import FreeCAD as App
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.colors import to_rgb  # noqa: E402
from mpl_toolkits.mplot3d.art3d import Poly3DCollection  # noqa: E402

AQUI = os.path.dirname(os.path.abspath(__file__))
ID = "cajonera-barra-cocina"
SAL = os.path.join(AQUI, "..", "salidas")
os.makedirs(SAL, exist_ok=True)

doc = App.openDocument(os.path.join(AQUI, f"{ID}.FCStd"))
SOLIDOS = [o for o in doc.Objects if o.isDerivedFrom("Part::Feature")]

COLOR = {"FRE": "#b98b5e", "REL": "#b98b5e", "LAT": "#d9b98f", "TEC": "#d9b98f", "PIS": "#d9b98f",
         "FON": "#cfae84", "DIV": "#d9b98f", "TAC": "#8d6e4c", "CAJ": "#e6cfa9",
         "COR": "#9e9e9e", "MAN": "#616161", "NIV": "#424242", "PAT": "#b0bec5"}


def caras(shape, tile=60.0):
    """(polígono, normal) por cara. Las caras planas rectangulares se dividen en teselas de ~60 mm para
    que el orden de pintado de matplotlib (por profundidad media de cada polígono) no falle."""
    out = []
    for f in shape.Faces:
        if f.Surface.__class__.__name__ == "Plane":
            u0, u1, v0, v1 = f.ParameterRange
            n = f.normalAt((u0 + u1) / 2, (v0 + v1) / 2)
            vs = f.OuterWire.OrderedVertexes
            if len(vs) == 4 and len(f.Wires) == 1 and all(e.Curve.__class__.__name__ == "Line" for e in f.Edges):
                a, b, c, d = [v.Point for v in vs]
                nu = max(1, math.ceil((b - a).Length / tile)); nv = max(1, math.ceil((d - a).Length / tile))
                for i in range(nu):
                    for j in range(nv):
                        def q(s_, t_):
                            p = a + (b - a) * s_ + (d - a) * t_
                            return (p.x, p.y, p.z)
                        s0, s1, t0, t1 = i / nu, (i + 1) / nu, j / nv, (j + 1) / nv
                        out.append(([q(s0, t0), q(s1, t0), q(s1, t1), q(s0, t1)], n))
            else:
                pts = f.OuterWire.discretize(Deflection=0.5)
                out.append(([(p.x, p.y, p.z) for p in pts], n))
        else:
            pts, tris = f.tessellate(1.0)
            for t in tris:
                a, b, c = (pts[i] for i in t)
                nn = (b - a).cross(c - a)
                out.append(([(p.x, p.y, p.z) for p in (a, b, c)], nn.normalize() if nn.Length > 1e-9 else App.Vector(0, 0, 1)))
    return out


def sombra(color, n, luz):
    k = 0.55 + 0.45 * abs(n.dot(luz))
    return tuple(min(1.0, ch * k) for ch in to_rgb(color))


INTERIORES = ("CAJ", "COR", "TAC", "DIV")


def dibujar(ax, elev, azim, titulo, etiquetas=None, ortho=False, olla=False, interiores=True):
    e, a = math.radians(elev), math.radians(azim)
    luz = App.Vector(math.cos(e) * math.cos(a) + 0.3, math.cos(e) * math.sin(a), math.sin(e) + 0.5).normalize()
    polys, fc = [], []
    for o in SOLIDOS:
        if o.Label in ("GRANITO-REF", "OLLA-REF") or (not interiores and o.Label[:3] in INTERIORES):
            continue
        col = COLOR.get(o.Label[:3], "#cccccc")
        for pts, n in caras(o.Shape):
            polys.append(pts); fc.append(sombra(col, n, luz))
    ax.add_collection3d(Poly3DCollection(polys, facecolors=fc, edgecolors=fc, linewidths=0.2))
    ax.computed_zorder = False
    g = doc.getObjectsByLabel("GRANITO-REF")[0]
    for e in g.Shape.Edges:
        p = e.discretize(2)
        ax.plot([p[0].x, p[1].x], [p[0].y, p[1].y], [p[0].z, p[1].z], color="#546e7a", lw=0.8, zorder=10)
    bb = g.Shape.BoundBox
    ax.plot([bb.XMin] * 2, [bb.YMin, bb.YMin], [0, bb.ZMin], color="#546e7a", lw=0.8, ls=":", zorder=10)  # arista de la pared
    if olla:
        for e in doc.getObjectsByLabel("OLLA-REF")[0].Shape.Edges:
            p = e.discretize(2)
            ax.plot([p[0].x, p[1].x], [p[0].y, p[1].y], [p[0].z, p[1].z], color="red", lw=1, ls="--", zorder=11)
    if etiquetas:
        y_txt, prefijos = etiquetas
        for o in SOLIDOS:
            if o.Label[:3] in prefijos or o.Label in prefijos:
                b = o.Shape.BoundBox
                # contorno de la pieza (es la más cercana al observador en el alzado, se dibuja encima)
                ax.plot([b.XMin, b.XMax, b.XMax, b.XMin, b.XMin], [y_txt] * 5,
                        [b.ZMin, b.ZMin, b.ZMax, b.ZMax, b.ZMin], color="#4e342e", lw=0.6, zorder=11)
                ax.text(b.Center.x, y_txt, b.Center.z, o.Label, fontsize=7, ha="center", va="center", zorder=12,
                        rotation=90 if b.XLength < 150 else 0)
    ax.set_xlim(0, 1550); ax.set_ylim(-50, 450); ax.set_zlim(0, 860)
    ax.set_box_aspect((1600, 500, 860))
    if ortho:
        ax.set_proj_type("ortho")
        ax.set_yticks([]); ax.set_ylabel("")
    ax.view_init(elev, azim)
    ax.set_xlabel("X (mm)", fontsize=7); ax.set_ylabel("Y (mm)", fontsize=7); ax.set_zlabel("Z (mm)", fontsize=7)
    ax.tick_params(labelsize=6)
    ax.set_title(titulo, fontsize=10)


NOTA = ("Generado de cajonera-barra-cocina.FCStd. Granito en alambre (espesor solo visual); pared a X = 0 (punteado). "
        "Manijas, correderas y niveladores: representación. H = 810 provisional.")

fig = plt.figure(figsize=(17, 8), dpi=150)
dibujar(fig.add_subplot(1, 2, 1, projection="3d"), 22, -120, "Isométrica desde la cocina", interiores=False)
dibujar(fig.add_subplot(1, 2, 2, projection="3d"), 0, -90, "Alzado frontal (lado cocina) — rojo: olla L29690 en CAJ-04",
        etiquetas=(-60, ("FRE", "REL-01", "REL-03")), ortho=True, olla=True)
fig.suptitle("Cajonera bajo barra — modelo FreeCAD", fontsize=13)
fig.text(0.5, 0.03, NOTA, ha="center", fontsize=8)
fig.savefig(os.path.join(SAL, "vista-cocina.png"), bbox_inches="tight")

fig = plt.figure(figsize=(17, 8), dpi=150)
dibujar(fig.add_subplot(1, 2, 1, projection="3d"), 22, 120, "Isométrica desde la sala", interiores=False)
dibujar(fig.add_subplot(1, 2, 2, projection="3d"), 0, 90, "Alzado trasero (lado sala)",
        etiquetas=(460, ("FON",)), ortho=True)
fig.suptitle("Cajonera bajo barra — modelo FreeCAD (parte trasera a la vista)", fontsize=13)
fig.text(0.5, 0.03, NOTA, ha="center", fontsize=8)
fig.savefig(os.path.join(SAL, "vista-sala.png"), bbox_inches="tight")

# --------------------------------------------------------------------------- VISTA DE CÓDIGOS
# Planta en corte (a media altura, vista desde arriba con la cocina abajo) + ampliaciones + alzado frontal,
# todo leído de las BoundBox del modelo, para ubicar cada código de pieza.
from matplotlib.patches import Circle, Rectangle  # noqa: E402

Z_CORTE = 400
PIEZAS = [o for o in SOLIDOS if getattr(o, "Categoria", "") == "pieza"]
CORTE = [o for o in PIEZAS if o.Shape.BoundBox.ZMin < Z_CORTE < o.Shape.BoundBox.ZMax or o.Label.startswith("SEP")]
PATA = doc.getObjectsByLabel("PATA-REF")[0].Shape.BoundBox
GRAN = doc.getObjectsByLabel("GRANITO-REF")[0].Shape.BoundBox
RESALTE = {"REL": "#e65100", "TAC": "#6d4c41", "SEP": "#2e7d32"}


def color_pieza(lab):
    return RESALTE.get(lab[:3], COLOR.get(lab[:3], "#cccccc"))


def planta(ax, xlim, ylim, etiquetas, titulo, tam=7):
    ax.add_patch(Rectangle((GRAN.XMin, GRAN.YMin), GRAN.XLength, GRAN.YLength, fill=False, ls="--", lw=0.8,
                           ec="#546e7a"))
    for o in CORTE:
        b = o.Shape.BoundBox
        if o.Label.startswith("CAJ"):
            ax.add_patch(Rectangle((b.XMin, b.YMin), b.XLength, b.YLength, fc="#f3e7d3", ec="#bfa98a", lw=0.3))
        else:
            ax.add_patch(Rectangle((b.XMin, b.YMin), b.XLength, b.YLength, fc=color_pieza(o.Label), ec="#3e2723",
                                   lw=0.5))
    ax.add_patch(Circle((PATA.Center.x, PATA.Center.y), PATA.XLength / 2, fc="#b0bec5", ec="#455a64", lw=0.8))
    ax.axvline(0, color="#37474f", lw=3)
    for lab, (dx, dy) in etiquetas.items():
        if lab == "PATA":
            x, y = PATA.Center.x, PATA.Center.y
            txt = "PATA\n(existente)"
        elif lab == "PARED":
            x, y, txt = 0, (ylim[0] + ylim[1]) / 2, "PARED"
        else:
            b = doc.getObjectsByLabel(lab)[0].Shape.BoundBox
            x, y, txt = b.Center.x, b.Center.y, lab
        ax.annotate(txt, (x, y), xytext=(dx, dy), textcoords="offset points", fontsize=tam, ha="center",
                    va="center", fontweight="bold" if lab.startswith("REL") else "normal",
                    color=RESALTE.get(lab[:3], "black"),
                    arrowprops=dict(arrowstyle="-", lw=0.6, color="#555555", shrinkA=0, shrinkB=0))
    ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.set_aspect("equal")
    ax.set_title(titulo, fontsize=10)
    ax.tick_params(labelsize=6)


fig = plt.figure(figsize=(18, 13), dpi=150)
gs = fig.add_gridspec(2, 3, width_ratios=[1, 3.2, 1], height_ratios=[1, 1.35], hspace=0.25, wspace=0.12)

ax = fig.add_subplot(gs[0, :])
planta(ax, (-60, 1610), (-90, 470),
       {"PARED": (-28, 0), "LAT-04": (0, 85), "FON-01": (220, 32), "DIV-01": (0, 85), "FRE-02": (0, -30),
        "FRE-05": (0, -30), "FRE-08": (0, -30), "LAT-03": (-30, 85), "LAT-02": (30, 85), "LAT-01": (0, 85),
        "REL-01": (0, -45), "REL-03": (-10, -45), "PATA": (0, 0)}, "")
ax.text(780, -75, "LADO COCINA: los cajones abren hacia acá", ha="center", fontsize=9, color="#1565c0")
ax.text(330, 450, "LADO SALA: parte trasera a la vista", ha="center", fontsize=9, color="#1565c0")
ax.set_title(f"PLANTA vista desde arriba, cortada a {Z_CORTE} mm de altura (cocina abajo, sala arriba; SEP, más arriba, se dibuja igual). "
             "Naranja = tapas de relleno REL; café = tacos TAC; crema = cajones; FON-01 = trasera única", fontsize=10)

planta(fig.add_subplot(gs[1, 0]), (-30, 170), (-60, 440),
       {"PARED": (-14, 120), "REL-03": (-22, -40), "TAC-03": (-40, 30), "LAT-04": (35, 60), "FRE-02": (40, -40), "SEP-01": (-25, 95), "SEP-05": (40, 25),
        "FON-01": (-20, 25)},
       "Ampliación junto a la pared (SEP: separador de anclaje, Z 615-815)", tam=7)
planta(fig.add_subplot(gs[1, 2]), (1095, 1285), (-60, 440),
       {"REL-01": (0, -40), "FON-01": (0, 40), "TAC-01": (-45, 25), "TAC-02": (45, 25), "LAT-03": (-45, 0), "LAT-02": (45, 0), "PATA": (0, 0)},
       "Ampliación en la pata", tam=7)

ax = fig.add_subplot(gs[1, 1])
for o in PIEZAS:
    if o.Label[:3] in ("FRE", "REL"):
        b = o.Shape.BoundBox
        ax.add_patch(Rectangle((b.XMin, b.ZMin), b.XLength, b.ZLength, fc=color_pieza(o.Label), ec="#3e2723", lw=0.6,
                               alpha=0.9 if o.Label.startswith("REL") else 1))
        ax.text(b.Center.x, b.Center.z, o.Label, ha="center", va="center", fontsize=8,
                rotation=90 if b.XLength < 150 else 0, fontweight="bold" if o.Label.startswith("REL") else "normal",
                color="white" if o.Label.startswith("REL") else "black")
ax.add_patch(Rectangle((PATA.XMin, 0), PATA.XLength, GRAN.ZMin, fill=False, ls=":", ec="#455a64", lw=0.8))
ax.text(PATA.Center.x, 860, "pata detrás\nde REL-01", ha="center", fontsize=7, color="#455a64")
ax.add_patch(Rectangle((GRAN.XMin, GRAN.ZMin), GRAN.XLength, 20, fc="#cfd8dc", ec="#546e7a", lw=0.6))
ax.axvline(0, color="#37474f", lw=3)
ax.text(-15, 420, "PARED", rotation=90, ha="right", va="center", fontsize=8)
ax.set_xlim(-60, 1610); ax.set_ylim(0, 900); ax.set_aspect("equal")
ax.set_title("ALZADO FRONTAL visto desde la cocina (frentes y tapas)", fontsize=10)
ax.tick_params(labelsize=6)

fig.suptitle("Cajonera bajo barra: ubicación de cada código de pieza (leído del modelo FreeCAD)", fontsize=13)
fig.savefig(os.path.join(SAL, "vista-codigos.png"), bbox_inches="tight")

print("Vistas escritas en", os.path.abspath(SAL))
sys.stdout.flush()
