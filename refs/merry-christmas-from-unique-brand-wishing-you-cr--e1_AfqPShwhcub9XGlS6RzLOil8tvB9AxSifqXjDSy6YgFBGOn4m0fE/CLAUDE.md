# Árbol de papel que se levanta del suelo, rojo y verde — referencia gráfica

> Saludo de marca: un fondo rojo de tela y una franja verde abajo; el verde «se despega» del suelo y se enrolla en forma de árbol con una estrella recortada. Todo lo demás es un título limpio y casi nada más.

**Fuente:** https://www.instagram.com/p/DSrIX48DzfY/ · «Unique Brand» (agencia, según el logo del arte)  ·  **Formato:** 1638×2048 4:5  ·  **Ficha:** `ref.json` · **Medido:** `analysis.json`

## Composición
- **Eje central, simetría casi total, mucho aire.** Dos mitades: arriba el texto, abajo la imagen.
- **Logo** arriba a la izquierda (x 10 %, y 8 %), alto ≈ 3 % del alto del cuadro. Es lo único fuera del eje.
- **Título** «Merry / Christmas» en dos líneas centradas: «Merry» y 18–25 % del alto, «Christmas» 27–33 %; la línea más ancha mide ≈ 53 % del ancho. Cada línea tiene ≈ 7 % del alto.
- **Subtítulo** una línea, y ≈ 37 %, ≈ 2,2 % del alto, ancho ≈ 44 % del ancho.
- **Árbol:** vértice en y ≈ 54 %, base en y ≈ 81 %, de x ≈ 30 % a 72 % (≈ 42 % del ancho). La **estrella recortada** (hueco verde) flota sobre el vértice, y 48–54 %.
- **Franja verde** inferior desde y ≈ 82 % hasta el pie. **Despedida** al centro, y ≈ 91 %, ≈ 1,8 % del alto.
- Orden de lectura: 1.º el título blanco, 2.º el árbol (el único objeto con volumen), 3.º la despedida. El espacio entre título y árbol (y 38–48 %) está vacío a propósito.
- `zonas_calmas` (medio-izq, medio-der, abajo-izq) coincide: el fondo rojo es una superficie sin sujeto a los lados del árbol.

## Tipografía
| Rol | Clasificación aparente | Peso | Caja | Tracking | Tamaño relativo |
|---|---|---|---|---|---|
| Título | Sans geométrica humanista (tipo DM Sans) | Semibold | Altas y bajas | Ajustado (−0,02 em) | ≈ 7 % del alto por línea |
| Subtítulo | Misma familia | Regular | Altas y bajas | Normal | ≈ 2,2 % del alto |
| Despedida | Misma familia | Regular | Altas y bajas | Normal | ≈ 1,8 % del alto |
| Logo | Isotipo + wordmark sans | Medium | Altas y bajas | Normal | ≈ 3 % del alto |

Una sola familia en dos pesos. Google Fonts: **DM Sans** (600 / 400).

## Color
| Rol | Hex | Medido o a ojo |
|---|---|---|
| Fondo rojo | #AC2526 (≈ 23 %); varía de #9E1A1B a #B02C2E | medido |
| Verde del árbol y la franja | #23513E (base) / #2A5E49 | medido |
| Verde claro de los pliegues | ≈ #2F8A55 | a ojo |
| Texto | ≈ #F8EEEE (blanco cálido) | a ojo |
| Sombra bajo el pliegue | ≈ #5A1112 | a ojo |

Contraste blanco sobre rojo: ≈ 6:1 (calculado). Solo dos colores, y se reparten casi mitad y mitad (rojo arriba, verde abajo).

## Imagen y elementos
- **Textura de tela o fieltro de trama visible** en las dos superficies (es el 3D de la pieza: la trama, la sombra del pliegue y el borde que se enrolla).
- El árbol **no se dibuja con líneas**: es el hueco que deja el verde al despegarse del suelo; las puntas inferiores se curvan hacia afuera.
- La estrella es un recorte con el mismo verde de abajo.
- Es un render o una foto de papel real plegado; el 3D no es reproducible a mano cada semana, pero un **recorte plano con sombra interna** da el 70 % del efecto.

## Qué la hace funcionar
1. **Una sola metáfora, un solo objeto.** «Algo se levanta y revela lo que hay debajo» explica la pieza sin leerla.
2. **Dos colores y una trama.** La textura compensa que no haya más recursos: el cuadro no se siente vacío.
3. **Eje + aire.** Con todo centrado y casi la mitad del cuadro sin elementos, el título blanco tiene máxima legibilidad sin velo ni sombra.
4. **Texto a tres niveles solamente** (título, línea de apoyo, despedida), cada uno en un solo peso.

## Adaptación a JER
- **Se conserva:** la metáfora «se levanta y revela» (en JER el hueco revela una foto, ver más abajo), eje central, dos colores con trama, tres niveles de texto.
- **Se cambia:**
  - Rojo y verde vivos → **bordó** profundo arriba y **verde oliva oscuro** abajo (paleta elegida), trama de tela como grano suave.
  - DM Sans → el título en **sans extendida inclinada 9°** (logo); el subtítulo en la serif del tono navideño.
  - El hueco en forma de árbol → una **estrella de 4 puntas o un arco/ventana** recortado en el bordó, y **dentro, una foto real** de una familia o de una canasta.
  - Estrella recortada → se mantiene (es un objeto navideño neutro y es cristiana: la estrella de Belén).
- **No hacer:** el árbol como protagonista único (no debe opacar el sentido cristiano de la fecha); el «Merry Christmas» genérico, ni la despedida corporativa. No generar el papel plegado con IA cada semana.
- **Encaja en:** post de feed del domingo de avance de la campaña. Copy: «UNA NAVIDAD MÁS» / «Tres familias más tienen canasta» / «Faltan 12 para la meta».

## Receta de recreación (HTML)
- **Capas:** `.canvas` (fondo bordó) > trama (`repeating-linear-gradient(135deg, rgba(255,255,255,.04) 0 1px, transparent 1px 3px)` + ruido) > franja inferior (`position:absolute; bottom:0; height:calc(var(--u)*18)`) > recorte > `.safe`.
- **Recorte:** `<div class="recorte">` con `clip-path: polygon(50% 0, 100% 100%, 0 100%)` (o `path()` con la estrella) y `background-image` de la foto (`data-slot-bg="foto"`). Pliegues: dos pseudo-elementos con `linear-gradient` claro→oscuro y `border-radius` en las puntas de abajo, más `filter: drop-shadow(0 calc(var(--u)*1) calc(var(--u)*2) rgba(0,0,0,.35))`.
- **Título:** `font-size: calc(var(--u)*8)`, `line-height: .95`, `text-align:center`, `data-fit`.
- **Slots:** `logo`, `titulo`, `apoyo`, `foto`, `despedida`.

## Límites de esta observación
- No se puede saber si el pliegue es foto de papel real, render o IA.
- La trama del fondo se ve en el preview, no su escala real.
- Las posiciones en % son aproximadas (±2 %).
- El verde claro de los pliegues y la sombra son a ojo.
