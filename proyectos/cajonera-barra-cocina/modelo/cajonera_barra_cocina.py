"""Modelo FreeCAD paramétrico de la cajonera bajo barra (`cajonera-barra-cocina`).

Uso (Windows):
  "C:\\Program Files\\FreeCAD 1.1\\bin\\freecadcmd.exe" cajonera_barra_cocina.py
Genera, junto a este archivo, cajonera-barra-cocina.FCStd y ../salidas/cajonera-barra-cocina.step.

Ejes (mm): X = ancho, de izquierda a derecha visto DESDE LA COCINA: pared en X = 0,
extremo libre de la barra en X = 1550 (la pata queda a la derecha vista desde la cocina).
Y = fondo, desde el canto del granito del lado cocina (los cajones abren hacia -Y).
Nota: en brief.md "extremo izquierdo" / "pared de la derecha" están vistos desde la sala.
Z = alto, desde el piso.

Todos los parámetros están en PARAMETROS (abajo) y se copian a la hoja `Parametros` con alias.
Cada tablero es un Part::Box cuyas medidas y posición son expresiones que leen esas celdas:
si se cambia una celda en FreeCAD y se recalcula, el modelo se actualiza.
Herrajes y geometría de referencia van en grupos aparte, con EnBOM = False.
Fuentes: brief.md y diseno.md (aprobados 2026-11-28; rev. B aprobada 2026-11-29), catalogos/*.yaml, config/proyecto.yaml.
Valores marcados PROPUESTA son decisiones de modelado que no están en esos archivos (ver README).
"""
import os
import re
import sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, "..", "..", ".."))
sys.path.insert(0, os.path.join(RAIZ, "scripts", "freecad"))

import FreeCAD as App  # noqa: E402
import Part            # noqa: E402
import base            # noqa: E402  (scripts/freecad/base.py)

V = App.Vector
ID = "cajonera-barra-cocina"
MATERIAL = "MDP-RH-OLMO-15"

# --------------------------------------------------------------------------- PARÁMETROS
# (alias, valor o fórmula con otros alias, unidad, fuente). Orden = orden de cálculo.
PARAMETROS = [
    # Espacio (brief.md)
    ("ancho_espacio", "1550", "mm", "brief: ancho del extremo libre de la barra a la pared"),
    ("fondo_granito", "400", "mm", "brief: fondo total de la barra, canto a canto"),
    ("z_granito", "840", "mm", "brief: piso a cara inferior del granito"),
    ("esp_granito_visual", "20", "mm", "SOLO VISUAL: espesor del granito no dado; no se usa en ninguna medida"),
    ("pata_diam", "80", "mm", "brief: pata de acero Ø80"),
    ("pata_dist_extremo", "320", "mm", "brief: borde de la pata a 320 del extremo libre de la barra"),
    ("pata_x_ini", "ancho_espacio - pata_dist_extremo - pata_diam", "mm", "borde de la pata del lado pared (1150)"),
    ("pata_y_ini", "150", "mm", "brief: 150 de la pata al canto lado cocina"),
    # Tablero y holguras (catálogo / diseño)
    ("esp", "15", "mm", "catalogos/tableros.yaml MDP-RH-OLMO-15 grosor_mm"),
    ("retranqueo", "5", "mm", "brief/diseno §7.1: frentes y trasera 5 mm; extremo libre = s (diseno, por confirmar)"),
    ("alto_casco", "810", "mm", "diseno §5: H = 810 (rango de NIV-516 ESTIMADO 15-38; verificar con pieza real)"),
    ("altura_niveladores", "25", "mm", "diseno: casco a ~25 del piso; acuñado a 30"),
    ("niv_min", "15", "mm", "catalogos/herrajes.yaml NIV-516 rango_regulacion_mm (ESTIMADO, extremo conservador)"),
    ("niv_max", "38", "mm", "catalogos/herrajes.yaml NIV-516 rango_regulacion_mm (ESTIMADO, deja 8-10 de rosca)"),
    ("esp_frente", "esp", "mm", "diseno §2: frente sobrepuesto 15"),
    ("holgura_frente", "2", "mm", "diseno §2: holgura frente-casco 2"),
    ("junta", "3", "mm", "diseno §5: juntas 3 mm (>= tolerancia ±1)"),
    ("holgura_pata", "10", "mm", "diseno §1: 10 mm a cada lado de la pata"),
    ("margen_pared_frente", "80", "mm", "usuario 2026-11-29: pared -> borde del frente MD-B, 80 en todas las filas "
     "(manija del horno arriba y de un gabinete abajo; incluye ~10 de holgura)"),
    # Casco: derivados
    ("y_frente", "retranqueo", "mm", "cara exterior de frentes"),
    ("y_casco", "retranqueo + esp_frente + holgura_frente", "mm", "canto delantero del casco (22)"),
    ("y_trasera", "fondo_granito - retranqueo", "mm", "cara trasera (395)"),
    ("y_fon", "y_trasera - esp", "mm", "cara interior de la trasera (380)"),
    ("prof_lateral", "y_fon - y_casco", "mm", "fondo de costados (358): la trasera única va sobrepuesta a sus cantos"),
    ("prof_interior", "y_fon - y_casco", "mm", "fondo de techo/piso/divisor (358)"),
    ("z_casco", "altura_niveladores", "mm", "cara inferior del casco"),
    ("z_tope", "z_casco + alto_casco", "mm", "cara superior del casco (835)"),
    ("x_md", "margen_pared_frente - junta / 2", "mm", "inicio MD, lado pared (78,5)"),
    ("x_md_fin", "pata_x_ini - holgura_pata", "mm", "fin MD, lado pata (1140)"),
    ("x_mi", "pata_x_ini + pata_diam + holgura_pata", "mm", "inicio MI, lado pata (1240)"),
    ("x_mi_fin", "ancho_espacio - retranqueo", "mm", "fin MI, extremo libre (1545)"),
    ("ancho_mi", "x_mi_fin - x_mi", "mm", "ancho MI (305)"),
    ("ancho_md", "x_md_fin - x_md", "mm", "ancho MD (1061,5)"),
    ("int_mi", "ancho_mi - 2 * esp", "mm", "ancho interior MI (275)"),
    ("int_md", "ancho_md - 2 * esp", "mm", "ancho interior MD (1031,5)"),
    ("vano_mda", "542.5", "mm", "vano MD-A (olla) igual al diseño aprobado; solo se angosta MD-B (usuario 2026-11-29)"),
    ("vano_mdb", "int_md - esp - vano_mda", "mm", "vano MD-B, junto a la pared (474)"),
    ("x_div", "x_md + esp + vano_mdb", "mm", "cara izq. de DIV-01 (descentrado)"),
    ("alto_div", "alto_casco - 2 * esp", "mm", "alto DIV-01 entre TEC-02 y PIS-02 (780)"),
    # Frentes (diseno §3)
    ("alto_fila2", "243", "mm", "diseno §3: fila 2 = 243"),
    ("alto_fila3", "243", "mm", "diseno §3: fila 3 = 243"),
    ("alto_fila1", "alto_casco - alto_fila2 - alto_fila3 - 3 * junta", "mm",
     "diseno §3: fila 1 = resto (315); junta de 3 arriba para no rozar el granito al acuñar (revisión 2026-11-29, usuario)"),
    ("z_fila3", "z_casco", "mm", "base fila 3"),
    ("z_fila2", "z_fila3 + alto_fila3 + junta", "mm", "base fila 2 (271)"),
    ("z_fila1", "z_fila2 + alto_fila2 + junta", "mm", "base fila 1 (517)"),
    ("ancho_fre_mi", "ancho_mi - junta", "mm", "frente MI (302), 1,5 de revelado por lado"),
    ("x_fre_mi", "x_mi + junta / 2", "mm", "inicio frente MI"),
    ("ancho_fre_mda", "vano_mda + 1.5 * esp - junta", "mm", "frente MD-A (562), junta centrada en DIV-01"),
    ("ancho_fre_mdb", "vano_mdb + 1.5 * esp - junta", "mm", "frente MD-B (493,5)"),
    ("x_fre_mdb", "x_md + junta / 2", "mm", "inicio frente MD-B (80 = margen a la pared)"),
    ("x_fre_mda", "x_md_fin - junta / 2 - ancho_fre_mda", "mm", "inicio frente MD-A (lado pata)"),
    # Rellenos zona de la pata
    ("x_rel1", "x_fre_mda + ancho_fre_mda + junta", "mm", "REL-01 entre frentes, junta 3 a cada lado"),
    ("ancho_rel1", "x_fre_mi - junta - x_rel1", "mm", "ancho REL-01 (97)"),
    ("x_rel3", "junta", "mm", "PROPUESTA: REL-03 a 3 de la pared (ajustar en obra si el muro no está a plomo)"),
    ("ancho_rel3", "x_fre_mdb - junta - x_rel3", "mm", "REL-03 tapa del hueco a la pared (usuario 2026-11-29), junta 3 con FRE-01..03 (74)"),
    ("ancho_fon", "x_mi_fin - x_rel3", "mm", "FON-01 trasera única (usuario 2026-11-29): de la pared (3) al extremo libre (1542)"),
    ("ancho_taco", "50", "mm", "PROPUESTA: taco de retazo 15 x 50"),
    # Separador de anclaje al muro (antivuelco de respaldo, usuario 2026-11-29)
    ("sep_capas", "5", "u", "PROPUESTA: 5 capas de retazo de 15 pegadas y atornilladas (75)"),
    ("sep_fondo", "150", "mm", "PROPUESTA: fondo del separador (Y), caben 2 anclajes en la capa del muro"),
    ("sep_alto", "200", "mm", "Opción A de la 2.ª revisión (usuario 2026-11-29): alto 200, chazos uno sobre otro"),
    ("sep_y", "y_fon - 5 - sep_fondo", "mm", "Opción A (usuario 2026-11-29): atrás, junto a FON-01 (Y 225-375): más brazo contra el vuelco"),
    ("sep_z", "z_tope - esp - 5 - sep_alto", "mm", "arriba, bajo el nivel de TEC-02 (615-815); por encima de los rieles de la fila 1"),
    ("calza_sep", "x_md - sep_capas * esp", "mm", "calza en obra entre SEP-05 y LAT-04 (3,5); absorbe muro fuera de plomo"),
    ("largo_taco", "alto_div", "mm", "PROPUESTA: taco de alto interior (780)"),
    # Correderas y cajones (catalogos/herrajes.yaml COR-350-CL)
    ("largo_corredera", "350", "mm", "COR-350-CL largo_mm"),
    ("descuento_corredera", "27", "mm", "COR-350-CL descuento_vano_total_mm"),
    ("esp_corredera", "descuento_corredera / 2", "mm", "13,5 por lado"),
    ("alto_corredera", "45", "mm", "COR-350-CL alto_riel_mm (nombre 45X350mm)"),
    ("largo_cajon", "largo_corredera", "mm", "diseno §6: largo cajón 350"),
    ("alto_lado_f1", "270", "mm", "diseno §3: alto interior ~270 (fila 1)"),
    ("alto_lado_f23", "195", "mm", "diseno §3: alto interior ~195 (filas 2 y 3)"),
    ("holgura_cajon_v", "10", "mm", "PROPUESTA: holgura vertical mínima del cajón a techo/piso"),
    ("y_cajon", "y_frente + esp_frente", "mm", "delantera del cajón contra el dorso del frente (20)"),
    ("ancho_caj_mi", "int_mi - descuento_corredera", "mm", "cajón MI (248)"),
    ("ancho_caj_mda", "vano_mda - descuento_corredera", "mm", "cajón MD-A (515,5)"),
    ("ancho_caj_mdb", "vano_mdb - descuento_corredera", "mm", "cajón MD-B (447)"),
    ("z_caj_f1", "z_tope - esp - holgura_cajon_v - alto_lado_f1 - esp", "mm", "base cajón fila 1 (10 bajo TEC)"),
    ("z_caj_f2", "z_fila2 + holgura_cajon_v", "mm", "base cajón fila 2"),
    ("z_caj_f3", "z_casco + esp + holgura_cajon_v", "mm", "base cajón fila 3 (10 sobre PIS)"),
    # Manijas (catalogos/herrajes.yaml MAN-192)
    ("cc_manija", "192", "mm", "MAN-192 distancia_entre_tornillos_mm (largo total PENDIENTE)"),
    ("dist_manija_borde", "40", "mm", "PROPUESTA: eje de la manija a 40 del borde superior del frente"),
    # Niveladores (catalogos/herrajes.yaml NIV-516)
    ("diam_niv", "40", "mm", "NIV-516 diametro_base_mm"),
    ("inset_niv", "40", "mm", "PROPUESTA: centro del nivelador a 40 del canto delantero/trasero del casco"),
    ("inset_niv_x", "70", "mm", "centro del nivelador a 70 del costado (usuario 2026-11-29, revisión de planos A3: "
     "la tuerca TUE-516 queda lejos del tornillo LAT -> PIS)"),
    ("x_niv_div", "x_div + esp + inset_niv", "mm",
     "NIV-09/10 corridos al lado MD-A de DIV-01 (usuario 2026-11-29, revisión 2 N2): la rosca no pincha su canto"),
]

# Representación de herrajes no publicada en catálogo: solo visual, no se usa en medidas.
MANIJA_VISUAL = dict(diam_barra=12, diam_poste=8, largo_poste=25)
# Olla a presión ref. L29690 (diseno §7.2): "44 x 24 x 24 cm" -> envolvente 440 x 240 x 240.
OLLA = dict(largo=440, diam=240, alto=240)


def calcular(params):
    vals = {}
    for alias, expr, _, _ in params:
        vals[alias] = eval(expr, {"__builtins__": {}}, dict(vals))
    return vals


VALS = calcular(PARAMETROS)
_IDENT = re.compile(r"\b([A-Za-z_][A-Za-z0-9_]*)\b")


def a_expr(expr):
    """'x_md + esp' -> 'Parametros.x_md + Parametros.esp' (solo alias conocidos)."""
    return _IDENT.sub(lambda m: f"Parametros.{m.group(1)}" if m.group(1) in VALS else m.group(1), str(expr))


def ev(expr):
    return eval(str(expr), {"__builtins__": {}}, dict(VALS))


# --------------------------------------------------------------------------- CONSTRUCCIÓN
def _props(obj, codigo, categoria, material, grosor, en_bom, catalogo="", nota=""):
    obj.Label = codigo
    for nombre, tipo, valor in (("Material", "App::PropertyString", material),
                                ("Grosor", "App::PropertyString", str(grosor)),
                                ("Categoria", "App::PropertyString", categoria),
                                ("CodigoCatalogo", "App::PropertyString", catalogo),
                                ("Nota", "App::PropertyString", nota),
                                ("EnBOM", "App::PropertyBool", en_bom)):
        obj.addProperty(tipo, nombre, "Mueble")
        setattr(obj, nombre, valor)


def caja(doc, grupo, codigo, x, y, z, dx, dy, dz, categoria="pieza", material=MATERIAL, grosor="esp",
         en_bom=True, catalogo="", nota=""):
    """Part::Box paramétrico: cada medida/posición es una expresión de la hoja Parametros."""
    obj = doc.addObject("Part::Box", codigo.replace("-", "_"))
    for prop, e in (("Length", dx), ("Width", dy), ("Height", dz),
                    ("Placement.Base.x", x), ("Placement.Base.y", y), ("Placement.Base.z", z)):
        obj.setExpression(prop, a_expr(e))
    _props(obj, codigo, categoria, material, ev(grosor) if grosor else "", en_bom, catalogo, nota)
    grupo.addObject(obj)
    return obj


def cilindro_z(doc, grupo, codigo, cx, cy, z, diam, alto, categoria, material="", en_bom=False, catalogo="", nota=""):
    obj = doc.addObject("Part::Cylinder", codigo.replace("-", "_"))
    for prop, e in (("Radius", f"({diam}) / 2"), ("Height", alto),
                    ("Placement.Base.x", cx), ("Placement.Base.y", cy), ("Placement.Base.z", z)):
        obj.setExpression(prop, a_expr(e))
    _props(obj, codigo, categoria, material, "", en_bom, catalogo, nota)
    grupo.addObject(obj)
    return obj


def manija(doc, grupo, codigo, xc, z_eje):
    """Representación visual MAN-192: barra Ø12 de largo cc 192 + 2 postes Ø8 hasta la cara del frente.
    Part::Feature (no paramétrico en la hoja): se regenera al correr el script."""
    m = MANIJA_VISUAL
    y0 = VALS["y_frente"]
    y_eje = y0 - m["largo_poste"] - m["diam_barra"] / 2
    cc = VALS["cc_manija"]
    sol = Part.makeCylinder(m["diam_barra"] / 2, cc, V(xc - cc / 2, y_eje, z_eje), V(1, 0, 0))
    for dx in (-cc / 2, cc / 2):
        sol = sol.fuse(Part.makeCylinder(m["diam_poste"] / 2, y0 - y_eje, V(xc + dx, y_eje, z_eje), V(0, 1, 0)))
    obj = doc.addObject("Part::Feature", codigo.replace("-", "_"))
    obj.Shape = sol.removeSplitter().Solids[0]
    _props(obj, codigo, "herraje", "acero 201 mate (MAN-192)", "", False, "MAN-192",
           "representación: largo total y diámetro no publicados")
    grupo.addObject(obj)
    return obj


# Columnas de cajones, de izquierda a derecha vistas desde la cocina:
# (nombre, x inicio del vano, ancho del vano, ancho cajón, x frente, ancho frente)
COLUMNAS = [
    ("MD-B", "x_md + esp", "vano_mdb", "ancho_caj_mdb", "x_fre_mdb", "ancho_fre_mdb"),
    ("MD-A", "x_div + esp", "vano_mda", "ancho_caj_mda", "x_fre_mda", "ancho_fre_mda"),
    ("MI", "x_mi + esp", "int_mi", "ancho_caj_mi", "x_fre_mi", "ancho_fre_mi"),
]
# Filas de arriba a abajo: (fila, z frente, alto frente, z cajón, alto costado de cajón)
FILAS = [
    (1, "z_fila1", "alto_fila1", "z_caj_f1", "alto_lado_f1"),
    (2, "z_fila2", "alto_fila2", "z_caj_f2", "alto_lado_f23"),
    (3, "z_fila3", "alto_fila3", "z_caj_f3", "alto_lado_f23"),
]


def mapa_cajones():
    """n -> (columna, fila). Vistas desde la cocina, de izq. a der.: FRE/CAJ-01..03 MD-B (pared),
    04..06 MD-A (pata), 07..09 MI (extremo libre); en cada columna de arriba a abajo."""
    out = {}
    n = 1
    for col in COLUMNAS:
        for fila in FILAS:
            out[n] = (col, fila)
            n += 1
    return out


def construir():
    doc, hoja = base.nuevo_documento(ID.replace("-", "_"))
    hoja.set("A1", "alias"); hoja.set("B1", "valor"); hoja.set("C1", "unidad"); hoja.set("D1", "fuente / nota")
    for i, (alias, expr, unidad, fuente) in enumerate(PARAMETROS, start=2):
        hoja.set(f"A{i}", alias)
        es_numero = re.fullmatch(r"-?\d+(\.\d+)?", expr) is not None
        hoja.set(f"B{i}", expr if es_numero else "=" + expr)
        hoja.setAlias(f"B{i}", alias)
        hoja.set(f"C{i}", unidad)
        hoja.set(f"D{i}", "'" + fuente)
    doc.recompute()

    G = {}
    for nombre in ("Casco_MI", "Casco_MD", "Rellenos", "Frentes", "Cajones", "Herrajes", "Referencia"):
        G[nombre] = doc.addObject("App::DocumentObjectGroup", nombre)
        G[nombre].Label = nombre

    # Casco MI y MD. LAT-02 y LAT-03 son los costados junto a la pata; LAT-01 el del extremo libre, LAT-04 el de la pared.
    for mod, x0, x1, ancho, lat_izq, lat_der, n_mod, nota_izq, nota_der in (
            ("MI", "x_mi", "x_mi_fin", "int_mi", 2, 1, 1, "costado MI junto a la pata", "costado MI del extremo libre"),
            ("MD", "x_md", "x_md_fin", "int_md", 4, 3, 2, "costado MD junto a la pared", "costado MD junto a la pata")):
        g = G[f"Casco_{mod}"]
        caja(doc, g, f"LAT-{lat_izq:02d}", x0, "y_casco", "z_casco", "esp", "prof_lateral", "alto_casco",
             nota=nota_izq)
        caja(doc, g, f"LAT-{lat_der:02d}", f"{x1} - esp", "y_casco", "z_casco", "esp", "prof_lateral", "alto_casco",
             nota=nota_der)
        caja(doc, g, f"TEC-{n_mod:02d}", f"{x0} + esp", "y_casco", "z_tope - esp", ancho, "prof_interior", "esp",
             nota=f"techo {mod}")
        caja(doc, g, f"PIS-{n_mod:02d}", f"{x0} + esp", "y_casco", "z_casco", ancho, "prof_interior", "esp",
             nota=f"piso {mod}; lleva tuercas TUE-516")
    caja(doc, G["Casco_MD"], "DIV-01", "x_div", "y_casco", "z_casco + esp", "esp", "prof_interior", "alto_div",
         nota="divisor central MD")

    # Rellenos de la zona de la pata y tacos de fijación
    g = G["Rellenos"]
    caja(doc, g, "REL-01", "x_rel1", "y_frente", "z_casco", "ancho_rel1", "esp_frente", "alto_casco",
         nota="tapa lado cocina, en el plano de los frentes")
    caja(doc, G["Casco_MD"], "FON-01", "x_rel3", "y_fon", "z_casco", "ancho_fon", "esp", "alto_casco",
         nota="trasera única a la vista (lado sala), sobrepuesta a los cantos de MD y MI; tapa la zona de la pata "
              "y el hueco a la pared; se atornilla al final, con los módulos ya nivelados")
    caja(doc, g, "TAC-01", "x_md_fin", "y_frente + esp_frente", "z_casco + esp", "esp", "ancho_taco", "largo_taco",
         nota="taco de retazo en LAT-03 para REL-01")
    caja(doc, g, "TAC-02", "x_mi - esp", "y_frente + esp_frente", "z_casco + esp", "esp", "ancho_taco", "largo_taco",
         nota="taco de retazo en LAT-02 para REL-01")
    caja(doc, g, "REL-03", "x_rel3", "y_frente", "z_casco", "ancho_rel3", "esp_frente", "alto_casco",
         nota="tapa del hueco junto a la pared (lado cocina), en el plano de los frentes")
    ga = doc.addObject("App::DocumentObjectGroup", "Anclaje")
    ga.Label = "Anclaje"
    for k in range(1, int(VALS["sep_capas"]) + 1):
        caja(doc, ga, f"SEP-{k:02d}", f"{k - 1} * esp", "sep_y", "sep_z", "esp", "sep_fondo", "sep_alto",
             nota=("capa contra el muro, 2 anclajes uno sobre otro (~130 entre ejes): CHZ-COL-516x2 + TOR-MAD-12x312 "
                   "si el muro es hueco, CHZ-14x278 si es concreto o macizo" if k == 1 else
                   "capa de retazo pegada (PEG-CARPINCOL-1KG, melamina lijada) y atornillada a SEP-01 con TOR-AGL-6x1 "
                   "(el 7x1-5/8 llegaría al muro)" if k == 2 else
                   "capa de retazo pegada (PEG-CARPINCOL-1KG, melamina lijada) y atornillada a la anterior con TOR-AGL-7x158")
             + ("; LAT-04 se atornilla a ella desde dentro del cajón MD-B con TOR-AGL-7x158 (con calza)"
                if k == int(VALS["sep_capas"]) else ""))
    caja(doc, g, "TAC-03", "x_md - esp", "y_frente + esp_frente", "z_casco + esp", "esp", "ancho_taco", "largo_taco",
         nota="taco de retazo en LAT-04 para REL-03")
    # Segunda capa de cada taco (taco doble de 30): el tornillo de REL queda a 13,5 del canto visto
    # (usuario 2026-11-29, revisión de planos A2). Pegada y atornillada a la primera capa.
    for k, x, capa1 in ((4, "x_md_fin + esp", "TAC-01"), (5, "x_mi - 2 * esp", "TAC-02"), (6, "x_md - 2 * esp", "TAC-03")):
        caja(doc, g, f"TAC-{k:02d}", x, "y_frente + esp_frente", "z_casco + esp", "esp", "ancho_taco", "largo_taco",
             nota=f"segunda capa del taco {capa1} (taco doble 30), pegada y atornillada a {capa1}")

    # Frentes, cajones, correderas y manijas
    for n, (col, fila) in mapa_cajones().items():
        cnom, xv, av, ac, xf, af = col
        nf, zf, hf, zc, hl = fila
        ref = f"{cnom} fila {nf}"
        caja(doc, G["Frentes"], f"FRE-{n:02d}", xf, "y_frente", zf, af, "esp_frente", hf, nota=ref)
        gc = doc.addObject("App::DocumentObjectGroup", f"CAJ_{n:02d}")
        gc.Label = f"CAJ-{n:02d}"
        G["Cajones"].addObject(gc)
        xc = f"{xv} + esp_corredera"
        caja(doc, gc, f"CAJ-{n:02d}-CI", xc, "y_cajon", f"{zc} + esp", "esp", "largo_cajon", hl,
             nota=f"costado izq. cajón {ref}")
        caja(doc, gc, f"CAJ-{n:02d}-CD", f"{xc} + {ac} - esp", "y_cajon", f"{zc} + esp", "esp", "largo_cajon", hl,
             nota=f"costado der. cajón {ref}")
        caja(doc, gc, f"CAJ-{n:02d}-DE", f"{xc} + esp", "y_cajon", f"{zc} + esp", f"{ac} - 2 * esp", "esp", hl,
             nota=f"delantera interior cajón {ref}")
        caja(doc, gc, f"CAJ-{n:02d}-TR", f"{xc} + esp", "y_cajon + largo_cajon - esp", f"{zc} + esp",
             f"{ac} - 2 * esp", "esp", hl, nota=f"trasera cajón {ref}")
        caja(doc, gc, f"CAJ-{n:02d}-PI", xc, "y_cajon", zc, ac, "largo_cajon", "esp",
             nota=f"fondo cajón {ref}, atornillado por debajo")
        for lado, xs in (("I", xv), ("D", f"{xv} + {av} - esp_corredera")):
            caja(doc, G["Herrajes"], f"COR-{n:02d}-{lado}", xs, "y_cajon", f"{zc} + esp", "esp_corredera",
                 "largo_corredera", "alto_corredera", categoria="herraje", material="acero zincado",
                 grosor=None, en_bom=False, catalogo="COR-350-CL", nota="representación envolvente 13,5 x 45 x 350")
        manija(doc, G["Herrajes"], f"MAN-{n:02d}", ev(xf) + ev(af) / 2, ev(zf) + ev(hf) - VALS["dist_manija_borde"])

    # Niveladores NIV-516 (envolvente Ø40 de piso a casco)
    pos = [("x_mi + inset_niv_x", "y_casco + inset_niv"), ("x_mi_fin - inset_niv_x", "y_casco + inset_niv"),
           ("x_mi + inset_niv_x", "y_trasera - inset_niv"), ("x_mi_fin - inset_niv_x", "y_trasera - inset_niv"),
           ("x_md + inset_niv_x", "y_casco + inset_niv"), ("x_md_fin - inset_niv_x", "y_casco + inset_niv"),
           ("x_md + inset_niv_x", "y_trasera - inset_niv"), ("x_md_fin - inset_niv_x", "y_trasera - inset_niv"),
           ("x_niv_div", "y_casco + inset_niv"), ("x_niv_div", "y_trasera - inset_niv")]
    for k, (cx, cy) in enumerate(pos, 1):
        cilindro_z(doc, G["Herrajes"], f"NIV-{k:02d}", cx, cy, "0", "diam_niv", "altura_niveladores", "herraje",
                   "polietileno / acero (NIV-516)", catalogo="NIV-516",
                   nota="envolvente: base Ø40 hasta la cara inferior del casco")

    # Referencias (no son piezas)
    cilindro_z(doc, G["Referencia"], "PATA-REF", "pata_x_ini + pata_diam / 2", "pata_y_ini + pata_diam / 2", "0",
               "pata_diam", "z_granito", "referencia", "acero inoxidable (existente)", nota="pata existente de la barra")
    caja(doc, G["Referencia"], "GRANITO-REF", "0", "0", "z_granito", "ancho_espacio", "fondo_granito",
         "esp_granito_visual", categoria="referencia", material="granito (existente)", grosor=None, en_bom=False,
         nota="espesor solo visual")
    # Olla en el cajón CAJ-04 (MD-A fila 1): envolvente 440 x 240 x 240, mango hacia el costado (X)
    xi = ev("x_div + esp + esp_corredera + esp")
    yi = ev("y_cajon + esp")
    ai, fi = ev("ancho_caj_mda - 2 * esp"), ev("largo_cajon - 2 * esp")
    olla = doc.addObject("Part::Feature", "OLLA_REF")
    olla.Shape = Part.makeBox(OLLA["largo"], OLLA["diam"], OLLA["alto"],
                              V(xi + (ai - OLLA["largo"]) / 2, yi + (fi - OLLA["diam"]) / 2, ev("z_caj_f1 + esp")))
    _props(olla, "OLLA-REF", "referencia", "", "", False, "", "olla L29690, envolvente 440 x 240 x 240 en CAJ-04")
    G["Referencia"].addObject(olla)

    doc.recompute()
    return doc


# --------------------------------------------------------------------------- VERIFICACIONES
def solidos(doc):
    return [o for o in doc.Objects if o.isDerivedFrom("Part::Feature")]


def obj(doc, label):
    return doc.getObjectsByLabel(label)[0]


def dims(o):
    bb = o.Shape.BoundBox
    return round(bb.XLength, 2), round(bb.YLength, 2), round(bb.ZLength, 2)


def verificaciones(doc):
    r = []

    def chk(ok, txt):
        r.append((bool(ok), txt))

    def medida(label, esperado):
        d = dims(obj(doc, label))
        chk(all(abs(a - b) < 1e-6 for a, b in zip(d, esperado)), f"{label} X×Y×Z = {d} (diseño {esperado})")

    # Medidas vs diseno.md §6 (X, Y, Z)
    for lab in ("LAT-01", "LAT-02", "LAT-03", "LAT-04"):
        medida(lab, (15, 358, 810))
    for lab, a in (("TEC-01", 275), ("PIS-01", 275), ("TEC-02", 1031.5), ("PIS-02", 1031.5)):
        medida(lab, (a, 358, 15))
    medida("DIV-01", (15, 358, 780))
    medida("FON-01", (1542, 15, 810))
    for n, (col, fila) in mapa_cajones().items():
        af = {"MI": 302, "MD-A": 562, "MD-B": 493.5}[col[0]]
        hf = {1: 315, 2: 243, 3: 243}[fila[0]]
        medida(f"FRE-{n:02d}", (af, 15, hf))
        ac = {"MI": 248, "MD-A": 515.5, "MD-B": 447}[col[0]]
        hl = 270 if fila[0] == 1 else 195
        medida(f"CAJ-{n:02d}-PI", (ac, 350, 15))
        medida(f"CAJ-{n:02d}-CI", (15, 350, hl))
        medida(f"CAJ-{n:02d}-DE", (ac - 30, 15, hl))
    chk(True, f"REL-01 {dims(obj(doc, 'REL-01'))} (INFORMATIVO)")
    sep = [obj(doc, f"SEP-{k:02d}").Shape.BoundBox for k in range(1, int(VALS["sep_capas"]) + 1)]
    calza = VALS["x_md"] - max(b.XMax for b in sep)
    rieles = [o.Shape.BoundBox for o in solidos(doc) if o.Label.startswith("COR-0") and o.Label.endswith("-I")
              and o.Label[4:6] in ("01", "02", "03")]
    zr = max(b.ZMax for b in rieles if b.ZMax < VALS["z_tope"])
    chk(abs(min(b.XMin for b in sep)) < 1e-6 and 0 <= calza <= 5,
        f"Separador SEP-01..{len(sep):02d}: del muro (X 0) a {max(b.XMax for b in sep):.1f}; calza {calza:.1f} hasta LAT-04")
    chk(min(b.ZMin for b in sep) > zr,
        f"Tornillos LAT-04 -> SEP por encima del riel más alto de MD-B (Z {zr:.0f}); SEP en Z "
        f"{min(b.ZMin for b in sep):.0f}-{max(b.ZMax for b in sep):.0f}")
    zfre = max(obj(doc, f"FRE-{n:02d}").Shape.BoundBox.ZMax for n in (1, 4, 7))
    acunar = VALS["z_granito"] - VALS["z_tope"]
    chk(zfre + acunar < VALS["z_granito"],
        f"Frentes fila 1 acuñados: canto a {zfre + acunar:.1f}, {VALS['z_granito'] - zfre - acunar:.1f} mm bajo el granito")
    chk(VALS["niv_min"] <= VALS["altura_niveladores"] and VALS["altura_niveladores"] + acunar <= VALS["niv_max"],
        f"Niveladores: {VALS['altura_niveladores']:.0f} al montar y {VALS['altura_niveladores'] + acunar:.0f} acuñado, "
        f"dentro del rango estimado {VALS['niv_min']:.0f}-{VALS['niv_max']:.0f}")
    bd = obj(doc, "DIV-01").Shape.BoundBox
    bajo = [f"NIV-{k:02d}" for k in range(1, 11)
            if bd.XMin - VALS["diam_niv"] / 2 < obj(doc, f"NIV-{k:02d}").Shape.BoundBox.Center.x
            < bd.XMax + VALS["diam_niv"] / 2]
    chk(not bajo, "Ningún nivelador bajo DIV-01 (la rosca no pincha su canto)" + (f": {bajo}" if bajo else ""))

    piezas = [o for o in solidos(doc) if o.Categoria == "pieza"]
    mueble = [o for o in solidos(doc) if o.Categoria in ("pieza", "herraje")]
    sin_manijas = [o for o in mueble if o.CodigoCatalogo != "MAN-192"]
    bb = piezas[0].Shape.BoundBox
    for o in piezas[1:]:
        bb.add(o.Shape.BoundBox)
    chk(abs(VALS["ancho_espacio"] - bb.XMax - 5) < 1e-6,
        f"Retranqueo extremo libre: X max tableros = {bb.XMax:.1f} (1545 = 1550 - 5)")
    chk(abs(bb.YMin - 5) < 1e-6, f"Retranqueo frente: Y min tableros = {bb.YMin:.1f} (5)")
    chk(abs(bb.YMax - 395) < 1e-6, f"Retranqueo trasero: Y max tableros = {bb.YMax:.1f} (395 = 400 - 5)")
    xfre = min(o.Shape.BoundBox.XMin for o in piezas if o.Label.startswith("FRE-"))
    chk(abs(xfre - VALS["margen_pared_frente"]) < 1e-6,
        f"Pared -> borde del frente más cercano: {xfre:.1f} mm (80, manijas del horno/gabinete); "
        f"LAT-04 a {obj(doc, 'LAT-04').Shape.BoundBox.XMin:.1f}; REL-03 a {obj(doc, 'REL-03').Shape.BoundBox.XMin:.1f}")
    zmax = max(o.Shape.BoundBox.ZMax for o in mueble)
    chk(zmax < VALS["z_granito"], f"Holgura al granito con niveladores a 25: {VALS['z_granito'] - zmax:.1f} mm "
                                  f"(se cierra al acuñar, diseno §4)")
    ymin_man = min(o.Shape.BoundBox.YMin for o in mueble if o.CodigoCatalogo == "MAN-192")
    chk(True, f"Manijas sobresalen {-ymin_man:.1f} mm por delante del canto del granito (representación) (INFORMATIVO)")
    pata = obj(doc, "PATA-REF")
    dist = sorted((pata.Shape.distToShape(o.Shape)[0], o.Label) for o in sin_manijas)
    chk(dist[0][0] >= VALS["holgura_pata"] - 1e-6,
        "Holgura a la pata (mín.): " + ", ".join(f"{lab} {d:.1f}" for d, lab in dist[:6]))
    # Interior de cajones
    for nom, ac, hl in (("MI", VALS["ancho_caj_mi"], VALS["alto_lado_f1"]), ("MD-A", VALS["ancho_caj_mda"], VALS["alto_lado_f1"]),
                        ("MD-B", VALS["ancho_caj_mdb"], VALS["alto_lado_f1"])):
        chk(True, f"Interior cajón {nom}: {ac - 30:.1f} ancho × {VALS['largo_cajon'] - 30:.0f} fondo × "
                  f"{hl:.0f} (fila 1) / {VALS['alto_lado_f23']:.0f} (filas 2-3) (INFORMATIVO)")
    chk(VALS["prof_interior"] >= VALS["largo_corredera"], f"Fondo interior {VALS['prof_interior']} >= corredera 350")
    chk(VALS["y_fon"] - (VALS["y_cajon"] + VALS["largo_cajon"]) >= 0,
        f"Trasera de cajón a FON: {VALS['y_fon'] - VALS['y_cajon'] - VALS['largo_cajon']:.1f} mm")
    # Holguras verticales entre cajones de una columna
    for n0 in (1, 4, 7):
        cajas = []
        for n in (n0, n0 + 1, n0 + 2):
            zs = [obj(doc, f"CAJ-{n:02d}-{p}").Shape.BoundBox for p in ("PI", "CI")]
            cajas.append((zs[0].ZMin, zs[1].ZMax))
        tec, pis = VALS["z_tope"] - VALS["esp"], VALS["z_casco"] + VALS["esp"]
        gaps = [tec - cajas[0][1], cajas[0][0] - cajas[1][1], cajas[1][0] - cajas[2][1], cajas[2][0] - pis]
        chk(min(gaps) >= VALS["holgura_cajon_v"] - 1e-6,
            f"Columna CAJ-{n0:02d}..{n0 + 2:02d}: holguras verticales techo/c1/c2/c3/piso = "
            + ", ".join(f"{gp:.1f}" for gp in gaps))
    # Olla
    ai = VALS["ancho_caj_mda"] - 30
    fi = VALS["largo_cajon"] - 30
    hi = VALS["alto_lado_f1"]
    chk(OLLA["largo"] <= ai and OLLA["diam"] <= fi and OLLA["alto"] <= hi,
        f"Olla L29690 en CAJ-04: largo {OLLA['largo']} en {ai:.1f} (sobra {ai - OLLA['largo']:.1f}), "
        f"Ø{OLLA['diam']} en fondo {fi:.0f} (sobra {fi - OLLA['diam']:.0f}), alto {OLLA['alto']} en {hi:.0f} "
        f"(sobra {hi - OLLA['alto']:.0f}); techo a {VALS['z_tope'] - VALS['esp'] - (VALS['z_caj_f1'] + VALS['esp'] + OLLA['alto']):.0f} sobre la olla")
    o = obj(doc, "OLLA-REF")
    choque = sum(o.Shape.common(p.Shape).Volume for p in mueble if p.Shape.BoundBox.intersect(o.Shape.BoundBox))
    chk(choque < 1e-3, f"Olla sin interferencia con el mueble: {choque:.1f} mm3")
    for p in solidos(doc):
        if not p.Shape.isValid():
            chk(False, f"Sólido inválido {p.Label}")
    return r


def tabla_piezas(doc):
    filas = []
    for o in solidos(doc):
        if o.Categoria != "pieza":
            continue
        l, a, e = sorted(dims(o), reverse=True)
        filas.append((o.Label, l, a, e, o.Nota))
    return filas


if True:  # freecadcmd ejecuta el script directamente
    doc = construir()
    salidas = os.path.join(AQUI, "..", "salidas")
    os.makedirs(salidas, exist_ok=True)
    doc.saveAs(os.path.join(AQUI, f"{ID}.FCStd"))
    import Import
    exportar = [o for o in solidos(doc) if o.Label not in ("GRANITO-REF", "OLLA-REF")]
    Import.export(exportar, os.path.join(salidas, f"{ID}.step"))
    print("=== VERIFICACIONES ===")
    faltan = 0
    for ok, t in verificaciones(doc):
        faltan += 0 if ok else 1
        print("OK   " if ok else "FALTA", t)
    print(f"Verificaciones con FALTA: {faltan}")
    print("=== PIEZAS (largo x ancho x grosor, mm) ===")
    for f in tabla_piezas(doc):
        print(f"| {f[0]} | {f[1]:g} | {f[2]:g} | {f[3]:g} | {f[4]} |")
    print(f"Tableros: {len(tabla_piezas(doc))}; sólidos totales: {len(solidos(doc))}")
    print("Modelo guardado.")
