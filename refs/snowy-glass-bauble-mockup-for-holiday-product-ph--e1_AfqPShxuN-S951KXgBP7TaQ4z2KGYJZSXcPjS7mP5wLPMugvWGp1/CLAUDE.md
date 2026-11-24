# Esferas de vidrio con un objeto adentro, colgadas de una rama sobre rojo — referencia gráfica

> Plantilla de fotografía de producto: dos esferas transparentes con lazo de satén cuelgan de una rama sobre un fondo rojo liso; dentro de cada una hay un producto sobre «nieve». El titular blanco ocupa la esquina inferior izquierda.

**Fuente:** https://www.agentdocks.com/templates/glass-ornament-product · AgentDocks (plataforma de producción visual con IA)  ·  **Formato:** 1650×2048 4:5  ·  **Ficha:** `ref.json` · **Medido:** `analysis.json`

## Composición
- **Diagonal descendente** de la rama (arriba-izq → derecha, y 0–28 %) y dos esferas escalonadas: la grande en la izquierda (centro x ≈ 29 %, y ≈ 54 %, diámetro ≈ 43 % del ancho) y la segunda en la derecha, más baja (centro x ≈ 71 %, y ≈ 68 %, diámetro ≈ 42 % del ancho). Los lazos y cintas cuelgan en vertical desde la rama.
- **Titular** abajo a la izquierda (x 5 % → 62 %, y 80–92 %), dos líneas, cada una ≈ 5,5 % del alto; **subtítulo** en y ≈ 95 %, ≈ 2,5 % del alto, y **URL** al pie a la derecha.
- **Texto pequeño** en las esquinas superiores: logo arriba izq. (y 5 %), descriptor en caja alta (y 9–13 %), llamado a la acción alineado a la derecha (x 77–95 %, y 5–8 %). **Aquí hay un defecto:** las dos etiquetas centrales de arriba quedan encimadas a la rama y no se leen.
- Orden de lectura: 1.º las dos esferas (el brillo del vidrio y el lazo rojo oscuro), 2.º el titular blanco, 3.º los textos pequeños.
- `zonas_calmas` (medio-der, medio-centro, abajo-der) acierta con el fondo rojo liso entre las esferas; el titular, en cambio, va sobre la zona de más detalle del pie (abajo-izq).

## Tipografía
| Rol | Clasificación aparente | Peso | Caja | Tracking | Tamaño relativo |
|---|---|---|---|---|---|
| Titular | Neogrotesca limpia (tipo Inter / Helvetica) | SemiBold | Altas y bajas | Ajustado (−0,02 em) | ≈ 5,5 % del alto por línea |
| Subtítulo | Misma familia | Medium | Altas y bajas | Normal | ≈ 2,5 % del alto |
| Etiquetas | Misma familia | Regular | Alta | ≈ 0,06 em | ≈ 1,2 % del alto |
| URL | Misma familia | Regular | Bajas | Normal | ≈ 1,4 % del alto |

Una familia, tres escalas. Google Fonts: **Inter Tight** (600 / 500 / 400).

## Color
| Rol | Hex | Medido o a ojo |
|---|---|---|
| Fondo rojo | #6C0409 (21 %) / #98101C (18 %) / #860712 (18 %): degradado de rojo profundo | medido |
| Cinta de satén | ≈ #A01020 con brillos ≈ #C0303A | a ojo |
| Vidrio y nieve | #D9C9C8 (11 %) | medido |
| Rama | ≈ #8A6A55 | a ojo |
| Producto (ámbar y lila) | ≈ #E3A93C / ≈ #9B8CD6 | a ojo |
| Texto | ≈ #FFFFFF | a ojo |

Contraste blanco sobre el rojo ≈ 8,7:1 (calculado). Un solo color de fondo, con la gradación del satén como textura.

## Imagen y elementos
- **Foto de estudio cuidada** (puede ser IA: la plantilla se anuncia como hecha con generador): fondo liso, un objeto transparente con otro adentro, reflejos y refracción en el vidrio.
- **Nieve** (cristales) en las bases de las esferas y sobre la rama. Fuera de contexto en Ecuador: sustituirla por paja, papel picado o tela.
- **Lazo de satén** con nudo hecho a mano, es el segundo foco de brillo.
- La pieza depende del vidrio transparente: se puede tomar con **una esfera de plástico transparente real** (se consigue por unos centavos) y un objeto dentro, sobre tela bordó, con luz lateral.

## Qué la hace funcionar
1. **Un objeto dentro de otro.** El vidrio funciona como un marco con significado («esto es lo que se guarda»), más fuerte que una foto del producto suelto.
2. **Fondo de un solo color + objetos con volumen.** El rojo liso hace que el brillo del vidrio y la cinta sean el único detalle.
3. **Titular en la esquina libre, abajo,** en blanco y en un solo peso: no compite con las esferas.
4. **Plantilla:** el sistema (rama, esferas, titular) se puede repetir cambiando solo el objeto de adentro.

## Adaptación a JER
- **Se conserva:** el objeto dentro de una esfera transparente, el fondo bordó liso, la cinta de satén, el titular en la esquina inferior, un solo peso de texto.
- **Se cambia:**
  - Producto de cuidado de piel → **un objeto real que una familia recibió** (un par de zapatos, un cuaderno, un paquete de arroz, una vela): es la imagen literal de «algo que no tenían».
  - Nieve → **tela, papel o paja**, sin nieve.
  - Rojo satinado → **bordó** de la paleta; la cinta → **crema** u **oliva** para que el objeto no se pierda.
  - Titular neogrotesco → **sans extendida inclinada 9°**; cifra de la meta en la serif del tono navideño.
  - Dos esferas → **una sola** (más repetible): una esfera por semana con un objeto distinto.
- **No hacer:** el producto comercial y el lenguaje de venta («Upload your product»); la nieve; la IA cada semana para el vidrio (es lo que más falla: se usa vidrio real); las etiquetas superiores encima de la rama, que no se leen.
- **Encaja en:** post de feed del domingo de la campaña y portada del reel «Una Navidad más». Copy: «UNA NAVIDAD MÁS» / «Esta semana: zapatos para Camila» / «68 de 120 familias».

## Receta de recreación (HTML)
- **Capas:** `.canvas` (degradado `radial-gradient(ellipse at 40% 30%, #98101C, #6C0409)`, tomado de `var(--c-primary)`) > foto (`data-slot-bg="foto"`, la esfera ya recortada o fotografiada sobre bordó) > velo inferior (`linear-gradient(to top, rgba(0,0,0,.35), transparent 40%)`) > `.safe`.
- **Titular:** `.safe` con `display:flex; flex-direction:column; justify-content:flex-end; align-items:flex-start; padding: calc(var(--u)*5)`; título `font-size: calc(var(--u)*5.5)`, `line-height: 1`, `data-fit data-fit-min="40"`; subtítulo debajo a `calc(var(--u)*2.5)`.
- **Etiquetas superiores:** `display:grid; grid-template-columns:1fr auto` en el borde superior, `text-transform:uppercase; letter-spacing:.06em`, sobre una pastilla bordó si caen sobre la foto.
- **Slots:** `foto`, `titulo`, `subtitulo`, `etiqueta`, `url`, `logo`.
- La esfera y la cinta no se recrean en CSS: se toman en foto.

## Límites de esta observación
- No se sabe si es foto de estudio o generada con IA; el material no lo dice.
- Los hex de cinta, rama y producto son a ojo.
- Las posiciones son aproximadas (±2 %).
- Texto de cabecera parcialmente ilegible por la rama.
