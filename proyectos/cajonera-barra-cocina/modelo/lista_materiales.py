"""Lista de materiales, despiece de corte y costo estimado de la cajonera bajo barra.

Uso (desde cualquier carpeta, con Python normal; NO necesita FreeCAD):
    python lista_materiales.py

Lee (no modifica):
  - ../salidas/piezas-modelo.csv          77 tableros (scripts/freecad/extraer_bom.py)
  - ../salidas/planos-perforaciones.csv   perforaciones por pieza (modelo/planos.py)
  - cajonera-barra-cocina.FCStd           solo Document.xml (zip), para saber la orientación X/Y/Z
                                          de cada Part::Box (veta y cantos); no se usa FreeCAD
  - ../../../config/proyecto.yaml         kerf, moneda
  - ../../../catalogos/{tableros,herrajes,uniones}.yaml   lámina, precios, unidades por paquete

Escribe:
  - ../salidas/bom.csv, ../salidas/bom.xlsx (requiere openpyxl), ../salidas/despiece.md
  - ../salidas/despiece-lamina-<n>.png (requiere matplotlib)

Dependencias: PyYAML (obligatoria), matplotlib y openpyxl (si faltan se avisa y se omite esa salida).
"""
import csv
import math
import re
import sys
import zipfile
import xml.etree.ElementTree as ET
from collections import Counter, OrderedDict, defaultdict
from datetime import date
from pathlib import Path

import yaml

AQUI = Path(__file__).resolve().parent
PROY = AQUI.parent
RAIZ = PROY.parent.parent
SAL = PROY / "salidas"
FCSTD = AQUI / "cajonera-barra-cocina.FCStd"
MATERIAL = "MDP-RH-OLMO-15"
CANTO = "CAN-OLMO-22"
P = "PENDIENTE"

# --------------------------------------------------------------------------------------------
# Decisiones del encargo / diseño (fuentes citadas). Nada de medidas aquí: todas salen del modelo.
# --------------------------------------------------------------------------------------------
# PROPUESTA (a confirmar por el usuario): veta vertical (sentido del alto, Z del modelo) en las
# piezas vistas. El resto puede rotar en la lámina.
PREFIJOS_VETA = ("FRE-", "REL-", "FON-", "LAT-")
# diseno.md §9: canteado. Regla por pieza -> función que devuelve los tramos (mm).
# Cantidades de herrajes de diseno.md §6 (se verifican contra planos-perforaciones.csv donde aplica).
CANT_DISENO = OrderedDict([
    ("COR-350-CL", 9),        # pares
    ("MAN-192", 9),
    ("NIV-516", 10),
    ("TUE-516", 10),
    ("PEG-CARPINCOL-1KG", 1),
])
ANCLAJE_A = [("CHZ-COL-516x2", 2), ("TOR-MAD-12x312", 2)]   # muro hueco
ANCLAJE_B = [("CHZ-14x278", 2)]                             # concreto o macizo
# PROPUESTA: tapatornillos en las cabezas de tornillo de caras vistas.
PIEZAS_TAPA = ("REL-01", "REL-03", "FON-01", "LAT-01")


def avisar(msg):
    print("AVISO:", msg, file=sys.stderr)


# ------------------------------------------------------------------ lectura de fuentes
def leer_yaml(ruta):
    with open(ruta, encoding="utf-8") as f:
        return yaml.safe_load(f)


def fecha_catalogo(ruta):
    """Fecha de toma de datos del encabezado del catálogo (primera fecha AAAA-MM-DD de los comentarios)."""
    for linea in open(ruta, encoding="utf-8"):
        if not linea.lstrip().startswith("#"):
            break
        m = re.search(r"\d{4}-\d{2}-\d{2}", linea)
        if m:
            return m.group(0)
    return P


def comentario_precio(ruta, codigo):
    """Comentario de la línea precio_cop del ítem (promociones y precio normal)."""
    txt = open(ruta, encoding="utf-8").read()
    i = txt.find(f"codigo: {codigo}")
    if i < 0:
        return ""
    j = txt.find("precio_cop", i)
    linea = txt[j:txt.find("\n", j)]
    return linea.split("#", 1)[1].strip() if "#" in linea else ""


def precio_normal(coment):
    m = re.search(r"normal\s+([\d.]+)", coment)
    return int(m.group(1).replace(".", "")) if m else None


def cargar_catalogo():
    cat, origen = {}, {}
    for nombre in ("tableros", "herrajes", "uniones"):
        ruta = RAIZ / "catalogos" / f"{nombre}.yaml"
        fecha = fecha_catalogo(ruta)
        for it in leer_yaml(ruta)["items"]:
            it["_archivo"] = f"catalogos/{nombre}.yaml"
            it["_fecha"] = fecha
            it["_coment_precio"] = comentario_precio(ruta, it["codigo"])
            cat[it["codigo"]] = it
    return cat


def leer_piezas():
    with open(SAL / "piezas-modelo.csv", encoding="utf-8-sig") as f:
        filas = list(csv.DictReader(f))
    for r in filas:
        for k in ("largo", "ancho", "grosor", "volumen"):
            r[k] = float(r[k])
    return filas


def leer_perforaciones():
    with open(SAL / "planos-perforaciones.csv", encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def leer_cajas_fcstd():
    """Label -> (dx, dy, dz) de cada Part::Box, leído de Document.xml del .FCStd (sin FreeCAD).
    Solo se aceptan cajas sin rotación (si hubiera rotación, la orientación no sería X/Y/Z)."""
    with zipfile.ZipFile(FCSTD) as z:
        raiz = ET.fromstring(z.read("Document.xml"))
    tipos = {o.get("name"): o.get("type") for o in raiz.find("Objects")}
    cajas = {}
    for o in raiz.find("ObjectData"):
        if tipos.get(o.get("name")) != "Part::Box":
            continue
        props = {p.get("name"): p for p in o.find("Properties")}
        lab = props["Label"].find("String").get("value")
        pl = props["Placement"].find("PropertyPlacement")
        if abs(float(pl.get("A"))) > 1e-9:
            raise SystemExit(f"{lab}: Part::Box rotada en el modelo; no se puede deducir la orientación")
        d = tuple(round(float(props[k].find("Float").get("value")), 1) for k in ("Length", "Width", "Height"))
        cajas[lab] = d
    return cajas


# ------------------------------------------------------------------ geometría de cada pieza
def orientar(piezas, cajas):
    """Añade a cada pieza: dx, dy, dz (modelo), eje del grosor, alto (Z) y comprueba contra el CSV."""
    for r in piezas:
        c = r["codigo"]
        if c not in cajas:
            raise SystemExit(f"{c}: no aparece como Part::Box en el .FCStd")
        dx, dy, dz = cajas[c]
        if sorted((dx, dy, dz), reverse=True) != [r["largo"], r["ancho"], r["grosor"]]:
            raise SystemExit(f"{c}: medidas del .FCStd {cajas[c]} distintas de piezas-modelo.csv")
        r["dx"], r["dy"], r["dz"] = dx, dy, dz
        r["eje_grosor"] = "XYZ"[(dx, dy, dz).index(r["grosor"])]


def lado(r, eje):
    return {"X": r["dx"], "Y": r["dy"], "Z": r["dz"]}[eje]


def tramos_canto(r):
    """Tramos de CAN-OLMO-22 (mm) según diseno.md §9. Devuelve (lista, descripción)."""
    c, L, A = r["codigo"], r["largo"], r["ancho"]
    otros = [e for e in "XYZ" if e != r["eje_grosor"]]
    if c.startswith("FRE-") or c in ("REL-01", "REL-03"):
        return [L, L, A, A], "4 cantos"
    if c.startswith("FON-"):
        return [L, L, A, A], "perímetro"
    if c[:3] in ("LAT", "TEC", "PIS", "DIV"):
        # canto delantero = cara de Y mínima; su largo es el lado de la pieza que no va en Y
        e = [x for x in otros if x != "Y"][0]
        return [lado(r, e)], f"canto delantero (lado en {e})"
    if c.startswith("CAJ-") and c[-2:] in ("CI", "CD", "DE", "TR"):
        # canto superior = el lado horizontal (X o Y) que no es el grosor
        e = [x for x in otros if x != "Z"][0]
        return [lado(r, e)], f"canto superior (lado en {e})"
    if c in ("TAC-01", "TAC-02", "TAC-03"):
        # canto delantero de la primera capa del taco: se ve por la junta entre REL y FRE (revisión de planos B6)
        return [lado(r, "Z")], "canto delantero (se ve por la junta)"
    return [], "sin canto"


# ------------------------------------------------------------------ optimización de corte
class Lamina:
    def __init__(self, W, H):
        self.W, self.H = W, H
        self.libres = [(0.0, 0.0, W, H)]
        self.puestas = []   # (pieza, x, y, w, h, rotada)


def _puntaje(regla, fw, fh, w, h):
    if regla == "BAF":
        return (fw * fh - w * h, min(fw - w, fh - h))
    if regla == "BSSF":
        return (min(fw - w, fh - h), max(fw - w, fh - h))
    return (max(fw - w, fh - h), min(fw - w, fh - h))   # BLSF


def _partir(libre, w, h, k, division):
    """Corte guillotina del rectángulo libre tras colocar w x h en su esquina (x, y), con kerf k."""
    x, y, fw, fh = libre
    rw, rh = fw - w - k, fh - h - k          # sobrantes a la derecha y arriba, ya sin el kerf
    if division == "SLAS":
        horiz = (fw - w) < (fh - h)
    elif division == "LLAS":
        horiz = (fw - w) >= (fh - h)
    elif division == "MAXA":                  # deja el sobrante más grande entero
        horiz = rw * fh < fw * rh if rw > 0 and rh > 0 else rh > 0
    else:                                     # MINA
        horiz = rw * fh >= fw * rh if rw > 0 and rh > 0 else rh <= 0
    if horiz:   # primer corte a lo ancho (paralelo a X): arriba queda la franja completa
        nuevos = [(x, y + h + k, fw, rh), (x + w + k, y, rw, h)]
    else:       # primer corte a lo largo (paralelo a Y): a la derecha queda la franja completa
        nuevos = [(x + w + k, y, rw, fh), (x, y + h + k, w, rh)]
    return [n for n in nuevos if n[2] > 0 and n[3] > 0]


def empacar(items, W, H, k, orden, regla, division):
    laminas = []
    for it in sorted(items, key=orden):
        mejor = None
        opciones = [(it["w"], it["h"], False)]
        if it["rota"] and it["w"] != it["h"]:
            opciones.append((it["h"], it["w"], True))
        for li, lam in enumerate(laminas):
            for fi, (fx, fy, fw, fh) in enumerate(lam.libres):
                for w, h, rot in opciones:
                    if w <= fw + 1e-9 and h <= fh + 1e-9:
                        s = (_puntaje(regla, fw, fh, w, h), li)
                        if mejor is None or s < mejor[0]:
                            mejor = (s, li, fi, w, h, rot)
        if mejor is None:
            lam = Lamina(W, H)
            laminas.append(lam)
            ok = [(w, h, r) for w, h, r in opciones if w <= W and h <= H]
            if not ok:
                raise SystemExit(f"{it['codigo']} no cabe en la lámina {W} x {H}")
            w, h, rot = ok[0]
            mejor = (None, len(laminas) - 1, 0, w, h, rot)
        _, li, fi, w, h, rot = mejor
        lam = laminas[li]
        libre = lam.libres.pop(fi)
        lam.puestas.append((it, libre[0], libre[1], w, h, rot))
        lam.libres.extend(_partir(libre, w, h, k, division))
    return laminas


def optimizar(items, W, H, k):
    ordenes = {
        "área desc.": lambda i: (-i["w"] * i["h"], i["codigo"]),
        "lado mayor desc.": lambda i: (-max(i["w"], i["h"]), -min(i["w"], i["h"]), i["codigo"]),
        "perímetro desc.": lambda i: (-(i["w"] + i["h"]), i["codigo"]),
        "alto desc.": lambda i: (-i["h"], -i["w"], i["codigo"]),
        "ancho desc.": lambda i: (-i["w"], -i["h"], i["codigo"]),
    }
    mejor = None
    for no, fo in ordenes.items():
        for regla in ("BAF", "BSSF", "BLSF"):
            for div in ("SLAS", "LLAS", "MAXA", "MINA"):
                lams = empacar(items, W, H, k, fo, regla, div)
                # criterio: menos láminas; luego el mayor rectángulo libre en la última lámina
                # (sobrante más aprovechable)
                libre_max = max((f[2] * f[3] for f in lams[-1].libres), default=0)
                clave = (len(lams), -libre_max)
                if mejor is None or clave < mejor[0]:
                    mejor = (clave, lams, f"orden {no}, elección {regla}, división {div}")
    return mejor[1], mejor[2]


# ------------------------------------------------------------------ formato
def cop(v):
    return "" if v is None else f"${v:,.0f}".replace(",", ".")


def num(v, dec=1):
    s = f"{v:,.{dec}f}".replace(",", "X").replace(".", ",").replace("X", ".")
    if dec and s.endswith("," + "0" * dec):
        s = s[: -(dec + 1)]
    return s


def mm(v):
    return num(v, 1)


# ------------------------------------------------------------------ principal
def main():
    cfg = leer_yaml(RAIZ / "config" / "proyecto.yaml")
    kerf = float(cfg["corte_proveedor"]["kerf_mm"])
    moneda = cfg["moneda"]
    cat = cargar_catalogo()
    tab = cat[MATERIAL]
    W, H = (float(v) for v in tab["formato_mm"])   # 1830 (ancho) x 2440 (largo)
    piezas = leer_piezas()
    perf = leer_perforaciones()
    orientar(piezas, leer_cajas_fcstd())

    supuestos = []
    materiales = sorted({(r["material"], r["grosor"]) for r in piezas})
    if materiales != [(MATERIAL, 15.0)]:
        raise SystemExit(f"Materiales no previstos en el modelo: {materiales}")

    # ---------- piezas para el corte (h = sentido 2440 de la lámina; w = sentido 1830)
    items = []
    for r in piezas:
        veta = r["codigo"].startswith(PREFIJOS_VETA)
        if veta:
            if r["eje_grosor"] == "Z":
                raise SystemExit(f"{r['codigo']}: pieza horizontal con veta vertical")
            alto = r["dz"]
            otro = [lado(r, e) for e in "XY" if e != r["eje_grosor"]][0]
            r["alto_veta"] = alto
            items.append({"codigo": r["codigo"], "w": otro, "h": alto, "rota": False, "veta": True})
        else:
            r["alto_veta"] = None
            items.append({"codigo": r["codigo"], "w": r["ancho"], "h": r["largo"], "rota": True, "veta": False})
    laminas, heur = optimizar(items, W, H, kerf)
    area_piezas = sum(i["w"] * i["h"] for i in items)
    area_lams = len(laminas) * W * H
    aprov = area_piezas / area_lams
    colocadas = [p[0]["codigo"] for l in laminas for p in l.puestas]
    assert sorted(colocadas) == sorted(r["codigo"] for r in piezas), "piezas perdidas en el empaque"

    # ---------- canto
    filas_canto, canto_mm = [], 0.0
    for r in piezas:
        tr, desc = tramos_canto(r)
        if tr:
            filas_canto.append((r["codigo"], desc, tr, sum(tr)))
            canto_mm += sum(tr)
    canto_m = canto_mm / 1000
    can = cat[CANTO]
    margen_canto = can.get("margen_desperdicio") or cfg.get("margen_canto")
    if margen_canto is None:
        canto_compra = math.ceil(canto_m)
        supuestos.append(f"Margen de desperdicio de `{CANTO}`: no está en config ni en catálogo. Se entrega el neto "
                         f"({num(canto_m, 3)} m) redondeado al metro entero ({canto_compra} m) porque se vende por metro. "
                         "Margen PENDIENTE: el usuario decide cuánto más comprar (recortes en las esquinas y al empalmar).")
    else:
        canto_compra = math.ceil(canto_m * (1 + float(margen_canto)))

    # ---------- conteos de perforaciones
    cuenta = Counter(p["tipo"] for p in perf)
    tapas = Counter(p["pieza"] for p in perf if p["pieza"] in PIEZAS_TAPA and p["tipo"].startswith("TOR-"))
    n_tapas = sum(tapas.values())
    # verificaciones contra diseno §6
    n_man_fre = sum(1 for p in perf if p["tipo"] == "MAN-192" and p["pieza"].startswith("FRE-"))
    assert n_man_fre == 2 * CANT_DISENO["MAN-192"], "MAN-192: perforaciones en frentes != 2 por manija"
    assert cuenta["TUE-516"] == CANT_DISENO["TUE-516"], "TUE-516 distinto del diseño"
    assert cuenta["ANCLAJE"] == 2, "anclajes distinto de 2"

    # ---------- BOM
    bom = []   # dicts

    def linea(rubro, codigo, cant_nec, unidad_nec, nota="", en_total=True, cant_compra=None, precio=None,
              unidad_compra=None, descripcion=None):
        it = cat.get(codigo, {})
        if precio is None:
            precio = it.get("precio_cop", it.get("precio_cop_m"))
        if isinstance(precio, str):
            precio = None
        sub = None if precio is None or cant_compra is None else precio * cant_compra
        bom.append({
            "rubro": rubro, "codigo": codigo, "descripcion": descripcion or it.get("descripcion", ""),
            "cant_necesaria": cant_nec, "unidad_necesaria": unidad_nec,
            "cant_compra": P if cant_compra is None else cant_compra, "unidad_compra": unidad_compra or unidad_nec,
            "precio_unit": precio, "subtotal": sub, "en_total": en_total and sub is not None,
            "fecha_precio": it.get("_fecha", ""), "proveedor": it.get("proveedor", ""),
            "sku": it.get("sku_proveedor", ""), "fuente": it.get("fuente", ""), "nota": nota,
        })

    def por_paquete(codigo, cantidad):
        upaq = cat[codigo].get("unidades_paquete")
        if not isinstance(upaq, int):
            return None, None
        return math.ceil(cantidad / upaq), upaq

    nota_tab = f"{num(aprov * 100, 1)} % de aprovechamiento; kerf {num(kerf, 0)} mm"
    if tab["_coment_precio"]:
        nota_tab += f"; precio {tab['_coment_precio']}"
    linea("Tableros", MATERIAL, len(piezas), "piezas", nota_tab, cant_compra=len(laminas),
          unidad_compra=f"láminas {num(W, 0)} x {num(H, 0)}")
    linea("Canto", CANTO, round(canto_m, 3), "m",
          f"neto según diseno §9; margen PENDIENTE; {can.get('stock', '')}; pegante preaplicado: "
          f"{can.get('pegante_preaplicado', P)}", cant_compra=canto_compra, unidad_compra="m")
    linea("Herrajes", "COR-350-CL", CANT_DISENO["COR-350-CL"], "pares", "incluye 12 tornillos por par (catálogo)",
          cant_compra=CANT_DISENO["COR-350-CL"], unidad_compra="pares")
    linea("Herrajes", "MAN-192", CANT_DISENO["MAN-192"], "und",
          f"incluye 2 tornillos por manija (catálogo); cada tornillo cruza delantera + frente "
          f"({cuenta['MAN-192']} perforaciones: 2 en el frente y 2 en la delantera por manija). Largo PENDIENTE (>= 30 + rosca)",
          cant_compra=CANT_DISENO["MAN-192"], unidad_compra="und")
    for cod in ("NIV-516", "TUE-516"):
        n, upaq = por_paquete(cod, CANT_DISENO[cod])
        linea("Herrajes", cod, CANT_DISENO[cod], "und", f"paquete de {upaq}; se compran {n * upaq} und",
              cant_compra=n, unidad_compra=f"paq. x{upaq}")
    for cod in ("TOR-AGL-7x158", "TOR-AGL-6x1"):
        n, upaq = por_paquete(cod, cuenta[cod])
        nota = f"{cuenta[cod]} perforaciones en planos-perforaciones.csv; paquete de {upaq}; se compran {n * upaq} und"
        if cod == "TOR-AGL-7x158":
            nota += "; hay presentación de 100 y 400 sin precio en catálogo (PENDIENTE cotizar, podría salir más barato)"
        else:
            nota += "; precio por confirmar en tienda (catálogo)"
        linea("Tornillería", cod, cuenta[cod], "und", nota, cant_compra=n, unidad_compra=f"paq. x{upaq}")

    def subtotal_variante(var):
        return sum(cat[c]["precio_cop"] * por_paquete(c, q)[0] for c, q in var)

    sub_a, sub_b = subtotal_variante(ANCLAJE_A), subtotal_variante(ANCLAJE_B)
    usar_a = sub_a >= sub_b
    for var, nombre, txt in ((ANCLAJE_A, "A", "muro hueco"), (ANCLAJE_B, "B", "concreto o macizo")):
        for cod, q in var:
            n, upaq = por_paquete(cod, q)
            elegida = (nombre == "A") == usar_a
            nota = (f"Variante {nombre} ({txt}); paquete de {upaq}; "
                    + ("SUMADA en el total (la más cara; muro sin confirmar)" if elegida
                       else "NO sumada (alternativa más barata)"))
            linea("Anclaje al muro", cod, q, "und", nota, en_total=elegida, cant_compra=n,
                  unidad_compra=f"paq. x{upaq}")
    peg = cat["PEG-CARPINCOL-1KG"]
    linea("Pegante", "PEG-CARPINCOL-1KG", 1, "und",
          f"para las capas de SEP; precio {peg['_coment_precio']}; apto melamina: {peg.get('apto_melamina', P)}",
          cant_compra=1, unidad_compra="botella 1 kg")
    tap = cat["TAP-OLMO-12"]
    upaq = tap.get("unidades_paquete")
    det = ", ".join(f"{k} {v}" for k, v in sorted(tapas.items()))
    linea("Tapatornillos", "TAP-OLMO-12", n_tapas, "und",
          f"PROPUESTA: 1 por cabeza en caras vistas ({det}); unidades por paquete {upaq} en catálogo; "
          f"precio de catálogo {cop(tap['precio_cop'])} por presentación de contenido desconocido: NO sumado",
          cant_compra=None, precio=None, unidad_compra="paq. (contenido PENDIENTE)")
    bom.append({"rubro": "Calza", "codigo": "CALZA-MDF15", "descripcion":
                "Tiras de MDF 15 (~15 x 150) cortadas en obra del material del usuario (diseno §6)",
                "cant_necesaria": "3 o 4", "unidad_necesaria": "tiras", "cant_compra": 0, "unidad_compra": "(no se compra)",
                "precio_unit": 0, "subtotal": 0, "en_total": True, "fecha_precio": "", "proveedor": "usuario",
                "sku": "", "fuente": "diseno.md §6", "nota": "costo 0, no se compra"})
    bom.append({"rubro": "Servicio de corte", "codigo": "CORTE-PROVEEDOR", "descripcion":
                f"Corte de las {len(laminas)} láminas por el proveedor (config: corte_por_proveedor)",
                "cant_necesaria": len(piezas), "unidad_necesaria": "piezas", "cant_compra": P,
                "unidad_compra": "", "precio_unit": None, "subtotal": None, "en_total": False,
                "fecha_precio": "", "proveedor": tab["proveedor"], "sku": "", "fuente": "",
                "nota": "precio del servicio no está en catálogo: PENDIENTE"})

    total = sum(b["subtotal"] for b in bom if b["en_total"])
    rubros = OrderedDict()
    for b in bom:
        rubros.setdefault(b["rubro"], [0, False])
        if b["en_total"]:
            rubros[b["rubro"]][0] += b["subtotal"]
        elif b["subtotal"] is None and b["cant_compra"] != 0:
            rubros[b["rubro"]][1] = True
    normal_tab = precio_normal(tab["_coment_precio"])
    normal_peg = precio_normal(peg["_coment_precio"])
    total_normal = total
    if normal_tab:
        total_normal += (normal_tab - tab["precio_cop"]) * len(laminas)
    if normal_peg:
        total_normal += normal_peg - peg["precio_cop"]

    # ---------- salidas
    SAL.mkdir(exist_ok=True)
    escribir_csv(bom)
    pngs = dibujar(laminas, W, H)
    xlsx_ok = escribir_xlsx(bom, piezas, laminas, filas_canto, rubros, total, W, H)
    escribir_md(locals())
    # ---------- verificación final
    assert len(piezas) == 77, f"se esperaban 77 piezas, hay {len(piezas)}"
    print(f"Piezas: {len(piezas)} | láminas: {len(laminas)} | aprovechamiento {aprov:.1%} | "
          f"canto neto {canto_m:.3f} m | total {cop(total)} {moneda} | heurística: {heur}")
    if not xlsx_ok:
        print("openpyxl no está instalado: no se generó bom.xlsx (pip install openpyxl)")


def escribir_csv(bom):
    campos = ["rubro", "codigo", "descripcion", "cant_necesaria", "unidad_necesaria", "cant_compra",
              "unidad_compra", "precio_unit", "subtotal", "en_total", "fecha_precio", "proveedor", "sku",
              "fuente", "nota"]
    with open(SAL / "bom.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f)
        w.writerow(["rubro", "codigo", "descripcion", "cant_necesaria", "unidad_necesaria", "cant_compra",
                    "unidad_compra", "precio_unit_cop", "subtotal_cop", "en_total", "fecha_precio",
                    "proveedor", "sku", "fuente", "nota"])
        for b in bom:
            fila = []
            for c in campos:
                v = b[c]
                if c in ("precio_unit", "subtotal") and v is None:
                    v = P
                if c == "en_total":
                    v = "si" if v else "no"
                fila.append(v)
            w.writerow(fila)


COLORES = {"FRE": "#d9a066", "REL": "#c98b4f", "FON": "#b5793f", "LAT": "#e0b07a", "TEC": "#9fc5e8",
           "PIS": "#9fc5e8", "DIV": "#a4c2a8", "TAC": "#cccccc", "SEP": "#bbbbbb", "CAJ": "#f2e6c9"}


def dibujar(laminas, W, H):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from matplotlib.patches import Rectangle
    except ImportError:
        avisar("matplotlib no está instalado: no se generan los diagramas PNG")
        return []
    rutas = []
    for n, lam in enumerate(laminas, 1):
        fig, ax = plt.subplots(figsize=(8.27, 11.0))
        ax.add_patch(Rectangle((0, 0), W, H, fill=False, lw=2, ec="black"))
        for it, x, y, w, h, rot in lam.puestas:
            col = COLORES.get(it["codigo"][:3], "#eeeeee")
            ax.add_patch(Rectangle((x, y), w, h, fc=col, ec="black", lw=0.8,
                                   hatch="||" if it["veta"] else None))
            fs = 7 if min(w, h) > 120 else 5.5
            giro = 90 if h > w * 1.6 and w < 200 else 0
            ax.text(x + w / 2, y + h / 2, f"{it['codigo']}\n{mm(w)} x {mm(h)}" + ("\nveta ↕" if it["veta"] else ""),
                    ha="center", va="center", fontsize=fs, rotation=giro,
                    bbox=dict(fc="white", ec="none", alpha=0.75, pad=0.8))
        ax.set_xlim(-60, W + 60)
        ax.set_ylim(-60, H + 60)
        ax.set_aspect("equal")
        ax.set_xlabel(f"{mm(W)} mm")
        ax.set_ylabel(f"{mm(H)} mm (sentido supuesto de la veta de la lámina)")
        ap = sum(p[3] * p[4] for p in lam.puestas) / (W * H)
        ax.set_title(f"Lámina {n} de {len(laminas)} – {MATERIAL} {mm(W)} x {mm(H)}\n"
                     f"{len(lam.puestas)} piezas, aprovechamiento {num(ap * 100, 1)} %. Rayado = veta fija (PROPUESTA)",
                     fontsize=10)
        ax.annotate("", xy=(W + 35, H * 0.75), xytext=(W + 35, H * 0.25),
                    arrowprops=dict(arrowstyle="<->", lw=1.2))
        ax.text(W + 45, H / 2, "veta", rotation=90, va="center", fontsize=8)
        fig.tight_layout()
        ruta = SAL / f"despiece-lamina-{n}.png"
        fig.savefig(ruta, dpi=150)
        plt.close(fig)
        rutas.append(ruta.name)
    return rutas


def escribir_xlsx(bom, piezas, laminas, filas_canto, rubros, total, W, H):
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Font
    except ImportError:
        avisar("openpyxl no está instalado: no se genera bom.xlsx")
        return False
    wb = Workbook()
    ws = wb.active
    ws.title = "BOM"
    cab = ["Rubro", "Código", "Descripción", "Cant. necesaria", "Unidad", "Cant. a comprar", "Unidad de compra",
           "Precio unit. COP", "Subtotal COP", "En total", "Fecha precio", "Proveedor", "SKU", "Fuente", "Nota"]
    ws.append(cab)
    for b in bom:
        ws.append([b["rubro"], b["codigo"], b["descripcion"], b["cant_necesaria"], b["unidad_necesaria"],
                   b["cant_compra"], b["unidad_compra"], P if b["precio_unit"] is None else b["precio_unit"],
                   P if b["subtotal"] is None else b["subtotal"], "sí" if b["en_total"] else "no",
                   b["fecha_precio"], b["proveedor"], b["sku"], b["fuente"], b["nota"]])
    ws.append([])
    for r, (v, pend) in rubros.items():
        ws.append(["Subtotal", r, "", "", "", "", "", "", v, "", "", "", "", "", "con PENDIENTE" if pend else ""])
    ws.append(["TOTAL", "", "con precios conocidos", "", "", "", "", "", total])
    for c in ws[1]:
        c.font = Font(bold=True)

    ws2 = wb.create_sheet("Piezas")
    ws2.append(["Código", "Material", "Largo", "Ancho", "Grosor", "Veta", "Alto (sentido veta)"])
    for r in piezas:
        ws2.append([r["codigo"], r["material"], r["largo"], r["ancho"], r["grosor"],
                    "fija vertical (PROPUESTA)" if r["alto_veta"] else "puede rotar", r["alto_veta"]])
    ws3 = wb.create_sheet("Cortes")
    ws3.append(["Lámina", "Código", f"Medida en {W:.0f} (mm)", f"Medida en {H:.0f} (mm)", "x (mm)", "y (mm)",
                "Veta", "Girada"])
    for n, lam in enumerate(laminas, 1):
        for it, x, y, w, h, rot in lam.puestas:
            ws3.append([n, it["codigo"], w, h, round(x, 1), round(y, 1), "fija" if it["veta"] else "libre",
                        "sí" if rot else "no"])
    ws4 = wb.create_sheet("Canto")
    ws4.append(["Código", "Regla (diseno §9)", "Tramos (mm)", "Total (mm)"])
    for c, d, tr, s in filas_canto:
        ws4.append([c, d, " + ".join(mm(t) for t in tr), s])
    ws4.append(["TOTAL", "", "", sum(f[3] for f in filas_canto)])
    for hoja in wb.worksheets:
        for col in hoja.columns:
            ancho = max(len(str(c.value)) if c.value is not None else 0 for c in col)
            hoja.column_dimensions[col[0].column_letter].width = min(max(10, ancho + 2), 60)
    wb.save(SAL / "bom.xlsx")
    return True


def escribir_md(v):
    piezas, laminas, bom, W, H, kerf = v["piezas"], v["laminas"], v["bom"], v["W"], v["H"], v["kerf"]
    tab, cat = v["tab"], v["cat"]
    L = []
    a = L.append
    a("# Lista de materiales y despiece: Cajonera bajo barra (`cajonera-barra-cocina`)")
    a("")
    a(f"Generado el {date.today().isoformat()} por `modelo/lista_materiales.py` desde `salidas/piezas-modelo.csv` "
      "(77 tableros del modelo), `salidas/planos-perforaciones.csv`, el `.FCStd` (orientación de cada pieza), "
      "`config/proyecto.yaml` y `catalogos/`. Unidades: mm. Moneda: COP.")
    a("")
    a("## Resumen")
    a("")
    a(f"- Tablero `{MATERIAL}` ({tab['descripcion']}), lámina {mm(W)} x {mm(H)}: **{len(laminas)} láminas**, "
      f"aprovechamiento **{num(v['aprov'] * 100, 1)} %** ({num(v['area_piezas'] / 1e6, 3)} m² de piezas en "
      f"{num(v['area_lams'] / 1e6, 3)} m²), kerf {num(kerf, 0)} mm.")
    a(f"- Canto `{CANTO}`: **{num(v['canto_m'], 3)} m netos**; se compran {v['canto_compra']} m (margen PENDIENTE).")
    a(f"- **Total estimado con precios conocidos: {cop(v['total'])} COP** (anclaje con la variante "
      f"{'A, muro hueco' if v['usar_a'] else 'B, concreto'}, la más cara). Sin promociones: {cop(v['total_normal'])} COP.")
    a("- Sin precio (no sumados): tapatornillos `TAP-OLMO-12`, servicio de corte del proveedor.")
    a("")

    # Materiales
    a("## Lista de materiales")
    a("")
    a("| Rubro | Código | Descripción | Necesario | Compra | Precio unit. | Subtotal | Nota |")
    a("|---|---|---|---|---|---|---|---|")
    for b in bom:
        nec = f"{num(b['cant_necesaria'], 3) if isinstance(b['cant_necesaria'], float) else b['cant_necesaria']} {b['unidad_necesaria']}"
        comp = f"{b['cant_compra']} {b['unidad_compra']}"
        pu = P if b["precio_unit"] is None else cop(b["precio_unit"])
        st = P if b["subtotal"] is None else cop(b["subtotal"]) + ("" if b["en_total"] else " (no sumado)")
        a(f"| {b['rubro']} | `{b['codigo']}` | {b['descripcion']} | {nec} | {comp} | {pu} | {st} | {b['nota']} |")
    a("")
    a("## Costo estimado por rubro")
    a("")
    a("| Rubro | Subtotal COP | Observación |")
    a("|---|---|---|")
    for r, (val, pend) in v["rubros"].items():
        a(f"| {r} | {P if pend and not val else cop(val)} | {'precio PENDIENTE, no sumado' if pend else ''} |")
    a(f"| **Total** | **{cop(v['total'])}** | con precios conocidos |")
    a("")
    fechas = sorted({(b['fecha_precio'], cat[b['codigo']]['_archivo']) for b in bom if b['codigo'] in cat})
    a("Fecha de los precios (encabezado de cada catálogo, Homecenter Colombia): "
      + "; ".join(f"`{arch}` {f}" for f, arch in fechas) + ". Los precios pueden cambiar.")
    a(f"- **Promoción del tablero:** {cop(tab['precio_cop'])} por lámina ({tab['_coment_precio']}). "
      f"Después del 2026-12-03 el tablero sube a {cop(precio_normal(tab['_coment_precio']))} "
      f"(+{cop((precio_normal(tab['_coment_precio']) - tab['precio_cop']) * len(laminas))} por {len(laminas)} láminas).")
    peg = cat["PEG-CARPINCOL-1KG"]
    a(f"- El pegante `PEG-CARPINCOL-1KG` también está en oferta ({peg['_coment_precio']}).")
    a(f"- Total a precio normal (sin las dos promociones): {cop(v['total_normal'])} COP.")
    a(f"- Anclaje: variante A (muro hueco: 2 `CHZ-COL-516x2` + 2 `TOR-MAD-12x312`) = {cop(v['sub_a'])}; "
      f"variante B (concreto: 2 `CHZ-14x278`) = {cop(v['sub_b'])}. El total usa la "
      f"{'A' if v['usar_a'] else 'B'} porque es la más cara y el muro no está confirmado.")
    a("")

    # Despiece
    a("## Despiece de tablero (piezas iguales agrupadas)")
    a("")
    a(f"Todas las piezas son `{MATERIAL}`, grosor 15. Medidas = caja envolvente del modelo (largo x ancho). "
      "Veta: **PROPUESTA** de veta vertical (en el sentido del alto del mueble) para las piezas vistas FRE, REL, FON y LAT; "
      "en ellas \"alto\" es la medida que va en el sentido de la veta. El resto puede girar en la lámina.")
    a("")
    grupos = OrderedDict()
    for r in piezas:
        clave = (r["largo"], r["ancho"], r["alto_veta"])
        grupos.setdefault(clave, []).append(r["codigo"])
    a("| Cant. | Códigos | Largo | Ancho | Grosor | Veta | Alto (sentido veta) |")
    a("|---|---|---|---|---|---|---|")
    for (lg, an, av), cods in sorted(grupos.items(), key=lambda g: (-g[0][0] * g[0][1], g[1][0])):
        a(f"| {len(cods)} | {', '.join(cods)} | {mm(lg)} | {mm(an)} | 15 | "
          f"{'vertical (PROPUESTA)' if av else 'libre'} | {mm(av) if av else '-'} |")
    a(f"| **{len(piezas)}** | | | | | | |")
    a("")

    a("## Optimización del corte")
    a("")
    a(f"- Lámina del catálogo: {mm(W)} x {mm(H)} ({tab['_archivo']}). Kerf: {num(kerf, 0)} mm (`config/proyecto.yaml`).")
    a("- Método: **guillotina** (cada corte atraviesa de lado a lado el trozo que se corta, como en una "
      "escuadradora o seccionadora). Cada pieza se coloca en la esquina de un rectángulo libre y el sobrante se "
      "divide en dos rectángulos con un corte recto; entre pieza y sobrante se descuentan los 4 mm del kerf.")
    a(f"- Se probaron 5 órdenes de piezas (decreciente), 3 reglas de elección de hueco y 4 reglas de división "
      f"(60 combinaciones) y se eligió la de menos láminas y, a igualdad, la que deja el sobrante más grande en la "
      f"última lámina. Ganó: {v['heur']}.")
    a(f"- Sentido de la veta de la lámina: se supone a lo largo de los {mm(H)} mm (el catálogo no lo indica; "
      "confirmar en la tienda). Las piezas con veta fija van con su alto en ese sentido.")
    a(f"- Área de piezas {num(v['area_piezas'] / 1e6, 3)} m²; {len(laminas) - 1} láminas darían "
      f"{num((len(laminas) - 1) * W * H / 1e6, 3)} m², así que {len(laminas)} es el mínimo posible por área. "
      "La última lámina queda casi libre (sobrante aprovechable o margen para recortes).")
    a("- No se descontó refilado de los bordes de fábrica (no está en config ni catálogo).")
    a("")
    for n, (lam, png) in enumerate(zip(laminas, v["pngs"] or [None] * len(laminas)), 1):
        ap = sum(p[3] * p[4] for p in lam.puestas) / (W * H)
        a(f"### Lámina {n}: {len(lam.puestas)} piezas, aprovechamiento {num(ap * 100, 1)} %")
        a("")
        if png:
            a(f"![Lámina {n}]({png})")
            a("")
            a(f"[Diagrama de la lámina {n}]({png})")
            a("")
    a("## Tabla de cortes para el proveedor")
    a("")
    a(f"Por lámina. \"Medida en {mm(H)}\" va en el sentido del largo de la lámina (veta supuesta). Posición x, y = "
      "esquina inferior izquierda de la pieza en el diagrama. Kerf 4 mm. El proveedor no cantea (lo hace el usuario): "
      "cortar a la medida exacta, el canto de 0,45 mm no se descuenta (diseno §9).")
    a("")
    a(f"| Lámina | Código | Medida en {mm(W)} | Medida en {mm(H)} | x | y | Veta |")
    a("|---|---|---|---|---|---|---|")
    for n, lam in enumerate(laminas, 1):
        for it, x, y, w, h, rot in sorted(lam.puestas, key=lambda p: (p[1], p[2])):
            a(f"| {n} | {it['codigo']} | {mm(w)} | {mm(h)} | {mm(x)} | {mm(y)} | "
              f"{'fija ↕ (PROPUESTA)' if it['veta'] else 'libre'} |")
    a("")
    a("Resumen para pedir el corte (medida en el sentido de la veta primero para las piezas de veta fija):")
    a("")
    a("| Cant. | Medida (mm) | Veta | Códigos |")
    a("|---|---|---|---|")
    res = OrderedDict()
    for lam in laminas:
        for it, x, y, w, h, rot in lam.puestas:
            k = (h, w, it["veta"]) if it["veta"] else (max(w, h), min(w, h), False)
            res.setdefault(k, []).append(it["codigo"])
    for (d1, d2, ve), cods in sorted(res.items(), key=lambda g: (-g[0][0], -g[0][1])):
        a(f"| {len(cods)} | {mm(d1)} x {mm(d2)} | {'veta en ' + mm(d1) + ' (PROPUESTA)' if ve else 'libre'} | "
          f"{', '.join(sorted(cods))} |")
    a("")

    a(f"## Canto `{CANTO}` (diseno §9)")
    a("")
    a("| Código | Regla | Tramos (mm) | Total (mm) |")
    a("|---|---|---|---|")
    for c, d, tr, s in v["filas_canto"]:
        a(f"| {c} | {d} | {' + '.join(mm(t) for t in tr)} | {mm(s)} |")
    a(f"| **Total** | | | **{mm(v['canto_mm'])} mm = {num(v['canto_m'], 3)} m** |")
    a("")
    a("Sin canto (diseno §9): TAC-04..06, SEP y los fondos de cajón (CAJ-nn-PI). Canto delantero de LAT y DIV = lado vertical "
      "(Z); de TEC y PIS = lado en X. Canto superior de costados de cajón = lado en Y; de delantera y trasera = lado en X "
      "(orientación leída del `.FCStd`).")
    a("")
    a("## Tapatornillos `TAP-OLMO-12` (PROPUESTA)")
    a("")
    a("Una tapa por cabeza de tornillo en caras vistas, contadas en `planos-perforaciones.csv`:")
    a("")
    for k, n in sorted(v["tapas"].items()):
        a(f"- {k}: {n}")
    a(f"- **Total: {v['n_tapas']} und.** Unidades por paquete PENDIENTE en el catálogo; no se suma al costo.")
    a("")

    a("## Comprobaciones")
    a("")
    cods_csv = sorted(r["codigo"] for r in piezas)
    cods_desp = sorted(p[0]["codigo"] for l in laminas for p in l.puestas)
    a(f"- Piezas en el despiece: {len(cods_desp)} (esperadas 77): {'OK' if len(cods_desp) == 77 else 'ERROR'}.")
    a(f"- Códigos del despiece = códigos de `piezas-modelo.csv`: {'OK' if cods_desp == cods_csv else 'ERROR'}; "
      f"sin repetidos: {'OK' if len(set(cods_desp)) == len(cods_desp) else 'ERROR'}.")
    a("- Medidas de `piezas-modelo.csv` = cajas del `.FCStd` (largo, ancho, grosor): OK (el script se detiene si no).")
    c = v["cuenta"]
    a(f"- Perforaciones: TOR-AGL-7x158 = {c['TOR-AGL-7x158']}, TOR-AGL-6x1 = {c['TOR-AGL-6x1']}, "
      f"MAN-192 = {c['MAN-192']} (2 en el frente y 2 en la delantera por manija), TUE-516 = {c['TUE-516']}, ANCLAJE = {c['ANCLAJE']}.")
    a("")

    a("## Supuestos y pendientes")
    a("")
    pend = [
        "**Veta (PROPUESTA, confirmar):** vertical en FRE, REL, FON y LAT; el resto gira libremente. Si se cambia, "
        "hay que volver a correr el script (puede cambiar el número de láminas).",
        f"**Sentido de la veta en la lámina:** supuesto a lo largo de los {mm(H)} mm. No está en el catálogo; confirmar "
        "en la tienda antes de pedir el corte.",
        "**Refilado de bordes de fábrica:** no está en config ni catálogo; el despiece usa la lámina completa. "
        "Preguntar al proveedor si refila y cuánto; si lo hace, volver a optimizar.",
        "**El despiece depende de `alto_casco` = 810, provisional** (diseno §5): antes de cortar se mide el rango real "
        "de `NIV-516` con `TUE-516`. Si cambia H, regenerar el modelo, `piezas-modelo.csv` y esta lista.",
        "`tolerancia_general` ±1 mm, \"posiblemente\", por confirmar con el proveedor.",
    ] + v["supuestos"] + [
        f"`{CANTO}`: sin stock al 2026-11-28; pegante preaplicado PENDIENTE (si no trae, falta el pegamento de canto, "
        "que no está en catálogo); comparar el tono con el tablero.",
        f"**`TAP-OLMO-12` (PROPUESTA):** {v['n_tapas']} und (1 por cabeza en REL-01, REL-03, FON-01 lado sala y cara "
        "exterior de LAT-01). Unidades por paquete PENDIENTE en el catálogo, así que no se calcula cuántos paquetes ni "
        "se suma el costo.",
        "**Servicio de corte del proveedor:** precio no está en catálogo, PENDIENTE (no sumado).",
        "**Anclaje al muro:** tipo de muro sin confirmar. El total incluye la variante más cara "
        f"({'A, muro hueco' if v['usar_a'] else 'B, concreto'}). Ver pendientes de broca, carga y tornillo en `catalogos/uniones.yaml`.",
        "`TOR-AGL-7x158`: se cotizó en paquetes de 10 (único precio del catálogo). Las presentaciones de 100 y 400 "
        "no tienen precio en el catálogo; podrían salir más baratas.",
        "`TOR-AGL-6x1` y chazos: precio \"confirmar en tienda\" según el catálogo.",
        "Tornillos de manija (2 por `MAN-192`) y de correderas (12 por par de `COR-350-CL`): incluidos según el catálogo, "
        "no se compran aparte.",
        "Calza: tiras de MDF 15 del usuario cortadas en obra, costo 0.",
        "Precios: tablero del 2026-11-22; herrajes y uniones del 2026-11-28 (algunos ítems de uniones agregados el "
        "2026-11-29). Promociones del tablero y del pegante válidas hasta el 2026-12-03.",
    ]
    for p_ in pend:
        a(f"- {p_}")
    a("")
    (SAL / "despiece.md").write_text("\n".join(L), encoding="utf-8")


if __name__ == "__main__":
    main()
