"use strict";

const ICOS = {
  subir: '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m17 8-5-5-5 5"/><path d="M12 3v12"/>',
  bajar: '<path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m7 10 5 5 5-5"/><path d="M12 15V3"/>',
  buscar: '<circle cx="11" cy="11" r="7.5"/><path d="m21 21-4.3-4.3"/>',
  candado: '<rect x="4" y="11" width="16" height="10" rx="2.5"/><path d="M8 11V7a4 4 0 0 1 8 0v4"/>',
  abierto: '<rect x="4" y="11" width="16" height="10" rx="2.5"/><path d="M8 11V7a4 4 0 0 1 7.75-1.4"/>',
  reiniciar: '<path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/>',
  flecha: '<path d="M5 12h14"/><path d="m13 6 6 6-6 6"/>',
  sube: '<path d="m18 15-6-6-6 6"/>',
  baja: '<path d="m6 9 6 6 6-6"/>',
  izq: '<path d="m15 18-6-6 6-6"/>',
  der: '<path d="m9 18 6-6-6-6"/>',
  ok: '<path d="M20 6 9 17l-5-5"/>',
  x: '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>',
  menos: '<path d="M6 12h12"/>',
  alerta: '<circle cx="12" cy="12" r="9"/><path d="M12 7.5v5"/><path d="M12 16.2h.01"/>',
  llave: '<path d="M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18v3h3l6.3-6.3a4 4 0 0 0 5.4-5.4l-2.5 2.5-2.4-.6-.6-2.4z"/>',
  gota: '<path d="M12 2.5S5.5 10.4 5.5 15a6.5 6.5 0 0 0 13 0C18.5 10.4 12 2.5 12 2.5Z"/>',
  capas: '<path d="m12 2 9 5-9 5-9-5 9-5Z"/><path d="m3 12 9 5 9-5"/><path d="m3 17 9 5 9-5"/>',
  libro: '<path d="M4 19.5V5a2 2 0 0 1 2-2h14v16H6.5A2.5 2.5 0 0 0 4 21.5v-2Z"/><path d="M20 19v3H6.5"/>',
  archivo: '<path d="M14 3H7a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h10a2 2 0 0 0 2-2V8z"/><path d="M14 3v5h5"/><path d="M9 13h6"/><path d="M9 17h4"/>',
  comando: '<path d="M9 6a3 3 0 1 0-3 3h12a3 3 0 1 0-3-3v12a3 3 0 1 0 3-3H6a3 3 0 1 0 3 3z"/>',
  grafica: '<path d="M3 3v18h18"/><path d="m7 15 4-4 3 3 6-6"/>',
  dispersion: '<path d="M3 3v18h18"/><circle cx="8" cy="15" r="1.4"/><circle cx="12.5" cy="9.5" r="1.4"/><circle cx="17.5" cy="12" r="1.4"/><circle cx="17" cy="6" r="1.4"/>',
  regla: '<path d="M21.3 15.3a2.4 2.4 0 0 1 0 3.4l-2.6 2.6a2.4 2.4 0 0 1-3.4 0L2.7 8.7a2.4 2.4 0 0 1 0-3.4l2.6-2.6a2.4 2.4 0 0 1 3.4 0Z"/><path d="m14.5 12.5 2-2"/><path d="m11.5 9.5 2-2"/><path d="m8.5 6.5 2-2"/><path d="m17.5 15.5 2-2"/>',
  orden: '<path d="m6 9 6 6 6-6"/>',
  vista: '<rect x="3" y="3" width="7" height="7" rx="1.5"/><rect x="14" y="3" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
};
const COLORES = {
  Azul: "#2F6BD8", Rojo: "#E0382F", Verde: "#2E9B5F", "Ámbar": "#E99A22", Canela: "#C4976A",
  "Gris/negro": "#4A4A54", "Café": "#8A5631", Blanco: "#ECE6DA", Natural: "#E2CB93", Otro: "#9C9CA4",
};
const TIPOS = { float64: "Decimal", Float64: "Decimal", int64: "Entero", Int64: "Entero", object: "Texto", str: "Texto", string: "Texto", bool: "Lógico", boolean: "Lógico" };
const VISTAS = { recomendar: "Recomendar", catalogo: "Catálogo", metodo: "Método" };
const EASE = "cubic-bezier(0.22, 1, 0.36, 1)";
const SPRING = getComputedStyle(document.documentElement).getPropertyValue("--spring").trim() || EASE;
const quieto = matchMedia("(prefers-reduced-motion: reduce)").matches;
const MAC = /Mac|iPhone|iPad/i.test(navigator.platform || navigator.userAgent);
const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];

const st = {
  props: [], opciones: {}, consultas: [], valores: {}, base: {}, oblig: new Set(), pesos: {},
  metodo: "distancia", orden: "similitud", texto: "", usarTexto: false, res: null, sel: null, prev: {}, cat: null, q: null,
  orden_cat: { k: "pct", asc: true }, cubeta: "todas", cargada: false, nombre: "", sucio: false, vista: "recomendar",
};

/* ———————————————————— Utilidades ———————————————————— */
function ico(n) {
  return `<svg class="ico" viewBox="0 0 24 24" aria-hidden="true">${ICOS[n] || ""}</svg>`;
}

function iconos(r = document) {
  $$("[data-ico]", r).forEach((e) => { e.outerHTML = ico(e.dataset.ico); });
}

function kbds() {
  const t = { k: MAC ? "⌘ K" : "Ctrl K", enter: MAC ? "⌘ ↵" : "Ctrl ↵" };
  $$("[data-kbd]").forEach((e) => { e.textContent = t[e.dataset.kbd] || ""; });
}

let gid = 0;
function gota(color) {
  const c = COLORES[color] || COLORES.Otro;
  const id = `g${gid++}`;
  const d = "M12 1S3 12.5 3 20a9 9 0 0 0 18 0C21 12.5 12 1 12 1Z";
  return `<svg class="gota" viewBox="0 0 24 32" aria-hidden="true"><defs>
<radialGradient id="${id}a" cx=".36" cy=".6" r=".8"><stop offset="0" stop-color="#fff" stop-opacity=".45"/><stop offset=".42" stop-color="#fff" stop-opacity="0"/></radialGradient>
<linearGradient id="${id}b" x1="0" y1="0" x2="0" y2="1"><stop offset=".45" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".42"/></linearGradient></defs>
<path fill="${c}" d="${d}"/><path fill="url(#${id}a)" d="${d}"/><path fill="url(#${id}b)" d="${d}"/>
<path fill="none" stroke="#fff" stroke-opacity=".3" stroke-width=".6" d="${d}"/>
<ellipse cx="8.4" cy="18.4" rx="1.6" ry="3.3" fill="#fff" opacity=".82" transform="rotate(-20 8.4 18.4)"/><circle cx="9.8" cy="24.6" r=".8" fill="#fff" opacity=".55"/></svg>`;
}

function numero(v) {
  if (v === null || v === undefined || v === "") return NaN;
  if (typeof v === "number") return v;
  const s = String(v).replace(/,/g, ".").trim();
  const n = (s.match(/-?\d+(?:\.\d+)?/g) || []).map(Number);
  if (!n.length) return NaN;
  if (s.includes("±")) return n[0];
  if (/\d\s*[–—-]\s*\d/.test(s) && n.length >= 2) return (n[0] + Math.abs(n[1])) / 2;
  return n[0];
}

function fmt(v, d = 2) {
  if (v === null || v === undefined || v === "") return "—";
  if (typeof v !== "number") return v;
  if (Number.isNaN(v)) return "—";
  if (Number.isInteger(v)) return String(v);
  const t = v.toFixed(Math.abs(v) >= 100 ? 0 : d);
  return t.includes(".") ? t.replace(/\.?0+$/, "") : t;
}

function esc(s) {
  return String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c]);
}

const lim = (v, a, b) => Math.max(a, Math.min(b, v));
const prop = (k) => st.props.find((p) => p.k === k);
const llenos = () => Object.values(st.valores).filter((v) => v !== null && v !== undefined && v !== "").length;

function marcas(a, b, n = 4) {
  const p0 = (b - a) / n || 1;
  const p10 = 10 ** Math.floor(Math.log10(p0));
  const f = p0 / p10;
  const paso = (f < 1.5 ? 1 : f < 3 ? 2 : f < 7 ? 5 : 10) * p10;
  const out = [];
  for (let v = Math.ceil(a / paso) * paso; v <= b + paso * 1e-6; v += paso) out.push(Number(v.toFixed(10)));
  return out;
}

async function api(url, body) {
  const op = body ? { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) } : {};
  const r = await fetch(url, op);
  if (!r.ok) {
    const e = await r.json().catch(() => ({}));
    throw new Error(e.error || "No se pudo completar la operación.");
  }
  return r;
}

function aviso(t, error = false) {
  const e = $("#toast");
  $(".toast-t", e).textContent = t;
  $(".toast-ico", e).innerHTML = ico(error ? "alerta" : "ok");
  e.classList.toggle("error", error);
  e.style.setProperty("--dur", `${error ? 5 : 3.6}s`);
  e.classList.remove("ver");
  void e.offsetWidth;
  e.classList.add("ver");
  clearTimeout(aviso.t);
  aviso.t = setTimeout(() => e.classList.remove("ver"), error ? 5000 : 3600);
}

function contar(el, de, a, dec = 2, dur = 760) {
  if (!el) return;
  if (quieto) { el.textContent = a.toFixed(dec); return; }
  const t0 = performance.now();
  (function paso(t) {
    const p = Math.min((t - t0) / dur, 1);
    const e = 1 - Math.pow(1 - p, 4);
    el.textContent = (de + (a - de) * e).toFixed(dec);
    if (p < 1) requestAnimationFrame(paso);
  })(t0);
}

/* ———————————————————— Controles segmentados ———————————————————— */
function pista(cont, animar = false) {
  const b = $('[aria-selected="true"], [aria-checked="true"]', cont);
  const p = $(".seg-pista", cont);
  if (!b || !p || !b.offsetWidth) return;
  const x1 = b.offsetLeft;
  const w1 = b.offsetWidth;
  const x0 = p._x ?? x1;
  const w0 = p._w ?? w1;
  p._x = x1;
  p._w = w1;
  p.style.width = `${w1}px`;
  p.style.transform = `translateX(${x1}px)`;
  if (!animar || quieto || (x0 === x1 && w0 === w1)) return;
  const xa = Math.min(x0, x1);
  const wa = Math.max(x0 + w0, x1 + w1) - xa;
  const der = x1 > x0;
  p.animate([
    { transform: `translateX(${x0}px) scaleY(1)`, width: `${w0}px` },
    { transform: `translateX(${der ? x0 : xa}px) scaleY(0.82)`, width: `${wa}px`, offset: 0.4 },
    { transform: `translateX(${der ? x1 + 3 : x1 - 3}px) scaleY(1.04)`, width: `${w1}px`, offset: 0.72 },
    { transform: `translateX(${x1}px) scaleY(1)`, width: `${w1}px` },
  ], { duration: 620, easing: "cubic-bezier(.35,.6,.25,1)" });
}

function segmento(cont, attr, fn) {
  const aria = $("[aria-selected]", cont) ? "aria-selected" : "aria-checked";
  const bs = $$("button", cont);
  bs.forEach((b, i) => {
    b.tabIndex = b.getAttribute(aria) === "true" ? 0 : -1;
    b.addEventListener("click", () => {
      if (b.getAttribute(aria) === "true") return;
      bs.forEach((x) => { x.setAttribute(aria, x === b ? "true" : "false"); x.tabIndex = x === b ? 0 : -1; });
      pista(cont, true);
      fn(b.dataset[attr]);
    });
    b.addEventListener("keydown", (ev) => {
      const j = ev.key === "ArrowRight" ? i + 1 : ev.key === "ArrowLeft" ? i - 1 : null;
      if (j === null || !bs[j]) return;
      ev.preventDefault();
      bs[j].focus();
      bs[j].click();
    });
  });
}

function navPista(animar = false) {
  const b = $(".nav button[aria-current]");
  const p = $(".nav-pista");
  if (!b || !p || !b.offsetHeight) return;
  const y1 = b.offsetTop;
  const y0 = p._y ?? y1;
  const h = b.offsetHeight;
  p._y = y1;
  p.style.transform = `translateY(${y1}px)`;
  if (!animar || quieto || y0 === y1) return;
  const ya = Math.min(y0, y1);
  const ha = Math.abs(y1 - y0) + h;
  const baja = y1 > y0;
  p.animate([
    { transform: `translateY(${y0}px) scaleX(1)`, height: `${h}px` },
    { transform: `translateY(${baja ? y0 : ya}px) scaleX(0.94)`, height: `${ha}px`, offset: 0.42 },
    { transform: `translateY(${baja ? y1 + 2 : y1 - 2}px) scaleX(1.01)`, height: `${h}px`, offset: 0.75 },
    { transform: `translateY(${y1}px) scaleX(1)`, height: `${h}px` },
  ], { duration: 600, easing: "cubic-bezier(.35,.6,.25,1)" });
}

function pistas() {
  $$(".seg").forEach(pista);
  navPista();
}

/* ———————————————————— Formulario ———————————————————— */
function form() {
  const f = $("#form");
  const grupos = [...new Set(st.props.map((p) => p.grupo))];
  f.innerHTML = grupos.map((g) => `<section class="grupo-f"><div class="grupo-cab"><h3>${esc(g)}</h3><span class="grupo-n"></span></div>
<div class="lista">${st.props.filter((p) => p.grupo === g).map(fila).join("")}</div></section>`).join("");
  $$(".fila", f).forEach(conectar);
  contadores();
}

function editada(k, v) {
  if (v === "" || v === null || v === undefined) return false;
  if (st.base[k] !== undefined) return String(st.base[k] ?? "") !== String(v);
  return st.cargada;
}

function fila(p) {
  const v = st.valores[p.k];
  const vacia = v === null || v === undefined || v === "";
  const w = st.pesos[p.k] || 1;
  const on = st.oblig.has(p.k);
  const dir = p.dir === 1 ? '<span class="dir" title="Mínimo: cumple si la grasa iguala o supera el valor">≥ mín.</span>'
    : p.dir === -1 ? '<span class="dir" title="Máximo: cumple si la grasa iguala o queda por debajo del valor">≤ máx.</span>' : "";
  const nota = `${p.unidad ? `<span>${esc(p.unidad)}</span>` : ""}${dir}`;
  let campo;
  if (p.tipo === "cat") {
    const ops = [...new Set([...(st.opciones[p.k] || []), ...(vacia ? [] : [v])])];
    campo = `<div class="v-sel"><select id="f-${p.k}" data-k="${p.k}"><option value="">—</option>${ops.map((o) => `<option ${o === v ? "selected" : ""}>${esc(o)}</option>`).join("")}</select></div>`;
  } else {
    campo = `<input class="v-in" id="f-${p.k}" data-k="${p.k}" inputmode="decimal" placeholder="—" value="${vacia ? "" : esc(fmt(v, 3))}">`;
  }
  const ed = editada(p.k, vacia ? "" : (typeof v === "number" ? fmt(v, 3) : v));
  return `<div class="fila${p.tipo === "cat" ? " fcat" : ""}${vacia ? " vacia" : ""}${ed ? " editada" : ""}" data-k="${p.k}">
<label for="f-${p.k}">${esc(p.etiqueta)}${nota ? `<span class="u">${nota}</span>` : ""}</label>${campo}
<button type="button" class="candado" aria-pressed="${on}" aria-label="Obligatoria: ${esc(p.etiqueta)}" title="Obligatoria: descarta las grasas que no la cumplan" ${vacia ? "disabled" : ""}>${ico(on ? "candado" : "abierto")}</button>
<button type="button" class="peso" data-w="${w}" aria-label="Peso de ${esc(p.etiqueta)}: ${w}" title="Peso en la similitud: ×1, ×2 o ×3" ${vacia ? "disabled" : ""}><span class="pips" aria-hidden="true"><i></i><i></i><i></i></span><span class="pw">×${w}</span></button></div>`;
}

function conectar(el) {
  const k = el.dataset.k;
  const c = $("[data-k]", el);
  const cand = $(".candado", el);
  const peso = $(".peso", el);
  const p = prop(k);
  c.addEventListener("input", () => {
    const v = c.value.trim();
    if (v === "") delete st.valores[k]; else st.valores[k] = v;
    const vacia = v === "";
    el.classList.toggle("vacia", vacia);
    cand.disabled = peso.disabled = vacia;
    if (vacia && st.oblig.has(k)) { st.oblig.delete(k); candado(cand, false); }
    const ed = editada(k, v);
    el.classList.toggle("editada", ed);
    c.title = !ed ? "" : st.base[k] !== undefined ? `Valor de la ficha: ${st.base[k]}` : "Agregado a mano";
    if (p.tipo !== "cat") c.classList.toggle("mal", !vacia && Number.isNaN(numero(v)));
    cambio();
  });
  cand.addEventListener("click", () => {
    const on = !st.oblig.has(k);
    on ? st.oblig.add(k) : st.oblig.delete(k);
    candado(cand, on);
    cambio();
  });
  peso.addEventListener("click", () => {
    const w = ((st.pesos[k] || 1) % 3) + 1;
    st.pesos[k] = w;
    peso.dataset.w = w;
    $(".pw", peso).textContent = `×${w}`;
    peso.setAttribute("aria-label", `Peso de ${p.etiqueta}: ${w}`);
    cambio();
  });
}

function candado(b, on) {
  b.setAttribute("aria-pressed", on);
  b.innerHTML = ico(on ? "candado" : "abierto");
}

function cambio() {
  if (st.res) {
    st.sucio = true;
    $("#buscar").classList.add("sucio");
  }
  contadores();
}

function contadores() {
  $$(".grupo-f").forEach((g) => {
    const fs = $$(".fila", g);
    const n = fs.filter((x) => !x.classList.contains("vacia")).length;
    const e = $(".grupo-n", g);
    e.textContent = `${n} de ${fs.length}`;
    e.classList.toggle("lleno", n > 0);
  });
  resumen();
}

function resumen() {
  const n = llenos();
  const o = st.oblig.size;
  const w = Object.entries(st.pesos).filter(([k, v]) => v > 1 && st.valores[k] !== undefined).length;
  const e = $("#resumen");
  if (!n) { e.innerHTML = '<span class="chip">Sin propiedades todavía</span>'; return; }
  e.innerHTML = `<span class="chip"><b>${n}</b> ${n === 1 ? "propiedad" : "propiedades"}</span>`
    + (o ? `<span class="chip">${ico("candado")}<b>${o}</b> ${o === 1 ? "obligatoria" : "obligatorias"}</span>` : "")
    + (w ? `<span class="chip"><b>${w}</b> con peso</span>` : "")
    + (st.sucio ? '<span class="chip aviso"><i></i>Cambios sin buscar</span>' : "");
}

function cargar(vals, nota, nombre = "") {
  st.valores = {};
  st.base = {};
  st.oblig = new Set();
  st.pesos = {};
  for (const p of st.props) {
    const v = vals[p.k];
    if (v !== null && v !== undefined && v !== "") {
      st.valores[p.k] = v;
      st.base[p.k] = typeof v === "number" ? fmt(v, 3) : v;
    }
  }
  st.cargada = Object.keys(st.valores).length > 0;
  st.texto = vals.texto || "";
  st.nombre = nombre;
  if (st.valores.nsf === "H1") st.oblig.add("nsf");
  // Un espesante incompatible descarta la grasa; solo se fija si el catálogo lo tiene.
  if ((st.opciones.esp || []).includes(st.valores.esp)) st.oblig.add("esp");
  form();
  $("#origen-nota").innerHTML = nota ? `${ico("ok")}<span>${nota}</span>` : "";
  miga();
  if (st.res) cambio();
}

function limpiar() {
  $("#consulta").value = "";
  cargar({}, "");
  aviso("Requisitos limpios.");
}

function cuerpo() {
  return { valores: { ...st.valores }, obligatorias: [...st.oblig], pesos: { ...st.pesos }, metodo: st.metodo, orden: st.orden, texto: st.usarTexto ? st.texto : "" };
}

/* ———————————————————— Búsqueda ———————————————————— */
async function buscar(reordenar = false) {
  if (!llenos()) { aviso("Elige una ficha o escribe al menos una propiedad.", true); return; }
  vista("recomendar");
  const b = $("#buscar");
  b.classList.add("ocupado");
  $(".btn-t", b).textContent = "Buscando…";
  if (!reordenar) cargando();
  st.prev = reordenar && st.res ? Object.fromEntries(st.res.items.map((x, i) => [x.codigo, i + 1])) : {};
  const body = cuerpo();
  try {
    const r = await (await api("/api/recomendar", body)).json();
    st.res = r;
    st.q = body;
    st.sucio = false;
    b.classList.remove("sucio");
    if (!reordenar || !r.items.some((x) => x.codigo === st.sel)) st.sel = r.items[0]?.codigo || null;
    estante(reordenar);
    hoja(reordenar ? null : r.regresion, reordenar);
    if (!reordenar && matchMedia("(max-width: 860px)").matches) $("#escenario").scrollIntoView({ behavior: quieto ? "auto" : "smooth" });
    $("#excel").disabled = !r.items.length;
  } catch (e) {
    aviso(e.message, true);
    if (!reordenar) {
      $("#inicio").classList.remove("cargando");
      $("#hoja").classList.remove("atenuada");
      if (st.res?.items.length) { st.prev = {}; estante(false); } else { restaurarInicio(); }
    }
  } finally {
    b.classList.remove("ocupado");
    $(".btn-t", b).textContent = "Buscar grasas";
    resumen();
  }
}

function cargando() {
  const ini = $("#inicio");
  $("#meta").textContent = "Comparando con el catálogo…";
  if (!ini.hidden) { ini.classList.add("cargando"); return; }
  $("#estante").innerHTML = Array.from({ length: 6 }, () => '<div class="tile esq" aria-hidden="true"></div>').join("");
  $("#hoja").classList.add("atenuada");
}

function restaurarInicio() {
  const ini = $("#inicio");
  $("#estante-env").hidden = true;
  $("#kpis").hidden = true;
  $("#hoja").hidden = true;
  ini.hidden = false;
  ini.classList.remove("cargando", "sin");
  $("#inicio-t").textContent = "¿Qué grasa necesita tu cliente?";
  $("#inicio-p").textContent = "Carga la ficha técnica, revisa los valores extraídos y obtén las grasas del catálogo más cercanas, con los ajustes que necesita cada una.";
  $("#meta").textContent = "Elige una ficha y busca la grasa Interlub más cercana.";
  atajosInicio();
}

const nAj = (x) => x.ajustes.filter((a) => a.estado === "ajuste").length;
const puntaje = (x) => x.total ?? (st.metodo === "coseno" ? x.coseno : x.distancia);

function estante(reordenar) {
  const r = st.res;
  const e = $("#estante");
  const env = $("#estante-env");
  const ini = $("#inicio");
  ini.classList.remove("cargando", "sin");
  const relleno = r.relleno ? ` Se agregan las <b>${r.relleno}</b> más cercanas que no cumplen el candado, para mostrar al menos 5.` : "";
  $("#meta").innerHTML = r.items.length
    ? `<b>${r.total - r.descartadas}</b> de ${r.total} grasas pasan los filtros. Se comparan <b>${r.usadas.length}</b> propiedades.${relleno}`
    : `Ninguna de las ${r.total} grasas cumple lo obligatorio.`;
  if (!r.items.length) {
    env.hidden = true;
    $("#kpis").hidden = true;
    ini.hidden = false;
    ini.classList.add("sin");
    $("#inicio-t").textContent = "Ninguna grasa cumple lo obligatorio";
    $("#inicio-p").textContent = "Quita el candado de alguna propiedad para ver las más cercanas con sus ajustes.";
    $("#atajos").innerHTML = [...st.oblig].map((k) => `<button class="atajo" data-quitar="${k}">${ico("abierto")}Quitar candado de ${esc(prop(k)?.etiqueta)}</button>`).join("");
    $$("[data-quitar]").forEach((b) => b.addEventListener("click", () => { st.oblig.delete(b.dataset.quitar); form(); buscar(); }));
    $("#pista-kbd").innerHTML = "";
    $("#hoja").hidden = true;
    return;
  }
  const antes = new Map($$(".tile[data-cod]", e).map((t) => [t.dataset.cod, t.getBoundingClientRect()]));
  const previo = new Map($$(".tile[data-cod]", e).map((t) => [t.dataset.cod, Number(t.dataset.s)]));
  const nuevo = ini.hidden === false;
  ini.hidden = true;
  env.hidden = false;
  kpis();
  e.innerHTML = r.items.map(tile).join("");
  const ts = $$(".tile", e);
  ts.forEach((t, i) => {
    t.addEventListener("click", () => elegir(t.dataset.cod));
    t.addEventListener("keydown", (ev) => {
      const j = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: ts.length - 1 }[ev.key];
      if (j === undefined || !ts[j]) return;
      ev.preventDefault();
      ts[j].focus();
      elegir(ts[j].dataset.cod);
    });
    const s = Number(t.dataset.s);
    const de = previo.has(t.dataset.cod) ? previo.get(t.dataset.cod) : 0;
    barra($(".medidor", t), de, s);
    contar($(".punt b", t), de, s);
    if (quieto) return;
    const a = antes.get(t.dataset.cod);
    if (a) {
      const n = t.getBoundingClientRect();
      const dx = a.left - n.left;
      if (dx) t.animate([{ transform: `translateX(${dx}px)` }, { transform: "none" }], { duration: 640, easing: SPRING });
    } else {
      const d = reordenar ? 0 : Math.min(i, 9) * 55;
      t.animate([
        { opacity: 0, transform: `translateY(${nuevo ? -34 : -22}px) scale(0.95, 1.05)` },
        { opacity: 1, transform: "translateY(4px) scale(1.03, 0.955)", offset: 0.55 },
        { transform: "translateY(-2px) scale(0.99, 1.012)", offset: 0.78 },
        { opacity: 1, transform: "none" },
      ], { duration: 860, delay: d, easing: "cubic-bezier(.32,.6,.3,1)", fill: "backwards" });
    }
  });
  e.scrollTo({ left: 0, behavior: quieto ? "auto" : "smooth" });
  setTimeout(flechas, 50);
  if (!reordenar) setTimeout(() => goteo($(".tile[aria-selected=true]", e)), 900);
}

function kpis() {
  const r = st.res;
  const cero = r.items.filter((x) => nAj(x) === 0).length;
  const k = $("#kpis");
  const nuevo = k.hidden;
  k.hidden = false;
  k.innerHTML = `<div class="kpi"><span>Candidatas</span><b><span data-n="${r.total - r.descartadas}">0</span><small>de ${r.total}</small></b></div>
<div class="kpi"><span>Descartadas por candado</span><b><span data-n="${r.descartadas}">0</span></b></div>
<div class="kpi"><span>Propiedades comparadas</span><b><span data-n="${r.usadas.length}">0</span></b></div>
<div class="kpi"><span>Cumplen todo</span><b><span data-n="${cero}">0</span><small>de ${r.items.length} mostradas</small></b></div>`;
  $$("[data-n]", k).forEach((s) => {
    const v = Number(s.dataset.n);
    if (nuevo) contar(s, 0, v, 0, 900); else s.textContent = v;
  });
}

function tile(x, i) {
  const n = nAj(x);
  const s = puntaje(x);
  const ant = st.prev[x.codigo];
  const dl = ant ? ant - (i + 1) : 0;
  const delta = dl ? `<span class="delta ${dl > 0 ? "sube" : "baja"}" title="${dl > 0 ? "Subió" : "Bajó"} ${Math.abs(dl)} ${Math.abs(dl) === 1 ? "lugar" : "lugares"}">${ico(dl > 0 ? "sube" : "baja")}${Math.abs(dl)}</span>` : "";
  const cls = x.incumple.length ? "fuera" : n === 0 ? "cero" : n <= 2 ? "pocos" : "muchos";
  const aj = x.incumple.length
    ? `${ico("abierto")}No cumple: ${esc(x.incumple.map((k) => prop(k)?.etiqueta).join(", "))}`
    : n === 0 ? `${ico("ok")}Cumple todo` : `${ico("llave")}${n} ${n === 1 ? "ajuste" : "ajustes"}`;
  const met = (st.metodo === "coseno" ? "coseno" : "similitud") + (x.total != null ? " + texto" : "");
  const sel = x.codigo === st.sel;
  return `<button class="tile${i === 0 ? " uno" : ""}" role="option" aria-selected="${sel}" tabindex="${sel ? 0 : -1}" data-cod="${esc(x.codigo)}" data-s="${s}" style="--c:${COLORES[x.color] || COLORES.Otro}">
<div class="tile-top"><span class="rk">${i + 1}</span>${delta}${gota(x.color)}</div>
<div class="tile-cuerpo"><span class="cod">${esc(x.codigo)}</span><span class="fam">${esc(x.familia)}</span>
<div class="punt"><b>0.00</b><span>${met}</span></div><div class="medidor${st.metodo === "coseno" ? " cos" : ""}"><i></i></div>
<span class="pill ${cls}"${x.incumple.length ? ` title="${esc(aj.replace(/<[^>]+>/g, ""))}"` : ""}>${aj}</span></div></button>`;
}

function barra(m, de, a) {
  const i = $("i", m);
  i.style.transition = "none";
  m.style.setProperty("--v", lim(de, 0, 1));
  i.getBoundingClientRect();
  i.style.transition = "";
  m.classList.remove("vivo");
  void m.offsetWidth;
  m.classList.add("vivo");
  m.toggleAttribute("data-cero", a <= 0.005);
  requestAnimationFrame(() => m.style.setProperty("--v", lim(a, 0, 1)));
}

function flechas() {
  const e = $("#estante");
  const max = e.scrollWidth - e.clientWidth;
  $(".desliza.izq").classList.toggle("ver", e.scrollLeft > 4);
  $(".desliza.der").classList.toggle("ver", e.scrollLeft < max - 4);
}

function goteo(t) {
  if (quieto || !t) return;
  const top = $(".tile-top", t);
  const g = $(".tile-top .gota", t);
  if (!top || !g) return;
  const rt = top.getBoundingClientRect();
  const rg = g.getBoundingClientRect();
  const d = document.createElement("span");
  d.className = "goteo";
  d.innerHTML = '<svg viewBox="0 0 10 14" aria-hidden="true"><path d="M5 .5S1 5.6 1 8.8a4 4 0 0 0 8 0C9 5.6 5 .5 5 .5Z"/><ellipse cx="3.6" cy="8.4" rx=".9" ry="1.7" fill="#fff" opacity=".75"/></svg>';
  d.style.left = `${rg.left - rt.left + rg.width / 2 - 4.5}px`;
  d.style.top = `${rg.bottom - rt.top - 11}px`;
  top.append(d);
  const caida = Math.max(rt.bottom - rg.bottom + 6, 14);
  d.animate([
    { transform: "translateY(0) scale(0.2, 0.1)", opacity: 0 },
    { transform: "translateY(3px) scale(0.75, 1.15)", opacity: 1, offset: 0.34, easing: "cubic-bezier(.55,0,1,.45)" },
    { transform: `translateY(${caida - 4}px) scale(0.78, 1.3)`, opacity: 1, offset: 0.7 },
    { transform: `translateY(${caida}px) scale(2.1, 0.28)`, opacity: 0.85, offset: 0.82 },
    { transform: `translateY(${caida}px) scale(3.2, 0.08)`, opacity: 0 },
  ], { duration: 1150, easing: "ease-in-out" }).onfinish = () => d.remove();
  setTimeout(() => {
    top.classList.remove("salpica");
    void top.offsetWidth;
    top.classList.add("salpica");
  }, 780);
}

function elegir(cod) {
  if (cod === st.sel) return;
  st.sel = cod;
  $$(".tile[data-cod]").forEach((t) => {
    const on = t.dataset.cod === cod;
    t.setAttribute("aria-selected", on);
    t.tabIndex = on ? 0 : -1;
  });
  const t = $(`.tile[data-cod="${CSS.escape(cod)}"]`);
  t?.scrollIntoView({ inline: "nearest", block: "nearest", behavior: quieto ? "auto" : "smooth" });
  goteo(t);
  hoja(null);
}

/* ———————————————————— Detalle de la grasa ———————————————————— */
function dif(a) {
  const p = prop(a.k);
  if (!p || p.tipo !== "num" || typeof a.actual !== "number") return "";
  const q = numero(a.pedido);
  if (!q) return "";
  const d = ((a.actual - q) / Math.abs(q)) * 100;
  return `<span class="dif" title="Diferencia del valor actual respecto a lo pedido">${d >= 0 ? "+" : "−"}${Math.abs(d).toFixed(Math.abs(d) < 10 ? 1 : 0)} %</span>`;
}

function medida(t, x) {
  const d = t === "d";
  const v = d ? x.distancia : x.coseno;
  const frac = d ? lim(v, 0, 1) : (lim(v, -1, 1) + 1) / 2;
  const on = (st.metodo === "distancia") === d;
  const C = 2 * Math.PI * 26;
  const cero = d ? "" : `<circle class="cero" cx="32" cy="32" r="26" stroke-dasharray="1.4 ${C}" stroke-dashoffset="${-(C / 2 - 0.7)}"/>`;
  return `<button type="button" class="medida ${t}${on ? " on" : ""}" data-metodo="${d ? "distancia" : "coseno"}" aria-pressed="${on}" title="${on ? "Método con el que se ordena" : "Ordenar con este método"}">
<svg class="anillo" viewBox="0 0 64 64" aria-hidden="true"><circle class="fondo" cx="32" cy="32" r="26"/><circle class="val" cx="32" cy="32" r="26" stroke-dasharray="${C}" stroke-dashoffset="${C}" data-off="${C * (1 - frac)}"/>${cero}<g class="giro" data-rot="${frac * 360}"${frac < 0.01 ? ' style="display:none"' : ""}><circle class="cabeza" cx="58" cy="32" r="3.6"/><circle class="brillo-c" cx="57" cy="31" r="1.1"/></g></svg>
<div><span>${d ? "Distancia" : "Coseno"}</span><b>${v.toFixed(3)}</b><small>Lugar ${d ? x.rk_dist : x.rk_cos}${d ? `, d = ${x.d.toFixed(2)}` : ", escala de −1 a 1"}</small></div></button>`;
}

async function hoja(reg, quieta = false) {
  const x = st.res?.items.find((i) => i.codigo === st.sel);
  const h = $("#hoja");
  h.classList.remove("atenuada");
  if (!x) { h.hidden = true; return; }
  h.hidden = false;
  h.classList.toggle("sin-entrada", quieta);
  const pos = st.res.items.indexOf(x) + 1;
  const fall = x.ajustes.filter((a) => a.estado === "ajuste");
  const sd = x.ajustes.filter((a) => a.estado !== "ajuste");
  const ajs = fall.length
    ? fall.map((a, i) => `<li style="--i:${i}"><span class="p">${esc(a.etiqueta)}</span><span class="v"><s>${esc(fmt(a.actual))}</s>${ico("flecha")}<b>${esc(fmt(a.pedido))}</b>${a.unidad ? `<small>${esc(a.unidad)}</small>` : ""}${dif(a)}</span></li>`).join("")
    : `<li class="ok"><span class="p">${ico("ok")}Cumple todas las propiedades con dato</span></li>`;
  const sdl = sd.map((a, i) => `<li class="sd" style="--i:${fall.length + i}"><span class="p">${esc(a.etiqueta)}</span><span class="v">Sin dato, se pide ${esc(fmt(a.pedido))} ${esc(a.unidad)}</span></li>`).join("");
  const cc = COLORES[x.color] || COLORES.Otro;
  h.innerHTML = `<header class="h-cab" style="--c:${cc}">
<div class="h-id"><div class="h-gota">${gota(x.color)}</div><div><h2>${esc(x.familia)}</h2>
<div class="meta-s"><span class="chip mono" title="Código de producto">${esc(x.codigo)}</span><span class="chip">Lugar <b>${pos}</b> de ${st.res.items.length}</span><span class="chip"><i class="punto-c" style="background:${cc}"></i>${esc(x.color || "Color sin dato")}</span></div></div></div>
<div class="duelo">${medida("d", x)}${medida("c", x)}</div></header>
<div class="h-grid"><div class="h-col">
<section class="tarjeta t-aj"><div class="t-cab"><h3>${ico("llave")}Ajustes para cumplir</h3><span class="chip">${fall.length ? `<b>${fall.length}</b> fuera de tolerancia` : "Ninguno"}</span></div><ul class="ajs">${ajs}${sdl}</ul></section>
<section class="tarjeta t-comp"><div class="t-cab"><h3>${ico("regla")}Propiedad por propiedad</h3>
<div class="leyenda" aria-hidden="true"><span><i class="lg-bola"></i>Actual</span><span><i class="lg-bola f"></i>Fuera</span><span><i class="lg-q"></i>Pedido</span><span><i class="lg-banda"></i>Tolerancia</span></div></div>
<div class="comp">${comparar(x)}</div>${categorias(x)}</section></div><div class="h-col">
<section class="tarjeta t-reg"><div class="t-cab"><h3>${ico("grafica")}Estimación por regresión</h3><span class="chip" id="reg-r2">Calculando</span></div><div id="reg"><div class="esq-b"></div></div></section>
<section class="tarjeta t-mapa"><div class="t-cab"><h3>${ico("dispersion")}Distancia contra coseno</h3></div><div class="mapa" id="mapa">${mapa()}</div>
<p class="mapa-nota">Cada punto es una grasa del ranking. Arriba a la derecha, las dos medidas la ven cercana. Elige un punto para abrirla.</p></section>
</div></div>`;
  anillos(h);
  conectarMapa();
  $$(".medida", h).forEach((b) => b.addEventListener("click", () => {
    if (b.dataset.metodo !== st.metodo) $(`.seg-metodo [data-metodo="${b.dataset.metodo}"]`).click();
  }));
  if (!reg) {
    try { reg = await (await api("/api/estimar", { item: x, valores: st.q?.valores || st.valores })).json(); } catch { reg = null; }
  }
  if (st.sel === x.codigo) regresion(reg);
}

function anillos(h) {
  const vs = $$(".anillo .val", h);
  const gs = $$(".anillo .giro", h);
  const fin = () => {
    vs.forEach((c) => { c.style.strokeDashoffset = c.dataset.off; });
    gs.forEach((g) => { g.style.transform = `rotate(${g.dataset.rot}deg)`; });
  };
  if (quieto) { fin(); return; }
  requestAnimationFrame(() => requestAnimationFrame(fin));
}

function comparar(x) {
  const vals = st.q?.valores || st.valores;
  const ks = st.res.usadas.filter((k) => prop(k) && prop(k).tipo !== "cat");
  return ks.map((k, i) => {
    const p = prop(k);
    const q = numero(vals[k]);
    const a = x.valores[k];
    if (a === null || a === undefined || Number.isNaN(q)) {
      return `<div class="cp sin" style="--i:${i}"><div class="cp-t">${esc(p.etiqueta)}<span>Sin dato, se pide ${esc(fmt(q))} ${esc(p.unidad)}</span></div><div class="carril"></div></div>`;
    }
    const t = p.tipo === "nlgi" ? 0.5 : Math.abs(q) * 0.1;
    let b0 = q - t;
    let b1 = q + t;
    const lo0 = Math.min(a, b0);
    const hi0 = Math.max(a, b1);
    const pad = (hi0 - lo0) * 0.18 || 1;
    const lo = lo0 - pad;
    const hi = hi0 + pad;
    let cls = "";
    if (p.dir === 1) { b1 = hi; cls = " abierta"; }
    if (p.dir === -1) { b0 = lo; cls = " abierta-izq"; }
    const pc = (v) => ((v - lo) / (hi - lo)) * 100;
    const fuera = x.ajustes.some((z) => z.k === k && z.estado === "ajuste");
    return `<div class="cp" style="--i:${i}"><div class="cp-t">${esc(p.etiqueta)}<span><b>${esc(fmt(a))}</b> / ${esc(fmt(q))} ${esc(p.unidad)}</span></div>
<div class="carril" role="img" aria-label="${esc(p.etiqueta)}: actual ${esc(fmt(a))}, pedido ${esc(fmt(q))}, ${fuera ? "fuera de tolerancia" : "dentro de tolerancia"}"><span class="banda${cls}" style="left:${pc(b0)}%;width:${pc(b1) - pc(b0)}%"></span><span class="marca-q" style="left:${pc(q)}%"></span><span class="bola${fuera ? " fuera" : ""}" style="left:${pc(a)}%;--i:${i}"></span></div></div>`;
  }).join("") || '<p class="reg-t">La ficha no trae propiedades numéricas.</p>';
}

function categorias(x) {
  const vals = st.q?.valores || st.valores;
  const ks = st.res.usadas.filter((k) => prop(k)?.tipo === "cat");
  if (!ks.length) return "";
  return `<div class="cats">${ks.map((k) => {
    const a = x.valores[k];
    const q = vals[k];
    const e = a === null || a === undefined ? "nd" : String(a) === String(q) ? "si" : "no";
    const txt = e === "nd" ? `sin dato, se pide ${esc(q)}` : e === "no" ? `${esc(a)}, se pide ${esc(q)}` : esc(a);
    return `<span class="cat-r ${e}">${ico(e === "si" ? "ok" : e === "no" ? "x" : "menos")}<b>${esc(prop(k).etiqueta)}</b><span>${txt}</span></span>`;
  }).join("")}</div>`;
}

function mapa() {
  const it = st.res.items;
  const W = 320;
  const H = 250;
  const m = { l: 42, r: 14, t: 18, b: 40 };
  const ext = (a, mn, mx) => {
    let lo = Math.min(...a);
    let hi = Math.max(...a);
    const p = (hi - lo) * 0.18 || 0.05;
    lo = Math.max(mn, lo - p);
    hi = Math.min(mx, hi + p);
    return [lo, hi];
  };
  const [x0, x1] = ext(it.map((i) => i.distancia), 0, 1);
  const [y0, y1] = ext(it.map((i) => i.coseno), -1, 1);
  const X = (v) => m.l + ((v - x0) / (x1 - x0)) * (W - m.l - m.r);
  const Y = (v) => H - m.b - ((v - y0) / (y1 - y0)) * (H - m.t - m.b);
  const tx = marcas(x0, x1, 4);
  const ty = marcas(y0, y1, 4);
  const f = (v) => (Math.abs(v) < 1e-9 ? "0" : v.toFixed(2).replace(/0$/, ""));
  const rej = tx.map((v) => `<line x1="${X(v)}" x2="${X(v)}" y1="${m.t}" y2="${H - m.b}"/>`).join("")
    + ty.map((v) => `<line x1="${m.l}" x2="${W - m.r}" y1="${Y(v)}" y2="${Y(v)}"/>`).join("");
  const et = tx.map((v) => `<text class="eje-t" x="${X(v)}" y="${H - m.b + 15}" text-anchor="middle">${f(v)}</text>`).join("")
    + ty.map((v) => `<text class="eje-t" x="${m.l - 8}" y="${Y(v) + 3.5}" text-anchor="end">${f(v)}</text>`).join("");
  const orden = it.map((x, i) => ({ x, i })).sort((a, b) => (a.x.codigo === st.sel) - (b.x.codigo === st.sel));
  const pts = orden.map(({ x, i }) => {
    const sel = x.codigo === st.sel;
    const cx = X(x.distancia);
    const cy = Y(x.coseno);
    const lbl = sel || i === 0 ? `<text x="${cx}" y="${cy - 12}" text-anchor="middle">${i + 1}</text>` : "";
    return `<g class="${sel ? "sel" : ""}" tabindex="0" role="button" data-cod="${esc(x.codigo)}" data-i="${i}" data-x="${cx}" data-y="${cy}" aria-label="Lugar ${i + 1}, ${esc(x.familia)}, distancia ${x.distancia.toFixed(3)}, coseno ${x.coseno.toFixed(3)}">
${sel ? `<circle class="halo" cx="${cx}" cy="${cy}" r="7"/>` : ""}<circle class="pt" cx="${cx}" cy="${cy}" r="5" style="animation-delay:${200 + i * 30}ms"/>${lbl}</g>`;
  }).join("");
  return `<svg viewBox="0 0 ${W} ${H}" role="group" aria-label="Similitud por distancia contra coseno de las grasas del ranking">
<g class="rej">${rej}</g>${et}
<line class="eje-x" x1="${m.l}" x2="${W - m.r}" y1="${H - m.b}" y2="${H - m.b}"/><line class="eje-y" x1="${m.l}" x2="${m.l}" y1="${m.t}" y2="${H - m.b}"/>
<text class="eje-n" x="${(m.l + W - m.r) / 2}" y="${H - 6}" text-anchor="middle">Similitud por distancia</text>
<text class="eje-n" transform="translate(11 ${(m.t + H - m.b) / 2}) rotate(-90)" text-anchor="middle">Coseno</text>
<g class="pts">${pts}</g></svg>`;
}

function conectarMapa() {
  const tip = $("#tip");
  const svg = $("#mapa svg");
  if (!svg) return;
  const gs = $$(".pts g", svg);
  let act = null;
  const mostrar = (g, px, py) => {
    const x = st.res.items[Number(g.dataset.i)];
    tip.innerHTML = `<b>${esc(x.familia)}</b><div class="tip-f"><span>Código</span><em>${esc(x.codigo)}</em></div>
<div class="tip-f"><span>Lugar</span><em>${Number(g.dataset.i) + 1}</em></div><div class="tip-f"><span>Distancia</span><em>${x.distancia.toFixed(3)}</em></div>
<div class="tip-f"><span>Coseno</span><em>${x.coseno.toFixed(3)}</em></div><div class="tip-f"><span>Ajustes</span><em>${nAj(x)}</em></div>`;
    tip.hidden = false;
    const r = tip.getBoundingClientRect();
    tip.style.left = `${lim(px + 14, 8, innerWidth - r.width - 8)}px`;
    tip.style.top = `${lim(py + 14, 8, innerHeight - r.height - 8)}px`;
  };
  const marcar = (g) => {
    if (act === g) return;
    act?.classList.remove("hov");
    act = g;
    g?.classList.add("hov");
    svg.classList.toggle("sobre", !!g);
  };
  const cercano = (e) => {
    const p = svg.createSVGPoint();
    p.x = e.clientX;
    p.y = e.clientY;
    const v = p.matrixTransform(svg.getScreenCTM().inverse());
    let mejor = null;
    let dm = 18;
    gs.forEach((g) => {
      const d = Math.hypot(Number(g.dataset.x) - v.x, Number(g.dataset.y) - v.y);
      if (d < dm) { dm = d; mejor = g; }
    });
    return mejor;
  };
  svg.addEventListener("pointermove", (e) => {
    const g = cercano(e);
    marcar(g);
    if (g) mostrar(g, e.clientX, e.clientY); else tip.hidden = true;
  });
  svg.addEventListener("pointerleave", () => { marcar(null); tip.hidden = true; });
  svg.addEventListener("click", (e) => {
    const g = cercano(e);
    if (g) { tip.hidden = true; elegir(g.dataset.cod); }
  });
  gs.forEach((g) => {
    g.addEventListener("focus", () => { const r = g.getBoundingClientRect(); mostrar(g, r.right, r.top); });
    g.addEventListener("blur", () => { tip.hidden = true; });
    g.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") { e.preventDefault(); tip.hidden = true; elegir(g.dataset.cod); }
    });
  });
}

function escala(r) {
  const a = r.actual;
  const b = r.estimado;
  let lo = Math.min(a, b);
  let hi = Math.max(a, b);
  const pad = Math.max((hi - lo) * 0.4, 6);
  lo -= pad;
  hi += pad;
  const pc = (v) => ((v - lo) / (hi - lo)) * 100;
  const ts = marcas(lo, hi, 4).filter((t) => pc(t) > 3 && pc(t) < 97);
  const juntos = Math.abs(pc(a) - pc(b)) < 22;
  return `<div class="escala" aria-hidden="true"><span class="eje"></span>${ts.map((t) => `<span class="tick" style="left:${pc(t)}%"><span>${fmt(t)}</span></span>`).join("")}
<span class="tramo${b < a ? " inv" : ""}" style="left:${pc(Math.min(a, b))}%;width:${Math.abs(pc(b) - pc(a))}%"></span>
<span class="pt" style="left:${pc(a)}%">${juntos ? "" : "<em>Actual</em>"}</span><span class="pt est" style="left:${pc(b)}%"><em>Estimado</em></span>
<span class="gota-cae" style="left:${pc(b)}%"><svg viewBox="0 0 10 14"><path d="M5 .5S1 5.6 1 8.8a4 4 0 0 0 8 0C9 5.6 5 .5 5 .5Z"/></svg></span></div>`;
}

function regresion(r) {
  const e = $("#reg");
  if (!e) return;
  if (!r) {
    e.innerHTML = '<p class="reg-t">No se pudo calcular la estimación con el catálogo cargado.</p>';
    $("#reg-r2").textContent = "Sin modelo";
    return;
  }
  $("#reg-r2").innerHTML = `R² <b>${r.r2.toFixed(2)}</b>&ensp;n = <b>${r.n}</b>`;
  const usa = new Set(r.cambios.map((c) => c.k));
  const coefs = `<table class="coefs"><thead><tr><th scope="col">Variable del modelo</th><th scope="col">Efecto</th></tr></thead><tbody>${r.coefs.map((c) => {
    const u = prop(c.k)?.unidad || "unidad";
    return `<tr class="${usa.has(c.k) ? "usa" : ""}"><td>${esc(c.etiqueta)}</td><td>${c.b >= 0 ? "+" : "−"}${Math.abs(c.b).toFixed(3)} ${esc(r.unidad)} por ${esc(u)}</td></tr>`;
  }).join("")}</tbody></table>`;
  let cab;
  if (r.actual === null || r.actual === undefined) {
    cab = `<p class="reg-t">${esc(r.objetivo)}: esta grasa no tiene el dato, así que no hay punto de partida para estimar.</p>`;
  } else if (!r.cambios.length) {
    cab = `<div class="reg-n"><b>${fmt(r.actual)}<small>${esc(r.unidad)}</small></b></div><p class="reg-t">${esc(r.objetivo)} actual. La ficha no pide cambios en las variables del modelo.</p>`;
  } else {
    const lista = r.cambios.map((c) => `${esc(c.etiqueta.charAt(0).toLowerCase() + c.etiqueta.slice(1))} (${fmt(c.de)} a ${fmt(c.a)} ${esc(c.unidad)})`).join(", ");
    cab = `<div class="reg-n"><b>${fmt(r.actual)}${ico("flecha")}${fmt(r.estimado)}<small>${esc(r.unidad)}</small></b><span class="d${r.delta < 0 ? " neg" : ""}">${r.delta >= 0 ? "+" : "−"}${Math.abs(r.delta).toFixed(1)} ${esc(r.unidad)}</span></div>
${escala(r)}<p class="reg-t">${esc(r.objetivo)} estimado si se ajustan ${lista}.</p>`;
  }
  e.innerHTML = `${cab}${coefs}<p class="nota-reg">R² ajustado ${r.r2a.toFixed(2)}. Modelo lineal con el catálogo cargado: indica la dirección del cambio, no sustituye la formulación en laboratorio.</p>`;
}

/* ———————————————————— Excel y PDF ———————————————————— */
async function excel() {
  if (!st.res?.items.length) { aviso("Busca primero para exportar las recomendaciones.", true); return; }
  const b = $("#excel");
  b.disabled = true;
  try {
    const r = await api("/api/excel", { ...(st.q || cuerpo()), metodo: st.metodo, orden: st.orden });
    const u = URL.createObjectURL(await r.blob());
    const a = Object.assign(document.createElement("a"), { href: u, download: "recomendaciones_interlub.xlsx" });
    document.body.append(a);
    a.click();
    a.remove();
    setTimeout(() => URL.revokeObjectURL(u), 1000);
    aviso("Excel exportado con recomendaciones y ajustes.");
  } catch (e) { aviso(e.message, true); } finally { b.disabled = !st.res?.items.length; }
}

function gradoPdf(i) {
  const { archivo, grados, texto } = st.pdf;
  const g = grados[i];
  const n = Object.keys(g.valores).length;
  const nombre = g.nombre && grados.length > 1 ? `${archivo} · ${g.nombre}` : archivo;
  cargar({ ...g.valores, texto }, n ? `${n} valores extraídos de ${esc(nombre)}. Revísalos antes de buscar.` : `No se reconocieron valores en ${esc(archivo)}. Escríbelos a mano.`, nombre);
  if (grados.length === 1) aviso(n ? `${n} valores extraídos del PDF.` : "El PDF no trae valores reconocibles.", !n);
}

async function subir(f) {
  if (!f) return;
  if (f.type !== "application/pdf" && !f.name.toLowerCase().endsWith(".pdf")) { aviso("El archivo debe ser un PDF.", true); return; }
  const d = $("#drop");
  d.classList.add("leyendo");
  $(".drop-t", d).textContent = `Leyendo ${f.name}…`;
  const fd = new FormData();
  fd.append("pdf", f);
  try {
    const r = await fetch("/api/pdf", { method: "POST", body: fd });
    const v = await r.json();
    if (!r.ok) throw new Error(v.error);
    $("#consulta").value = "";
    st.pdf = { archivo: f.name, ...v };
    const varios = v.grados.length > 1;
    $("#grado").innerHTML = v.grados.map((g, i) => `<option value="${i}">${esc(g.nombre || f.name)}</option>`).join("");
    $("#grado-sel").hidden = !varios;
    gradoPdf(0);
    if (varios) aviso(`La ficha trae ${v.grados.length} grados. Elige cuál comparar.`);
  } catch (e) { aviso(e.message || "No se pudo leer el PDF.", true); }
  d.classList.remove("leyendo");
  $(".drop-t", d).textContent = "Suelta otra ficha";
  $("#pdf").value = "";
}

/* ———————————————————— Catálogo ———————————————————— */
const CUBETAS = [
  { k: "todas", t: "Todas", c: "k-todas", f: () => true },
  { k: "completas", t: "Completas", c: "k-ok", f: (x) => x.pct === 0 },
  { k: "alta", t: "70 a 99 %", c: "k-ok", f: (x) => x.pct > 0 && 100 - x.pct >= 70 },
  { k: "media", t: "30 a 69 %", c: "k-media", f: (x) => 100 - x.pct >= 30 && 100 - x.pct < 70 },
  { k: "baja", t: "1 a 29 %", c: "k-baja", f: (x) => 100 - x.pct > 0 && 100 - x.pct < 30 },
  { k: "vacias", t: "Sin ningún dato", c: "k-baja", f: (x) => x.pct === 100 },
];

function catalogo() {
  const c = st.cat;
  const completas = c.faltantes.filter((x) => x.pct === 0).length;
  const vacias = c.faltantes.filter((x) => x.pct === 100).length;
  const prom = c.faltantes.length ? 100 - c.faltantes.reduce((s, x) => s + x.pct, 0) / c.faltantes.length : 0;
  $("#cifras").innerHTML = [
    ["Grasas", c.filas, c.demo ? "Catálogo de demostración" : "Catálogo local", "var(--rojo-vivo)"],
    ["Columnas", c.columnas, `Cobertura media ${prom.toFixed(0)} %`, "var(--azul-vivo)"],
    ["Completas", completas, "Sin ningún faltante", "var(--verde)"],
    ["Sin ningún dato", vacias, "Columnas vacías", "var(--tinta-3)"],
  ].map(([a, b, s, col], i) => `<div class="cifra" style="animation-delay:${i * 60}ms"><span><i style="background:${col}"></i>${a}</span><b data-n="${b}">0</b><small>${s}</small></div>`).join("");
  $$("#cifras [data-n]").forEach((b) => contar(b, 0, Number(b.dataset.n), 0, 1000));
  const tipos = Object.entries(c.tipos).sort((a, b) => b[1] - a[1]);
  const max = Math.max(...tipos.map((t) => t[1]), 1);
  $("#tipos").innerHTML = `<h2 id="t-tipos">Tipos de columna</h2><p>Cómo se leyó cada columna del archivo.</p>${tipos.map(([k, v], i) => `<div class="tipo"><span title="${esc(k)}">${esc(TIPOS[k] || k)}</span><div class="tipo-b"><i style="width:${(v / max) * 100}%;animation-delay:${200 + i * 80}ms"></i></div><b>${v}</b></div>`).join("")}`;
  cubetas();
  tabla();
}

function cubetas() {
  const f = st.cat.faltantes;
  const ns = CUBETAS.map((b) => f.filter(b.f).length);
  const max = Math.max(...ns.slice(1), 1);
  $("#cubetas").innerHTML = CUBETAS.map((b, i) => {
    const h = i === 0 ? 100 : (ns[i] / max) * 100;
    return `<button type="button" class="cubeta ${b.c}" data-c="${b.k}" aria-pressed="${st.cubeta === b.k}"><span class="cubeta-col" aria-hidden="true"><i style="height:${Math.max(h, 4)}%;animation-delay:${i * 50}ms"></i></span><span><b>${ns[i]}</b><span>${b.t}</span></span></button>`;
  }).join("");
  $$("#cubetas .cubeta").forEach((b) => b.addEventListener("click", () => {
    st.cubeta = st.cubeta === b.dataset.c ? "todas" : b.dataset.c;
    $$("#cubetas .cubeta").forEach((x) => x.setAttribute("aria-pressed", x.dataset.c === st.cubeta));
    tabla();
  }));
}

function tabla() {
  const q = $("#filtro-col").value.trim().toLowerCase();
  const { k, asc } = st.orden_cat;
  const cb = CUBETAS.find((b) => b.k === st.cubeta) || CUBETAS[0];
  const f = st.cat.faltantes.filter((x) => x.col.toLowerCase().includes(q) && cb.f(x))
    .sort((a, b) => (a[k] > b[k] ? 1 : a[k] < b[k] ? -1 : 0) * (asc ? 1 : -1));
  $("#cob-n").textContent = `Mostrando ${f.length} de ${st.cat.faltantes.length} columnas`;
  $("#tabla-cat tbody").innerHTML = f.map((x, i) => {
    const cob = 100 - x.pct;
    const cls = cob >= 70 ? "" : cob >= 30 ? "media" : "baja";
    return `<tr><td>${esc(x.col)}</td><td class="num">${x.n}</td><td class="num">${x.pct.toFixed(1)} %</td>
<td><div class="cob ${cls}"><div class="cob-b"><i style="width:${cob}%;animation-delay:${Math.min(i, 16) * 22}ms"></i></div><em>${cob.toFixed(0)} %</em></div></td></tr>`;
  }).join("") || '<tr><td colspan="4" class="vacio">Ninguna columna coincide con el filtro.</td></tr>';
}

/* ———————————————————— Vistas ———————————————————— */
function miga() {
  const v = st.vista;
  const extra = v === "recomendar" && st.nombre ? `<span class="sep">/</span>${esc(st.nombre)}` : "";
  $("#miga").innerHTML = `<b>${VISTAS[v]}</b>${extra}`;
}

function vista(v) {
  const cambia = st.vista !== v;
  st.vista = v;
  $$(".nav button").forEach((b) => (b.dataset.vista === v ? b.setAttribute("aria-current", "page") : b.removeAttribute("aria-current")));
  $$(".principal > main").forEach((m) => {
    const on = m.id === v;
    if (on && m.hidden && !quieto) m.animate([{ opacity: 0, transform: "translateY(12px)" }, { opacity: 1, transform: "none" }], { duration: 420, easing: EASE });
    m.hidden = !on;
  });
  if (v === "catalogo" && st.cat && cambia) catalogo();
  if (cambia) scrollTo({ top: 0, behavior: "auto" });
  miga();
  requestAnimationFrame(() => { pistas(); if (cambia) navPista(true); });
}

/* ———————————————————— Héroe ———————————————————— */
function dial() {
  const g = $("#dial");
  let s = "";
  for (let i = 0; i < 120; i++) {
    const a = (i / 120) * Math.PI * 2;
    const may = i % 10 === 0;
    const r0 = may ? 124 : 129;
    const r1 = 134;
    s += `<line class="${may ? "mayor" : ""}" x1="${(160 + Math.cos(a) * r0).toFixed(2)}" y1="${(160 + Math.sin(a) * r0).toFixed(2)}" x2="${(160 + Math.cos(a) * r1).toFixed(2)}" y2="${(160 + Math.sin(a) * r1).toFixed(2)}"/>`;
  }
  g.innerHTML = s;
}

function heroe() {
  const h = $("#heroe");
  const svg = $("#heroe-escena");
  const b1 = $(".brillo", h);
  const b2 = $(".brillo-2", h);
  const ra = $(".reflejo-a", h);
  let pend = false;
  let ev = null;
  addEventListener("pointermove", (e) => {
    if (quieto || $("#inicio").hidden || st.vista !== "recomendar") return;
    ev = e;
    if (pend) return;
    pend = true;
    requestAnimationFrame(() => {
      pend = false;
      const r = h.getBoundingClientRect();
      const dx = lim((ev.clientX - (r.left + r.width / 2)) / 420, -1, 1);
      const dy = lim((ev.clientY - (r.top + r.height / 2)) / 420, -1, 1);
      b1.style.transform = `translate(${dx * 14}px, ${dy * 12}px)`;
      b2.style.transform = `translate(${dx * 9}px, ${dy * 8}px)`;
      ra.style.transform = `translate(${-dx * 10}px, ${-dy * 8}px)`;
      svg.style.transform = `rotateY(${dx * 9}deg) rotateX(${-dy * 7}deg)`;
      st.liq?.luz(dx, dy);
    });
  });
}

function ondas() {
  if (quieto) return;
  $$("#heroe .onda").forEach((o, i) => o.animate(
    [{ transform: "scale(0.55)", opacity: 0.95 }, { transform: "scale(2.3)", opacity: 0 }],
    { duration: 1400, delay: i * 160, easing: "cubic-bezier(.15,.7,.3,1)" },
  ));
  $("#heroe .piso-brillo")?.animate(
    [{ opacity: 0.5, transform: "scale(1)" }, { opacity: 1, transform: "scale(1.18, 1.3)" }, { opacity: 0.5, transform: "scale(1)" }],
    { duration: 900, easing: "cubic-bezier(.2,.7,.3,1)" },
  );
}

function liquidoIniciar() {
  const c = $("#liquido");
  if (!window.Liquido || !c) return;
  const L = window.Liquido.crear(c, { alImpacto: ondas });
  if (!L) return;
  st.liq = L;
  $("#heroe").classList.add("liquido");
  const ini = $("#inicio");
  const revisar = () => {
    L.velocidad(ini.classList.contains("cargando") ? 2.6 : 1);
    L.gris(ini.classList.contains("sin") ? 1 : 0);
    if (quieto) { L.estatico(); return; }
    const on = !ini.hidden && st.vista === "recomendar" && !document.hidden;
    if (on) L.iniciar(); else L.detener();
  };
  new MutationObserver(revisar).observe(ini, { attributes: true, attributeFilter: ["hidden", "class"] });
  new MutationObserver(revisar).observe($("#recomendar"), { attributes: true, attributeFilter: ["hidden"] });
  document.addEventListener("visibilitychange", revisar);
  revisar();
}

function atajosInicio() {
  const q = st.consultas;
  $("#atajos").innerHTML = [0, 4, 11].filter((i) => q[i]).map((i) => `<button class="atajo" data-c="${i}">${gota(q[i].valores.color)}${esc(q[i].nombre)}</button>`).join("");
  $$("[data-c]", $("#atajos")).forEach((b) => b.addEventListener("click", () => fichaGuardada(b.dataset.c, true)));
  $("#pista-kbd").innerHTML = `<span><kbd>${MAC ? "⌘ K" : "Ctrl K"}</kbd>Comandos y fichas</span><span><kbd>${MAC ? "⌘ ↵" : "Ctrl ↵"}</kbd>Buscar</span>`;
}

function fichaGuardada(id, ya = false) {
  const c = st.consultas.find((x) => String(x.id) === String(id));
  origen("consulta");
  $("#consulta").value = c ? String(c.id) : "";
  if (c) {
    const n = Object.values(c.valores).filter((v) => v !== null && v !== undefined && v !== "").length;
    cargar({ ...c.valores, texto: c.texto }, `${n} propiedades de ${esc(c.fuente || c.nombre)}`, c.nombre);
  } else {
    cargar({}, "");
  }
  if (ya && c) buscar();
}

function origen(o) {
  const b = $(`.lado .seg [data-origen="${o}"]`);
  if (b && b.getAttribute("aria-selected") !== "true") b.click();
}

/* ———————————————————— Paleta de comandos ———————————————————— */
const cmd = { lista: [], vis: [], i: 0 };

function norm(t) {
  return [...String(t)].map((ch) => ch.normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().charAt(0) || ch);
}

function comandos() {
  const L = [
    { g: "Acciones", t: "Buscar grasas", ico: "buscar", k: MAC ? "⌘ ↵" : "Ctrl ↵", fn: () => buscar() },
    { g: "Acciones", t: "Exportar Excel", ico: "bajar", off: !st.res?.items.length, fn: excel },
    { g: "Acciones", t: "Subir PDF de ficha técnica", ico: "subir", fn: () => { origen("pdf"); $("#pdf").click(); } },
    { g: "Acciones", t: "Limpiar requisitos", ico: "reiniciar", fn: limpiar },
    { g: "Orden", t: "Ordenar por distancia", ico: "gota", sub: st.metodo === "distancia" ? "Activo" : "", fn: () => $('.seg-metodo [data-metodo="distancia"]').click() },
    { g: "Orden", t: "Ordenar por coseno", ico: "gota", sub: st.metodo === "coseno" ? "Activo" : "", fn: () => $('.seg-metodo [data-metodo="coseno"]').click() },
    { g: "Orden", t: "Más similar primero", ico: "sube", sub: st.orden === "similitud" ? "Activo" : "", fn: () => $('[data-orden="similitud"]').click() },
    { g: "Orden", t: "Menos ajustes primero", ico: "llave", sub: st.orden === "ajustes" ? "Activo" : "", fn: () => $('[data-orden="ajustes"]').click() },
    { g: "Vistas", t: "Ir a Recomendar", ico: "gota", fn: () => vista("recomendar") },
    { g: "Vistas", t: "Ir a Catálogo", ico: "capas", fn: () => vista("catalogo") },
    { g: "Vistas", t: "Ir a Método", ico: "libro", fn: () => vista("metodo") },
    ...st.consultas.map((c) => ({ g: "Fichas guardadas", t: c.nombre, gota: c.valores.color, sub: "Cargar y buscar", fn: () => fichaGuardada(c.id, true) })),
  ];
  return L.filter((x) => !x.off);
}

function abrirCmd() {
  const d = $("#cmd");
  if (d.open) return;
  cmd.lista = comandos();
  $("#cmd-q").value = "";
  pintarCmd();
  d.showModal();
  $("#cmd-q").focus();
}

function pintarCmd() {
  const q = norm($("#cmd-q").value.trim()).join("");
  cmd.vis = [];
  let html = "";
  let g = "";
  cmd.lista.forEach((c) => {
    const n = norm(c.t);
    const j = q ? n.join("").indexOf(q) : -1;
    if (q && j < 0) return;
    if (c.g !== g) { g = c.g; html += `<li class="cmd-grupo" role="presentation">${esc(g)}</li>`; }
    const chars = [...c.t];
    const t = j < 0 ? esc(c.t) : `${esc(chars.slice(0, j).join(""))}<mark>${esc(chars.slice(j, j + q.length).join(""))}</mark>${esc(chars.slice(j + q.length).join(""))}`;
    const idx = cmd.vis.push(c) - 1;
    html += `<li class="cmd-op" role="option" id="cmd-${idx}" data-i="${idx}" aria-selected="false">${c.gota !== undefined ? gota(c.gota) : ico(c.ico)}<span>${t}</span>${c.k ? `<kbd>${c.k}</kbd>` : c.sub ? `<small>${esc(c.sub)}</small>` : ""}</li>`;
  });
  $("#cmd-lista").innerHTML = html || '<li class="cmd-vacio" role="presentation">Sin resultados. Prueba con otro nombre o acción.</li>';
  cmd.i = 0;
  marcarCmd();
}

function marcarCmd() {
  $$(".cmd-op").forEach((o) => o.setAttribute("aria-selected", Number(o.dataset.i) === cmd.i));
  const a = $(`#cmd-${cmd.i}`);
  $("#cmd-q").setAttribute("aria-activedescendant", a ? a.id : "");
  a?.scrollIntoView({ block: "nearest" });
}

function ejecutarCmd(i) {
  const c = cmd.vis[i];
  if (!c) return;
  $("#cmd").close();
  c.fn();
}

/* ———————————————————— Laboratorio del método ———————————————————— */
const lab = { q: [1.6, 1], z: [0.7, 1.9], O: [150, 196], u: 46, anim: 0 };

function labPintar() {
  const { q, z, O, u } = lab;
  const P = (v) => [O[0] + v[0] * u, O[1] - v[1] * u];
  const [qx, qy] = P(q);
  const [zx, zy] = P(z);
  const d = Math.hypot(z[0] - q[0], z[1] - q[1]) / Math.SQRT2;
  const s = 1 / (1 + d);
  const nz = Math.hypot(...z);
  const nq = Math.hypot(...q);
  const c = nz > 1e-9 ? (z[0] * q[0] + z[1] * q[1]) / (nz * nq) : 0;
  const a1 = Math.atan2(q[1], q[0]);
  const a2 = Math.atan2(z[1], z[0]);
  let da = a2 - a1;
  while (da > Math.PI) da -= 2 * Math.PI;
  while (da <= -Math.PI) da += 2 * Math.PI;
  let ux = zx - qx;
  let uy = zy - qy;
  const un = Math.hypot(ux, uy);
  if (un < 1) { ux = 1; uy = 0; } else { ux /= un; uy /= un; }
  const ancla = (dx) => (dx < -0.35 ? "end" : dx > 0.35 ? "start" : "middle");
  const etq = (x, y, dx, dy, r, cls, t) => `<text class="${cls}" x="${x + dx * r}" y="${y + dy * r + (dy > 0.35 ? 9 : dy < -0.35 ? -2 : 4)}" text-anchor="${ancla(dx)}">${t}</text>`;
  const R = 30;
  const arc = nz > 0.3 ? `<path class="ang" d="M${O[0]} ${O[1]} L${O[0] + R * Math.cos(a1)} ${O[1] - R * Math.sin(a1)} A${R} ${R} 0 0 ${da > 0 ? 0 : 1} ${O[0] + R * Math.cos(a2)} ${O[1] - R * Math.sin(a2)} Z"/>` : "";
  let rej = "";
  for (let i = -3; i <= 5; i++) rej += `<line x1="${O[0] + i * u}" x2="${O[0] + i * u}" y1="0" y2="320"/>`;
  for (let j = -3; j <= 5; j++) rej += `<line x1="0" x2="400" y1="${O[1] - j * u}" y2="${O[1] - j * u}"/>`;
  $("#lab-svg").innerHTML = `<g class="rej">${rej}</g>
<g class="ejes"><line x1="0" x2="400" y1="${O[1]}" y2="${O[1]}"/><line x1="${O[0]}" x2="${O[0]}" y1="0" y2="320"/></g>
${arc}
<line class="vec-q" x1="${O[0]}" y1="${O[1]}" x2="${qx}" y2="${qy}"/>
<line class="vec-z" x1="${O[0]}" y1="${O[1]}" x2="${zx}" y2="${zy}"/>
<line class="seg-d" x1="${zx}" y1="${zy}" x2="${qx}" y2="${qy}"/>
<text x="392" y="${O[1] - 8}" text-anchor="end">Propiedad 1 (z)</text><text x="${O[0] + 8}" y="16">Propiedad 2 (z)</text>
<text x="${O[0] - 8}" y="${O[1] + 18}" text-anchor="end">Promedio del catálogo</text>
<circle class="p-q" cx="${qx}" cy="${qy}" r="6"/>${etq(qx, qy, -ux, -uy, 14, "t-q", "Requisito")}
<circle class="p-z-halo" cx="${zx}" cy="${zy}" r="16"/><circle class="p-z" cx="${zx}" cy="${zy}" r="7"/>${etq(zx, zy, ux, uy, 22, "t-z", "Grasa")}`;
  $("#lab-d").textContent = d.toFixed(2);
  $("#lab-s").textContent = s.toFixed(3);
  $("#lab-c").textContent = c.toFixed(3);
  $("#lab-s-b").parentElement.style.setProperty("--v", s);
  $("#lab-c-b").parentElement.style.setProperty("--v", Math.max(0, c));
  $("#lab-c-b").parentElement.toggleAttribute("data-cero", c <= 0.005);
}

function labIr(dest) {
  cancelAnimationFrame(lab.anim);
  if (quieto) { lab.z = dest; labPintar(); return; }
  const de = [...lab.z];
  const t0 = performance.now();
  const paso = (t) => {
    const p = Math.min((t - t0) / 520, 1);
    const e = 1 - Math.pow(1 - p, 3);
    lab.z = [de[0] + (dest[0] - de[0]) * e, de[1] + (dest[1] - de[1]) * e];
    labPintar();
    if (p < 1) lab.anim = requestAnimationFrame(paso);
  };
  lab.anim = requestAnimationFrame(paso);
}

function labIniciar() {
  const svg = $("#lab-svg");
  svg.tabIndex = 0;
  const desde = (e) => {
    const p = svg.createSVGPoint();
    p.x = e.clientX;
    p.y = e.clientY;
    const v = p.matrixTransform(svg.getScreenCTM().inverse());
    lab.z = [lim((v.x - lab.O[0]) / lab.u, -3.2, 5.4), lim((lab.O[1] - v.y) / lab.u, -2.6, 4.2)];
    labPintar();
  };
  svg.addEventListener("pointerdown", (e) => {
    cancelAnimationFrame(lab.anim);
    svg.setPointerCapture(e.pointerId);
    svg.classList.add("arrastra");
    desde(e);
  });
  svg.addEventListener("pointermove", (e) => { if (svg.hasPointerCapture(e.pointerId)) desde(e); });
  svg.addEventListener("pointerup", () => svg.classList.remove("arrastra"));
  svg.addEventListener("keydown", (e) => {
    const s = e.shiftKey ? 0.5 : 0.1;
    const m = { ArrowRight: [s, 0], ArrowLeft: [-s, 0], ArrowUp: [0, s], ArrowDown: [0, -s] }[e.key];
    if (!m) return;
    e.preventDefault();
    lab.z = [lim(lab.z[0] + m[0], -3.2, 5.4), lim(lab.z[1] + m[1], -2.6, 4.2)];
    labPintar();
  });
  $$(".lab-presets button").forEach((b) => b.addEventListener("click", () => {
    const [qx, qy] = lab.q;
    labIr({ cerca: [qx + 0.3, qy - 0.25], doble: [qx * 2, qy * 2], opuesta: [-qx, -qy] }[b.dataset.p]);
  }));
  labPintar();
}

/* ———————————————————— Arranque ———————————————————— */
function estadoCat(c) {
  const e = $("#estado-cat");
  e.className = `estado-cat ${c.demo ? "demo" : "local"}`;
  e.innerHTML = `<i></i><span><b>${c.demo ? "Catálogo demo" : "Catálogo local"}</b>&ensp;${c.filas} grasas</span>`;
  e.title = c.demo ? "Se usa el catálogo de demostración. Define CATALOGO para usar la base real." : "Se usa la base local configurada en CATALOGO.";
}

async function inicio() {
  iconos();
  kbds();
  dial();
  heroe();
  liquidoIniciar();
  labIniciar();
  pistas();
  const [p, c, q] = await Promise.allSettled(["/api/props", "/api/catalogo", "/api/consultas"].map((u) => api(u).then((r) => r.json())));
  if (p.status !== "fulfilled" || c.status !== "fulfilled") throw new Error("catalogo");
  st.props = p.value;
  st.cat = c.value;
  st.opciones = c.value.opciones;
  st.consultas = q.status === "fulfilled" ? q.value : [];
  $("#n-cat").textContent = c.value.filas;
  estadoCat(c.value);
  $("#consulta").innerHTML += st.consultas.map((x) => `<option value="${x.id}">${esc(x.nombre)}</option>`).join("");
  if (!st.consultas.length) {
    $("#consulta").options[0].textContent = "No hay fichas guardadas";
    origen("pdf");
    $("#origen-nota").textContent = "No se encontró Tabla_Grasas.xlsx. Sube un PDF o escribe los valores.";
  }
  atajosInicio();
  form();
  requestAnimationFrame(pistas);
}

$("#consulta").addEventListener("change", (e) => fichaGuardada(e.target.value));
$("#grado").addEventListener("change", (e) => gradoPdf(Number(e.target.value)));
$("#form").addEventListener("submit", (e) => { e.preventDefault(); buscar(); });
$("#limpiar").addEventListener("click", limpiar);
$("#excel").addEventListener("click", excel);
$("#pdf").addEventListener("change", (e) => subir(e.target.files[0]));
const drop = $("#drop");
["dragenter", "dragover"].forEach((t) => drop.addEventListener(t, (e) => { e.preventDefault(); drop.classList.add("sobre"); }));
["dragleave", "drop"].forEach((t) => drop.addEventListener(t, () => drop.classList.remove("sobre")));
drop.addEventListener("drop", (e) => { e.preventDefault(); subir(e.dataTransfer.files[0]); });
segmento($(".lado .seg"), "origen", (o) => $$(".origen").forEach((p) => { p.hidden = p.dataset.panel !== o; }));
segmento($(".seg-metodo"), "metodo", (m) => {
  st.metodo = m;
  document.body.dataset.metodo = m;
  if (st.res?.items.length) buscar(true);
});
$("#usar-texto").addEventListener("click", (e) => {
  st.usarTexto = !st.usarTexto;
  e.currentTarget.setAttribute("aria-pressed", String(st.usarTexto));
  if (st.usarTexto && !st.texto) aviso("Esta ficha no trae descripción; el texto no cambia el orden.");
  if (st.res?.items.length) buscar(true);
});
segmento($$(".ctrl .seg")[1], "orden", (o) => { st.orden = o; if (st.res?.items.length) buscar(true); });
$$(".nav button").forEach((b) => b.addEventListener("click", () => vista(b.dataset.vista)));
$("#filtro-col").addEventListener("input", tabla);
$$("#tabla-cat th button").forEach((b) => b.addEventListener("click", () => {
  const k = b.dataset.sort;
  st.orden_cat = { k, asc: st.orden_cat.k === k ? !st.orden_cat.asc : true };
  $$("#tabla-cat th button").forEach((x) => x.removeAttribute("aria-sort"));
  b.setAttribute("aria-sort", st.orden_cat.asc ? "ascending" : "descending");
  tabla();
}));

const est = $("#estante");
est.addEventListener("scroll", flechas, { passive: true });
est.addEventListener("pointermove", (e) => {
  const t = e.target.closest(".tile");
  if (!t) return;
  const r = t.getBoundingClientRect();
  t.style.setProperty("--mx", `${e.clientX - r.left}px`);
  t.style.setProperty("--my", `${e.clientY - r.top}px`);
});
$$(".desliza").forEach((b) => b.addEventListener("click", () => est.scrollBy({ left: Number(b.dataset.dir) * est.clientWidth * 0.8, behavior: quieto ? "auto" : "smooth" })));

$("#abrir-cmd").addEventListener("click", abrirCmd);
$("#cmd-q").addEventListener("input", pintarCmd);
$("#cmd-q").addEventListener("keydown", (e) => {
  const n = cmd.vis.length;
  if (!n) return;
  if (e.key === "ArrowDown") { e.preventDefault(); cmd.i = (cmd.i + 1) % n; marcarCmd(); }
  else if (e.key === "ArrowUp") { e.preventDefault(); cmd.i = (cmd.i - 1 + n) % n; marcarCmd(); }
  else if (e.key === "Home") { e.preventDefault(); cmd.i = 0; marcarCmd(); }
  else if (e.key === "End") { e.preventDefault(); cmd.i = n - 1; marcarCmd(); }
  else if (e.key === "Enter") { e.preventDefault(); ejecutarCmd(cmd.i); }
});
$("#cmd-lista").addEventListener("pointermove", (e) => {
  const o = e.target.closest(".cmd-op");
  if (o && Number(o.dataset.i) !== cmd.i) { cmd.i = Number(o.dataset.i); marcarCmd(); }
});
$("#cmd-lista").addEventListener("click", (e) => {
  const o = e.target.closest(".cmd-op");
  if (o) ejecutarCmd(Number(o.dataset.i));
});
$("#cmd").addEventListener("click", (e) => { if (e.target === e.currentTarget) e.currentTarget.close(); });

addEventListener("keydown", (e) => {
  const mod = e.ctrlKey || e.metaKey;
  if (mod && e.key.toLowerCase() === "k") { e.preventDefault(); $("#cmd").open ? $("#cmd").close() : abrirCmd(); }
  else if (mod && e.key === "Enter" && !$("#cmd").open) { e.preventDefault(); buscar(); }
});

const ro = new ResizeObserver(() => { pistas(); flechas(); });
$$(".seg, .nav, .estante").forEach((s) => ro.observe(s));
document.fonts.ready.then(pistas);
inicio().catch(() => aviso("No se pudo cargar el catálogo. Revisa la ruta en CATALOGO.", true));
