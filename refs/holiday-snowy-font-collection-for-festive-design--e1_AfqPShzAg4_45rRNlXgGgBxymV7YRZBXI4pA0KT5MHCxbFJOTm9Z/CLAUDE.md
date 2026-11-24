# Letras gigantes inclinadas «ho ho ho» sobre verde con confeti — referencia gráfica

> Cartel tipográfico: seis letras ultra pesadas, en crema, que ocupan casi todo el cuadro en zigzag y sangran por los bordes; las ilustraciones planas y el confeti llenan los huecos entre ellas.

**Fuente:** https://payhip.com/SeasonSpark2027/blog/news/40-christmas-clipart-designs-to-simplify-your-holiday-projects/ · crédito visible «design by vlasov.creative»  ·  **Formato:** 1080×1350 4:5  ·  **Ficha:** `ref.json` · **Medido:** `analysis.json`

## Composición
- **Seis letras en tres filas escalonadas** («h o / h o / h o»), cada una de 25 a 36 % del alto del cuadro. Es un zigzag que baja en diagonal: la mirada lee h-o, baja a la derecha, vuelve al centro y baja otra vez.
- Posición aproximada (a ojo sobre el preview): fila 1, «h» en x 4–32 % / y 0–36 % (toca el borde superior) y «o» en x 38–65 % / y 18–40 %. Fila 2, «h» en x 37–65 % / y 40–72 % y «o» en x 64–92 % / y 40–65 %. Fila 3, «h» en x 8–32 % / y 64–100 % y «o» en x 35–68 % / y 73–100 % (las dos cortadas por el pie).
- Las letras se inclinan ≈ 12° (a ojo) hacia la derecha, como una cursiva: es el único gesto de movimiento y es el mismo sentido que la inclinación del logo JER.
- **Cuatro ilustraciones planas** en los huecos: adorno rojo grande arriba a la derecha (≈ x 69–98 %, y 12–36 %), regalo arriba centro-derecha, patinador a la izquierda (x 0–27 %, y 36–65 %) y patinadora abajo a la derecha (x 69–94 %, y 70–98 %).
- **Crédito vertical** en una tira crema (x 27–41 %, y 44–72 %), girado: es texto chico incrustado como un rótulo.
- Orden de lectura: 1.º las letras, 2.º el adorno rojo (el único color saturado grande), 3.º los personajes.
- Margen: ninguno. Todo sangra. `zonas_calmas` (arriba-izq, abajo-izq, abajo-centro) **no son aire libre**: son el relleno plano crema de las letras. No hay espacio vacío donde ponerle texto nuevo.

## Tipografía
| Rol | Clasificación aparente | Peso | Caja | Tracking | Tamaño relativo |
|---|---|---|---|---|---|
| Letras «ho» | Grotesca ancha ultra pesada, contraformas estrechas e inclinadas | Black / Ultra | Baja | Negativo (letras casi tocándose) | ≈ 25–36 % del alto cada una |
| Crédito | Grotesca condensada, rotada | Bold | Baja | Normal | ≈ 2 % del alto |

Pareja en Google Fonts: **Archivo** (eje de ancho 125, peso 900, cursiva) para las letras; **Archivo Narrow** Bold para el rótulo. Alternativa con más carácter: *Bowlby One*.

## Color
| Rol | Hex | Medido o a ojo |
|---|---|---|
| Fondo verde pino | #0D4637 | medido (34 % de la imagen) |
| Letras y confeti | #F8F0DD (crema) | medido (41 %) |
| Rojo de pantalones y adorno | #A02C28 (medido, atenuado); el vivo ≈ #E3201B | medido / a ojo |
| Amarillo pálido (lazos, estrella) | #FBF5AE | medido (2 %) |
| Azul de suéteres y rombos | ≈ #7DA3EA | a ojo |
| Verde azulado (gorro, regalo) | ≈ #2FA39A | a ojo |

Contraste crema sobre verde: ≈ 9,5:1 (calculado). La imagen funciona con dos colores dominantes y tres acentos que aparecen solo en las ilustraciones.

## Imagen y elementos
- **Ilustración vectorial plana** de estilo retro-escandinavo (figuras de proporciones exageradas, patrones de hojas y puntos en la ropa).
- **Grano de salpicaduras** crema sobre todo el verde (puntitos irregulares): da textura de papel serigrafiado sin ser una foto.
- **Confeti de líneas:** garabatos en zigzag, rayas curvas y asteriscos de copo, todos en crema.
- No es 3D. Las ilustraciones son costosas de dibujar, pero el cartel funciona sin ellas: lo que lo sostiene son las letras y el grano.
- Nota: el copo de asterisco remite a nieve; en Ecuador no aplica.

## Qué la hace funcionar
1. **La letra es la imagen.** Seis letras de un tercio del alto: el cartel se lee de lejos y en miniatura de móvil.
2. **Inclinación y recorte.** Letras inclinadas y cortadas por el borde dan movimiento sin ningún efecto. El corte dice «esto es más grande que el cuadro».
3. **Dos colores de base + grano.** Crema y verde con salpicadura es una paleta pobre en recursos pero rica en textura; es barata de repetir cada semana.
4. **Huecos rellenados con motivos pequeños.** Los elementos chicos (copos, rayas) compensan el peso de las letras y evitan el vacío.

## Adaptación a JER
- **Se conserva:** letras gigantes inclinadas que sangran, crema sobre verde con grano, confeti de líneas.
- **Se cambia:**
  - «ho ho ho» → una palabra o cifra de la campaña, p. ej. «UNA / NAVIDAD / MÁS» o la meta en número.
  - Cursiva ≈ 12° → **inclinación de 9°** del logo; la sans extendida del logo en lugar de la grotesca de la referencia.
  - Verde pino azulado → **verde oliva oscuro** elegido; el rojo vivo → el **bordó** elegido; el amarillo y el azul se omiten.
  - Ilustraciones de personajes → **recorte de foto real** de una persona de la comunidad en una de las esquinas, o ninguna.
- **No hacer:** «ho ho ho» (es la risa de Papá Noel); la patinadora lleva un gorro rojo con ribete blanco de Papá Noel, no copiarlo. No copiar los personajes ni su paleta (rojo + azul + turquesa). Evitar los asteriscos de copo de nieve.
- **Encaja en:** miniatura de YouTube del especial navideño y portada de reel. Copy: «UNA / NAVIDAD / MÁS» + etiqueta «6 → 27 DIC».

## Receta de recreación (HTML)
- **Capas:** `.canvas` (fondo `var(--c-primary)` de la paleta navideña) > grano (`radial-gradient` de puntos crema en un `background-size` de 3 u, o PNG de ruido con `mix-blend-mode: screen`, opacidad .5) > motivos SVG (garabatos, líneas) > letras > `.safe`.
- **Letras:** una sola `<h1 data-slot="titulo">` con `font-size: calc(var(--u)*34)`, `line-height: .78`, `letter-spacing: -.04em`, `font-style: italic` (o `transform: skewX(-9deg)`), `text-transform: lowercase`. Para el zigzag, cada palabra en un `<span>` con `display:block` y `margin-left` escalonado (0 / 30 % / 8 %).
- **Sangrado:** el contenedor del título con `position:absolute; inset: calc(var(--u)*-6) calc(var(--u)*-4)` y `overflow:hidden` en `.canvas`, de modo que las letras queden cortadas por el borde.
- **Tira de crédito:** `writing-mode: vertical-rl; transform: rotate(180deg)` sobre un rectángulo crema.
- **Slots:** `titulo`, `etiqueta`, `foto` (recorte opcional), `fecha`.
- Los textos con `data-fit` no sirven aquí (el tamaño es fijo por el zigzag): validar el largo con `__afterFit`.

## Límites de esta observación
- La fuente exacta no se puede saber; la aproximación de Google Fonts es de forma general, no de contraformas.
- La inclinación de 12° es una medida a ojo sobre un preview de 1024 px; puede ser cursiva de la fuente o rotación del texto.
- La posición en % es aproximada (±2 %).
- Los azules, verdes azulados y el rojo vivo son a ojo; `analysis.json` mide los promedios de bloque.
