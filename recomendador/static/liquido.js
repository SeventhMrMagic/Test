"use strict";

/* Grasa líquida en tiempo real: campo implícito (metaballs) con sombreado brillante.
   Escena en unidades de 320 × 320; el lienzo se escala a la resolución del dispositivo. */
window.Liquido = (() => {
  const VS = "attribute vec2 a;void main(){gl_Position=vec4(a,0.,1.);}";
  const FS = `precision highp float;
uniform vec2 u_res;
uniform vec3 u_b[16];
uniform int u_n;
uniform vec4 u_c[6];
uniform vec2 u_cr[6];
uniform int u_nc;
uniform vec4 u_pool;
uniform float u_piso;
uniform vec2 u_luz;
uniform float u_k;
uniform float u_gris;
const float T = 0.3;

float campo(vec2 p, out vec2 g) {
  float f = 0.0;
  g = vec2(0.0);
  for (int i = 0; i < 16; i++) {
    if (i >= u_n) break;
    vec2 d = p - u_b[i].xy;
    float R2 = u_b[i].z * u_b[i].z;
    float q = dot(d, d) / R2;
    if (q < 1.0) { float w = 1.0 - q; f += w * w; g -= 4.0 * w * d / R2; }
  }
  for (int i = 0; i < 6; i++) {
    if (i >= u_nc) break;
    vec2 a = u_c[i].xy;
    vec2 ab = u_c[i].zw - a;
    float t = clamp(dot(p - a, ab) / max(dot(ab, ab), 1e-4), 0.0, 1.0);
    vec2 d = p - (a + ab * t);
    float R = mix(u_cr[i].x, u_cr[i].y, t);
    float R2 = R * R;
    float q = dot(d, d) / R2;
    if (q < 1.0) { float w = 1.0 - q; f += w * w; g -= 4.0 * w * d / R2; }
  }
  vec2 e = (p - u_pool.xy) / u_pool.zw;
  float q = dot(e, e);
  if (q < 1.0) { float w = 1.0 - q; f += w * w; g -= 4.0 * w * e / u_pool.zw; }
  return f;
}

vec4 sombrear(vec2 p) {
  vec2 g;
  float f = campo(p, g);
  float gl = max(length(g), 1e-4);
  float a = clamp(0.5 + (f - T) / gl, 0.0, 1.0);
  if (a <= 0.0) return vec4(0.0);
  vec2 gh = g / (2.0 * sqrt(max(f - T, 0.004)));
  vec3 n = normalize(vec3(-gh * u_k, 1.0));
  vec3 V = vec3(0.0, 0.0, 1.0);
  vec3 L = normalize(vec3(u_luz, 0.8));
  vec3 H = normalize(L + V);
  float dif = max(dot(n, L), 0.0);
  float nh = max(dot(n, H), 0.0);
  float esp = smoothstep(0.962, 0.988, nh);
  float halo = pow(nh, 30.0) * 0.28;
  vec3 L2 = normalize(vec3(0.86, 0.12, 0.48));
  float esp2 = smoothstep(0.91, 0.975, max(dot(n, normalize(L2 + V)), 0.0));
  float fr = pow(1.0 - n.z, 3.0);
  float grosor = smoothstep(T, 1.05, f);
  vec3 hondo = mix(vec3(0.15, 0.004, 0.017), vec3(0.06, 0.06, 0.07), u_gris);
  vec3 vivo = mix(vec3(0.93, 0.07, 0.17), vec3(0.46, 0.46, 0.52), u_gris);
  vec3 c = mix(hondo, vivo, dif * 0.82 + 0.04);
  c += vivo * pow(max(dot(n, -L), 0.0), 1.4) * grosor * 0.6;
  c += vivo * 0.22 * max(n.y, 0.0);
  c *= 1.0 - fr * 0.3;
  c += vec3(0.30, 0.52, 1.0) * fr * smoothstep(0.0, 0.8, n.x) * 0.45;
  c += vec3(0.56, 0.74, 1.0) * esp2 * 0.6;
  c += vec3(1.0, 0.96, 0.97) * (esp * 0.95 + halo);
  return vec4(c * a, a);
}

void main() {
  vec2 p = vec2(gl_FragCoord.x, u_res.y - gl_FragCoord.y);
  if (p.y <= u_piso) { gl_FragColor = sombrear(p); return; }
  float k = (p.y - u_piso) / (u_res.y * 0.17);
  if (k >= 1.0) { gl_FragColor = vec4(0.0); return; }
  vec4 r = sombrear(vec2(p.x, 2.0 * u_piso - p.y));
  gl_FragColor = r * 0.3 * (1.0 - k) * (1.0 - k);
}`;

  const KER = 1 / 0.672;
  const PISO = 252;
  const BOQ = { x: 160, y: 63 };
  const RMAX = 27;

  function compilar(gl, tipo, src) {
    const s = gl.createShader(tipo);
    gl.shaderSource(s, src);
    gl.compileShader(s);
    return gl.getShaderParameter(s, gl.COMPILE_STATUS) ? s : null;
  }

  function crear(canvas, { alImpacto } = {}) {
    let gl = null;
    try {
      gl = canvas.getContext("webgl", { alpha: true, premultipliedAlpha: true, antialias: false, depth: false, stencil: false, powerPreference: "low-power" });
    } catch { gl = null; }
    if (!gl) return null;
    const vs = compilar(gl, gl.VERTEX_SHADER, VS);
    const fs = compilar(gl, gl.FRAGMENT_SHADER, FS);
    if (!vs || !fs) return null;
    const pr = gl.createProgram();
    gl.attachShader(pr, vs);
    gl.attachShader(pr, fs);
    gl.linkProgram(pr);
    if (!gl.getProgramParameter(pr, gl.LINK_STATUS)) return null;
    gl.useProgram(pr);
    gl.bindBuffer(gl.ARRAY_BUFFER, gl.createBuffer());
    gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
    const la = gl.getAttribLocation(pr, "a");
    gl.enableVertexAttribArray(la);
    gl.vertexAttribPointer(la, 2, gl.FLOAT, false, 0, 0);
    const U = {};
    ["u_res", "u_b", "u_n", "u_c", "u_cr", "u_nc", "u_pool", "u_piso", "u_luz", "u_k", "u_gris"].forEach((n) => { U[n] = gl.getUniformLocation(pr, n); });
    const B = new Float32Array(16 * 3);
    const C = new Float32Array(6 * 4);
    const CR = new Float32Array(6 * 2);

    const sim = {
      fase: "espera", t: 0, espera: 0.5, reloj: 0,
      D: { x: BOQ.x, y: BOQ.y, r: 0, vy: 0 },
      resto: null, caen: [], gotas: [], fus: [],
      P: { a: 0, va: 0, vol: 0 },
      vel: 1, gris: 0, gObj: 0,
      luz: { x: -0.45, y: -0.62 }, luzObj: { x: -0.45, y: -0.62 },
    };

    const montura = () => {
      const sx = 62 * (1 + sim.P.vol) * (1 - 0.2 * sim.P.a);
      const sy = 19 * (1 + sim.P.vol * 0.55) * (1 + sim.P.a);
      return { sx, sy };
    };
    const superficie = (x) => {
      const { sx, sy } = montura();
      const u = (x - BOQ.x) / sx;
      return u * u >= 1 ? PISO : PISO - sy * Math.sqrt(1 - u * u);
    };
    const nodo = () => ({ x: BOQ.x + Math.sin(sim.reloj * 0.9) * 0.35, y: BOQ.y, r: 7.6 + Math.sin(sim.reloj * 2.2) * 0.25 });

    function hilo(N, D) {
      const y0 = N.y + N.r * 0.35;
      const y1 = D.y - D.r * 0.5;
      const L = y1 - y0;
      const fino = Math.pow(Math.min(Math.max(1 - (L - 12) / 74, 0.2), 1), 1.15);
      return { y0, y1, L, r0: Math.max(N.r * 0.62 * fino, 1.5), r1: Math.max(D.r * 0.5 * fino, 2.4) };
    }

    function cortar(N) {
      const D = sim.D;
      const h = hilo(N, D);
      const ym = h.y0 + h.L * 0.38;
      sim.resto = { x: N.x, y: h.y0, l: ym - h.y0, r0: h.r0, r1: Math.max(h.r0 * 0.7, 1.3), vida: 1 };
      sim.caen.push({ x: D.x, y: D.y, r: D.r, vy: D.vy, cola: h.y1 - ym, rc: h.r1 });
      sim.fase = "espera";
      sim.t = 0;
      sim.espera = 0.9 + Math.random() * 0.5;
    }

    function impacto(F) {
      const top = superficie(F.x);
      sim.fus.push({ x: F.x, y: Math.min(F.y, top + 2), r: F.r, x1: BOQ.x + (F.x - BOQ.x) * 0.5, y1: PISO - 6, t: 0 });
      sim.P.va -= 2.7 + F.r * 0.04;
      sim.P.vol = Math.min(sim.P.vol + 0.045, 0.32);
      const n = 2 + (Math.random() < 0.6 ? 1 : 0);
      for (let i = 0; i < n; i++) {
        const lado = i % 2 ? 1 : -1;
        sim.gotas.push({ x: F.x + lado * (5 + Math.random() * 6), y: top - 2, r: 2.2 + Math.random() * 1.8, vx: lado * (38 + Math.random() * 60), vy: -(150 + Math.random() * 110), vida: 0 });
      }
      if (alImpacto) alImpacto();
    }

    function paso(dt) {
      const dv = dt * sim.vel;
      sim.reloj += dt;
      const N = nodo();
      const D = sim.D;
      if (sim.fase === "espera") {
        sim.t += dv;
        if (sim.t >= sim.espera) { sim.fase = "crece"; sim.t = 0; D.vy = 0; }
      } else if (sim.fase === "crece") {
        sim.t += dv;
        const u = Math.min(sim.t / 2.1, 1);
        const e = 1 - Math.pow(1 - u, 2.4);
        D.r = 7 + (RMAX - 7) * e;
        D.y = N.y + 1.5 + D.r * 0.92 + e * 5;
        D.x = BOQ.x + Math.sin(sim.reloj * 1.3) * 0.7 * e;
        if (u >= 1) { sim.fase = "estira"; D.vy = 5; }
      } else if (sim.fase === "estira") {
        D.vy += (88 - 2.3 * D.vy) * dv;
        D.y += D.vy * dv;
        D.x = BOQ.x + Math.sin(sim.reloj * 1.3) * 0.7;
        if (hilo(N, D).L > 72) cortar(N);
      }
      if (sim.resto) {
        const R = sim.resto;
        R.vida -= dt * 2.6;
        R.l *= Math.exp(-dt * 7.5);
        R.r0 *= Math.exp(-dt * 1.2);
        R.r1 *= Math.exp(-dt * 3);
        if (R.vida <= 0 || R.l < 0.6) sim.resto = null;
      }
      sim.caen = sim.caen.filter((F) => {
        F.vy += 640 * dt;
        F.y += F.vy * dt;
        F.cola = F.cola * Math.exp(-dt * 6.5) + F.vy * 0.0016;
        F.rc *= Math.exp(-dt * 3.5);
        if (F.y + F.r * 0.55 >= superficie(F.x)) { impacto(F); return false; }
        return true;
      });
      sim.gotas = sim.gotas.filter((g) => {
        g.vida += dt;
        g.vy += 640 * dt;
        g.x += g.vx * dt;
        g.y += g.vy * dt;
        if (g.vy > 0 && g.y >= superficie(g.x) - g.r * 0.3) {
          sim.fus.push({ x: g.x, y: g.y, r: g.r, x1: g.x, y1: Math.min(g.y + 3, PISO - 1), t: 0 });
          return false;
        }
        return g.vida < 2;
      });
      sim.fus = sim.fus.filter((z) => { z.t += dt / 0.32; return z.t < 1; });
      const P = sim.P;
      P.va += (-170 * P.a - 6.5 * P.va) * dt;
      P.a += P.va * dt;
      P.vol -= P.vol * 0.07 * dt;
      sim.gris += (sim.gObj - sim.gris) * Math.min(1, dt * 4);
      sim.luz.x += (sim.luzObj.x - sim.luz.x) * Math.min(1, dt * 5);
      sim.luz.y += (sim.luzObj.y - sim.luz.y) * Math.min(1, dt * 5);
    }

    function pintar() {
      const s = canvas.width / 320;
      let nb = 0;
      let nc = 0;
      const bola = (x, y, r) => {
        if (nb >= 16 || r <= 0.35) return;
        B[nb * 3] = x * s; B[nb * 3 + 1] = y * s; B[nb * 3 + 2] = r * KER * s;
        nb++;
      };
      const capsula = (ax, ay, bx, by, r0, r1) => {
        if (nc >= 6) return;
        C[nc * 4] = ax * s; C[nc * 4 + 1] = ay * s; C[nc * 4 + 2] = bx * s; C[nc * 4 + 3] = by * s;
        CR[nc * 2] = Math.max(r0, 0.4) * KER * s; CR[nc * 2 + 1] = Math.max(r1, 0.4) * KER * s;
        nc++;
      };
      const N = nodo();
      const D = sim.D;
      bola(N.x, N.y, N.r);
      if (sim.fase === "crece" || sim.fase === "estira") {
        bola(D.x, D.y, D.r);
        const h = hilo(N, D);
        if (h.L > 1) capsula(N.x, h.y0, D.x, h.y1, h.r0, h.r1);
      }
      if (sim.resto) { const R = sim.resto; capsula(R.x, R.y, R.x, R.y + R.l, R.r0, R.r1); }
      sim.caen.forEach((F) => {
        bola(F.x, F.y, F.r);
        const ya = F.y - F.r * 0.55;
        capsula(F.x, ya, F.x, ya - F.cola, Math.max(F.r * 0.46, F.rc), Math.max(F.rc * 0.5, 1.2));
      });
      sim.gotas.forEach((g) => bola(g.x, g.y, g.r));
      sim.fus.forEach((z) => {
        const e = 1 - Math.pow(1 - z.t, 2);
        bola(z.x + (z.x1 - z.x) * e, z.y + (z.y1 - z.y) * e, z.r * (1 - e * 0.95));
      });
      const { sx, sy } = montura();
      gl.viewport(0, 0, canvas.width, canvas.height);
      gl.uniform2f(U.u_res, canvas.width, canvas.height);
      gl.uniform3fv(U.u_b, B);
      gl.uniform1i(U.u_n, nb);
      gl.uniform4fv(U.u_c, C);
      gl.uniform2fv(U.u_cr, CR);
      gl.uniform1i(U.u_nc, nc);
      gl.uniform4f(U.u_pool, BOQ.x * s, PISO * s, sx * KER * s, sy * KER * s);
      gl.uniform1f(U.u_piso, PISO * s);
      gl.uniform2f(U.u_luz, sim.luz.x, sim.luz.y);
      gl.uniform1f(U.u_k, 27 * s);
      gl.uniform1f(U.u_gris, sim.gris);
      gl.clearColor(0, 0, 0, 0);
      gl.clear(gl.COLOR_BUFFER_BIT);
      gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
    }

    function medir() {
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      const w = Math.round(canvas.clientWidth * dpr);
      const h = Math.round(canvas.clientHeight * dpr);
      if (w && h && (canvas.width !== w || canvas.height !== h)) { canvas.width = w; canvas.height = h; }
    }
    new ResizeObserver(() => { medir(); if (!corre) pintar(); }).observe(canvas);
    medir();

    let corre = false;
    let t0 = 0;
    function cuadro(t) {
      if (!corre) return;
      const dt = Math.min((t - t0) / 1000, 1 / 30);
      t0 = t;
      paso(dt);
      pintar();
      requestAnimationFrame(cuadro);
    }

    return {
      iniciar() {
        if (corre) return;
        corre = true;
        t0 = performance.now();
        requestAnimationFrame(cuadro);
      },
      detener() { corre = false; },
      velocidad(v) { sim.vel = v; if (v > 1 && sim.fase === "espera") sim.espera = Math.min(sim.espera, 0.15); },
      gris(v) { sim.gObj = v; },
      luz(dx, dy) { sim.luzObj = { x: -0.45 + dx * 0.75, y: -0.62 + dy * 0.6 }; },
      estatico() {
        sim.fase = "estira";
        const N = nodo();
        sim.D = { x: BOQ.x, y: N.y + 1.5 + RMAX * 0.92 + 30, r: RMAX, vy: 0 };
        sim.P.vol = 0.12;
        pintar();
      },
    };
  }

  return { crear };
})();
