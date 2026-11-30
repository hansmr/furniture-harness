# Guía de montaje e instalación: Cajonera bajo barra (`cajonera-barra-cocina`)

Rev. B, 2026-11-29. Unidades: mm.

Fuentes: `diseno.md`, `modelo/README.md`, `salidas/bom.csv`, `salidas/despiece.md`, `salidas/planos-perforaciones.csv`, `config/proyecto.yaml` y `catalogos/*.yaml`. Las cantidades de herrajes y tornillos vienen de `bom.csv` y de `planos-perforaciones.csv`; no se contaron a ojo.

Cómo leer esta guía:

- "Desde la cocina" significa parado en la cocina, mirando la barra: la pared queda a la izquierda y la pata de acero a la derecha.
- El **módulo MD** es el de la pared, con dos columnas de cajones (MD-B junto a la pared y MD-A junto a la pata). El **módulo MI** es el del extremo libre de la barra.
- Cada pieza tiene un código (`LAT-04`, `FRE-01`...), el mismo que aparece en los planos, la lista de materiales y el modelo.
- **PENDIENTE** marca un dato que no está en las fuentes. No lo adivine: resuélvalo antes del paso que lo usa.

![Ubicación de los códigos](vista-codigos.png)

![Vista desde la cocina](vista-cocina.png)

![Vista desde la sala](vista-sala.png)

---

## 0. Antes de empezar

### 0.1 Regla de seguridad (léala primero)

> **El mueble se puede volcar hacia adelante si se abren cajones antes de acuñarlo contra el granito y anclarlo al muro.**
> Hasta terminar los pasos 5c (acuñado) y 5e (atornillado a SEP), los cajones no se cuelgan y no se apoya peso en el mueble. El acuñado es el sistema principal contra el vuelco y el anclaje es el respaldo (diseno §4). La carga que resisten los chazos no está publicada.

### 0.2 Cuidados por el problema de cadera

Estos avisos se repiten en cada paso donde aplican (marcados **[cadera]**):

- Trabaje las piezas sueltas a la altura de la cintura, sobre una mesa o caballetes si tiene. No están en `herramientas_disponibles`; si no tiene, PENDIENTE decidir dónde trabajar sin agacharse.
- No levante sola el casco MD armado. Por cálculo con los 10,5 kg/m² del tablero (diseno §4), sin herrajes, pesa unos 18 kg y mide 1061,5 × 810 × 358. FON-01 pesa unos 13 kg y mide 1542 × 810. Hágalo entre dos personas.
- Tres tareas obligan a trabajar a ras del piso: regular los niveladores (paso 5c), los tornillos bajos de FON-01 (paso 5g) y colgar los cajones de la fila 3 (paso 5h). Hágalas de rodillas (con rodillera o un cojín) o sentada en el piso, sin doblarse desde la cadera y **sin cargar peso en esa postura**.
- Cuelgue los cajones vacíos. Cárguelos solo cuando el mueble esté terminado.

### 0.3 Revisar el pedido de corte

El proveedor corta y no cantea. Al recibir las piezas, compare con la tabla "Resumen para pedir el corte" de `despiece.md`:

| Revisar | Qué debe cumplir |
|---|---|
| Cantidad | **77 piezas** de `MDP-RH-OLMO-15` (3 láminas). |
| Medidas | Las de la tabla, con tolerancia de ±1 mm. Esa tolerancia está por confirmar con el proveedor ("posiblemente 1 mm"). El canto de 0,45 mm no se descontó del corte. |
| Veta | Vertical (en el sentido del alto) en FRE, REL, FON-01 y LAT. Es PROPUESTA: confirme que el proveedor la respetó. |
| Melamina | Caras sin astillas en las piezas vistas: FRE-01..09, REL-01, REL-03, FON-01 y LAT-01. |
| Identificación | Escriba el código de cada pieza en una cara que no se vea. El lápiz no está en `herramientas_disponibles` (ver 0.4). |
| Sobrante | Si el proveedor entrega el sobrante de la lámina 3, guarde un retazo para probar brocas, canto y tuercas. PENDIENTE: no consta si lo entrega. |

![Lámina 1](despiece-lamina-1.png)
![Lámina 2](despiece-lamina-2.png)
![Lámina 3](despiece-lamina-3.png)

> Aviso: el despiece se calculó con `alto_casco` = 810, que es provisional (diseno §5). El rango real de los niveladores debía medirse **antes de cortar** (ver 0.5, punto 7).

### 0.4 Herramientas

Solo se usan las de `config/proyecto.yaml` → `herramientas_disponibles`:

| Herramienta | Para qué se usa en esta guía |
|---|---|
| Plancha | Pegar el canto `CAN-OLMO-22` (paso 1). |
| Cuchilla / refilador | Recortar el canto de 22 al espesor de 15 y en las puntas (paso 1). |
| Lija | Repasar el canto recortado. Lijar la melamina donde va pegante (TAC-04..06, SEP). |
| Taladro percutor | En madera, usarlo **sin percusión**: perforaciones piloto y atornillado. Con percusión, solo en el muro (paso 5a). |
| Brocas de madera | Pilotos y pasantes en tablero (diámetros PENDIENTES, ver 0.5). |
| Brocas de mampostería | Agujeros de los chazos en el muro (diámetro PENDIENTE). |
| Avellanador | Avellanar todas las cabezas de tornillo trompeta para que queden a ras. |
| Puntas de atornillar | Atornillar con el taladro. |
| Martillo | Clavar las tuercas `TUE-516`. Instalar el chazo de impacto `CHZ-14x278` si el muro es de concreto. |
| Nivel | Nivelar y aplomar los módulos (paso 5c). |
| Llave de 12 mm | Girar los niveladores `NIV-516` (llave de 12 según el catálogo). |
| Sierra circular | Cortar en obra las tiras de calza de MDF 15 (paso 5d). |
| Sierra caladora, router | No se usan en esta guía. |

Hacen falta y **no están en la lista** (PENDIENTE confirmar si los tiene): flexómetro, escuadra y lápiz para marcar; prensas o sargentos para sostener piezas mientras atornilla (si no tiene, busque una segunda persona); gafas de seguridad y tapabocas para perforar el tablero y el muro (recomendados).

### 0.5 PENDIENTES que hay que resolver antes de perforar

Resuélvalos en la tienda, en el empaque o con una pieza de muestra. Sin estos datos no se puede perforar bien.

| # | Pendiente | Dónde se resuelve | Bloquea |
|---|---|---|---|
| 1 | **Brocas piloto** de `TOR-AGL-7x158` y `TOR-AGL-6x1`: diámetro del pasante en la primera pieza y del piloto en el canto o la cara que recibe. No están publicados. | Empaque o tienda; probar en un retazo | Pasos 2 a 5 |
| 2 | **Broca de `TUE-516`** y diámetro de su brida (catálogo: PENDIENTE). | Empaque o tienda; probar en un retazo | Paso 2.1 |
| 3 | **Largo del tornillo de `MAN-192`.** Debe cruzar 30 mm (delantera 15 + frente 15) y además entrar en la rosca de la manija. Revise los 2 tornillos incluidos con cada manija. Si no alcanzan, hay que comprar otros, que no están en el catálogo. Tampoco está publicada la broca del agujero. | Probar con una manija, la delantera y el frente | Pasos 2.5 y 4 |
| 4 | **Broca y carga de los chazos** `CHZ-COL-516x2` y `CHZ-14x278`, y espesor máximo de fijación (no publicados). Confirmar también si el colapsible sirve en concreto (la página no lo dice). | Empaque o tienda | Paso 5a |
| 5 | **Largo real de `TOR-MAD-12x312`.** La ficha dice 3-1/2" (88,9 mm) y el título dice "12x3" (76,2 mm). Según el catálogo, los dos largos cumplen; confirme cuál le entregan. Tampoco está confirmada su compatibilidad con el chazo. | En la tienda | Paso 5a (muro hueco) |
| 6 | **¿`CHZ-14x278` trae tornillo o puntilla?** No está confirmado: el material, el tornillo incluido y la cabeza no están publicados. La cabeza debe quedar a ras, porque encima va SEP-02. | Empaque | Paso 5a (muro de concreto) |
| 7 | **Rango real de `NIV-516`**, medido con una pieza y una `TUE-516` en un retazo de 15. El valor 15–38 es ESTIMADO. El diseño usa 25 al montar y unos 30 acuñado. Esto debía hacerse antes de cortar. Si ya cortó, compruebe por lo menos que el rango cubre de 25 a 30 o más. Si no lo cubre, pare y consulte: puede cambiar `alto_casco`. | Con una pieza real | Pasos 2.1 y 5c |
| 8 | **Tipo de muro**: hueco (ladrillo o bloque) o concreto/macizo. Define la variante del anclaje: **A, muro hueco:** 2 `CHZ-COL-516x2` + 2 `TOR-MAD-12x312`. **B, concreto o macizo:** 2 `CHZ-14x278`. | Perforando una prueba en el muro o preguntando | Paso 5a |

Otros datos para revisar en la tienda: si `CAN-OLMO-22` trae pegante preaplicado (si no lo trae, la plancha no sirve y falta el pegante de canto, que no está en el catálogo); si el tono del canto combina con el tablero; si `PEG-CARPINCOL-1KG` sirve sobre melamina lijada (`apto_melamina` PENDIENTE); y cuántas tapas trae cada paquete de `TAP-OLMO-12`.

### 0.6 Material y herrajes (de `bom.csv`)

| Código | Uso | Necesario | Se compra |
|---|---|---|---|
| `MDP-RH-OLMO-15` | Tableros | 77 piezas | 3 láminas |
| `CAN-OLMO-22` | Canto | 43,233 m | 44 m (margen PENDIENTE) |
| `COR-350-CL` | Correderas, 1 par por cajón | 9 pares | 9 pares (12 tornillos por par incluidos) |
| `MAN-192` | Manijas | 9 | 9 (2 tornillos por manija incluidos) |
| `NIV-516` | Niveladores | 10 | 3 paquetes de 4 = 12 |
| `TUE-516` | Tuercas de los niveladores | 10 | 5 paquetes de 2 = 10 |
| `TOR-AGL-7x158` | Casco, cajones, SEP, REL, FON | 276 | 28 paquetes de 10 = 280 |
| `TOR-AGL-6x1` | Tacos, SEP-02, frentes | 67 | 1 paquete de 100 |
| `CHZ-COL-516x2` + `TOR-MAD-12x312` | Anclaje, variante A (muro hueco) | 2 + 2 | 1 paquete de 6 + 1 de 10 |
| `CHZ-14x278` | Anclaje, variante B (concreto) | 2 | 1 paquete de 6 |
| `PEG-CARPINCOL-1KG` | Capas de SEP y tacos dobles | 1 | 1 botella de 1 kg |
| `TAP-OLMO-12` | Tapatornillos | 62 | PENDIENTE (no se sabe cuántas trae el paquete) |
| `CALZA-MDF15` | Calza LAT-04 → SEP | 3 o 4 tiras | No se compra: MDF 15 suyo |

---

## 1. Canteado

**Piezas:** las de la tabla. **Material:** `CAN-OLMO-22`, 43,233 m netos. **Herramientas:** plancha, cuchilla o refilador, lija.
**Planos:** el canto se dibuja como una línea gruesa naranja junto al borde, en las hojas 2 a 10 (`planos-2.png` a `planos-10.png`).

Qué cantos lleva cada grupo (diseno §9 y `despiece.md`):

| Grupo | Piezas | Cantos con canto |
|---|---|---|
| Frentes | FRE-01..09 | Los 4 cantos |
| Tapas | REL-01, REL-03 | Los 4 cantos |
| Trasera | FON-01 | Todo el perímetro |
| Casco | LAT-01..04, DIV-01 | El canto delantero (el lado de 810 o de 780) |
| Casco | TEC-01, TEC-02, PIS-01, PIS-02 | El canto delantero (el lado de 275 o de 1031,5) |
| Tacos, 1.ª capa | TAC-01, TAC-02, TAC-03 | El canto delantero (780), porque se ve por la junta |
| Cajones | CAJ-01..09-CI y -CD | El canto superior (lado de 350) |
| Cajones | CAJ-01..09-DE y -TR | El canto superior (el lado del ancho) |
| Sin canto | TAC-04..06, SEP-01..05, CAJ-01..09-PI | Ninguno |

Pasos:

1. Mire cada pieza contra la tabla y marque los cantos que llevan canto antes de pegar. En LAT, DIV, TEC y PIS, el canto que se cantea es el **delantero**. Más adelante sirve de referencia para medir las perforaciones.
2. Corte un tramo de canto un poco más largo que el borde.
3. Péguelo con la plancha, presionando a lo largo. Sirve solo si el canto trae pegante preaplicado (PENDIENTE, ver 0.5).
4. El canto mide 22 mm y el tablero 15: recorte el sobrante a ras de las dos caras con la cuchilla o el refilador. Después recorte las puntas.
5. Repase las aristas con la lija, sin tocar la melamina de la cara.

Advertencias:

- La plancha está caliente. Apóyela siempre en un sitio seguro.
- Corte con la cuchilla alejándola del cuerpo y de la mano que sostiene la pieza.
- Pruebe primero en un retazo: temperatura de la plancha, pegado y recorte.
- **[cadera]** Las piezas grandes (FON-01 de 1542 × 810, LAT de 810 × 358) se cantean apoyadas a la altura de la cintura. No se agache sobre el piso.

---

## 2. Preparación y perforación

### 2.0 Reglas para todas las piezas

**Cómo leer las cotas.** Cada pieza está dibujada desde una vista: "desde +X", "desde la cocina" o "desde arriba". Las cotas `h` (horizontal) y `v` (vertical) se miden desde la esquina inferior izquierda de esa vista:

- **Vista desde +X** (LAT, DIV, TAC, SEP, costados de cajón): `h` desde el **canto delantero** y `v` desde el **canto inferior**.
- **Vista desde la cocina** (FRE, REL, FON-01, delanteras DE): `h` desde el canto **izquierdo visto desde la cocina** y `v` desde el inferior.
- **Vista desde arriba**, con la cocina abajo (TEC, PIS, fondos PI): `h` desde el canto izquierdo visto desde la cocina y `v` desde el **canto delantero**.

**Cara de entrada.** Es la columna `cara_de_entrada` de `planos-perforaciones.csv`. En los planos, una marca hueca significa que el tornillo entra por la cara dibujada (**vista**). Una marca rellena significa que entra por la cara opuesta (**oculta**). La cabeza del tornillo queda en la cara de entrada, así que se avellana por esa cara.

**Efecto espejo.** Si marca por la cara opuesta a la dibujada, `h` pasa a medirse desde el canto opuesto. Las piezas en las que esto cambia el resultado (cotas no simétricas) son:

| Pieza | Cota no simétrica | Referencia física |
|---|---|---|
| PIS-02 (entra por debajo) | Tuercas en h = 529; tornillos a DIV en h = 481,5; v = 333 | `h` desde el canto del **lado de LAT-04 (pared)**; `v` desde el canto delantero (el que tiene canto) |
| PIS-01 (entra por debajo) | v = 333 | `v` desde el canto delantero |
| FON-01 (entra por la cara de la sala) | Todas | `h` desde el canto del **lado de la pared** |
| CAJ-01..06-DE, agujeros de manija | h = 108,8 / 300,8 (MD-B) y 150,5 / 342,5 (MD-A) | `h` desde el extremo del **costado CI** (el izquierdo visto desde la cocina) |
| LAT-04, agujeros a SEP | h = 223 a 333; v = 670 a 710 | Desde el canto delantero y el inferior |
| TAC-01..03 | v = 85, 220, 390, 560, 730 | Antes de marcar, decida cuál es el canto inferior y márquelo |

Las demás piezas tienen sus perforaciones simétricas.

**Procedimiento de cada perforación:**

1. Marque el punto en la cara de entrada.
2. Perfore pasante la primera pieza con la broca de madera, con el taladro sin percusión. Diámetro PENDIENTE (0.5, punto 1).
3. Ponga un retazo debajo para que la melamina no se astille al salir la broca.
4. Avellane por la cara de entrada hasta que la cabeza trompeta quede **a ras**.
5. El piloto en la pieza que recibe el tornillo (canto o cara) se hace **en el armado**, con las dos piezas en posición, perforando a través del agujero. Diámetro y profundidad PENDIENTES.

**[cadera]** Todo este paso se hace con las piezas sueltas, a la altura de la cintura.

### 2.1 Casco: LAT, TEC, PIS, DIV

**Herrajes:** 10 `TUE-516` (4 en PIS-01, 6 en PIS-02). **Herramientas:** brocas de madera, avellanador, martillo. **Planos:** hoja 2 (LAT, TEC) y hoja 3 (PIS, DIV, FON).

![Hoja 2: LAT y TEC](planos-2.png)
![Hoja 3: PIS, DIV y FON](planos-3.png)

| Pieza | Perforaciones (`planos-perforaciones.csv`) | Cara de entrada | Va hacia |
|---|---|---|---|
| LAT-01 | 6 `TOR-AGL-7x158`: v = 7,5 y v = 802,5; h = 50, 179 y 308 | vista (exterior, la del extremo libre: lleva 6 tapas) | cantos de PIS-01 y TEC-01 |
| LAT-02 | 6, en las mismas cotas | oculta (exterior, lado pata) | cantos de PIS-01 y TEC-01 |
| LAT-03 | 6, en las mismas cotas | vista (exterior, lado pata) | cantos de PIS-02 y TEC-02 |
| LAT-04 | 6, en las mismas cotas | oculta (exterior, lado pared) | cantos de PIS-02 y TEC-02 |
| LAT-04 | **4 más, a SEP**: (h 223; v 690), (278; 670), (278; 710), (333; 690). Es el patrón B | vista (**interior**, dentro de MD-B) | SEP-05, con calza (paso 5e) |
| TEC-02 | 3 `TOR-AGL-7x158`: h = 481,5; v = 50, 179 y 308 | vista (cara **superior**, va contra el granito) | canto de DIV-01 |
| PIS-02 | 3 `TOR-AGL-7x158`: h = 481,5; v = 50, 179 y 308 | oculta (cara inferior) | canto de DIV-01 |
| PIS-01 | 4 `TUE-516`: h = 55 y 220; v = 40 y 333 | oculta (cara inferior) | niveladores NIV-01..04 |
| PIS-02 | 6 `TUE-516`: h = 55, 529 y 976,5; v = 40 y 333 | oculta (cara inferior) | niveladores NIV-05..10 |
| TEC-01 | Sin perforaciones | – | – |
| DIV-01 | Sin perforaciones propias. Lleva correderas en las dos caras (2.6) | – | – |

**Tuercas `TUE-516`.** Su centro queda a 70 mm de la cara exterior del costado: 55 en la pieza + 15 del costado (diseno §9 A3). Las dos de PIS-02 en h = 529 quedan a 40 de DIV-01, del lado de MD-A (README).

1. Perfore pasante cada punto con la broca de la tuerca (PENDIENTE, 0.5 punto 2).
2. Por la **cara inferior**, clave la tuerca con el martillo hasta que la brida asiente y las 4 puntas entren en el tablero.
3. Hágalo con la pieza suelta y apoyada en una superficie firme, nunca con el casco armado.

**Advertencias:**

- **TEC-02:** sus 3 cabezas quedan en la cara que va contra el granito. Avellánelas a ras y **no les ponga tapatornillos** (planos, hoja 2).
- **LAT-04:** los 4 agujeros a SEP se avellanan por la cara **interior**, a ras, para que no rocen el cajón.
- **Rosca del nivelador:** puede asomar unos 7 a 10 mm sobre el piso del casco, bajo los cajones de la fila 3, que tienen 10 de holgura (planos, hoja 1). Compruébelo con la pieza. Cortar la rosca "si hace falta" lo dice el plano, pero no hay herramienta para cortar metal en la lista: PENDIENTE.

### 2.2 Tapas y tacos: REL-01, REL-03, TAC-01..06

**Herramientas:** brocas de madera, avellanador. **Plano:** hoja 4.

![Hoja 4: REL y TAC](planos-4.png)

| Pieza | Perforaciones | Cara de entrada | Va hacia |
|---|---|---|---|
| REL-01 | 10 `TOR-AGL-7x158`: h = 13,5 y 83,5; v = 65, 235, 405, 575 y 745 | vista (frente, lado cocina) | cantos de TAC-01+04 (h 13,5) y TAC-02+05 (h 83,5) |
| REL-03 | 5 `TOR-AGL-7x158`: h = 60,5; v = 65, 235, 405, 575 y 745 | vista (frente) | canto de TAC-03+06 |
| TAC-01 | 5 `TOR-AGL-6x1`: h = 26; v = 85, 220, 390, 560 y 730 | vista | cara exterior de LAT-03 |
| TAC-02 | 5, en las mismas cotas | oculta | cara exterior de LAT-02 |
| TAC-03 | 5, en las mismas cotas | oculta | cara exterior de LAT-04 |
| TAC-04 | 4 `TOR-AGL-6x1`: h = 25; v = 135, 305, 475 y 645 | vista | TAC-01 |
| TAC-05 | 4, en las mismas cotas | oculta | TAC-02 |
| TAC-06 | 4, en las mismas cotas | oculta | TAC-03 |

- En REL-01 y REL-03, avellane para que entre la tapa `TAP-OLMO-12`: 10 en REL-01 y 5 en REL-03.
- Las cotas de los tacos ya tienen en cuenta las correderas: los tornillos se subieron por encima de su franja (diseno §9 A2). No los mueva.
- Lije la melamina de las caras que se van a pegar: la cara de TAC-01..03 que recibe la segunda capa y la cara de TAC-04..06 que apoya en ella.

### 2.3 Trasera: FON-01

**Herramientas:** brocas de madera, avellanador. **Plano:** hoja 3.

- 41 `TOR-AGL-7x158`. Entran por la cara **oculta** de la vista desde la cocina, es decir **por la cara de la sala**, que queda a la vista. Las cotas son las de la hoja 3 y del CSV: columnas sobre los cantos de LAT-04, DIV-01, LAT-03, LAT-02 y LAT-01, y filas en v = 7,5 y v = 802,5 sobre los cantos de PIS y TEC.
- Como entran por la cara de la sala, mida `h` desde el canto del **lado de la pared** (efecto espejo, 2.0).
- Avellane por la cara de la sala, a la medida de `TAP-OLMO-12` (41 tapas).
- **[cadera]** FON-01 mide 1542 × 810. Muévala entre dos personas.

### 2.4 Separador: SEP-01..05

**Herramientas:** brocas de madera, avellanador, lija. **Plano:** hoja 5.

![Hoja 5: SEP y FRE-01](planos-5.png)

Todas las cotas son de la vista desde +X, con entrada por la cara vista. Las capas de SEP no llevan canto.

| Capa | Patrón | Perforaciones (h; v) | Tornillo |
|---|---|---|---|
| SEP-01 | Anclajes | 2: (75; 35) y (75; 165), uno sobre otro, a unos 130 entre ejes | Chazo según la variante (0.5, punto 8) |
| SEP-02 | A | (35; 60), (115; 60), (35; 140), (115; 140) | 4 `TOR-AGL-6x1`. El de 7x1-5/8 llegaría al muro |
| SEP-03 | B | (75; 80), (75; 120), (20; 100), (130; 100) | 4 `TOR-AGL-7x158` |
| SEP-04 | C | (35; 20), (115; 20), (35; 180), (115; 180) | 4 `TOR-AGL-7x158` |
| SEP-05 | A | Las mismas de SEP-02 | 4 `TOR-AGL-7x158` |

- En SEP-01, el diámetro del agujero depende del chazo (PENDIENTE). Avellane para que la cabeza quede a ras, porque encima va SEP-02.
- Avellane todas las capas a ras: cada capa tapa las cabezas de la anterior.
- Lije la melamina de las dos caras de contacto entre capas (diseno §6).

### 2.5 Frentes y cajones

**Herramientas:** brocas de madera, avellanador. **Planos:** hoja 5 (FRE-01), hoja 6 (FRE-02..09 y costados derechos de la fila 1) y hojas 7 a 10 (resto de las piezas CAJ).

![Hoja 6: FRE y CAJ](planos-6.png)

| Pieza | Perforaciones | Cara de entrada |
|---|---|---|
| FRE-01..09 | 2 agujeros de manija `MAN-192` (cc 192). Fila 1: v = 275; filas 2 y 3: v = 203. h = 150,8 / 342,8 en MD-B; 185 / 377 en MD-A; 55 / 247 en MI | oculta (dorso del frente) |
| CAJ-nn-DE | 2 agujeros de manija (tabla del paso 4) + 4 `TOR-AGL-6x1` para el frente | oculta (cara interior del cajón) |
| CAJ-nn-CD | 4 `TOR-AGL-7x158`: h = 7,5 y 342,5. v = 50 y 220 en la fila 1; v = 50 y 145 en las filas 2 y 3 | vista (cara exterior) |
| CAJ-nn-CI | 4, en las mismas cotas | oculta (cara exterior) |
| CAJ-nn-PI | 12 `TOR-AGL-7x158` (MD-B y MD-A) o 10 (MI) | oculta (cara inferior) |
| CAJ-nn-TR | Sin perforaciones (recibe los tornillos de los costados y del fondo) | – |

Advertencias:

- **Agujeros de manija en FRE.** El tornillo entra por el dorso. Perfore con un retazo apretado contra la cara vista para que no se astille. En la tienda, compruebe con una manija que los agujeros coinciden (cc 192).
- **Agujeros de manija en DE.** En MD-B y MD-A no son simétricos: mida `h` desde el extremo del costado CI. La forma más segura es marcarlos en la cara de la DE que apoya contra el frente, tal como están dibujados, y perforar pasante.
- **Costados de cajón.** Las cabezas quedan en la cara exterior, donde va la corredera. Si no quedan a ras, la corredera no asienta.
- **Cajones MI (CAJ-07..09).** Los agujeros de manija de la DE quedan a 13 mm de cada costado. Compruebe que el taladro con la punta cabe en ese rincón por dentro del cajón. No hay destornillador manual en la lista de herramientas: PENDIENTE.

### 2.6 Correderas `COR-350-CL` (9 pares)

**Herrajes:** 9 pares. Cada par trae 12 tornillos. **Herramientas:** brocas de madera, puntas de atornillar.

- **Perfore según la plantilla o las instrucciones del fabricante.** La posición dibujada en los planos es **PROPUESTA**: sirve solo como referencia de altura.
- Huellas PROPUESTAS (`v` desde el canto inferior de la pieza):
  - LAT-01..04: fila 3 en v 40–85, fila 2 en v 271–316 y fila 1 en v 515–560.
  - DIV-01: v 25–70, 256–301 y 500–545.
  - Costados de cajón: v 0–45, a ras de la base del costado.
- El retranqueo desde el canto delantero sale de la plantilla.
- Caras que llevan corredera, por columna (siempre la cara **interior** del vano):
  - MD-B: LAT-04 (cara vista) y la cara de DIV-01 hacia la pared.
  - MD-A: la cara de DIV-01 hacia la pata y LAT-03 (cara oculta).
  - MI: LAT-02 (cara vista) y LAT-01 (cara oculta).
- **DIV-01 lleva correderas en las dos caras, a la misma altura.** Antes de atornillar, compruebe que los tornillos de un lado no se cruzan con los del otro dentro de los 15 mm del divisor. El largo de los tornillos de la corredera no está publicado: PENDIENTE. Si se cruzan, consulte antes de seguir.
- En LAT-01 la cara exterior queda a la vista. Ningún tornillo de corredera debe asomar por ella.

---

## 3. Armado de los cascos MD y MI

**[cadera]** Arme los cascos a la altura de la cintura. Un casco sin trasera se descuadra fácilmente: muévalo con cuidado y entre dos personas, sobre todo el MD. Queda escuadrado del todo cuando se atornilla FON-01, en el paso 5g.

### 3.1 Casco MD (LAT-03, LAT-04, TEC-02, PIS-02, DIV-01)

![Explotado, hoja 2: casco MD](explotado-2.png)

**Piezas:** LAT-03, LAT-04, TEC-02, PIS-02, DIV-01, TAC-01, TAC-04, TAC-03 y TAC-06.

**Herrajes:**

- 18 `TOR-AGL-7x158`: 6 en LAT-03, 6 en LAT-04, 3 en TEC-02 y 3 en PIS-02.
- 10 `TOR-AGL-6x1` para la primera capa de tacos (5 en TAC-01, 5 en TAC-03) y 8 para la segunda (4 en TAC-04, 4 en TAC-06).
- `PEG-CARPINCOL-1KG`.
- La parte del casco de 6 pares `COR-350-CL`.

**Herramientas:** taladro (sin percusión), brocas de madera, puntas de atornillar, lija.

**a) Tacos dobles en los costados, ANTES de armar e instalar.** Ya instalado el mueble, el taladro no cabe (explotado, hoja 1).

1. TAC-01 va en la cara **exterior** de LAT-03 (lado pata) y TAC-03 en la cara **exterior** de LAT-04 (lado pared).
2. Posición (modelo): el canto delantero del taco **asoma 2 mm** por delante del canto delantero del costado, para que REL apoye sobre él. El taco queda a 15 mm del canto inferior y a 15 del superior del costado.
3. Atornille la primera capa desde la cara del taco: 5 `TOR-AGL-6x1` en TAC-01 y 5 en TAC-03. El piloto en el costado **no debe atravesarlo**: el tornillo de 25,4 mm entra unos 10 en el costado de 15.
4. Segunda capa: ponga pegante en las caras lijadas y coloque TAC-04 sobre TAC-01 y TAC-06 sobre TAC-03, con los cantos alineados. Atornille 4 `TOR-AGL-6x1` en cada una, desde su cara.
5. Así quedan los tacos dobles **TAC-01+04 en LAT-03** y **TAC-03+06 en LAT-04**, de 30 mm cada uno.

**b) Correderas antes de cerrar el casco.** Atornille la parte del casco de las correderas (2.6):

- 3 en la cara interior de LAT-04;
- 3 en cada cara de DIV-01 (6 en total);
- 3 en la cara interior de LAT-03.

**c) Divisor con techo y piso.**

1. Apoye DIV-01 sobre PIS-02, centrado en h = 481,5 de PIS-02 y medido desde el lado de LAT-04.
2. Perfore los pilotos en el canto de DIV-01 y atornille los 3 `TOR-AGL-7x158` desde la cara inferior de PIS-02.
3. Ponga TEC-02 encima y atornille los 3 `TOR-AGL-7x158` desde arriba, hacia el canto superior de DIV-01.
4. Los cantos delanteros (los que llevan canto) de PIS-02, DIV-01 y TEC-02 deben quedar en el mismo plano.

**d) Costados.**

1. Coloque LAT-04 en el extremo del lado pared, con el canto delantero alineado con los de TEC y PIS.
2. Perfore los pilotos en los cantos de PIS-02 y TEC-02 y atornille 6 `TOR-AGL-7x158` desde la cara exterior.
3. Repita con LAT-03 en el lado pata (6 tornillos).

**Advertencias:**

- Use pegante solo en los tacos (y en SEP, en el paso 5a). Las demás uniones van solo atornilladas.
- No apriete de más: el tornillo puede barrer la rosca en el aglomerado.
- Las cabezas de TEC-02 deben quedar a ras y sin tapa.

### 3.2 Casco MI (LAT-01, LAT-02, TEC-01, PIS-01)

![Explotado, hoja 3: casco MI](explotado-3.png)

**Piezas:** LAT-01, LAT-02, TEC-01, PIS-01, TAC-02 y TAC-05.

**Herrajes:** 12 `TOR-AGL-7x158` (6 en LAT-01, 6 en LAT-02); 5 `TOR-AGL-6x1` en TAC-02 y 4 en TAC-05; pegante; la parte del casco de 3 pares `COR-350-CL`.

1. **Taco doble TAC-02+05:** va en la cara **exterior** de LAT-02 (lado pata), en la misma posición que en el casco MD. TAC-02 se atornilla con 5 `TOR-AGL-6x1` desde su cara. TAC-05 se pega y se atornilla con 4.
2. **Correderas:** 3 en la cara interior de LAT-02 y 3 en la cara interior de LAT-01.
3. **Costados:** PIS-01 y TEC-01 entre LAT-01 y LAT-02, con 6 `TOR-AGL-7x158` desde la cara exterior de cada costado.

**Advertencia:** la cara exterior de LAT-01 queda a la vista en el extremo libre. Sus 6 cabezas se avellanan y se tapan con `TAP-OLMO-12` al final (paso 6).

### 3.3 Niveladores

Enrosque los 10 `NIV-516` en sus tuercas (4 en PIS-01 y 6 en PIS-02) y déjelos a unos **25 mm** bajo el piso del casco. Hágalo de pie, con el casco de lado, entre dos personas y sin agacharse. Si el casco no se puede poner de lado sin cargarlo agachada, deje este paso para el sitio (paso 5b).

---

## 4. Cajones (9 unidades)

![Explotado, hoja 4: cajón tipo CAJ-04](explotado-4.png)

**Herramientas:** taladro sin percusión, brocas de madera, avellanador, puntas de atornillar.
**Planos:** hojas 5 a 10.

Todos los cajones se arman igual. CAJ-04 es el de la olla. Cada cajón lleva:

- 2 costados (CI, CD), una delantera interior (DE), una trasera (TR) y un fondo (PI);
- su frente FRE con el mismo número;
- un par de `COR-350-CL` y una `MAN-192`.

### 4.1 Medidas por cajón (del modelo, `README.md`)

Medidas en mm (largo × alto × 15, o ancho × alto para el frente). Manija: posición de los 2 agujeros (h; v).

| Cajón | Columna / fila | CI, CD | DE, TR | PI | Frente | Manija en FRE | Manija en DE | Tornillos del PI |
|---|---|---|---|---|---|---|---|---|
| CAJ-01 | MD-B / 1 | 350 × 270 | 417 × 270 | 447 × 350 | FRE-01, 493,5 × 315 | 150,8 / 342,8; 275 | 108,8 / 300,8; 252 | 12 |
| CAJ-02 | MD-B / 2 | 350 × 195 | 417 × 195 | 447 × 350 | FRE-02, 493,5 × 243 | 150,8 / 342,8; 203 | 108,8 / 300,8; 178 | 12 |
| CAJ-03 | MD-B / 3 | 350 × 195 | 417 × 195 | 447 × 350 | FRE-03, 493,5 × 243 | 150,8 / 342,8; 203 | 108,8 / 300,8; 163 | 12 |
| **CAJ-04 (olla)** | MD-A / 1 | 350 × 270 | 485,5 × 270 | 515,5 × 350 | FRE-04, 562 × 315 | 185 / 377; 275 | 150,5 / 342,5; 252 | 12 |
| CAJ-05 | MD-A / 2 | 350 × 195 | 485,5 × 195 | 515,5 × 350 | FRE-05, 562 × 243 | 185 / 377; 203 | 150,5 / 342,5; 178 | 12 |
| CAJ-06 | MD-A / 3 | 350 × 195 | 485,5 × 195 | 515,5 × 350 | FRE-06, 562 × 243 | 185 / 377; 203 | 150,5 / 342,5; 163 | 12 |
| CAJ-07 | MI / 1 | 350 × 270 | 218 × 270 | 248 × 350 | FRE-07, 302 × 315 | 55 / 247; 275 | 13 / 205; 252 | 10 |
| CAJ-08 | MI / 2 | 350 × 195 | 218 × 195 | 248 × 350 | FRE-08, 302 × 243 | 55 / 247; 203 | 13 / 205; 178 | 10 |
| CAJ-09 | MI / 3 | 350 × 195 | 218 × 195 | 248 × 350 | FRE-09, 302 × 243 | 55 / 247; 203 | 13 / 205; 163 | 10 |

Herrajes por cajón:

- 8 `TOR-AGL-7x158` en los costados;
- 12 o 10 `TOR-AGL-7x158` en el fondo;
- 4 `TOR-AGL-6x1` en el frente;
- 1 par de `COR-350-CL` y 1 `MAN-192` con sus 2 tornillos.

Total de los 9 cajones: 72 + 102 = 174 `TOR-AGL-7x158` y 36 `TOR-AGL-6x1`.

### 4.2 Pasos por cajón

**a) Caja: costados a la delantera y la trasera.**

1. Ponga DE y TR entre CI y CD, con los cantos superiores (los que llevan canto) hacia arriba y a ras.
2. Perfore los pilotos en los cantos de DE y TR.
3. Atornille 4 `TOR-AGL-7x158` desde la cara exterior de cada costado: 2 hacia DE (h = 7,5) y 2 hacia TR (h = 342,5).

**b) Fondo por debajo.**

1. Apoye PI bajo la caja, a ras con las caras exteriores de los costados, de DE y de TR.
2. Atornille desde abajo: 12 `TOR-AGL-7x158` en MD-B y MD-A, o 10 en MI, hacia los cantos inferiores de CI, CD, DE y TR.

**c) Correderas.** Atornille la parte del cajón en la cara exterior de cada costado, según la plantilla del fabricante. La posición PROPUESTA está a ras de la base del costado (v 0–45). Las cabezas de los tornillos de los costados deben estar a ras.

**d) Frente desde dentro.**

1. Ponga el frente FRE contra la delantera, con los agujeros de manija del frente alineados con los de la DE. Así queda en la posición del modelo.
2. Para sostener la alineación, pase una broca o los tornillos de la manija por los agujeros.
3. Desde dentro del cajón, atornille 4 `TOR-AGL-6x1` por los agujeros de la DE, a 50 mm de las esquinas de la delantera.
4. **El piloto en el frente no debe atravesarlo**: el tornillo entra unos 10 mm en un frente de 15. Marque en la broca la profundidad (no hay tope de profundidad en la lista: PENDIENTE cómo).

**e) Manija.**

1. Desde dentro del cajón, pase los 2 tornillos de la `MAN-192` por la DE y el frente (30 mm en total) y enrósquelos en la manija.
2. Si no alcanzan, no fuerce: es el PENDIENTE 3 de 0.5.

**Advertencias:**

- **[cadera]** Los cajones de la fila 1 pesan más (CAJ-04 pesa unos 8,5 kg en tablero solo, por cálculo). Ármelos y muévalos a la altura de la cintura.
- Guarde cada cajón armado con su número a la vista. Todavía **no se cuelgan**: eso se hace en el paso 5h.

---

## 5. Instalación en sitio (este orden es obligatorio, diseno §4)

![Explotado, hoja 1: conjunto e instalación](explotado-1.png)
![Plano de conjunto](planos-1.png)

Orden: **a)** SEP al muro → **b)** meter MD y MI → **c)** nivelar y acuñar → **d)** calza → **e)** LAT-04 → SEP → **f)** REL-01 y REL-03 → **g)** FON-01 → **h)** colgar los cajones.

> Recordatorio: hasta terminar el paso **e**, no cuelgue cajones ni apoye peso en el mueble.

### a) Separador SEP en el muro

**Piezas:** SEP-01..05.

**Herrajes:**

- Variante A (muro hueco): 2 `CHZ-COL-516x2` + 2 `TOR-MAD-12x312`.
- Variante B (concreto o macizo): 2 `CHZ-14x278`.
- 4 `TOR-AGL-6x1` (SEP-02) y 12 `TOR-AGL-7x158` (SEP-03, -04 y -05).
- `PEG-CARPINCOL-1KG`.

**Herramientas:** taladro percutor con broca de mampostería (con percusión en el muro), brocas de madera, martillo (variante B), puntas de atornillar, nivel, lija.

1. **Ubicación (modelo; planos, hoja 1).** SEP-01 va contra el muro, del lado pared:
   - en fondo, de 225 a 375 mm medidos desde el canto del granito del lado de la cocina;
   - en altura, de 615 a 815 mm medidos desde el piso.
   - Así los anclajes quedan a unos 300 mm del canto del granito y a 650 y 780 mm del piso.
   - **[cadera]** Es una altura de trabajo de pie.
2. **Antes de perforar el muro,** compruebe que por ahí no pasan tuberías ni cables. No hay detector en la lista: PENDIENTE cómo comprobarlo (planos de la casa, ubicación de tomas e interruptores).
3. Presente SEP-01, nivélela y marque el muro a través de sus 2 agujeros.
4. Perfore el muro con el diámetro y la profundidad del chazo (PENDIENTE, 0.5 punto 4).
   - **Variante A, muro hueco:** meta el `CHZ-COL-516x2` y atornille el `TOR-MAD-12x312` a través de SEP-01. La punta debe quedar en la cavidad del ladrillo. Si topa con una pared interna, el chazo no colapsa bien (catálogo).
   - **Variante B, concreto:** instale el `CHZ-14x278` a través de SEP-01 con el martillo, como dice el empaque. No está confirmado si trae tornillo (PENDIENTE 6).
   - En las dos variantes, la cabeza debe quedar **a ras** de SEP-01.
5. **Capas SEP-02 a SEP-05,** una por una:
   1. Lije la melamina de las dos caras de contacto.
   2. Ponga pegante.
   3. Presente la capa alineada con la anterior.
   4. Atorníllela con su patrón: SEP-02 con el **A** (4 `TOR-AGL-6x1`), SEP-03 con el **B** (4 `TOR-AGL-7x158`), SEP-04 con el **C** (4 `TOR-AGL-7x158`) y SEP-05 con el **A** (4 `TOR-AGL-7x158`).
   - Los patrones van desfasados para que los tornillos no choquen entre capas (diseno §9 A1).
6. Respete el secado final del pegante, 30 min según la ficha, antes de cargar el separador en el paso e. El tiempo de prensado no está publicado.

**Advertencias:**

- En SEP-02 use solo `TOR-AGL-6x1`: el de 7x1-5/8 llegaría al muro.
- No cambie el orden de los patrones.
- El pegante no es resistente al agua (ficha).

### b) Meter MD y MI desde la cocina

**Piezas:** casco MD y casco MI, armados y sin cajones.

1. Revise que los niveladores estén a unos 25 mm (paso 3.3). Con 810 de casco, el mueble queda a 5 mm del granito (25 + 810 = 835, frente a 840). Si roza al entrar, baje los niveladores hacia el mínimo del rango. Ese mínimo está estimado en 15 y debe comprobarlo con la pieza.
2. Entre **MD** desde la cocina, a la **izquierda de la pata** (lado pared), empujándolo hacia el fondo. LAT-04 pasa a pocos milímetros de SEP.
3. Entre **MI** a la **derecha de la pata** (extremo libre).
4. Posición del modelo:
   - 10 mm de LAT-03 a la pata y 10 mm de LAT-02 a la pata;
   - LAT-04 a 78,5 mm del muro;
   - el borde de MI a 5 mm del extremo libre de la barra;
   - los cantos delanteros a 22 mm detrás del canto del granito.
   - La separación final entre los módulos la fijan REL-01 y FON-01.

**[cadera]** Empuje el mueble con las manos a la altura de la cintura y sin girar el tronco. Muévalo entre dos personas (MD pesa unos 18 kg más las correderas). No lo levante agachada.

### c) Nivelar y acuñar contra el granito

**Herrajes:** los 10 `NIV-516`. **Herramientas:** nivel, llave de 12 mm.

1. Con el nivel, compruebe los costados a plomo y el piso del casco a nivel. Corrija con los niveladores.
   - Los niveladores delanteros se alcanzan desde la cocina, porque todavía no hay cajones.
   - Los traseros se alcanzan desde la sala, porque todavía no está FON-01.
2. Suba todos los niveladores por igual hasta que TEC-01 y TEC-02 queden **apretadas contra la cara inferior del granito**. La holgura de 5 mm se cierra y los niveladores quedan en unos **30 mm**. Así el mueble queda trabado entre el piso y la barra (diseno §4).
3. Vuelva a comprobar el plomo de los costados.

**Advertencias:**

- **[cadera]** Este paso es a ras del piso. Hágalo de rodillas (con rodillera o cojín) o sentada, sin doblarse desde la cadera. Descanse entre nivelador y nivelador. No cargue nada en esa postura.
- No hay un criterio de apriete definido: PENDIENTE. Apriete hasta que el mueble quede firme, sin forzar la llave.
- Si el nivelador llega al final de su rosca antes de acuñar, pare. El rango real no alcanza (PENDIENTE 7).
- Las cabezas de la cara superior de TEC-02 tocan el granito: deben estar a ras y **no llevan tapatornillos**.

### d) Calza entre SEP-05 y LAT-04

**Material:** 3 o 4 tiras de unos 15 × 150 mm, cortadas del canto de un MDF de 15 suyo (`CALZA-MDF15`). **Herramienta:** sierra circular con guía.

1. Con el mueble ya acuñado, mida el hueco real entre la cara de SEP-05 y la cara exterior de LAT-04. El nominal es 3,5 mm y el rango previsto es de 0 a 5.
2. Corte las tiras al grueso de ese hueco con la sierra circular y la guía, dejando **la tira del lado libre** de la hoja, no entre la hoja y la guía (diseno §6).
3. Meta las tiras **junto a los tornillos LAT-04 → SEP**, por detrás, desde el lado de la sala (FON-01 todavía no está puesta).

**Advertencias:**

- Las tiras finas pueden salir disparadas: no se ponga en la línea de la hoja y use la guía.
- Si el hueco mide más de 5 o el módulo no entra (menos de 0), pare y consulte.
- No está definido cómo se sostienen las tiras mientras se atornilla (pegante, cinta u otra persona): PENDIENTE.
- Tampoco está definida su orientación (vertical u horizontal): PENDIENTE.

### e) Atornillar LAT-04 a SEP desde dentro del cajón MD-B

**Herrajes:** 4 `TOR-AGL-7x158` con el **patrón B**. **Herramientas:** taladro sin percusión, broca de madera, puntas de atornillar.

1. Dentro del vano vacío de MD-B, en la zona de la fila 1, use los 4 agujeros que hizo en LAT-04 (paso 2.1): (h 223; v 690), (278; 670), (278; 710), (333; 690).
2. Perfore el piloto en SEP-05 a través de la calza.
3. Atornille. El tornillo cruza 15 de LAT-04 más la calza y entra en SEP.
4. **[cadera]** Queda a unos 700 mm del piso: se trabaja de pie.

**Advertencias:**

- Las cabezas deben quedar a ras de la cara interior, para no rozar el cajón CAJ-01.
- Desde aquí el mueble está acuñado y anclado. Aun así, todavía no cuelgue cajones: siga con f y g.

### f) REL-01 y REL-03 a los tacos dobles

**Piezas:** REL-01 y REL-03. **Herrajes:** 15 `TOR-AGL-7x158` (10 en REL-01, 5 en REL-03) y 15 `TAP-OLMO-12`. **Herramientas:** taladro, broca de madera, avellanador, puntas de atornillar.

1. **REL-01** va en el plano de los frentes, entre las columnas MD-A y MI, frente a la pata.
   - Se atornilla en h = 13,5 al canto de **TAC-01+04** (en LAT-03) y en h = 83,5 al canto de **TAC-02+05** (en LAT-02). Son 5 tornillos en cada taco, al eje del taco doble, a 13,5 mm del canto visto.
   - Deje una junta de 3 mm con los frentes de cada lado. Use FRE-04..09 como referencia cuando cuelgue los cajones, o mida 3 mm en los cantos.
2. **REL-03** tapa el hueco junto a la pared y se atornilla en h = 60,5 al canto de **TAC-03+06** (en LAT-04), con 5 tornillos.
   - Su posición a 3 mm del muro es PROPUESTA: ajústela en obra.
   - Si el muro no está a plomo y REL-03 no entra, no la recorte sin consultar: lleva canto en los 4 lados.
3. Perfore el piloto en el canto de cada taco a través de los agujeros de REL, avellane y atornille.
4. Ponga una tapa `TAP-OLMO-12` sobre cada cabeza. Si prefiere, deje las tapas para el final (paso 6), por si tiene que desmontar algo.

**Advertencia:** compruebe que las manijas del horno y del gabinete pasan por delante de REL-03 sin chocar. En el diseño figura como PENDIENTE.

### g) FON-01 al final, desde la sala

**Pieza:** FON-01. **Herrajes:** 41 `TOR-AGL-7x158` y 41 `TAP-OLMO-12`. **Herramientas:** taladro, broca de madera, avellanador, puntas de atornillar.

1. Presente FON-01 desde la sala sobre los cantos traseros de MD y MI.
2. Alinee su canto inferior con la **cara inferior de los pisos** del casco, no con el piso de la casa: después de acuñar, el casco queda a unos 30 del suelo. Las filas de tornillos en v = 7,5 y v = 802,5 deben caer en los cantos de PIS y TEC.
3. En horizontal, ubíquela de modo que la primera columna de agujeros (h = 83, medida desde el canto del lado pared) caiga en el centro del canto de LAT-04. Según el modelo, el borde queda entonces a 3 mm del muro.
4. Perfore los pilotos en los cantos a través de los agujeros y atornille los 41.
5. FON-01 une los dos módulos y deja la pata encerrada.
6. Ponga las 41 tapas `TAP-OLMO-12`.

**Advertencias:**

- **[cadera]** FON-01 pesa unos 13 kg y mide 1542 × 810. Una persona la sostiene y otra atornilla.
- La fila de abajo (v = 7,5) queda a unos 37 mm del piso: atorníllela de rodillas o sentada, sin cargar la pieza en esa postura.
- Empiece por algunos tornillos altos para que la pieza quede colgada y la otra persona pueda soltarla.

### h) Colgar los cajones y regular

**Piezas:** CAJ-01..09, ya con frente y manija. **Herrajes:** las correderas ya instaladas.

1. Cuelgue cada cajón en su vano según las instrucciones del fabricante de la corredera:
   - CAJ-01..03 en MD-B;
   - CAJ-04..06 en MD-A;
   - CAJ-07..09 en MI;
   - de arriba hacia abajo.
2. Compruebe:
   - juntas de 3 mm entre frentes, con REL-01 y con REL-03;
   - 3 mm entre FRE-01, FRE-04 y FRE-07 y el granito;
   - los frentes de MD-B a 80 mm del muro;
   - que los cajones abren hasta el final y cierran con el cierre lento sin rozar;
   - que los cajones de la fila 3 no rozan con la rosca de los niveladores (2.1).
3. **Regular:** la ficha de `COR-350-CL` no dice si la corredera trae regulación (PENDIENTE). Si un frente queda desalineado, afloje los 4 `TOR-AGL-6x1` del frente, corríjalo y vuelva a apretarlos.

**Advertencia [cadera]:** los cajones de la fila 3 se cuelgan a ras del piso. Hágalo con el cajón vacío, de rodillas o sentada. Si puede, que otra persona le pase el cajón.

---

## 6. Verificación final y uso

### 6.1 Verificación

- [ ] TEC-01 y TEC-02 apretadas contra el granito. El mueble no se mueve al empujarlo arriba.
- [ ] Costados a plomo (nivel).
- [ ] LAT-04 atornillada a SEP con 4 tornillos y calza.
- [ ] REL-01, REL-03 y FON-01 completamente atornilladas.
- [ ] 62 tapas `TAP-OLMO-12`: FON-01 41, REL-01 10, REL-03 5 y cara exterior de LAT-01 6. Ninguna en la cara superior de TEC.
- [ ] Los 9 cajones abren y cierran sin rozar. Juntas de 3 mm.
- [ ] Las manijas del horno y del gabinete no chocan con REL-03.
- [ ] Prueba de la olla en CAJ-04: según el modelo cabe con el mango hacia el costado y quedan 40 mm hasta TEC-02. Abra y cierre con la olla dentro.

### 6.2 Qué va en cada cajón (diseno §3)

| Fila (Z del frente) | Cajones | Contenido |
|---|---|---|
| 1, arriba (517–832) | **CAJ-04 (MD-A): olla a presión** y ollas grandes. CAJ-01 (MD-B) y CAJ-07 (MI): uso diario | Lo más pesado y lo más usado. Se saca a la altura de la cintura, sin agacharse |
| 2 (271–514) | CAJ-02, CAJ-05, CAJ-08 | Ollas medianas, alimentos de 1 kg |
| 3, abajo (25–268) | CAJ-03, CAJ-06, CAJ-09 | **Solo cosas livianas y de poco uso** |

- **La olla a presión va en CAJ-04,** con el mango hacia el costado. No cabe en MD-B (CAJ-01..03) ni en MI (CAJ-07..09).
- **Lo pesado va arriba y lo liviano abajo.** Así no se carga peso desde abajo.
- El módulo MI (cajones angostos, unos 218 mm por dentro) es para paquetes y utensilios.
- Carga de la corredera: 30 kg según el catálogo, pero la ficha no dice si es por par o por riel. Mientras no se aclare, no ponga más de 30 kg en un cajón.
- Las manijas sobresalen unos 32 mm del canto del granito hacia la cocina. Cuidado al pasar cerca.
- No se apoye ni se suba en los cajones abiertos.

---

## 7. Mantenimiento

- **Humedad:** el tablero es MDP **RH** (resistente a la humedad, según el catálogo). No es impermeable. Seque enseguida los derrames, sobre todo en los cantos y en el piso del mueble. El pegante de SEP y de los tacos no es resistente al agua (ficha).
- **Canto:** si un canto se despega, vuelva a pegarlo con la plancha antes de que entre humedad en el tablero.
- **Reapriete:** de vez en cuando revise los tornillos de los frentes, las manijas y las correderas. Apriete con suavidad, porque en el aglomerado la rosca se barre. La frecuencia no está definida en las fuentes.
- **Niveladores y acuñado:** compruebe de vez en cuando que TEC sigue apretado contra el granito y que el mueble no se mueve. Con el mueble terminado, los niveladores quedan detrás de los frentes de la fila 3 (lado cocina) y de FON-01 (lado sala). Las fuentes no dicen cómo alcanzarlos sin desmontar: PENDIENTE. Si hay que reajustarlos, es trabajo a ras del piso con la llave de 12 mm (**[cadera]**, ver 5c).
- **Correderas:** retire las migas y la suciedad de los rieles. No supere la carga (ver 6.2). La ficha no indica lubricación ni mantenimiento: siga las instrucciones del fabricante.

---

## 8. Supuestos y pendientes

**Datos de herrajes y uniones (bloquean la perforación):**

- Diámetros de las brocas piloto y de paso de `TOR-AGL-7x158` y `TOR-AGL-6x1`: no publicados.
- Broca y diámetro de la brida de `TUE-516`: no publicados.
- `MAN-192`: largo de los tornillos incluidos (deben cruzar 30 mm más la rosca), broca del agujero y largo total de la manija: no publicados.
- Chazos `CHZ-COL-516x2` y `CHZ-14x278`: no están publicados la broca, la carga ni el espesor máximo de fijación. Tampoco si el colapsible sirve en concreto.
- `TOR-MAD-12x312`: largo real (3" o 3-1/2") y compatibilidad con el colapsible, sin confirmar.
- `CHZ-14x278`: no se sabe si trae tornillo o puntilla, ni de qué material y cabeza es.
- `NIV-516`: el rango de 15 a 38 es ESTIMADO y debía verificarse antes de cortar. Tampoco está resuelto qué hacer si la rosca asoma más de la holgura de 10 bajo la fila 3: cortarla requiere una herramienta para metal que no está en la lista. No está definido cómo alcanzar los niveladores con el mueble terminado.
- Tipo de muro sin confirmar. Define la variante A o B del anclaje.
- `COR-350-CL`:
  - el largo de los tornillos no está publicado; hay riesgo de cruce en DIV-01 (correderas a la misma altura en las dos caras) y de que asomen por la cara vista de LAT-01;
  - no se sabe si la corredera tiene regulación;
  - no se sabe si la carga de 30 kg es por par o por riel.
- `CAN-OLMO-22`: pegante preaplicado sin confirmar (si no lo trae, falta el pegante de canto y la plancha no sirve), tono por comparar y sin stock al 2026-11-28. El margen de desperdicio también está PENDIENTE.
- `PEG-CARPINCOL-1KG`: no se sabe si sirve sobre melamina lijada; el tiempo de prensado no está publicado.
- `TAP-OLMO-12`: no se sabe cuántas tapas trae el paquete.

**Herramientas y medios que no están en `herramientas_disponibles`:**

- Flexómetro, escuadra, lápiz, prensas o sargentos, tope de profundidad para brocas, destornillador manual, detector de cables y tuberías, y equipo de protección (gafas, tapabocas).
- Mesa o caballetes para trabajar a la altura de la cintura.

**Del diseño y el modelo (PROPUESTA o sin confirmar):**

- Posición de las correderas en los planos: PROPUESTA. Se perfora según la plantilla del fabricante.
- Medidas de los tacos (50 × 780), holgura vertical de los cajones (10), posición de los niveladores en fondo (40), eje de la manija a 40 del borde superior del frente, REL-03 a 3 mm del muro y medidas de SEP: PROPUESTA de modelado.
- Holgura de 5 mm al granito y acuñado a unos 30: depende del rango real del nivelador.
- No está definido el criterio de apriete del acuñado.
- Calza: no está definido cómo se sostienen las tiras mientras se atornilla, ni su orientación.
- REL-03: falta confirmar que las manijas del horno y del gabinete pasan por delante sin chocar.
- Veta vertical en FRE, REL, FON y LAT: PROPUESTA. Sentido de la veta en la lámina, supuesto.
- Tolerancia de ±1 mm: "posiblemente", por confirmar con el proveedor.
- Retranqueo de 5 en el extremo libre y holguras de 10 a la pata: por confirmar o ajustables.
- Olla L29690: "44 × 24 × 24 cm" se interpretó como largo con mango × diámetro × alto.
- La verificación numérica del vuelco con los cajones abiertos y cargados no aparece en las fuentes consultadas.
- No consta si el proveedor entrega el sobrante de la lámina 3 para hacer pruebas.

**Supuestos de esta guía:**

- Los pesos (casco MD unos 18 kg, FON-01 unos 13 kg, CAJ-04 unos 8,5 kg) son cálculos con los 10,5 kg/m² de diseno §4, sin herrajes. No son pesos medidos.
- El orden interno del armado del casco (primero los tacos, luego las correderas, luego DIV con PIS y TEC y al final los costados) y el método para alinear el frente con los agujeros de manija se deducen del modelo y de las perforaciones. Las fuentes no los dicen explícitamente.
- Los niveladores traseros solo se alcanzan desde la sala antes de poner FON-01. Esto se deduce de la geometría (FON-01 baja hasta el canto inferior del casco).
- Las tiras de calza se meten desde la sala, antes de FON-01. También se deduce de la geometría.
- En `planos-perforaciones.csv`, las notas de destino de varios cajones apuntan a CAJ-01 o CAJ-02. Por ejemplo, `CAJ-04-CD` dice "hacia el canto de CAJ-01-DE" y `CAJ-05-PI` dice "CAJ-04-CI". Las cotas son correctas, pero cada cajón se atornilla a sus propias piezas (CAJ-nn-DE, -TR, -CI, -CD). Hay que corregir esas notas en el script de planos.
