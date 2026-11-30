# Modelo de la cajonera bajo barra (`cajonera-barra-cocina`)

> Fase: modelo (`/modelado-freecad`). Fuentes: `brief.md` y `diseno.md` aprobados el 2026-11-28,
> `catalogos/*.yaml`, `config/proyecto.yaml`. FreeCAD 1.1.3 (`freecadcmd.exe`, verificado en el equipo).
> **Rev. B APROBADA por el usuario el 2026-11-29:** orientación corregida (el modelo estaba en espejo) y margen de 80 mm de la pared
> al frente, por las manijas del horno y de un gabinete. Ver `diseno.md` §7, puntos 7 y 8.

## Archivos
| Archivo | Qué es |
|---|---|
| `cajonera_barra_cocina.py` | Script paramétrico. Crea el modelo, lo guarda, exporta el STEP e imprime las verificaciones y la tabla de piezas. |
| `cajonera-barra-cocina.FCStd` | Modelo FreeCAD generado por el script. |
| `vista_previa.py` | Lee el `.FCStd` y dibuja las vistas PNG (matplotlib incluido en FreeCAD). |
| `../salidas/cajonera-barra-cocina.step` | STEP con 112 sólidos con nombre: piezas, herrajes y pata. No incluye el granito ni la olla. |
| `../salidas/vista-cocina.png` | Isométrica desde la cocina y alzado frontal con códigos. La olla va en rojo discontinuo. |
| `../salidas/vista-sala.png` | Isométrica desde la sala y alzado trasero con códigos. |
| `../salidas/vista-codigos.png` | Planta, ampliaciones y alzado con la ubicación de cada código de pieza. |
| `explotado.py` | Lee el `.FCStd` y genera la vista explotada: `../salidas/explotado.pdf` (4 hojas A3) y `explotado-1..4.png`. Direcciones en diseno §8. |
| `planos.py` | Lee el `.FCStd` y genera `../salidas/planos.pdf` (A3, ISO 128, primer diedro) y `planos-perforaciones.csv`. Reglas en diseno §9. |
| `lista_materiales.py` | Sin FreeCAD: `bom.csv`, `bom.xlsx`, `despiece.md` y diagramas de corte, desde `piezas-modelo.csv` y `planos-perforaciones.csv`. |
| `guia_pdf.py` | Convierte `../salidas/guia-montaje.md` en `guia-montaje.pdf` (A4) con Chrome/Edge sin interfaz. |

Comandos (Windows, desde esta carpeta):
```
"C:\Program Files\FreeCAD 1.1\bin\freecadcmd.exe" cajonera_barra_cocina.py
"C:\Program Files\FreeCAD 1.1\bin\freecadcmd.exe" ..\..\..\scripts\freecad\validar.py "<ruta absoluta>\cajonera-barra-cocina.FCStd"
"C:\Program Files\FreeCAD 1.1\bin\freecadcmd.exe" vista_previa.py
"C:\Program Files\FreeCAD 1.1\bin\freecadcmd.exe" explotado.py
```

## Cómo está armado el modelo
- **Hoja `Parametros`.** Lleva alias, valor o fórmula, unidad y fuente de cada parámetro.
  - Cada tablero es un `Part::Box` y sus medidas y posición son expresiones sobre esos alias.
  - Si se cambia una celda (por ejemplo `alto_casco`) y se recalcula, el modelo se actualiza. Se probó
    con `alto_casco` = 800: LAT pasa a 800, FRE fila 1 a 305 y TEC baja 10 (valor de antes de la rev. B; no se repitió la prueba), sin errores.
  - Las manijas y la olla son `Part::Feature`: se regeneran al volver a correr el script.
- **Grupos:** `Casco_MI`, `Casco_MD`, `Rellenos`, `Frentes`, `Cajones` (un subgrupo `CAJ-nn` por cajón), `Herrajes`, `Referencia`.
- **Propiedades de cada objeto:** `Material`, `Grosor`, `Categoria` (`pieza` / `herraje` / `referencia`), `CodigoCatalogo`, `Nota` y `EnBOM`.
  - Herrajes y referencias llevan `EnBOM = False`. `scripts/freecad/extraer_bom.py` ya los excluye: salen 77 tableros.
- **Ejes:** X de izquierda a derecha visto desde la cocina: pared en X = 0, extremo libre de la barra en X = 1550.
  Y desde el canto del granito del lado cocina (los cajones abren hacia −Y). Z desde el piso.
  En el brief, "extremo izquierdo" y "pared de la derecha" están vistos desde la sala.

## Parámetros principales (mm)
| Alias | Valor | Fuente |
|---|---|---|
| `ancho_espacio` / `fondo_granito` / `z_granito` | 1550 / 400 / 840 | brief |
| `pata_diam`, `pata_dist_extremo`, `pata_y_ini` | 80, 320, 150 | brief (pata: X 1150–1230, Y 150–230) |
| `margen_pared_frente` | 80 | usuario 2026-11-29: pared → borde del frente MD-B (manijas de horno y gabinete) |
| `vano_mda` | 542,5 | igual al diseño aprobado (columna de la olla); `vano_mdb` = resto = 474 |
| `esp` | 15 | `MDP-RH-OLMO-15` |
| `retranqueo` | 5 | brief / diseno §7.1 (extremo libre = s, por confirmar) |
| `alto_casco` | 810 | diseno §5, **provisional** |
| `altura_niveladores` | 25 | diseno (casco a ~25 del piso) |
| `holgura_frente` / `junta` | 2 / 3 | diseno §2 / §5 |
| `holgura_pata` | 10 | diseno §1 |
| `alto_fila2` / `alto_fila3` / `alto_fila1` | 243 / 243 / 315 (= resto, con junta de 3 arriba) | diseno §3 |
| `largo_corredera` / `descuento_corredera` / `alto_corredera` | 350 / 27 / 45 | `COR-350-CL` |
| `alto_lado_f1` / `alto_lado_f23` | 270 / 195 | diseno §3: alto interior ~270 / ~195 |
| `cc_manija` | 192 | `MAN-192` |
| `diam_niv` | 40 | `NIV-516` |
| `holgura_cajon_v`, `ancho_taco`, `largo_taco`, `dist_manija_borde`, `inset_niv` | 10, 50, 780, 40, 40 | **PROPUESTA** de modelado |

Derivados: canto del casco Y = 22, cara trasera Y = 395, cara interior de la trasera Y = 380, fondo interior 358.
MD de X 78,5 a 1140, DIV-01 en X 567,5–582,5, MI de X 1240 a 1545. Casco de Z 25 a 835.

## Correspondencia de frentes y cajones
FRE-nn y CAJ-nn usan el mismo número. Las columnas van de izquierda a derecha vistas desde la cocina
y en cada columna se numera de arriba a abajo.

| Columna (frente) | Fila 1 (Z 517–832) | Fila 2 (Z 271–514) | Fila 3 (Z 25–268) |
|---|---|---|---|
| MD-B, junto a la pared (X 80–573,5) | FRE/CAJ-01 | FRE/CAJ-02 | FRE/CAJ-03 |
| MD-A, junto a la pata (X 576,5–1138,5) | FRE/CAJ-04 (olla) | FRE/CAJ-05 | FRE/CAJ-06 |
| MI, extremo libre (X 1241,5–1543,5) | FRE/CAJ-07 | FRE/CAJ-08 | FRE/CAJ-09 |

Cada cajón tiene 5 piezas: `CAJ-nn-CI` (costado izq.), `-CD` (costado der.), `-DE` (delantera interior),
`-TR` (trasera) y `-PI` (fondo de 15 atornillado por debajo, del ancho del cajón × 350).

## Piezas (medidas leídas del modelo; largo × ancho × grosor, mm; todo `MDP-RH-OLMO-15`)
| Código | Cant. | Medida | Nota |
|---|---|---|---|
| LAT-01..04 | 4 | 810 × 358 × 15 | 01 MI extremo libre, 02 MI junto a la pata, 03 MD junto a la pata, 04 MD junto a la pared |
| TEC-01 / PIS-01 | 1 + 1 | 358 × 275 × 15 | techo y piso MI; PIS lleva tuercas `TUE-516` |
| TEC-02 / PIS-02 | 1 + 1 | 1031,5 × 358 × 15 | techo y piso MD |
| FON-01 | 1 | 1542 × 810 × 15 | trasera única a la vista (lado sala), X 3–1545, Y 380–395. Va sobrepuesta a los cantos traseros de MD y MI y tapa la zona de la pata y el hueco a la pared. Se atornilla al final, con los módulos ya nivelados |
| DIV-01 | 1 | 780 × 358 × 15 | divisor MD (descentrado: MD-B 474, MD-A 542,5) |
| REL-01 | 1 | 810 × 97 × 15 | tapa lado cocina, X 1141,5–1238,5, Y 5–20 |
| TAC-01, 02 | 2 | 780 × 50 × 15 | tacos de retazo en la cara exterior de LAT-03 (01) y LAT-02 (02), para REL-01 |
| REL-03 | 1 | 810 × 74 × 15 | tapa del hueco junto a la pared, lado cocina, X 3–77, Y 5–20 (junta 3 a la pared y a FRE-01..03; ajustar en obra) |
| TAC-03 | 1 | 780 × 50 × 15 | taco de retazo en la cara exterior de LAT-04, para REL-03 |
| TAC-04..06 | 3 | 780 × 50 × 15 | segunda capa de TAC-01..03 (taco doble 30, usuario 2026-11-29): el tornillo de REL queda a 13,5 del canto |
| SEP-01..05 | 5 | 200 × 150 × 15 | separador de anclaje al muro (grupo `Anclaje`), de retazo: X 0–75, Y 225–375, Z 615–815 (opción A de la 2.ª revisión, elegida por el usuario). SEP-01 al muro con 2 anclajes: CHZ-COL-516x2 + TOR-MAD-12x312 si el muro es hueco, CHZ-14x278 si es concreto o macizo; capas pegadas y atornilladas; LAT-04 a SEP-05 desde dentro con `TOR-AGL-7x158` y calza de 3,5 (tiras de MDF 15 del usuario cortadas en obra). Medidas PROPUESTA |
| FRE-01 | 1 | 493,5 × 315 × 15 | MD-B fila 1 |
| FRE-02, 03 | 2 | 493,5 × 243 × 15 | MD-B filas 2 y 3 |
| FRE-04 | 1 | 562 × 315 × 15 | MD-A fila 1 |
| FRE-05, 06 | 2 | 562 × 243 × 15 | MD-A filas 2 y 3 |
| FRE-07 | 1 | 315 × 302 × 15 | MI fila 1 |
| FRE-08, 09 | 2 | 302 × 243 × 15 | MI filas 2 y 3 |
| CAJ-01/04/07-CI/CD | 6 | 350 × 270 × 15 | costados, cajones de la fila 1 |
| CAJ-02/03/05/06/08/09-CI/CD | 12 | 350 × 195 × 15 | costados, cajones de las filas 2 y 3 |
| CAJ-01-DE/TR | 2 | 417 × 270 × 15 | delantera y trasera, MD-B fila 1 |
| CAJ-02/03-DE/TR | 4 | 417 × 195 × 15 | MD-B filas 2 y 3 |
| CAJ-04-DE/TR | 2 | 485,5 × 270 × 15 | MD-A fila 1 |
| CAJ-05/06-DE/TR | 4 | 485,5 × 195 × 15 | MD-A filas 2 y 3 |
| CAJ-07-DE/TR | 2 | 270 × 218 × 15 | MI fila 1 |
| CAJ-08/09-DE/TR | 4 | 218 × 195 × 15 | MI filas 2 y 3 |
| CAJ-01..03-PI | 3 | 447 × 350 × 15 | fondos MD-B |
| CAJ-04..06-PI | 3 | 515,5 × 350 × 15 | fondos MD-A |
| CAJ-07..09-PI | 3 | 350 × 248 × 15 | fondos MI |

Total: 77 tableros (117 sólidos con herrajes y referencias; validación: 0 errores).
`../salidas/vista-codigos.png` muestra en planta y en alzado dónde va cada código. Interior de cajón: MD-B 417 × 320; MD-A 485,5 × 320; MI 218 × 320.
Alto interior 270 en la fila 1 y 195 en las filas 2–3.

Herrajes modelados (grupo `Herrajes`, fuera de la lista de tableros):
- 18 rieles `COR-350-CL` (9 pares), como envolvente de 13,5 × 45 × 350.
- 9 manijas `MAN-192`, como representación.
- 10 niveladores `NIV-516`: 4 en MI y 6 en MD (2 de ellos bajo DIV-01), como envolvente Ø40 de Z 0 a 25.
  Ojo: si el piso tiene el perfil de transición bajo el mueble, revisar dónde caen.

Referencias (grupo `Referencia`): `PATA-REF` (Ø80, de piso a granito), `GRANITO-REF` y `OLLA-REF`.
`GRANITO-REF` tiene un espesor de 20 que es solo visual.

## Decisiones de modelado y diferencias con lo indicado
1. **REL-01 mide 97 de ancho y no ~130.** Va en el plano de los frentes (Y 5–20), así que con ~130
   chocaría con los frentes de MD-A (FRE-04..06) y de MI (FRE-07..09). Queda entre los frentes, con junta de 3 a cada lado (X 1141,5–1238,5).
   Se fija desde el frente al eje de los tacos dobles TAC-01+04 / TAC-02+05 con `TOR-AGL-7x158` y las cabezas se tapan con `TAP-OLMO-12`.
   Los tacos asoman 2 mm del canto del casco (Y 20–70) para que REL-01 apoye sobre ellos.
2. **Trasera única FON-01 (usuario 2026-11-29).** Reemplaza a FON-01/FON-02 embutidas y a REL-02 (y sus tacos).
   Va sobrepuesta a los cantos traseros, así que los costados bajan a 358 de fondo. Se atornilla al final y une los
   dos módulos (antivuelco, diseno §4); también fija la separación de 10 mm a la pata.
3. **El cajón va de Y 20 a 370, no de 22 a 372.** Así su delantera toca el dorso del frente (Y 20) y el frente se puede
   atornillar desde el cajón. La holgura de 2 mm queda entre el frente y el canto del casco, como dice el diseño.
   De la trasera del cajón a FON quedan 10 mm.
4. **Alto de los costados de cajón: 270 / 195.** Coincide con el "alto interior ~270 / ~195" de diseno §3, porque el fondo
   va por debajo. El alto total del cajón es 285 / 210. Las instrucciones decían "costado 285 / 210 con interior
   ≈270 / ≈195", pero con el fondo por debajo esas dos cosas se contradicen. Se siguió el diseño aprobado.
5. **Posición vertical de los cajones** (`holgura_cajon_v` = 10):
   - Fila 1: 10 por debajo de TEC.
   - Fila 2: 10 sobre la base de su frente.
   - Fila 3: 10 sobre PIS.
   - Holguras por columna (techo / c1-c2 / c2-c3 / piso): 10 / 34 / 21 / 10.

## Resultados de validación (2026-11-29, rev. B)
- `cajonera_barra_cocina.py`: **0 verificaciones con FALTA.**
  - Todas las medidas de diseno §6 coinciden.
  - Retranqueos: 5 al extremo libre (X máx. 1545), 5 al frente y 5 atrás (Y máx. 395). 80 de la pared a FRE-01..03.
  - Fondo interior 358 ≥ 350.
- `scripts/freecad/validar.py`: **117 piezas, 0 errores.** Todos los sólidos son válidos y no hay interferencias,
  incluida la pata, el granito y la olla.
- Prueba paramétrica: cambiar `alto_casco` en la hoja actualiza las piezas, sin objetos en error.

### Holguras (medidas en el modelo)
| Hacia | Valor | Detalle |
|---|---|---|
| Pata (Ø80) | **10,0** | LAT-02 y LAT-03 (mínimo) |
| | 25,0 | rieles de MI y MD-A |
| | 85,0 | TAC-01/02 |
| | 96,5 | niveladores más cercanos |
| | 130,0 | REL-01 |
| | 137,6 | frentes |
| Pared (X = 0) | **80,0** | al borde de FRE-01..03 (margen por las manijas del horno y del gabinete); LAT-04 a 78,5 |
| Granito (Z = 840) | **5,0** | con niveladores a 25. Diseno §4 prevé subir los niveladores hasta acuñar TEC contra el granito |
| Canto del granito, lado cocina | 5,0 | frentes y REL-01 en Y = 5 |
| | −32 | las manijas (representación) sobresalen 32 del canto del granito hacia la cocina |
| Canto del granito, lado sala | 5,0 | FON-01 en Y = 395 |

### Olla a presión L29690 en CAJ-04 (MD-A, fila 1, junto a la pata)
Se modeló como una envolvente de 440 × 240 × 240, con el mango hacia el costado (X):
- Largo: 440 en 485,5 de interior. Sobran 45,5 (22,75 por lado).
- Diámetro: 240 en 320 de fondo. Sobran 80.
- Alto: 240 en 270 de costado. Sobran 30.
- Con la olla en el fondo del cajón (Z 540), quedan 40 hasta TEC-02, así que pasa al abrir y cerrar.
- `OLLA-REF` no interfiere con ninguna pieza. **Cabe.**

## Supuestos y pendientes
- **Rango de regulación de `NIV-516`: ESTIMADO 15–38** (`niv_min`/`niv_max`, dato del usuario a partir de la ficha). Con
  `alto_casco` = 810 se usan 25 al montar y 30 acuñado. Hay que comprobarlo con una pieza y `TUE-516` antes de cortar.
  - La rosca de 35 sobresale sobre PIS: NIV-09/10 se corrieron al lado MD-A de DIV-01 (a 40 de su cara) para que no pinchen
    su canto (revisión 2, N2, aprobado por el usuario 2026-11-29).
- **Anclaje al muro (SEP-01..05, opción A):** tipo de muro sin confirmar (camino A). Carga, broca y espesor de fijación de
  `CHZ-COL-516x2` y `CHZ-14x278` sin publicar; largo real de `TOR-MAD-12x312` (3" o 3-1/2"); si el chazo de impacto trae puntilla;
  `apto_melamina` del pegante; número de tornillos LAT-04 → SEP (PROPUESTA: 4) y de FON-01.
  - Orden de montaje obligatorio: anclar SEP, meter los módulos, nivelar y acuñar, calzar, atornillar LAT-04 → SEP y,
    al final, FON-01.
  - Falta el diámetro de la brida de `TUE-516` y la broca. Puede limitar la posición de los niveladores
    (`inset_niv` = 40 es PROPUESTA).
- **Holgura superior.** El modelo deja 5 mm al granito (25 + 810 = 835). El brief hablaba de unos 10 mm y un alto máximo de
  ~830, pero diseno §4 usa esa holgura para acuñar. Hay que confirmarlo junto con el rango del nivelador.
- **Largo total de `MAN-192` PENDIENTE en catálogo.** La manija se representa con una barra de largo = cc 192
  y postes hasta el frente.
  - El diámetro de la barra (12), los postes (Ø8 × 25) y la salida de 37 desde el frente son solo visuales; no hay dato.
  - La altura del eje a 40 del borde superior del frente es PROPUESTA.
- **Olla:** "44 x 24 x 24 cm" se interpreta como largo con mango × diámetro × alto (diseno §7.2). Por confirmar.
- **`tolerancia_general` ±1 mm**, "posiblemente", por confirmar con el proveedor. Juntas de 3 mm ≥ ±1.
  - Separación de 100 entre módulos, fijada por los agujeros de FON-01.
    - Si el corte sale −1, la holgura a la pata baja a 9,5 por lado.
    - Si sale +1, los módulos se separan 1 mm, que se descuenta del margen de 80 a la pared o del retranqueo del extremo libre.
- **Retranqueo del extremo libre de la barra** = 5 (igual a s), por confirmar (diseno).
- **Holguras de 10 mm a la pata:** valores de diseño propuestos.
- **Rev. B (usuario 2026-11-29):** se angosta solo MD-B (MD-A conserva 542,5 para la olla) y el hueco de 80 mm
  a la pared se tapa con REL-03, en el plano de los frentes.
  - Falta confirmar que las manijas del horno y del gabinete quedan por delante del canto del granito (Y < 0),
    para que no choquen con REL-03, que está a 5 mm por dentro.
  - Lado sala: lo tapa FON-01, que llega hasta 3 mm de la pared.
  - X de REL-03 desde la pared (3 mm) es PROPUESTA.
- **Medidas PROPUESTA de modelado, no fijadas en el diseño:**
  - tacos TAC de 50 × 780 (de retazo);
  - holgura vertical de cajones de 10;
  - posición de los niveladores a 40 de los bordes;
  - rieles colocados a ras de la base del costado del cajón (posición real según la plantilla del fabricante).
- **Rieles:** representados como envolvente de 13,5 × 45 × 350, no como geometría del fabricante.
- **Granito:** el espesor no es dato; el de `GRANITO-REF` (20) es solo visual y no se usa en ninguna medida.
- **Vistas PNG:** son renders de matplotlib. En la isométrica puede haber pequeños defectos de orden de pintado (por ejemplo,
  la pata asoma junto a la base de REL-01). La geometría correcta está en el `.FCStd` y el `.step`.
- **Tornillería y anclajes** (`TOR-AGL-7x158`, `TOR-AGL-6x1`, `TOR-MAD-12x312`, chazos, `TAP-OLMO-12`) y pegante: no están modelados; las cantidades se calculan en `/lista-materiales`.
