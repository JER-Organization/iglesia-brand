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

  // Objetos de la librería (assets/<tema>/<objeto>/cutout.png) colocados sobre el lienzo.
  //   data.objetos (u objetos_<formato>): [{src, x, y, w, rot, capa: "atras"|"frente", sombra, flip}]
  //   x, y = centro del objeto en % del lienzo · w = ancho en % del lienzo.
  //   capa «atras» queda detrás del texto (z 1), «frente» lo tapa (z 3): así se logra la profundidad.
  const canvas = document.querySelector(".canvas");
  for (const o of data[`objetos_${format}`] || data.objetos || []) {
    const img = Object.assign(document.createElement("img"), { src: o.src, className: "obj" + (o.sombra === false ? "" : " sombra") });
    img.style.cssText = `left:${o.x}%;top:${o.y}%;width:${o.w}%;z-index:${o.capa === "frente" ? 3 : 1};` +
      `transform:translate(-50%,-50%) rotate(${o.rot || 0}deg)${o.flip ? " scaleX(-1)" : ""};`;
    canvas.appendChild(img);
  }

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

  window.__REPORT = report;
  document.body.dataset.ready = "1";
})();
