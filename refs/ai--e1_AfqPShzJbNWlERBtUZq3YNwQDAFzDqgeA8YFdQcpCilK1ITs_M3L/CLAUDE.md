# Árbol de terciopelo verde tapando un 2026 en serif — referencia gráfica

> Story navideña monocroma en verde: un árbol de pétalos de terciopelo que entra en diagonal desde abajo-izquierda y **tapa** el año en serif blanco; la estrella blanda de la punta cruza el «0». El objeto es del mismo tono que el fondo y se separa solo por luz y textura.

**Fuente:** pin sin URL pública · contenido de instagram.com/belaiakate (serie «Новогодние AI генерации»)  ·  **Formato:** 1080×1920 9:16  ·  **Ficha:** `ref.json` · **Medido:** `analysis.json`

## Composición
Medidas leídas sobre el preview de 720×1280, en % del cuadro.
- **Año «20 / 26»:** arriba a la izquierda. «20» entre x = 7 y 54 %, y = 6 y 25 %; «26» entre x = 6 y 49 %, y = 27 y 46 %. Cada línea mide ≈ 19–20 % del alto. Interlínea apretada (≈ 0,8).
- **Árbol:** cono inclinado hacia la derecha que nace en el borde inferior-izquierdo (cortado por la izquierda y por abajo). Cubre de y = 33 % a 100 % y de x = 0 a 71 %. Está hecho de pétalos redondos superpuestos (como escamas) con 3 pompones.
- **Estrella:** x = 47 a 76 %, y = 18 a 35 %. Se superpone al «0» de «20» y el cuerpo del árbol tapa la parte baja del «6» y el «2». Aquí el objeto está **delante** del texto.
- **Deseo:** 3 líneas **alineadas a la derecha**, x = 28 a 93 %, y = 83 a 87 %, sobre el árbol y el fondo oscuro. Entre llaves.
- **Orden de lectura:** 1.º el «2026» blanco, 2.º la estrella (punto brillante), 3.º el árbol, 4.º el deseo.
- **Aire:** la mitad derecha, de y = 0 a 18 % y de y = 35 a 80 %, es verde liso. `analysis.json → zonas_calmas`: medio-der, arriba-der, abajo-izq. Coincide.
- **Zona segura de story (JER):** el deseo (83–87 %) cae en la franja inferior de 360 px (desde el 81 %); el número empieza en 6 %, dentro de los 260 px superiores (13,5 %). Hay que bajar el número y subir el deseo.

## Tipografía
| Rol | Clasificación aparente | Peso | Caja | Tracking | Tamaño relativo |
|---|---|---|---|---|---|
| Año / dato | Serif de transición con contraste alto | Regular | Cifras | Ajustado | ≈ 19 % del alto por línea |
| Deseo | Grotesca extendida | Regular | Alta | Neutro | ≈ 1,1 % del alto (cap) |

Es la misma pareja que la lámina de la bola roja: **Playfair Display** (o *Bodoni Moda*) + **Archivo** con `font-stretch:125%`.

## Color
| Rol | Hex | Medido o a ojo |
|---|---|---|
| Fondo, extremo superior | #186B3D | muestreado (coincide con `#1B6B3F`) |
| Fondo, centro | #0C542E / #093F21 | medido (`analysis.json`) |
| Fondo, extremo inferior | #001305 / #02210D | muestreado / medido |
| Árbol, pétalos iluminados | #2C7C4F / #17673B | medido (acentos) |
| Árbol, sombra | ≈ #001C06 | muestreado |
| Brillo del terciopelo | #9BC0A9 (9,1 %) | medido |
| Año y deseo | #FFFFFF | a ojo |

Degradado **vertical** de verde esmeralda claro (arriba) a casi negro (abajo). Contraste blanco/verde: ≈ 7:1 arriba y > 15:1 abajo. El verde es esmeralda frío (`#0C542E`), no oliva: el oliva del cliente es más amarillo y apagado.

## Imagen y elementos
- Objeto 3D (render o IA) de terciopelo, **tono sobre tono** con el fondo: se separa por el pelo del tejido y la luz lateral, no por el color. Es el truco más caro de la lámina.
- Pétalos superpuestos, pompones y estrella blanda: todo forma redondeada, sin aristas.
- Sin sombra proyectada; el degradado oscurece hacia abajo y el árbol se funde con él en la base.
- **Cuánto se puede reemplazar por foto real:** la estrella sí (una estrella de fieltro o papel fotografiada sobre fondo liso). El árbol completo no es repetible; mejor usar **solo la estrella**.

## Qué la hace funcionar
1. **Monocromía.** Un solo matiz con muchas luminosidades: el ojo no tiene dónde distraerse y la lámina se siente lujosa.
2. **Objeto delante de la cifra.** Taparla parcialmente («2 0 2 6» apenas legible en su parte baja) da profundidad y no impide leerla porque el contexto («2026») es obvio.
3. **Diagonal fuerte.** El árbol inclinado y la estrella en el borde dan movimiento a una lámina estática; guía el ojo del número al deseo.
4. **Texto alineado al lado del objeto:** el deseo a la derecha se apoya en el borde del árbol y deja el resto liso.

## Adaptación a JER
- **Se conserva:** monocromía con objeto del mismo tono; objeto delante de la cifra; diagonal; deseo diminuto en sans extendida; degradado vertical liso.
- **Se cambia:**
  - Verde esmeralda → **oliva oscuro** de la paleta elegida (`#3C412D`, muestreado en el tablero `christmas-cards`) con un degradado hacia `#1E2218`. Tokens: `var(--c-oliva)`.
  - Árbol de terciopelo → **la estrella sola** (de fieltro, papel o la silueta de una estrella de Belén), recortada, grande, rozando el número. La estrella tiene sentido cristiano; el árbol por sí solo, no.
  - «2026» → número de la campaña (meta de familias o fecha «6 DIC → 27 DIC»).
  - Tono sobre tono: se mantiene, pero **con foto real** de un objeto verde oliva sobre papel del mismo color, luz de ventana lateral.
- **No hacer:** árbol de Navidad protagonista; pompones y adornos de supermercado; esmeralda saturado (choca con vino y crema); tapar tanto el número que no se entienda (aquí se ve claramente «2 0 2 6»).
- **Encaja en:** story/portada de la **serie de adviento** o del lanzamiento de campaña. Copy: «{ UNA NAVIDAD MÁS PARA 120 FAMILIAS }», número «6 DIC».

## Receta de recreación (HTML)
- **Capas:** `.canvas` > fondo `linear-gradient(180deg, var(--c-oliva-claro), var(--c-oliva-oscuro))` > número > objeto PNG (delante) > `.safe` con el deseo.
- **Número:** `font: 400 calc(var(--u)*47)/.8 var(--f-serif)`, esquina superior-izquierda, `left:calc(var(--u)*6)`, `top:calc(var(--u)*16)` (bajado para respetar los 260 px).
- **Objeto:** PNG recortado, `position:absolute; right:calc(var(--u)*-6); bottom:calc(var(--u)*-30); width:calc(var(--u)*84); transform:rotate(9deg)`; usa los 9° de JER en vez de la inclinación del árbol. La estrella sobresale en `top: 30 %` y cruza el segundo dígito con `z-index` alto.
- **Truco de profundidad:** dos copias del número y `clip-path` (la de atrás completa, la de adelante recortada) cuando el objeto debe tapar un dígito y no otro.
- **Deseo:** `text-align:right; font-stretch:125%; position:absolute; right:calc(var(--u)*7); bottom:calc(var(--u)*22)` (dentro de `.safe`, antes del 81 %); llaves por pseudo-elementos.
- **Slots:** `dato`, `deseo`, `objeto`, `fondo`.

## Límites de esta observación
- Fuente exacta desconocida.
- El número de puntas de la estrella no se distingue con certeza (parece de puntas redondeadas por el terciopelo).
- El objeto es 3D o generado: su iluminación no es replicable en HTML; solo la composición.
- Preview de 720×1280 sobre original de 1080×1920: suficiente para proporciones.
