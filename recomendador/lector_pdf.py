"""Lectura de fichas técnicas en PDF.

1. Lee las tablas con pdfplumber. Cada columna de valores es un grado del
   producto (NLGI 00, 0, 1, 2…) y da su propio juego de propiedades.
2. Separa las celdas de varias líneas (mínima/máxima, cSt a 40/100 °C).
3. Reconoce la propiedad por la etiqueta, en español o inglés, y convierte
   unidades (N a kgf). Descarta valores fuera de rango.
4. Lo que no esté en tablas lo busca en las líneas del texto.

El usuario siempre revisa los valores antes de buscar.
"""

import math
import re
import unicodedata

import pdfplumber
from motor import NLGI, cat, num

KGF_POR_N = 1 / 9.80665

# Valores fuera de estos rangos no son mediciones de una grasa y se ignoran.
RANGOS = {
    "nlgi": (-2, 6), "pen": (85, 475), "gota": (80, 400), "tmax": (40, 300), "tmin": (-80, 20),
    "v40": (2, 10000), "sold": (50, 1200), "desg": (0.1, 1.5), "timken": (5, 100), "lavado": (0, 100),
}

# Propiedad, etiqueta que debe aparecer y etiqueta que la descarta (texto sin acentos).
ETIQUETAS = [
    ("nlgi", r"nlgi|consistencia", r"designa"),
    ("pen", r"penetra", r"sin trabaj|unworked|reposo|golpes|104|10\.?000|100\.?000"),
    ("gota", r"punto de go(ta|teo)|dropping point", None),
    ("tmin", r"temperatur.*(min|bajo)|temperatur.*\bmin", r"peak|pico|torque|fluidez|pour"),
    ("tmax", r"temperatur.*(max|alto)", r"peak|pico|torque|fluidez|pour"),
    ("rango", r"temperatur.*(operaci|operating|servicio|service|long)", r"peak|pico|short|corto|torque"),
    ("v40", r"(viscosi|kinematic|cinemat).*40|base oil viscosity|viscosidad (del )?aceite base", r"100 ?°?c|sus|saybolt"),
    ("iso", r"iso.*(viscosi|vg)|(viscosi).*iso", None),
    ("sold", r"soldadura|weld", r"indice|index"),
    ("desg", r"desgaste|wear scar|huella|cicatriz", r"indice|index|carga de desgaste"),
    ("timken", r"timken", None),
    ("lavado", r"washout|lavado", r"spray|pulveriz"),
    ("esp", r"thickener|espesante", None),
    ("base", r"base oil|aceite base", r"viscosi"),
    ("color", r"^colou?r|^aspecto|^appearance", None),
]
COMPOSICION = {
    "esp": r"lithium complex|complejo de litio|calcium sulfonate|sulfonato de calcio|polyurea|poliurea"
           r"|alumin(um|io) complex|complejo de aluminio|bentonit\w*|clay|arcilla",
    "base": r"white (mineral )?oil|aceite blanco|\bPAO\b|polyalphaolefin|polialfaolefina|\bester\b|\béster\b"
            r"|aceite mineral|mineral oil|base mineral|alto refino|altamente refinad|base altamente|highly refined",
    "color": r"grasa (verde|roja|azul|ámbar|negra|blanca)|(green|red|blue|amber|black|white) grease",
}
# Rango de servicio escrito en la descripción: "-20 a +180 ºC".
RANGO_TEXTO = re.compile(r"(-\d{1,2})\s*[°º]?\s*C?\s*(?:a|to|hasta|–)\s*\+?(\d{2,3})\s*[°º]\s*C", re.IGNORECASE)
MAX_RENGLON = 80
NORMAS = re.compile(r"\b(?:ASTM|DIN|ISO|IP|EN)(?:\s+(?:ISO|EN))?\s*-?\s*D?\s*-?\s*\d+(?:[.\-–]\d+)*", re.IGNORECASE)
CONDICION = re.compile(r"\b(?:a|at|@|tras)\s*-?\d+\s*[°º]\s*[cf]\b", re.IGNORECASE)


def plano(s):
    """Minúsculas y sin acentos, para comparar etiquetas."""
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", s).strip().lower()


def propiedad(etiqueta):
    e = plano(etiqueta)
    for k, si, no in ETIQUETAS:
        if re.search(si, e) and not (no and re.search(no, e)):
            return k
    return None


def valor(k, texto, etiqueta=""):
    """Interpreta el texto de una celda para la propiedad k; None si no es válido."""
    t = str(texto or "").replace(",", ".").strip()
    if not t or plano(t) in ("n/a", "-", "—", "na"):
        return None
    if k in ("esp", "base", "color"):
        return cat(k, t) if re.search(r"[a-zA-Z]{3}", t) else None
    if k == "nlgi":
        m = re.search(r"(?<![\w.])(000|00|0|[1-6])(?![\w.])", t)
        return float(NLGI.get(m.group(1), m.group(1))) if m else None
    t = NORMAS.sub(" ", t)
    if k not in ("tmin", "tmax", "rango"):
        t = CONDICION.sub(" ", t)
    t = re.sub(r"(-?\d+(?:\.\d+)?)\s+(?:to|a|hasta)\s+\+?(-?\d+(?:\.\d+)?)", r"\1 – \2", t)
    if k == "rango":
        n = re.findall(r"[-+]?\d+(?:\.\d+)?", t)
        return (float(n[0]), float(n[1])) if len(n) >= 2 else None
    v = num(re.sub(r"\(\s*-?\d+\s*\)", " ", t))  # quita los °F entre paréntesis
    if math.isnan(v):
        return None
    if k == "sold" and re.search(r"\d\s*N\b", texto) and not re.search(r"kg", f"{texto} {etiqueta}", re.IGNORECASE):
        v *= KGF_POR_N
    lo, hi = RANGOS.get(k, (-1e9, 1e9))
    return round(v, 2) if lo <= v <= hi else None


def lineas(etiqueta, celdas):
    """Separa una fila con celdas de varias líneas en filas simples (etiqueta, celdas)."""
    partes = str(etiqueta or "").split("\n")
    vals = [str(c or "").split("\n") for c in celdas]
    # Texto sin números partido en renglones ("Complejo / de Litio") es un solo valor.
    if all(not re.search(r"\d", "".join(v)) for v in vals):
        vals = [[" ".join(v)] for v in vals]
    k = max(len(v) for v in vals)
    if k <= 1:
        return [(" ".join(partes), [v[0] for v in vals])]
    # Un subrenglón sin sentido propio ("Tipo", "Mínima") hereda la etiqueta de arriba.
    def con_contexto(cab, p):
        return p if propiedad(p) else f"{cab} {p}"

    if len(partes) == k:
        nombres = [partes[0]] + [con_contexto(partes[0], p) for p in partes[1:]]
    elif len(partes) > k:
        cab = " ".join(partes[: len(partes) - k])
        nombres = [con_contexto(cab, p) for p in partes[-k:]]
    else:
        return [(" ".join(partes), [" ".join(v) for v in vals])]
    return [(nombres[i], [v[i] if i < len(v) else "" for v in vals]) for i in range(k)]


def columnas_valor(tabla):
    """Columnas con valores de grado: ni la etiqueta, ni la norma, ni la unidad."""
    cols = []
    for j in range(1, max(len(r) for r in tabla)):
        celdas = [str(r[j]) for r in tabla if j < len(r) and r[j]]
        if not celdas:
            continue
        cab = plano(" ".join(celdas[:2]))
        normas = sum(bool(re.search(r"astm|din|iso|^ip|k95400", plano(c))) for c in celdas)
        if re.search(r"metodo|norma|test method|unidad|unit", cab) or normas > len(celdas) / 2:
            continue
        cols.append(j)
    return cols


def nombres_grados(tabla, cols):
    """Nombre de cada grado: la primera fila con un valor distinto en cada columna."""
    for r in tabla:
        celdas = [re.sub(r"\s+", " ", str(r[j] or "")).strip() for j in cols]
        if all(celdas) and len(set(celdas)) == len(celdas):
            nlgi = re.search(r"nlgi", plano(r[0])) and all(len(c) <= 3 for c in celdas)
            return [f"NLGI {c}" if nlgi else c for c in celdas]
    return [None] * len(cols)


def asignar(valores, k, v):
    if v is None or k in valores:
        return
    if k == "rango":
        valores.setdefault("tmin", v[0])
        valores.setdefault("tmax", v[1])
    elif k == "iso":
        valores.setdefault("v40", v)
    else:
        valores[k] = v


def grados_de_tabla(tabla, vistas):
    """Grados de una tabla; vistas acumula las propiedades que la tabla trae, aunque sea "n/a"."""
    cols = columnas_valor(tabla)
    if not cols:
        return []
    grados = [{"nombre": n, "valores": {}} for n in nombres_grados(tabla, cols)]
    for r in tabla:
        celdas, ant = [], ""
        for j in cols:  # celdas combinadas: pdfplumber deja None a la derecha
            c = r[j] if j < len(r) else None
            ant = ant if c is None else c
            celdas.append(ant)
        for etiqueta, vals in lineas(r[0], celdas):
            k = propiedad(etiqueta)
            if k:
                vistas.update({"tmin", "tmax"} if k == "rango" else {"v40" if k == "iso" else k})
                for g, texto in zip(grados, vals):
                    asignar(g["valores"], k, valor(k, texto, etiqueta))
    return [g for g in grados if g["valores"]]


def desde_texto(txt):
    """Propiedades en líneas "Etiqueta: valor" o renglones cortos de tabla, para lo que no vino en tablas."""
    out = {}
    for ln in txt.splitlines():
        if ":" in ln:
            etiqueta, resto = ln.split(":", 1)
            k = propiedad(etiqueta)
        elif len(ln) <= MAX_RENGLON:  # los párrafos largos son prosa, no datos
            etiqueta, resto = ln, ln
            k = propiedad(ln)
            k = None if k in ("esp", "base", "color") else k
        else:
            continue
        if k:
            asignar(out, k, valor(k, resto, etiqueta))
    # Composición mencionada en la descripción, si no hay renglón propio.
    for k, patron in COMPOSICION.items():
        m = re.search(patron, txt, re.IGNORECASE)
        if m and k not in out:
            out[k] = cat(k, m.group(0))
    m = RANGO_TEXTO.search(txt)
    if m:
        asignar(out, "rango", (float(m.group(1)), float(m.group(2))))
    return out


def leer_pdf(arch):
    """Grados encontrados en la ficha, cada uno con sus propiedades, y el texto completo."""
    with pdfplumber.open(arch) as doc:
        txt = "\n".join((pg.extract_text() or "") for pg in doc.pages)
        tablas = [t for pg in doc.pages for t in pg.extract_tables() if t and len(t) > 1]
    vistas = set()
    grados = [g for t in tablas for g in grados_de_tabla(t, vistas)] or [{"nombre": None, "valores": {}}]
    comunes = {k: v for k, v in desde_texto(txt).items() if k not in vistas}
    comunes["nsf"] = "H1" if re.search(r"\bH1\b", txt) else "No"
    for g in grados:
        for k, v in comunes.items():
            g["valores"].setdefault(k, v)
    return {"grados": grados, "texto": txt}
