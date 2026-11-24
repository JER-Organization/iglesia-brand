// Runtime compartido por las plantillas. El renderizador inyecta window.__DATA y window.__FORMAT
// antes de cargar la página; en el navegador se puede probar con ?f=story&debug=1.
(async () => {
  const qs = new URLSearchParams(location.search);
  // ?tokens=/ruta/tokens.css reemplaza lib/tokens.css (direcciones visuales y campañas).
  if (qs.get("tokens")) {
    // Un <link> nuevo detrás del base (reasignar href a uno ya cargado no dispara `load`).
    const base = document.querySelector('link[href$="lib/tokens.css"]');
    const alt = Object.assign(document.createElement("link"), { rel: "stylesheet", href: qs.get("tokens") });
    await new Promise((ok) => { alt.onload = ok; alt.onerror = ok; (base || document.head.lastChild).after(alt); });
    base?.remove();
  }
  const data = window.__DATA || {};
  const format = window.__FORMAT || qs.get("f") || "feed";
  document.body.dataset.format = format;
  if (data.pieza) document.body.dataset.pieza = data.pieza;
  if (data.tono) document.body.dataset.tono = data.tono;      // «oscuro»: texto claro sobre fondo de marca   // una plantilla, varias piezas
  // Variables CSS libres desde data.css: {"--pos": "70% 30%"} → encuadre de la foto, etc.
  // Se aplican en .canvas (donde existe --u), así data.css puede usar calc(var(--u) * N).
  const cssHost = document.querySelector(".canvas") || document.body;
  for (const [k, v] of Object.entries(data.css || {})) cssHost.style.setProperty(k, v);
  for (const [k, v] of Object.entries(data[`css_${format}`] || {})) cssHost.style.setProperty(k, v);
  if (qs.get("debug")) document.body.classList.add("debug");

  // 1. Slots: data-slot="titulo" recibe data.titulo (texto). data-slot-src → atributo src.
  //    Un slot sin dato se oculta, así una plantilla sirve con o sin subtítulo, fecha, etc.
  document.querySelectorAll("[data-slot]").forEach((el) => {
    const v = data[el.dataset.slot];
    if (v == null || v === "") el.hidden = true;
    else el.textContent = v;
  });
  document.querySelectorAll("[data-slot-src]").forEach((el) => {
    const v = data[el.dataset.slotSrc];
    if (v) el.src = v; else el.hidden = true;
  });
  // Fondos por formato: «fondo_story», «fondo_screen»… tienen prioridad sobre «fondo». Cada formato
  // necesita su propia composición: recortar un fondo vertical a 16:9 deja el texto sobre la escena.
  document.querySelectorAll("[data-slot-bg]").forEach((el) => {
    const v = data[`${el.dataset.slotBg}_${format}`] || data[el.dataset.slotBg];
    if (v) el.style.backgroundImage = `url("${v}")`; else el.hidden = true;
  });

  // Objetos de la librería (render.py resuelve «asset:<tema>/<slug>[@N]» y completa `sombra` desde la ficha).
  //   data.objetos (u objetos_<formato>): [{src, x, y, w, rot, capa, sombra, flip, z, blur, ajuste, brillo, opacidad}]
  //   x, y   centro del objeto en % del lienzo · w ancho en % del lienzo · rot grados.
  //   capa   «atras» (z 1, detrás del texto) | «frente» (z 3, tapa el texto). `z` fino lo sobreescribe.
  //   sombra «apoyo» (contacto en la base + sombra corta) | «colgante» | «flotante» | «ninguna».
  //   blur   desenfoque en u (profundidad: lo lejano se desenfoca) · opacidad 0–1.
  //   ajuste {brillo, saturacion, calidez, contraste} → integra el color del objeto con la escena.
  //   brillo resplandor cálido (velas, luces): número en u.
  const canvas = document.querySelector(".canvas");
  for (const o of data[`objetos_${format}`] || data.objetos || []) {
    const wrap = document.createElement("div");
    const sombra = o.sombra || "flotante";
    wrap.className = `obj sombra-${sombra}`;
    wrap.style.cssText = `left:${o.x}%;top:${o.y}%;width:${o.w}%;z-index:${o.z ?? (o.capa === "frente" ? 3 : 1)};` +
      `transform:translate(-50%,-50%) rotate(${o.rot || 0}deg)${o.flip ? " scaleX(-1)" : ""};` +
      (o.opacidad != null ? `opacity:${o.opacidad};` : "");
    const img = Object.assign(document.createElement("img"), { src: o.src, alt: "" });
    const aj = o.ajuste || {};
    const f = [];
    if (aj.brillo != null) f.push(`brightness(${aj.brillo})`);
    if (aj.contraste != null) f.push(`contrast(${aj.contraste})`);
    if (aj.saturacion != null) f.push(`saturate(${aj.saturacion})`);
    if (aj.calidez) f.push(`sepia(${aj.calidez})`);
    if (o.blur) f.push(`blur(calc(var(--u) * ${o.blur}))`);
    if (o.brillo) f.push(`drop-shadow(0 0 calc(var(--u) * ${o.brillo}) rgb(255 196 120 / .55))`);
    if (f.length) img.style.setProperty("--f-obj", f.join(" "));
    if (sombra === "apoyo") wrap.appendChild(Object.assign(document.createElement("span"), { className: "contacto" }));
    wrap.appendChild(img);
    canvas.appendChild(wrap);
  }
  if (data.filtro) document.body.dataset.filtro = data.filtro;   // «vineta», «calido», «vineta calido»

  // Capa activa (marca madre «jer» o una campaña): las plantillas cambian motivos con body[data-campana].
  document.body.dataset.campana = getComputedStyle(document.documentElement).getPropertyValue("--campana").replace(/["']/g, "").trim() || "jer";

  await document.fonts.ready;
  await Promise.all([...document.images].map((i) => i.complete ? null : new Promise((r) => { i.onload = i.onerror = r; })));

  // 2. Ajuste de texto: baja el font-size de cada [data-fit] hasta que no desborde su caja.
  //    data-fit-min (px) es el piso: por debajo, se reporta como error en vez de achicar más.
  const report = { format, overflow: [], tooSmall: [] };
  document.querySelectorAll("[data-fit]").forEach((el) => {
    if (el.hidden) return;
    const min = parseFloat(el.dataset.fitMin || "0");
    let size = parseFloat(getComputedStyle(el).fontSize);
    // Se mide el CONTENEDOR, no el glifo: con interlineado < 1 los rasgos siempre sobresalen de la
    // caja del texto y medir el propio elemento da desborde falso (el título se encoge al mínimo).
    const box = el.parentElement;
    const fits = () => box.scrollHeight <= box.clientHeight + 1 && el.scrollWidth <= el.clientWidth + 2;
    while (!fits() && size > min) { size -= 1; el.style.fontSize = size + "px"; }
    if (!fits()) report.overflow.push(el.dataset.slot || el.className);
    else if (size <= min) report.tooSmall.push(el.dataset.slot || el.className);
  });

  // Hook de la plantilla tras el ajuste de texto (p. ej. medir dónde quedó el título).
  if (typeof window.__afterFit === "function") await window.__afterFit({ format, data });

  // 3. Todo elemento visible debe quedar dentro del lienzo.
  const W = innerWidth, H = innerHeight;
  document.querySelectorAll(".safe *").forEach((el) => {
    if (el.hidden || !el.offsetParent) return;
    const r = el.getBoundingClientRect();
    if (r.width && (r.left < -1 || r.top < -1 || r.right > W + 1 || r.bottom > H + 1))
      report.overflow.push("fuera-de-lienzo:" + (el.dataset.slot || el.tagName.toLowerCase()));
  });

  // 4. Inspección para QA (la usan tools/arte.py inspeccionar y /jer-arte):
  //    - cajas de cada texto visible con su tamaño de letra real,
  //    - cuánto de cada texto tapa cada objeto, medido en PÍXELES OPACOS del recorte (no su rectángulo),
  //    - objetos y textos fuera de la zona segura del story.
  const rect = (el) => { const r = el.getBoundingClientRect(); return { x: r.left, y: r.top, w: r.width, h: r.height }; };
  report.textos = [...document.querySelectorAll(".safe [data-slot]")]
    .filter((el) => !el.hidden && el.offsetParent && el.textContent.trim())
    .map((el) => ({ slot: el.dataset.slot, texto: el.textContent.trim().slice(0, 60), px: parseFloat(getComputedStyle(el).fontSize), ...rect(el) }));
  const objs = [...document.querySelectorAll(".canvas > .obj")];
  report.objetos = objs.map((w, i) => ({ i, src: w.querySelector("img").getAttribute("src"), z: +getComputedStyle(w).zIndex, ...rect(w) }));
  const alphaOf = (img) => {           // devuelve f(xPágina, yPágina) → alfa 0–255 del píxel del recorte
    const c = Object.assign(document.createElement("canvas"), { width: img.naturalWidth, height: img.naturalHeight });
    const g = c.getContext("2d"); g.drawImage(img, 0, 0);
    const px = g.getImageData(0, 0, c.width, c.height).data;
    const wrap = img.parentElement, m = new DOMMatrix(getComputedStyle(wrap).transform);
    const cx = wrap.offsetLeft + wrap.offsetWidth / 2, cy = wrap.offsetTop + wrap.offsetHeight / 2;
    const inv = m.inverse(), k = img.naturalWidth / img.offsetWidth;
    return (x, y) => {
      const q = inv.transformPoint(new DOMPoint(x - cx, y - cy));
      const ix = Math.floor((q.x + img.offsetWidth / 2) * k), iy = Math.floor((q.y + img.offsetHeight / 2) * k);
      return ix < 0 || iy < 0 || ix >= c.width || iy >= c.height ? 0 : px[(iy * c.width + ix) * 4 + 3];
    };
  };
  report.tapado = [];
  const textZ = 2;
  for (const w of objs) {
    if (+getComputedStyle(w).zIndex <= textZ) continue;           // solo lo que está POR ENCIMA del texto
    let a; try { a = alphaOf(w.querySelector("img")); } catch { continue; }
    for (const t of report.textos) {
      let hit = 0, n = 0;
      for (let y = t.y + t.h * .1; y < t.y + t.h * .9; y += Math.max(t.h / 14, 2))
        for (let x = t.x; x < t.x + t.w; x += Math.max(t.w / 40, 2)) { n++; if (a(x, y) > 128) hit++; }
      if (hit / n >= .01) report.tapado.push({ slot: t.slot, objeto: w.querySelector("img").getAttribute("src").split("/").slice(-4, -1).join("/"), pct: Math.round(hit / n * 100) });
    }
  }
  if (format === "story") {
    report.zonaSegura = report.textos.filter((t) => t.y < 260 || t.y + t.h > H - 360).map((t) => t.slot);
  }

  window.__REPORT = report;
  document.body.dataset.ready = "1";
})();
