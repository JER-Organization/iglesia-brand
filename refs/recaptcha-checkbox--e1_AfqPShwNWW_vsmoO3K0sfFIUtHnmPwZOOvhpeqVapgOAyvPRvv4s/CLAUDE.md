# Cajas de regalo que dibujan un árbol en negativo sobre bordó — referencia gráfica

> Aviso comercial: cajas celestes vistas desde arriba, giradas y apretadas, dejan entre ellas un hueco en forma de árbol; el hueco es bordó liso y ahí va el texto, con una estrella dorada en la punta.

**Fuente:** https://3bundleschr-261027031744173xzo-best.vercel.app/ (sitio de ideas de empaque; la pieza es de una marca de cuidado de piel rusa, M.AKLIVE)  ·  **Formato:** 1440×1800 4:5  ·  **Ficha:** `ref.json` · **Medido:** `analysis.json`

## Composición
- **Fotografía cenital (flat lay) a sangre completa**, con un hueco central en forma de árbol: el árbol **no se dibuja**, es el espacio que dejan las cajas. Eje central, simétrica.
- **Árbol en negativo:** vértice en y ≈ 16 %, base del follaje en y ≈ 76 %; ancho máximo ≈ 60 % (x 21–81 %). **Tronco** entre las dos cajas inferiores (x 42–58 %, y 76–90 %).
- **Estrella dorada** (objeto real, de metal) en y 25–32 %, x 45–55 %, justo bajo el vértice.
- **Cajas**: ≈ 12 cajas giradas entre −25° y +25°, que sangran por los cuatro bordes; dos esferas rojas mate y un moño rojo encima de las cajas (esfera sup. izq. x 19–28 %, y 20–28 %; moño x 89–100 %, y 62–72 %).
- **Bloque de texto** dentro del hueco, centrado (x 29–66 %): ícono de marca (y 48 %), título en dos líneas (y 51–58 %, cada línea ≈ 3 % del alto, caja alta) y una línea de apoyo (y 61 %, ≈ 1,6 % del alto).
- Orden de lectura: 1.º el árbol rojo (el color más saturado y la forma), 2.º el título blanco en su centro, 3.º la estrella y los adornos.
- `zonas_calmas` (abajo-centro, abajo-der, abajo-izq) no coincide del todo con el hueco bordó, que ocupa el centro: el hueco es lo más calmado del cuadro, pero la medida lo parte en tercios. Se confía en lo visto.

## Tipografía
| Rol | Clasificación aparente | Peso | Caja | Tracking | Tamaño relativo |
|---|---|---|---|---|---|
| Título | Sans humanista / geométrica, caja alta | Medium | Alta | ≈ 0,06 em | ≈ 3 % del alto por línea |
| Apoyo | Misma familia | Regular | Alta | ≈ 0,04 em | ≈ 1,6 % del alto |
| Marca en cajas | Sans humanista, color oro, rotada con la caja | Regular | Alta | Amplio | ≈ 1,5 % del alto (se lee como textura) |

Texto en cirílico: forma y proporciones valen; el idioma no. Google Fonts: **Montserrat** o **Figtree** (500), mayúsculas con 0,06 em.

## Color
| Rol | Hex | Medido o a ojo |
|---|---|---|
| Hueco bordó | #660E18 (24 %); acentos #840F1B / #780714 / #52050D | medido |
| Cajas aguamarina | #9DBFC0 / #A9D1D6 / #C4DCDB | medido |
| Sombras entre cajas | #557A7D / #859994 | medido |
| Texto | ≈ #FFFFFF | a ojo |
| Estrella y marca | ≈ #C9A24F (oro) | a ojo |
| Esferas y moño | ≈ #B21A22 | a ojo |

Contraste blanco sobre bordó: ≈ 12,8:1 (calculado). Dos temperaturas: el rojo cálido en el centro y el celeste frío alrededor; el oro es el acento.

## Imagen y elementos
- **Foto de estudio** con luz suave y sombra proyectada hacia abajo-derecha. Todos los objetos son reales; no hay 3D.
- **Esferas rojas mate y moño** como únicos adornos, ubicados sobre las cajas, no sobre el bordó.
- No hay grano, líneas ni formas gráficas: el recurso es la forma negativa.
- Para JER se puede **hacer con fotografía real**: cajas o canastas de la campaña tomadas desde arriba sobre una tela bordó. Es la referencia más reproducible del grupo.

## Qué la hace funcionar
1. **La forma navideña emerge del espacio vacío.** El árbol se reconoce de inmediato sin dibujarlo, y el hueco regala una zona de texto perfecta.
2. **El texto vive sobre una superficie lisa** (el bordó) rodeada de detalle: contraste máximo sin velo.
3. **Giros distintos en cada caja** aportan energía y orgánico; el hueco impone el orden.
4. **Mensaje comercial con tres niveles:** ícono, título, línea de apoyo. Con poco texto, la pieza se lee de lejos.

## Adaptación a JER
- **Se conserva:** el hueco en forma de árbol (o de estrella) como zona de texto, bordó liso y centrado, el texto en tres niveles, la foto cenital con giros.
- **Se cambia:**
  - Cajas aguamarina de marca → **canastas y cajas reales de la campaña**, tomadas por el equipo, con la tela bordó de fondo; el celeste se reemplaza por el **crema** y el **verde oliva** del entorno.
  - Texto en cirílico → «UNA NAVIDAD MÁS» y la meta («120 canastas»).
  - Árbol en negativo → **también puede ser una estrella de 4 puntas** para quedar más cerca del sentido cristiano; el árbol solo es válido si no se roba el mensaje.
  - Título en caja alta de peso medio → **sans extendida inclinada 9°** para la cifra; la línea de apoyo en caja alta espaciada.
- **No hacer:** las marcas visibles de producto en las cajas (aquí es el logo de otra marca); el celeste, que no conversa con la paleta; la estrella de metal si no se tiene.
- **Encaja en:** pantalla 16:9 del avance semanal de la campaña (un hueco central con la meta) y post de feed. Copy: «QUEDAN 45 CANASTAS» / «DE 120 PARA LLEGAR A LA META».

## Receta de recreación (HTML)
- **Capas:** `.canvas` (bordó, `var(--c-primary)`) > foto (`data-slot-bg="foto"`, a sangre) con **máscara** del hueco > velo (ninguno) > `.safe`.
- **Hueco:** el recorte se resuelve en la foto (las cajas se fotografían con el hueco ya dejado) o con `mask-image: url(arbol.svg)` + `mask-composite: exclude`. Si la foto no deja el hueco: capa bordó con `clip-path: polygon(50% 16%, 81% 76%, 58% 76%, 58% 90%, 42% 90%, 42% 76%, 21% 76%)`.
- **Texto en el hueco:** `.safe` con `display:grid; place-content:center; text-align:center; gap: calc(var(--u)*1.6)`. Título `font-size: calc(var(--u)*3.2)`, `text-transform:uppercase`, `letter-spacing:.06em`; usar `data-fit`.
- **Slots:** `foto`, `icono`, `titulo`, `apoyo`, `estrella` (opcional).
- Sombra interna: `box-shadow: inset 0 calc(var(--u)*1) calc(var(--u)*3) rgba(0,0,0,.35)` para que el hueco parezca profundo.

## Límites de esta observación
- La imagen es de producto de otra marca; no se sabe si es foto o render.
- El texto está en cirílico: la tipografía exacta no se puede identificar.
- Las posiciones en % son a ojo (±2 %).
- Las medidas de `zonas_calmas` no coinciden con lo visto; no se usaron.
