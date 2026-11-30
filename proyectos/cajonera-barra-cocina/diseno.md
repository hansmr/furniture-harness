# Propuesta de diseño: Cajonera bajo barra (`cajonera-barra-cocina`)

> Estado: APROBADO por el usuario el 2026-11-28. Decisiones del usuario del 2026-11-28 en la sección 7.
> **Rev. B APROBADA por el usuario el 2026-11-29:** orientación corregida y margen de 80 mm a la pared (§7, puntos 7 y 8).
> Fuentes: `brief.md` aprobado, `config/proyecto.yaml`, `catalogos/`.
> Unidades: mm. Ejes: X = ancho, de izquierda a derecha visto desde la cocina: pared en X = 0,
> extremo libre de la barra en X = 1550. (En el brief, "izquierdo"/"derecha" están vistos desde la sala.)
> Y = fondo, desde el canto del granito del lado de la cocina; Z = alto, desde el piso.
> Z de los frentes con el casco apoyado a ~25 mm del piso (niveladores; rango por medir).

## 1. Concepto
Son **dos módulos de cajones independientes**, uno a cada lado de la pata de acero. Se unen con
tapas de relleno al frente y atrás, y una vez instalados funcionan como un solo mueble.

- La pata va de piso a granito y no se puede quitar. Por eso un mueble de una sola pieza no se
  puede colocar: tendría que pasar "alrededor" de la pata.
- Los nombres MI y MD vienen del brief (vistos desde la sala). **Desde la cocina, MD queda a la
  izquierda, junto a la pared, y MI a la derecha, en el extremo libre.**
- **Módulo MD:** de X = 78,5 a 1140. Tiene dos columnas de cajones separadas por un divisor:
  - MD-B, junto a la pared: vano de 474.
  - MD-A, junto a la pata: vano de 542,5, para la olla.
  - El frente de MD-B empieza a 80 mm de la pared, para librar la manija del horno (arriba) y
    la de un gabinete (abajo). Ese hueco se tapa con `REL-03` (74 × 810), en el plano de los frentes.
- **Zona de la pata:** de X = 1140 a 1240 (pata de 1150 a 1230). Queda sin uso y se tapa con
  `REL-01` (lado cocina) y la trasera única `FON-01` (lado sala). Hay 10 mm de holgura a cada lado del Ø80 de la pata.
- **Módulo MI:** de X = 1240 a 1545 (s = 5 al extremo libre). Tiene una columna de cajones angostos.

```
 Vista desde la cocina (frentes)
 pared
   │  80  ┌─────────────────┬────────────────────┐┌─┐┌──────┐
   │ hueco│  FRE-01 (MD-B1) │  FRE-04 (MD-A1)    ││ ││FRE-07│  fila 1  olla a presión (CAJ-04) / diario
   │ libre├─────────────────┼────────────────────┤│R│├──────┤
   │      │  FRE-02 (MD-B2) │  FRE-05 (MD-A2)    ││E││FRE-08│  fila 2  ollas medianas / alimentos
   │      ├─────────────────┼────────────────────┤│L│├──────┤
   │      │  FRE-03 (MD-B3) │  FRE-06 (MD-A3)    ││ ││FRE-09│  fila 3  liviano / poco uso
   │      └─────────────────┴────────────────────┘└─┘└──────┘
                                                   pata
```

## 2. Decisión clave: fondo disponible y largo de corredera
El espacio útil de fondo es 400 − 2·s, donde s es el retranqueo delante y atrás. Se descuentan:
- frente de cajón (sobrepuesto): 15
- holgura frente-casco: 2
- trasera a la vista: 15 (sobrepuesta desde la rev. B)

| Opción | Retranqueo s | Fondo interior | Corredera | Largo cajón |
|---|---|---|---|---|
| **A (elegida)** | 5 | 400 − 10 − 17 − 15 = **358** | `COR-350-CL` (350) | 350 |
| B (descartada) | 10 | 400 − 20 − 17 − 15 = **348** | 350 **no cabe**; se usaría 300 (Bonuit 468697, aún no está en catálogo) | 300 |

El usuario eligió la opción A: unos 50 mm más de fondo por cajón (≈ +17 % de capacidad), con
el granito sobresaliendo 5 mm. El brief quedó actualizado.

## 3. Ergonomía (usuaria de 156 cm, problema de cadera)
Alturas de frente propuestas (parámetros, con casco de 810 y juntas de 3 mm). Fondo interior de
todos los cajones: 320. Ancho interior: MD-A 485,5; MD-B 417 (rev. B); MI 218.

| Fila | Frente | Z aprox. | Alto interior cajón | Contenido |
|---|---|---|---|---|
| 1 (arriba) | 315 (junta de 3 arriba) | 517–832 | ~270 | **MD-A1: olla a presión y ollas grandes.** MD-B1 y MI-1: uso diario |
| 2 | 243 | 271–514 | ~195 | ollas medianas, alimentos de 1 kg |
| 3 (abajo) | 243 | 25–268 | ~195 | solo cosas livianas y de poco uso |

- **La olla a presión va en la fila de arriba.** Mide unos 240 de alto y 440 con el mango.
  - Entra en el cajón MD-A (CAJ-04) con el mango hacia el costado: 440 < 485,5. En MD-B (417) no cabe.
  - Así se saca a la altura de la cintura, sin agacharse ni cargar peso desde abajo. Va en la
    línea del brief: "los cajones superiores son los más importantes".
  - No cabe en el MI (unos 218 de ancho interior). Ese módulo queda para paquetes y utensilios.
- Con la extensión total, el contenido de la fila 3 se ve entero desde arriba.
- Todos los cajones llevan `COR-350-CL` (cierre lento) y manija `MAN-192`.
- Espacio frente a los cajones: 1100 mm hasta la nevera. Abiertos, quedan ~750 mm para estar de pie.

## 4. Antivuelco (acuñado + anclaje a muro)
1. **Acuñado contra el granito.** Con los niveladores se sube el mueble hasta que la tapa
   superior (`TEC`) quede apretada contra la cara inferior del granito. Así el mueble queda
   trabado entre el piso y la barra y no puede inclinarse hacia adelante. Para esto se usa la
   holgura de ~10 mm prevista en el brief.
2. **Módulos unidos.** `REL-01` y la trasera única `FON-01` atornillados a ambos módulos los convierten en una sola
   pieza de 1466,5 mm. La pata de acero queda encerrada entre los dos y limita además cualquier
   desplazamiento lateral.
3. **Respaldo (OBLIGATORIO desde la revisión del 2026-11-29; el usuario eligió el anclaje a muro):** fijar al muro el costado del MD junto a la pared (`LAT-04`). Con la
   rev. B queda a 78,5 mm del muro: separador `SEP-01..05` (5 capas de retazo, 200 × 150, atrás y arriba:
   Y 225–375, Z 615–815, opción A de la 2.ª revisión). Anclajes: `CHZ-COL-516x2` + `TOR-MAD-12x312` (muro hueco)
   o `CHZ-14x278` (concreto o macizo). La carga de los chazos no está publicada: el acuñado sigue siendo el
   sistema principal y el anclaje, el respaldo.
   - Orden: anclar SEP, meter los módulos, nivelar y acuñar, calzar, atornillar LAT-04 → SEP y, al final, FON-01.

La verificación numérica del vuelco (cajones abiertos con carga) se hace en `/revision-diseno`
con el peso del modelo. El tablero pesa 47 kg por plancha de 1830×2440 (catálogo), unos 10,5 kg/m².

## 5. Alturas
- Alto de casco H = 810 (parámetro).
- Niveladores `NIV-516` atornillados en tuercas `TUE-516` bajo el piso del casco.
  - Altura bajo el piso: 15 a 38 mm según cuánto se desenrosque (**estimado** a partir de la ficha; usuario,
    2026-11-29).
  - Total ≈ 825–845, que cubre los 840 hasta el granito.
  - **Antes de cortar se mide el rango real y, si hace falta, se ajusta H.**
- Frentes sobrepuestos de altura completa, con juntas de 3 mm (parámetro, ≥ tolerancia ±1).

## 6. Piezas (opción A, s = 5). Todo en `MDP-RH-OLMO-15` salvo indicación
Medidas nominales. Las cotas finales se leerán del modelo.

| Código | Pieza | Cant. | Medida (mm) | Unión |
|---|---|---|---|---|
| LAT-01..02 | Costados MI | 2 | 810 × 358 | `TOR-AGL-7x158` a TEC/PIS/FON |
| LAT-03..04 | Costados MD | 2 | 810 × 358 | ídem |
| TEC-01 | Techo MI | 1 | 275 × 358 | entre costados |
| TEC-02 | Techo MD | 1 | 1031,5 × 358 | entre costados |
| PIS-01 | Piso MI | 1 | 275 × 358 | entre costados; lleva tuercas `TUE-516` |
| PIS-02 | Piso MD | 1 | 1031,5 × 358 | ídem |
| DIV-01 | Divisor central MD | 1 | 780 × 358 | entre TEC-02 y PIS-02 |
| FON-01 | Trasera única a la vista (MD + pata + MI + hueco a la pared) | 1 | 1542 × 810 | sobrepuesta a los cantos traseros, al final del montaje |
| REL-01 | Tapa de la zona de la pata (lado cocina) | 1 | 97 × 810 | a LAT-03 y LAT-02 con los tacos TAC-01/02 (`TOR-AGL-6x1` taco–costado) |
| SEP-01..05 | Separador de anclaje al muro (5 capas de retazo, 200 × 150) | 5 | 200 × 150 | SEP-01 al muro con 2 anclajes: CHZ-COL-516x2 + TOR-MAD-12x312 si el muro es hueco, CHZ-14x278 si es concreto o macizo; LAT-04 a SEP-05 con `TOR-AGL-7x158` |
| REL-03 | Tapa del hueco junto a la pared (lado cocina) | 1 | 74 × 810 | a `LAT-04` con el taco `TAC-03` |
| FRE-01..09 | Frentes de cajón (01–03 MD-B, 04–06 MD-A, 07–09 MI, de izq. a der. desde la cocina) | 9 | MD-B 493,5; MD-A 562; MI 302 de ancho; alto 315 / 243 / 243 | `TOR-AGL-6x1` desde el cajón (15 + 15; el 7x1-5/8 asomaría) |
| CAJ-01..09 | Cajones: 2 costados + delantera + trasera + fondo, 15 mm | 9 | largo 350; ancho = vano − 27 (MD-B 447, MD-A 515,5, MI 248); alto por fila | `TOR-AGL-7x158` |

Herrajes:
- 9 pares de `COR-350-CL`
- 9 manijas `MAN-192`
- 10 niveladores `NIV-516` (4 en MI, 6 en MD), es decir 3 paquetes de 4
- 10 tuercas `TUE-516`, es decir 5 paquetes de 2
- Tornillos `TOR-AGL-7x158` (casco) y `TOR-AGL-6x1` (uniones cara contra cara 15 + 15): la cantidad sale del modelo
- Anclaje al muro: 2 `CHZ-COL-516x2` + 2 `TOR-MAD-12x312` (muro hueco) o 2 `CHZ-14x278` (concreto o macizo)
- Pegante `PEG-CARPINCOL-1KG` para las capas de SEP (lijar la melamina)
- Calza de 3,5 entre SEP-05 y LAT-04: 3 o 4 tiras de unos 15 × 150 cortadas en obra del canto de un MDF de 15
  del usuario (decisión del usuario 2026-11-29). El grueso se corta a la medida real del hueco (rango 0–5) y
  las tiras van junto a los tornillos LAT-04 → SEP. Corte con sierra circular y guía, con la tira del lado libre.

## 7. Decisiones del usuario (2026-11-28)
1. Opción A: retranqueo de 5 mm delante y atrás, correderas `COR-350-CL`. Cambia el retranqueo
   de 10 mm del brief.
2. Olla a presión: el usuario pasó la ficha de Carulla "Olla UNIVERSAL 6 Litros", ref. L29690
   (https://www.carulla.com/olla-a-presion-nova-6-lts-140303/p). Medidas: "44 x 24 x 24 cm",
   sin decir a qué corresponde cada una. Interpretación: 440 de largo con el mango × 240 de
   diámetro × 240 de alto. Por confirmar. El usuario mencionó antes la ref. L27630 (LPC), un
   modelo distinto.
3. Antivuelco: acuñado contra el granito y los dos módulos unidos.
4. Zona de la pata: tapada con `REL-01` y, desde la rev. B, con la trasera única `FON-01`.
5. Canto: `CAN-OLMO-22` (Rehau 341255), aprobado.
6. Tapatornillos: `TAP-OLMO-12` (Fixser 300603), aprobado.

### Rev. B (2026-11-29)
7. **Orientación.** Parado en la cocina, la pata queda a la derecha y la pared a la izquierda
   (confirmado por el usuario). El esquema anterior estaba en espejo. Se renumeraron los frentes y
   cajones de izquierda a derecha desde la cocina. La olla sigue en CAJ-04 (MD-A, fila 1).
8. **Margen de 80 mm a la pared** (usuario), de la pared al borde del frente más cercano, en todas
   las filas: arriba hay una manija de horno y abajo una manija de gabinete. Ya incluye ~10 mm de
   holgura. Se absorbe angostando solo MD-B (aprobado por el usuario); MD-A y MI no cambian.
   El hueco se tapa con `REL-03` para que quede estético (usuario).
9. **Trasera única `FON-01`** (propuesta del usuario): reemplaza a FON-01/FON-02 y REL-02, y llega
   hasta la pared para que no se vea el hueco desde la sala. Va sobrepuesta: los costados bajan a 358.
10. **Modelo aprobado** (2026-11-29), con estos ajustes de modelado: `REL-01` de 97 de ancho, 5 mm de
    holgura al granito (se cierra al acuñar) y manijas que sobresalen ~32 mm del canto del granito.

## 8. Direcciones de montaje (vista explotada; aprobadas por el usuario el 2026-11-29)
Vistas desde la cocina:
- Los módulos se alejan de la pata: MD hacia la pared (−X) y MI hacia el extremo libre (+X).
- Costados hacia afuera (±X). Techos hacia arriba (+Z). Pisos y niveladores hacia abajo (−Z).
- Cajones, frentes, manijas y tapas `REL` hacia la cocina (−Y). La trasera `FON-01` hacia la sala (+Y).
- Separador `SEP` hacia el muro (−X).
- Los tacos `TAC` se alejan de la cara del costado a la que van atornillados. Las correderas acompañan al costado
  o al divisor donde van.

Salida: `salidas/explotado.pdf` (4 hojas A3), generado por `modelo/explotado.py` desde el `.FCStd`.

## 9. Canteado y tornillería (decisiones del usuario del 2026-11-29, para planos y lista de materiales)
- **Canteado `CAN-OLMO-22` en los cantos vistos:**
  - frentes `FRE` y tapas `REL-01`/`REL-03`: los 4 cantos;
  - `FON-01`: todo el perímetro;
  - `LAT`, `TEC`, `PIS` y `DIV`: el canto delantero;
  - cajones: el canto superior de los costados, la delantera y la trasera.
  - `TAC`, `SEP` y los fondos de cajón no llevan canto.
  - El canto (0,45 mm, catálogo) no se descuenta de la medida de corte: queda dentro de la tolerancia de ±1.
- **Ubicación de tornillos:**
  - Uniones canto contra cara: uno a 50 mm de cada extremo de la unión y los intermedios repartidos a no más de
    200 mm, sobre el eje del tablero que recibe el tornillo.
  - Frentes: 4 `TOR-AGL-6x1` desde dentro del cajón, a 50 mm de las esquinas de la delantera.
  - El resto de uniones cara contra cara (tacos, capas de SEP) siguen la misma regla de 50 / ≤ 200.

### Revisión de planos (2026-11-29): decisiones del usuario
- **Separador SEP (A1).** Cada tornillo cruza casi 3 capas, así que se usan 3 patrones de 4 tornillos, desfasados
  25 mm o más, que se alternan. Es una excepción a la regla 50/≤200. Coordenadas desde el canto delantero e
  inferior de la capa:
  - A: (35, 60), (115, 60), (35, 140), (115, 140)
  - B: (75, 80), (75, 120), (20, 100), (130, 100)
  - C: (35, 20), (115, 20), (35, 180), (115, 180)
  - SEP-02 = A, SEP-03 = B, SEP-04 = C, SEP-05 = A, LAT-04 → SEP = B.
- **Tacos dobles (A2).** `TAC-04..06` es una segunda capa pegada y atornillada a `TAC-01..03`.
  - Los tornillos de `REL-01`/`REL-03` van al eje del taco doble, a 13,5 mm del canto visto.
  - Los tacos se atornillan a los costados desde la cara del taco y **antes** de meter los módulos.
  - El tornillo de taco que caiga en la franja de una corredera se sube por encima de ella.
  - El canto delantero de `TAC-01..03` lleva canto, porque se ve por la junta.
- **Niveladores (A3).** Centro a 70 mm del costado (`inset_niv_x`). En fondo siguen a 40.
- **Manijas (A4).** El tornillo de `MAN-192` cruza la delantera y el frente (30 mm): se perforan los dos. El
  largo del tornillo incluido está PENDIENTE.

## Supuestos y pendientes
- Rango de regulación de `NIV-516`: ESTIMADO 15–38 a partir de la ficha (usuario, 2026-11-29). H = 810 lo cumple:
  25 al montar y 30 acuñado. Verificar con una pieza real antes de cortar.
- Retranqueo del extremo libre de la barra: lo tomo igual a s (5 mm), por coherencia con el frente y el
  fondo. Por confirmar.
- Holguras de 10 mm a la pata: valores de diseño propuestos, ajustables.
- `REL-03`: falta confirmar que las manijas del horno y del gabinete quedan por delante del canto del
  granito, para que no choquen con la tapa. Desde la sala lo tapa la trasera única FON-01 (pedido del usuario). Interpretación de la foto IMG_3720: las manijas quedan del lado cocina, por delante del canto de la barra.
- `CAN-OLMO-22`: sin stock al 2026-11-28. La ficha no dice si trae pegante (si no, falta
  registrar el pegamento). Comparar el tono con el tablero en la tienda.
- `TAP-OLMO-12`: unidades por paquete no publicadas.
- Olla a presión: el usuario confirmó la ref. L29690. Las medidas 44 × 24 × 24 cm se toman
  como largo con mango × diámetro × alto (la ficha no lo detalla).
- Tacos y tornillos de muro para el respaldo antivuelco: no están en catálogo (solo si se usan).
- `tolerancia_general` ±1 mm "posiblemente", por confirmar con el proveedor.
