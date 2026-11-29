# Propuesta de diseño: Cajonera bajo barra (`cajonera-barra-cocina`)

> Estado: APROBADO por el usuario el 2026-11-28. Decisiones del usuario del 2026-11-28 en la sección 7.
> Fuentes: `brief.md` aprobado, `config/proyecto.yaml`, `catalogos/`.
> Unidades: mm. Ejes: X = ancho, desde el extremo izquierdo de la barra hacia la pared;
> Y = fondo, desde el canto del granito del lado de la cocina; Z = alto, desde el piso.
> Z de los frentes con el casco apoyado a ~25 mm del piso (niveladores; rango por medir).

## 1. Concepto
Son **dos módulos de cajones independientes**, uno a cada lado de la pata de acero. Se unen con
tapas de relleno al frente y atrás, y una vez instalados funcionan como un solo mueble.

- La pata va de piso a granito y no se puede quitar. Por eso un mueble de una sola pieza no se
  puede colocar: tendría que pasar "alrededor" de la pata.
- **Módulo izquierdo (MI):** de X = s a X = 310. Tiene una columna de cajones angostos.
- **Zona de la pata:** de X = 310 a 410. Queda sin uso y se tapa con `REL-01` (lado cocina) y
  `REL-02` (lado sala). Hay 10 mm de holgura a cada lado del Ø80 de la pata.
- **Módulo derecho (MD):** de X = 410 a 1540. Tiene dos columnas de cajones separadas por un
  divisor central. Quedan 10 mm de holgura a la pared, porque los muros no suelen estar a plomo.

```
 Vista desde la cocina (frentes)                              pared
 ┌──────┐┌─┐┌────────────────────┬────────────────────┐          │
 │ MI-1 ││ ││       MD-A1        │       MD-B1        │  fila 1  │  olla a presión / diario
 ├──────┤│R│├────────────────────┼────────────────────┤          │
 │ MI-2 ││E││       MD-A2        │       MD-B2        │  fila 2  │  ollas medianas / alimentos
 ├──────┤│L│├────────────────────┼────────────────────┤          │
 │ MI-3 ││ ││       MD-A3        │       MD-B3        │  fila 3  │  liviano / poco uso
 └──────┘└─┘└────────────────────┴────────────────────┘          │
   ▲ ▲      ▲ ▲          ▲            ▲         ▲ ▲   niveladores NIV-516
```

## 2. Decisión clave: fondo disponible y largo de corredera
El espacio útil de fondo es 400 − 2·s, donde s es el retranqueo delante y atrás. Se descuentan:
- frente de cajón (sobrepuesto): 15
- holgura frente-casco: 2
- trasera embutida a la vista: 15

| Opción | Retranqueo s | Fondo interior | Corredera | Largo cajón |
|---|---|---|---|---|
| **A (elegida)** | 5 | 400 − 10 − 17 − 15 = **358** | `COR-350-CL` (350) | 350 |
| B (descartada) | 10 | 400 − 20 − 17 − 15 = **348** | 350 **no cabe**; se usaría 300 (Bonuit 468697, aún no está en catálogo) | 300 |

El usuario eligió la opción A: unos 50 mm más de fondo por cajón (≈ +17 % de capacidad), con
el granito sobresaliendo 5 mm. El brief quedó actualizado.

## 3. Ergonomía (usuaria de 156 cm, problema de cadera)
Alturas de frente propuestas (parámetros, con casco de 810 y juntas de 3 mm). Los cajones del MD
tienen unos 485 de ancho interior × 320 de fondo interior.

| Fila | Frente | Z aprox. | Alto interior cajón | Contenido |
|---|---|---|---|---|
| 1 (arriba) | 318 | 517–835 | ~270 | **MD-A1: olla a presión y ollas grandes.** MD-B1 y MI-1: uso diario |
| 2 | 243 | 271–514 | ~195 | ollas medianas, alimentos de 1 kg |
| 3 (abajo) | 243 | 25–268 | ~195 | solo cosas livianas y de poco uso |

- **La olla a presión va en la fila de arriba.** Mide unos 240 de alto y 440 con el mango.
  - Entra en el cajón del MD con el mango hacia el costado: 440 < 485.
  - Así se saca a la altura de la cintura, sin agacharse ni cargar peso desde abajo. Va en la
    línea del brief: "los cajones superiores son los más importantes".
  - No cabe en el MI (unos 218 de ancho interior). Ese módulo queda para paquetes y utensilios.
- Con la extensión total, el contenido de la fila 3 se ve entero desde arriba.
- Todos los cajones llevan `COR-350-CL` (cierre lento) y manija `MAN-192`.
- Espacio frente a los cajones: 1100 mm hasta la nevera. Abiertos, quedan ~750 mm para estar de pie.

## 4. Antivuelco sin anclaje a la pared
1. **Acuñado contra el granito.** Con los niveladores se sube el mueble hasta que la tapa
   superior (`TEC`) quede apretada contra la cara inferior del granito. Así el mueble queda
   trabado entre el piso y la barra y no puede inclinarse hacia adelante. Para esto se usa la
   holgura de ~10 mm prevista en el brief.
2. **Módulos unidos.** `REL-01`/`REL-02` atornillados a ambos módulos los convierten en una sola
   pieza de 1530 mm. La pata de acero queda encerrada entre los dos y limita además cualquier
   desplazamiento lateral.
3. **Respaldo (opcional):** atornillar el costado derecho del MD al muro. El brief lo deja
   aprobado como alternativa. Los tacos y tornillos de muro aún no están en catálogo.

La verificación numérica del vuelco (cajones abiertos con carga) se hace en `/revision-diseno`
con el peso del modelo. El tablero pesa 47 kg por plancha de 1830×2440 (catálogo), unos 10,5 kg/m².

## 5. Alturas
- Alto de casco H = 810 (parámetro).
- Niveladores `NIV-516` atornillados en tuercas `TUE-516` bajo el piso del casco.
  - Altura bajo el piso: unos 15 a 35 mm según cuánto se desenrosque. **Estimado: la ficha no
    publica el rango.**
  - Total ≈ 825–845, que cubre los 840 hasta el granito.
  - **Antes de cortar se mide el rango real y, si hace falta, se ajusta H.**
- Frentes sobrepuestos de altura completa, con juntas de 3 mm (parámetro, ≥ tolerancia ±1).

## 6. Piezas (opción A, s = 5). Todo en `MDP-RH-OLMO-15` salvo indicación
Medidas nominales. Las cotas finales se leerán del modelo.

| Código | Pieza | Cant. | Medida (mm) | Unión |
|---|---|---|---|---|
| LAT-01..02 | Costados MI | 2 | 810 × 373 | `TOR-AGL-7x158` a TEC/PIS/FON |
| LAT-03..04 | Costados MD | 2 | 810 × 373 | ídem |
| TEC-01 | Techo MI | 1 | 275 × 358 | entre costados |
| TEC-02 | Techo MD | 1 | 1100 × 358 | entre costados |
| PIS-01 | Piso MI | 1 | 275 × 358 | entre costados; lleva tuercas `TUE-516` |
| PIS-02 | Piso MD | 1 | 1100 × 358 | ídem |
| DIV-01 | Divisor central MD | 1 | 780 × 358 | entre TEC-02 y PIS-02 |
| FON-01 | Trasera MI (a la vista) | 1 | 275 × 810 | embutida entre costados |
| FON-02 | Trasera MD (a la vista) | 1 | 1100 × 810 | embutida entre costados |
| REL-01..02 | Tapas de la zona de la pata | 2 | ~130 × 810 | a costados de MI y MD con tacos de retazo |
| FRE-01..09 | Frentes de cajón | 9 | MI ≈ 302 ancho; MD ≈ 562 ancho; alto 318 / 243 / 243 | tornillo desde el cajón |
| CAJ-01..09 | Cajones: 2 costados + delantera + trasera + fondo, 15 mm | 9 | largo 350; ancho = vano − 27 (MI ≈ 248, MD ≈ 515); alto por fila | `TOR-AGL-7x158` |

Herrajes:
- 9 pares de `COR-350-CL`
- 9 manijas `MAN-192`
- 10 niveladores `NIV-516` (4 en MI, 6 en MD), es decir 3 paquetes de 4
- 10 tuercas `TUE-516`, es decir 5 paquetes de 2
- Tornillos `TOR-AGL-7x158`: la cantidad sale del modelo

## 7. Decisiones del usuario (2026-11-28)
1. Opción A: retranqueo de 5 mm delante y atrás, correderas `COR-350-CL`. Cambia el retranqueo
   de 10 mm del brief.
2. Olla a presión: el usuario pasó la ficha de Carulla "Olla UNIVERSAL 6 Litros", ref. L29690
   (https://www.carulla.com/olla-a-presion-nova-6-lts-140303/p). Medidas: "44 x 24 x 24 cm",
   sin decir a qué corresponde cada una. Interpretación: 440 de largo con el mango × 240 de
   diámetro × 240 de alto. Por confirmar. El usuario mencionó antes la ref. L27630 (LPC), un
   modelo distinto.
3. Antivuelco: acuñado contra el granito y los dos módulos unidos.
4. Zona de la pata: tapada con `REL-01`/`REL-02`.
5. Canto: `CAN-OLMO-22` (Rehau 341255), aprobado.
6. Tapatornillos: `TAP-OLMO-12` (Fixser 300603), aprobado.

## Supuestos y pendientes
- Rango de regulación de `NIV-516`: no publicado. El alto H = 810 es provisional y se mide antes
  de cortar.
- Retranqueo del extremo izquierdo: lo tomo igual a s (5 mm), por coherencia con el frente y el
  fondo. Por confirmar.
- Holguras de 10 mm a la pata y a la pared: valores de diseño propuestos, ajustables.
- `CAN-OLMO-22`: sin stock al 2026-11-28. La ficha no dice si trae pegante (si no, falta
  registrar el pegamento). Comparar el tono con el tablero en la tienda.
- `TAP-OLMO-12`: unidades por paquete no publicadas.
- Olla a presión: el usuario confirmó la ref. L29690. Las medidas 44 × 24 × 24 cm se toman
  como largo con mango × diámetro × alto (la ficha no lo detalla).
- Tacos y tornillos de muro para el respaldo antivuelco: no están en catálogo (solo si se usan).
- `tolerancia_general` ±1 mm "posiblemente", por confirmar con el proveedor.
