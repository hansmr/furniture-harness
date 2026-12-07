# Lista de materiales y despiece: Organizador de lavadora

Generado 2026-12-06 desde `modelo/geometria.py`. Rev. E.

## Materiales

| Item | Descripción | Cant. | Unidad | Precio unit. COP | Subtotal COP |
|---|---|---|---|---|---|
| PVC-T-1 | Tubo PVC presión 1" RDE 13.5 x 3 m (confirmar RDE en etiqueta) | 4 | tubo | 19.900 | 79.600 |
| PVC-TEE-1 | Tee 1" presión, para soldar (4 de estante + 8 de esquina en lugar de codos) | 12 | und | PENDIENTE |  |
| TRX-15 | Triplex Refopanel 15 mm 1220 x 2440 (ya disponible) | 1 | hoja | 0 | 0 |
| LIS-18 | Listón 18 x 30 mm (material PENDIENTE) | 4 | und | PENDIENTE |  |
| TOR-1 | Tornillo madera 1-3/4" (44,5 mm) + arandela, tubo a listón; recorrido disponible 51.4 mm (entra ~11 mm en el listón) | 8 | und | PENDIENTE |  |
| TOR-2 | Tornillo madera 1-1/4" (31,8 mm) estante a listón; recorrido disponible 33.0 mm | 8 | und | PENDIENTE |  |
| TOR-3 | Tornillo madera 2" (50,8 mm) panel/diagonal a paral; atraviesa 48.4 mm y la punta asoma ~2.4 mm | 8 | und | PENDIENTE |  |
| TOR-4 | Tornillo madera 1-1/4" (31,8 mm) estante a lateral, desde abajo; entra ~17 mm en el canto del lateral (hacer hueco guía) | 12 | und | PENDIENTE |  |
| ESC-1 | Escuadra metálica antivuelco paral trasero a pared, con tornillos y chazos para el muro | 2 | und | PENDIENTE |  |
| ARA-1 | Arandela para TOR-1 | 8 | und | PENDIENTE |  |
| SOL-PVC-946 | Soldadura PVC Soldaya 1/4 gal (946 cc), Soldacol; rinde ~215 uniones de 1" | 1 | tarro | 53.900 | 53.900 |
| SEL-BAR | Sellador para madera + barniz (elección del usuario) | PENDIENTE | - | PENDIENTE |  |

**Total con precios conocidos: $133.500 COP**
(faltan los precios marcados PENDIENTE).

## Cortes de tubo PVC 1"

| Código | Descripción | Corte (mm) | Extremo A | Extremo B |
|---|---|---|---|---|
| TUB-01 | Paral piso-estante 1 | 1299 | TEE-05 | TEE-01 |
| TUB-02 | Paral estante 1-estante 2 | 429 | TEE-01 | TEE-09 |
| TUB-03 | Paral piso-estante 1 | 1299 | TEE-06 | TEE-02 |
| TUB-04 | Paral estante 1-estante 2 | 429 | TEE-02 | TEE-10 |
| TUB-05 | Paral piso-estante 1 | 1299 | TEE-07 | TEE-03 |
| TUB-06 | Paral estante 1-estante 2 | 429 | TEE-03 | TEE-11 |
| TUB-07 | Paral piso-estante 1 | 1299 | TEE-08 | TEE-04 |
| TUB-08 | Paral estante 1-estante 2 | 429 | TEE-04 | TEE-12 |
| TUB-09 | Larguero piso (fondo) | 554 | TEE-05 | TEE-07 |
| TUB-10 | Larguero piso (fondo) | 554 | TEE-06 | TEE-08 |
| TUB-11 | Larguero estante 1 (ancho) | 684 | TEE-01 | TEE-02 |
| TUB-12 | Larguero estante 1 (ancho) | 684 | TEE-03 | TEE-04 |
| TUB-13 | Larguero estante 2 (ancho) | 684 | TEE-09 | TEE-10 |
| TUB-14 | Larguero estante 2 (ancho) | 684 | TEE-11 | TEE-12 |

Optimización en barras de 3000 mm con 4 mm por corte:

- Barra 1: TUB-01 (1299), TUB-03 (1299). Sobrante 394 mm.
- Barra 2: TUB-05 (1299), TUB-07 (1299). Sobrante 394 mm.
- Barra 3: TUB-11 (684), TUB-12 (684), TUB-13 (684), TUB-14 (684). Sobrante 248 mm.
- Barra 4: TUB-09 (554), TUB-10 (554), TUB-02 (429), TUB-04 (429), TUB-06 (429), TUB-08 (429). Sobrante 152 mm.

## Despiece de madera

| Código | Largo | Ancho | Espesor | Nota |
|---|---|---|---|---|
| EST-01 | 800 | 649 | 15 | muescas |
| EST-02 | 800 | 665 | 15 |  |
| LAT-01 | 552 | 100 | 15 |  |
| LAT-02 | 552 | 100 | 15 |  |
| LAT-03 | 665 | 100 | 15 |  |
| LAT-04 | 665 | 100 | 15 |  |
| PAN-01 | 800 | 490 | 15 |  |
| LIS-01 | 636 | 30 | 18 |  |
| LIS-02 | 636 | 30 | 18 |  |
| LIS-03 | 636 | 30 | 18 |  |
| LIS-04 | 636 | 30 | 18 |  |
| DIA-01 | 1439 | 60 | 15 | extremos cortados a plomo (26.6° respecto al largo) |
| DIA-02 | 1439 | 60 | 15 | extremos cortados a plomo (26.6° respecto al largo) |

Muescas EST-01: 59 x 59 mm en las esquinas delanteras y 59 x 38 mm en las traseras.

## Supuestos y pendientes

- Precio de tee 1", listón (material), tornillos, arandelas, escuadras y acabado: PENDIENTE.
- Esquinas con tee 1" en vez de codo (codo agotado); brazos de la tee: 35 mm línea recta y 40 mm salida lateral, campana 22 mm (medidas del usuario). Armar en seco y recortar.
- Bocas libres de las tees de esquina: abajo miran al piso (la tee apoya en su borde) y arriba quedan tapadas por EST-02. No llevan tapón.
- Kerf de 4 mm aplicado también al corte de tubo (valor de la config para el proveedor).
- El triplex ya lo tiene el usuario: costo 0 en el total.
- Laterales LAT-01 a LAT-04 de 100 mm (rango pedido 80-100 mm); 3 tornillos TOR-4 por lateral: propuesta.
