# Brief: Cajonera bajo barra de cocina (`cajonera-barra-cocina`)

> Estado: APROBADO por el usuario el 2026-11-28.

- Uso y ubicación: mueble inferior de cocina bajo la barra desayunadora (barra americana)
  existente, para ampliar el almacenamiento. Guardará ollas, alimentos y demás enseres.
  Interior. Los cajones abren hacia el lado de la cocina.
- Usuario principal: persona de la tercera edad con dificultad para agacharse.
  - Estatura 156 cm. No usa ayudas para caminar, pero tiene un problema de cadera.
  - Tiene fuerza en las manos. Se desea cierre suave y apertura fácil.
  - Prioridad del usuario: más comodidad sin sacrificar demasiada capacidad.
  - Los cajones superiores son los más importantes.
  - Los cajones inferiores deben ser accesibles, evitando al máximo que haya que agacharse.
- Tipo de mueble: cajonera (varios cajones).
- Medidas del espacio disponible (dadas por el usuario):
  - Ancho: 1550 mm, del extremo izquierdo de la barra hasta la pared de la derecha.
    **Izquierda y derecha vistas desde la sala.** Desde la cocina, la pared queda a la izquierda y
    la pata a la derecha (aclarado por el usuario el 2026-11-29).
  - Margen junto a la pared: 80 mm de la pared al borde de los cajones, en todas las filas.
    Arriba está la manija del horno y abajo la de un gabinete de la cocina; los 80 mm ya incluyen
    ~10 mm de holgura (usuario, 2026-11-29).
  - Alto: 840 mm, del piso a la cara inferior del granito. El soporte metálico de la barra
    está a la misma altura que esa cara, así que no resta altura.
  - Fondo: 400 mm, el fondo total de la barra visto desde arriba (de canto a canto).
    El usuario corrigió el valor de 390 mm que dio antes.
- Holgura superior: unos 10 mm entre el mueble y el granito, ajustable con las patas regulables.
  Alto máximo del mueble con patas: unos 830 mm.
- Pata de acero de la barra: diámetro 80 mm. Su borde externo está a 320 mm del extremo
  izquierdo de la barra, así que ocupa de 320 a 400 mm medidos desde ese extremo.
  - En el fondo: 170 mm de la pata al canto del lado de la sala y 150 mm al canto del lado de
    la cocina (170 + 80 + 150 = 400 mm).
  - El mueble la integra y esa zona queda sin uso.
- Espacio libre del lado de la cocina, frente a los cajones: 1100 mm, de la barra a la nevera.
- Parte trasera: queda a la vista desde la sala y debe ir terminada.
- Retranqueo: frentes y parte trasera 5 mm por dentro del canto del granito. Al principio
  eran 10 mm; el usuario lo cambió a 5 mm el 2026-11-28 para que quepan las correderas de 350 mm
  (ver `diseno.md`).
- Medidas exteriores máximas del mueble: PENDIENTE (se definen a partir del espacio y las holguras).
- Carga esperada: olla a presión y alimentos en paquetes de unos 1 kg (arroz y similares),
  entre 6 y 15 kg en total. Reparto por cajón: PENDIENTE
- Material principal: aglomerado melamínico MDP RH color olmo de 15 mm (`MDP-RH-OLMO-15`).
  Fondos de cajón: también de MDP olmo de 15 mm. Si el tablero no alcanza, se usa
  MDF RH de 12 mm (`MDF-RH-12`).
- Acabado: el de la melamina olmo. Canteado a cargo del usuario (`config/proyecto.yaml`).
  Manijas de barra largas. Correderas con cierre suave.
- Uniones: tornillo para aglomerado Fixser 7x1-5/8" (`TOR-AGL-7x158`). Reemplaza al confirmat
  porque Homecenter no lo vende (cambio aprobado por el usuario el 2026-11-28).
- Herrajes aprobados: correderas `COR-350-CL`, manijas `MAN-192`, niveladores `NIV-516` con tuerca
  de anclaje `TUE-516` (reemplazan al nivelador de Mercado Libre; aprobado el 2026-11-28).
- Anclaje a pared/piso: patas regulables en altura para nivelar (lo propuso el usuario).
  Fijación al muro de la derecha. El usuario prefiere una solución antivuelco sin anclaje
  si la hay: se evaluará en la fase de diseño.
- Presupuesto: sin límite (el usuario dice que no es una limitante).
- Referencias (fotos/bocetos): foto `C:\Users\hans\Downloads\IMG_3716.DNG`, tomada desde la
  sala. Se ve:
  - Barra con cubierta de granito.
  - Pata de acero inoxidable cerca del extremo izquierdo.
  - Extremo derecho contra una columna o muro, junto a los muebles de cocina existentes
    (melamina tono gris-marrón, manijas de barra).
  - El piso bajo la barra es de baldosa, con un perfil de transición a piso de madera.

## Supuestos y pendientes
- `tolerancia_general` = 1 mm, aplicado como ±1 mm. El proveedor dijo "posiblemente": conviene confirmarlo.
- El color olmo no es el mismo de los muebles de cocina existentes. El usuario aceptó el
  material del catálogo.
- `NIV-516`: la ficha no publica el rango de regulación. Se diseña con margen y se mide al
  montar. Falta el diámetro de la brida de `TUE-516` y la broca para instalarla.
- Las medidas exteriores, el reparto de carga por cajón y la solución antivuelco se definen
  en la fase de diseño.
