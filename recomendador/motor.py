import os
import re
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.impute import SimpleImputer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

RAIZ = Path(__file__).parent
DEMO = RAIZ / "data" / "catalogo_demo.csv"
UNIFICADO = RAIZ.parent / "data" / "processed" / "productos_unificados.csv"
CONSULTAS = RAIZ / "Tabla_Grasas.xlsx"

# k, etiqueta, columnas (en orden de preferencia), unidad, tipo, dirección, grupo.
# Primero va el nombre de la base limpia y después el de DATOS_TEC, que usa el demo.
# No se usan columnas del plan de calidad: son límites de control, no valores de ficha.
PROPS = [
    ("nlgi", "Grado NLGI", ["grado_nlgi", "Grado_NLGI_Consistencia"], "00 = -1 · 000 = -2", "nlgi", None, "Consistencia"),
    ("pen", "Penetración trabajada", ["penetracion_cono_25c_dmm", "Penetración_de_Cono_a_25°C_0.1mm"], "0.1 mm", "num", None, "Consistencia"),
    ("gota", "Punto de gota", ["punto_gota_c", "Punto_de_Gota_°C"], "°C", "num", 1, "Temperatura"),
    ("tmax", "Temp. servicio máx.", ["temp_servicio_max_c", "Temperatura_de_Servicio_°C_max"], "°C", "num", 1, "Temperatura"),
    ("tmin", "Temp. servicio mín.", ["temp_servicio_min_c", "Temperatura_de_Servicio_°C_min"], "°C", "num", -1, "Temperatura"),
    ("v40", "Viscosidad aceite base 40 °C", ["viscosidad_aceite_base_40c_cst", "Viscosidad_del_Aceite_Base_a_40°C._cSt"], "cSt", "num", None, "Aceite base"),
    ("sold", "Soldadura 4 bolas", ["soldadura_4bolas_kgf", "Punto_de_Soldadura_Cuatro_Bolas_kgf"], "kgf", "num", 1, "Extrema presión"),
    ("desg", "Desgaste 4 bolas", ["desgaste_4bolas_mm", "Desgaste_Cuatro_Bolas_mm"], "mm", "num", -1, "Extrema presión"),
    ("timken", "Carga Timken OK", ["carga_timken_lb", "Carga_Timken_Ok_lb"], "lb", "num", 1, "Extrema presión"),
    ("lavado", "Lavado por agua 80 °C", ["lavado_agua_80c_pct", "Resistencia_al_Lavado_por_Agua_a_80°C_%"], "%", "num", -1, "Extrema presión"),
    ("esp", "Espesante", ["espesante_detalle", "espesante", "Espesante"], "", "cat", None, "Composición"),
    ("base", "Aceite base", ["aceite_base", "Aceite_Base"], "", "cat", None, "Composición"),
    ("nsf", "Grado alimenticio (NSF H1)", ["grado_alimenticio", "Registro_NSF"], "", "cat", None, "Composición"),
    ("color", "Color", ["color", "Color"], "", "cat", None, "Composición"),
]
P = {p[0]: p for p in PROPS}
NUM = [p[0] for p in PROPS if p[4] != "cat"]
TOL = 0.10
NLGI = {"000": -2, "00": -1}
# Valores fuera de estos rangos no son mediciones de una grasa: en el catálogo se
# tratan como faltantes y en una consulta se rechazan.
RANGOS = {
    "nlgi": (-2, 6), "pen": (85, 475), "gota": (80, 400), "tmax": (40, 300), "tmin": (-80, 20),
    "v40": (2, 10000), "sold": (50, 1200), "desg": (0.1, 1.5), "timken": (5, 100), "lavado": (0, 100),
}

# Peso base de cada propiedad; el peso que elige el usuario lo multiplica.
# La viscosidad es la propiedad más importante al elegir una grasa (con ×2 las
# propiedades de desempeño aún la superaban), y NLGI y penetración miden lo mismo
# (r = -0.98), así que cada una cuenta la mitad. Ver docs/decisiones_recomendador.md.
PESOS_BASE = {"v40": 4.0, "nlgi": 0.5, "pen": 0.5}
# Cada grado ISO VG es ~1.5 veces el anterior (22, 32, 46, 68…): la viscosidad se
# compara en escala logarítmica, o 220 y 400 cSt casi no se distinguirían.
LOGARITMICAS = ("v40",)
# Diferencia al cuadrado que se asigna en la distancia a una propiedad sin dato.
FALTANTE = 1.0
# El reto pide al menos 5 recomendaciones por ficha.
MINIMO = 5

# Similitud de texto (opcional): se suma al puntaje con este peso.
COLUMNAS_TEXTO = ["subtitulo", "descripcion", "beneficios", "aplicaciones"]
PESO_TEXTO = 0.15

# Mismo vocabulario que scripts/esquema.py, para que PDF, demo y base limpia coincidan.
ESPESANTES = [
    ("sulfonat", "complejo sulfonato de calcio"), ("alumin", "complejo de aluminio"), ("poliure", "poliurea"),
    ("polyure", "poliurea"), ("bentonit", "bentonita"), ("arcilla", "bentonita"), ("clay", "bentonita"),
    ("litio", "complejo de litio"), ("lithium", "complejo de litio"),
    ("sílica", "sílica"), ("silica", "sílica"),
]
ACEITES = [
    ("usp", "mineral usp"), ("blanc", "mineral usp"), ("white", "mineral usp"), ("semi", "semisintético"),
    ("pao", "pao"), ("pag", "pag"), ("éster", "éster"), ("ester", "éster"),
]
# Los colores se agrupan en la paleta que dibuja la interfaz.
COLORES = [
    ("canela", "Canela"), ("tan", "Canela"), ("beige", "Canela"), ("crema", "Canela"),
    ("ámbar", "Ámbar"), ("ambar", "Ámbar"), ("gris", "Gris/negro"), ("negr", "Gris/negro"),
    ("azul", "Azul"), ("roj", "Rojo"), ("verde", "Verde"), ("café", "Café"), ("cobre", "Café"),
    ("blanc", "Blanco"), ("incoloro", "Natural"), ("cristalino", "Natural"), ("amarillo", "Natural"),
    ("natural", "Natural"),
    # Fichas en inglés.
    ("amber", "Ámbar"), ("grey", "Gris/negro"), ("gray", "Gris/negro"), ("black", "Gris/negro"),
    ("blue", "Azul"), ("red", "Rojo"), ("green", "Verde"), ("brown", "Café"), ("white", "Blanco"),
]


def num(v):
    """Convierte un valor de ficha a número: rangos al punto medio, '290 ± 15' a 290, NLGI 00/000 a -1/-2."""
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return np.nan
    if isinstance(v, (int, float, np.number)):
        return float(v)
    s = str(v).replace(",", ".").strip()
    if s in NLGI:
        return float(NLGI[s])
    n = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", s)]
    if not n:
        return np.nan
    if "±" in s:
        return n[0]
    if re.search(r"\d\s*[–—-]\s*\d", s) and len(n) >= 2:
        return (n[0] + abs(n[1])) / 2
    return n[0]


def cat(k, v):
    """Lleva una categoría al vocabulario común de la propiedad k."""
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return None
    s = str(v).lower().strip()
    if k == "esp":
        return next((b for a, b in ESPESANTES if a in s), s)
    if k == "base":
        return next((b for a, b in ACEITES if a in s), "mineral")
    if k == "nsf":
        # Base limpia: True/False. DATOS_TEC: número de registro. Fichas: "Sí – H1".
        if s == "true" or "h1" in s or s.removesuffix(".0").isdigit():
            return "H1"
        return None if "indicado" in s else "No"
    if k == "color":
        return next((b for a, b in COLORES if a in s), "Otro")
    return str(v)


def ruta():
    """Catálogo a usar: variable CATALOGO, config.local, base unificada o demo, en ese orden."""
    r = os.environ.get("CATALOGO")
    cfg = RAIZ / "config.local"
    if not r and cfg.exists():
        for ln in cfg.read_text(encoding="utf-8").splitlines():
            if ln.startswith("CATALOGO="):
                r = ln.split("=", 1)[1].strip()
    if r:
        return Path(r)
    return UNIFICADO if UNIFICADO.exists() else DEMO


def leer(p):
    """Lee el catálogo conservando los códigos como texto."""
    if p.suffix in (".xlsx", ".xls"):
        return pd.read_excel(p)
    return pd.read_csv(p, dtype={"codigo_producto": str, "registro_nsf": str})


def candidatos(d):
    """En la base unificada solo se recomiendan grasas de Interlub."""
    if "es_interlub" not in d:
        return d
    return d[d["es_interlub"] & (d["familia"] == "grasa")].reset_index(drop=True)


def descripcion(d):
    if "subtitulo" not in d:
        return d["Familia"].fillna("")
    sin_subtitulo = "Grasa de " + d["espesante"].fillna("espesante sin dato")
    return d["subtitulo"].str.capitalize().fillna(sin_subtitulo)


def valor(fila, k):
    """Primer valor no vacío de la propiedad k entre sus columnas posibles."""
    for c in P[k][2]:
        if c in fila and not pd.isna(fila[c]):
            return fila[c]
    return None


def rasgos(d):
    """Tabla con una columna por propiedad: numéricas como float y categóricas homologadas."""
    f = pd.DataFrame(index=d.index)
    for k in P:
        v = [valor(r, k) for _, r in d.iterrows()]
        f[k] = [num(x) for x in v] if k in NUM else [cat(k, x) for x in v]
    return f


@lru_cache(maxsize=1)
def catalogo():
    """Rasgos de las grasas candidatas con código y descripción; se calcula una vez."""
    p = ruta()
    d = candidatos(leer(p))
    f = rasgos(d)
    for k, (lo, hi) in RANGOS.items():
        f[k] = f[k].where(f[k].between(lo, hi))
    codigo = d["codigo_producto"] if "codigo_producto" in d else d["CodigoProducto"]
    f["codigo"] = codigo.astype("string").str.replace(r"\.0$", "", regex=True).fillna("s/c")
    f["familia"] = descripcion(d)
    return f, p == DEMO


def resumen():
    """Tamaño, tipos y porcentaje de faltantes del catálogo para la vista Catálogo."""
    p = ruta()
    d = candidatos(leer(p))
    falt = (d.isna().mean() * 100).round(1)
    return {
        "demo": p == DEMO,
        "filas": int(d.shape[0]),
        "columnas": int(d.shape[1]),
        "tipos": {str(k): int(v) for k, v in d.dtypes.astype(str).value_counts().items()},
        "faltantes": [{"col": c, "pct": float(falt[c]), "n": int(d[c].notna().sum())} for c in d.columns],
    }


def consultas():
    """Fichas de la competencia: las ya limpias de la base unificada o, si no existe, Tabla_Grasas.xlsx."""
    if UNIFICADO.exists():
        d = leer(UNIFICADO)
        d = d[~d["es_interlub"]].reset_index(drop=True)
        nombres, fuentes = d["nombre_producto"], d["fuente_pdf"]
    else:
        d = pd.read_excel(CONSULTAS, sheet_name=0)
        nombres, fuentes = d["Producto"], d["Fuente_PDF"]
    f = rasgos(d)
    out = []
    for i in d.index:
        q = {k: (None if pd.isna(f.at[i, k]) else (float(f.at[i, k]) if k in NUM else str(f.at[i, k]))) for k in P}
        texto = d.at[i, "subtitulo"] if "subtitulo" in d and not pd.isna(d.at[i, "subtitulo"]) else ""
        out.append({"id": int(i), "nombre": str(nombres[i]), "fuente": str(fuentes[i]), "valores": q, "texto": texto})
    return out


def dentro(k, a, q):
    """True si el valor a cumple lo pedido q (exacto en categorías, ±10 % o mejor en numéricas); None sin dato."""
    if a is None or pd.isna(a):
        return None
    t = P[k][4]
    if t == "cat" or t == "nlgi":
        return bool(a == q)
    s = P[k][5]
    if (s == 1 and a >= q) or (s == -1 and a <= q):
        return True
    return bool(abs(a - q) <= TOL * max(abs(q), 1e-9))


def ajustes(fila, q):
    """Propiedades de la grasa que no cumplen lo pedido o no tienen dato."""
    out = []
    for k, v in q.items():
        ok = dentro(k, fila[k], v)
        if ok is True:
            continue
        out.append({"k": k, "etiqueta": P[k][1], "unidad": P[k][3],
                    "actual": None if ok is None else (float(fila[k]) if k in NUM else str(fila[k])), "pedido": v,
                    "estado": "sin dato" if ok is None else "ajuste"})
    return out


def limpio(q):
    """Consulta sin valores vacíos, con numéricas y categorías ya convertidas."""
    out = {}
    for k, v in q.items():
        if k not in P or v is None or v == "" or (not isinstance(v, str) and pd.isna(v)):
            continue
        out[k] = num(v) if k in NUM else str(v)
        if k in NUM and np.isnan(out[k]):
            del out[k]
        elif k in RANGOS and not RANGOS[k][0] <= out[k] <= RANGOS[k][1]:
            lo, hi = RANGOS[k]
            unidad = "" if k == "nlgi" else f" {P[k][3]}"
            raise ValueError(f"{P[k][1]} debe estar entre {lo:g} y {hi:g}{unidad}.")
    return out


def escala(x):
    """Numéricas como float, con la viscosidad en log10 (ISO VG es una serie geométrica)."""
    x = x.astype(float)
    for k in LOGARITMICAS:
        if k in x:
            x[k] = np.log10(x[k].where(x[k] > 0))
    return x


def tabla_sklearn(x, nk, ck):
    """Numéricas como float y categóricas como object con NaN, como espera SimpleImputer."""
    x = x[nk + ck].copy()
    x[nk] = escala(x[nk])
    for k in ck:
        x[k] = x[k].astype(object).where(x[k].notna(), np.nan)
    return x


@lru_cache(maxsize=1)
def matriz():
    """Matriz de características del catálogo, con la estructura del cuaderno del equipo.

    Numéricas: puntaje z y faltantes en 0 (la media). Categóricas: one-hot, sin
    columna de faltantes. A diferencia del cuaderno se usa StandardScaler en vez
    de MinMaxScaler: centrar en la media hace que el coseno compare desviaciones
    y no premie valores grandes (ver evaluacion.py).
    """
    f, _ = catalogo()
    ks = [k for k in P if f[k].notna().any()]
    nk = [k for k in ks if k in NUM]
    ck = [k for k in ks if k not in NUM]
    numericas = Pipeline([
        ("scaler", StandardScaler()),
        ("imputer", SimpleImputer(strategy="constant", fill_value=0.0)),
    ])
    categoricas = Pipeline([
        ("imputer", SimpleImputer(strategy="constant", fill_value="MISSING")),
        ("encoder", OneHotEncoder(sparse_output=False, handle_unknown="ignore")),
    ])
    pre = ColumnTransformer([("num", numericas, nk), ("cat", categoricas, ck)])
    X = pre.fit_transform(tabla_sklearn(f, nk, ck))
    nombres = pre.get_feature_names_out()
    validas = [i for i, nom in enumerate(nombres) if not nom.endswith("_MISSING")]
    return pre, validas, [nombres[i] for i in validas], X[:, validas], nk, ck


def coseno(q, pos, w):
    """Similitud coseno entre la consulta y las candidatas en las filas pos de la matriz."""
    pre, validas, nombres, X, nk, ck = matriz()
    activas = [k for k in q if k in nk or k in ck]
    cols, llaves = [], []
    for j, nom in enumerate(nombres):
        tipo, col = nom.split("__", 1)
        k = next((k for k in activas if (tipo == "num" and col == k) or (tipo == "cat" and col.startswith(f"{k}_"))), None)
        if k:
            cols.append(j)
            llaves.append(k)
    if not cols:
        return np.zeros(len(pos))
    consulta = tabla_sklearn(pd.DataFrame([{k: q.get(k, np.nan) for k in nk + ck}]), nk, ck)
    peso = np.sqrt([w.get(k, 1.0) for k in llaves])
    xq = pre.transform(consulta)[:, validas][:, cols] * peso
    xc = X[pos][:, cols] * peso
    return cosine_similarity(xq, xc)[0]


def distancia(f, g, q, w):
    """Distancia euclidiana ponderada sobre puntajes z; las categorías suman 1 si no coinciden."""
    kn = [k for k in q if k in NUM]
    kc = [k for k in q if k not in NUM]
    sq = np.zeros(len(g))
    wt = sum(w.get(k, 1.0) for k in q) or 1.0
    if kn:
        todo = escala(f[kn]).to_numpy()
        mu = np.nanmean(todo, axis=0)
        sd = np.nanstd(todo, axis=0)
        sd[~(sd > 0)] = 1.0
        z = (escala(g[kn]).to_numpy() - mu) / sd
        zq = (escala(pd.DataFrame([{k: q[k] for k in kn}])).to_numpy()[0] - mu) / sd
        # Sin dato cuenta como una desviación estándar de diferencia, igual que una
        # categoría distinta cuenta 1. Tratarlo como la media castigaba a las grasas
        # sin dato cuando la ficha pedía un valor alejado del promedio.
        dif = np.where(np.isnan(z), FALTANTE, (z - zq) ** 2)
        sq += (dif * np.array([w.get(k, 1.0) for k in kn])).sum(axis=1)
    for k in kc:
        sq += w.get(k, 1.0) * (g[k].to_numpy() != q[k]).astype(float)
    return np.sqrt(sq / wt)


def obligatorias(q):
    """Filtros por defecto, los mismos que fija la interfaz: espesante si el catálogo lo tiene, y H1."""
    f, _ = catalogo()
    q = limpio(q)
    out = ["esp"] if q.get("esp") in set(f["esp"].dropna()) else []
    return out + (["nsf"] if q.get("nsf") == "H1" else [])


@lru_cache(maxsize=1)
def textos():
    """TF-IDF del subtítulo, descripción, beneficios y aplicaciones de cada candidata.

    Usa n-gramas de 4 y 5 caracteres para que "alimenticio" y "alimenticia"
    coincidan. Solo las grasas de datos_grasas_Tec tienen descripción.
    """
    d = candidatos(leer(ruta()))
    if not set(COLUMNAS_TEXTO) <= set(d):
        return None
    texto = d[COLUMNAS_TEXTO].fillna("").agg(" ".join, axis=1)
    vec = TfidfVectorizer(strip_accents="unicode", analyzer="char_wb", ngram_range=(4, 5))
    return vec, vec.fit_transform(texto), texto.str.strip().ne("").to_numpy()


def similitud_texto(texto, pos):
    """Coseno TF-IDF entre el texto de la consulta y las candidatas; None si la grasa no tiene descripción."""
    t = textos()
    if t is None or not texto.strip():
        return [None] * len(pos)
    vec, X, tiene = t
    s = cosine_similarity(vec.transform([texto]), X[pos])[0]
    return [float(v) if tiene[p] else None for v, p in zip(s, pos)]


def recomendar(q, oblig=(), pesos=None, metodo="distancia", orden="similitud", n=10, texto=""):
    """Ordena las grasas del catálogo por parecido con la consulta q.

    oblig: propiedades que funcionan como filtro; si dejan menos de MINIMO grasas,
    se completa con las más cercanas que no cumplen, marcadas en "incumple".
    pesos: multiplicador que elige
    el usuario sobre PESOS_BASE (1 por defecto). metodo: "coseno" o "distancia".
    texto: descripción de la ficha; si se da, la similitud TF-IDF se suma al
    puntaje con PESO_TEXTO.
    """
    f, demo = catalogo()
    q = limpio(q)
    if not q:
        raise ValueError("Escribe al menos una propiedad para buscar.")
    pesos = pesos or {}
    w = {k: PESOS_BASE.get(k, 1.0) * float(pesos.get(k, 1.0)) for k in q}
    filtros = [k for k in oblig if k in q]
    falla = pd.DataFrame({k: [dentro(k, a, q[k]) is not True for a in f[k]] for k in filtros}, index=f.index, dtype=bool)
    ok = ~falla.any(axis=1).to_numpy()
    pos = np.arange(len(f))
    d = distancia(f, f, q, w)
    t = pd.DataFrame({"cos": coseno(q, pos, w), "dist": 1 / (1 + d), "d": d, "ok": ok}, index=f.index)
    t["txt"] = similitud_texto(texto, pos)
    t["aj"] = [len([a for a in ajustes(f.loc[i], q) if a["estado"] == "ajuste"]) for i in f.index]
    # Las que cumplen los candados van antes que las de relleno (los puntajes valen como mucho 1).
    for rk, c in (("rk_cos", "cos"), ("rk_dist", "dist")):
        t[rk] = (t[c] + 10 * t["ok"]).rank(ascending=False, method="first").astype(int)
    s = "cos" if metodo == "coseno" else "dist"
    if texto.strip():
        t["total"] = t[s] + PESO_TEXTO * t["txt"].fillna(0.0)
        s = "total"
    t = t.sort_values(["aj", s] if orden == "ajustes" else [s, "aj"], ascending=[True, False] if orden == "ajustes" else [False, True])
    # Si los candados dejan menos de MINIMO grasas, se completa con las más cercanas que no los cumplen.
    validas = t.index[t["ok"]][: max(MINIMO, n)]
    relleno = t.index[~t["ok"]][: max(0, MINIMO - len(validas))]
    items = []
    for i in [*validas, *relleno]:
        r = f.loc[i]
        items.append({
            "fila": int(i), "codigo": r["codigo"], "familia": r["familia"],
            "color": None if pd.isna(r["color"]) else str(r["color"]), "coseno": round(float(t.at[i, "cos"]), 4),
            "distancia": round(float(t.at[i, "dist"]), 4), "d": round(float(t.at[i, "d"]), 4),
            "rk_cos": int(t.at[i, "rk_cos"]), "rk_dist": int(t.at[i, "rk_dist"]),
            "texto": None if pd.isna(t.at[i, "txt"]) else round(float(t.at[i, "txt"]), 4),
            "total": round(float(t.at[i, "total"]), 4) if "total" in t else None,
            "ajustes": ajustes(r, q),
            "incumple": [k for k in filtros if falla.at[i, k]],
            "valores": {k: (None if pd.isna(r[k]) else (float(r[k]) if k in NUM else str(r[k]))) for k in P},
        })
    return {"demo": demo, "total": len(f), "descartadas": int((~ok).sum()), "relleno": len(relleno),
            "items": items, "usadas": list(q)}


@lru_cache(maxsize=1)
def modelo(y="gota", xs=("tmax", "v40", "pen", "sold")):
    """Regresión lineal múltiple por mínimos cuadrados de y sobre xs con R² y R² ajustado."""
    f, _ = catalogo()
    d = f[[y, *xs]].astype(float).dropna()
    X = np.column_stack([np.ones(len(d)), d[list(xs)].to_numpy()])
    b, *_ = np.linalg.lstsq(X, d[y].to_numpy(), rcond=None)
    e = d[y].to_numpy() - X @ b
    sst = ((d[y] - d[y].mean()) ** 2).sum()
    r2 = 1 - (e ** 2).sum() / sst
    n, p = X.shape
    r2a = 1 - (1 - r2) * (n - 1) / (n - p)
    return {"y": y, "xs": list(xs), "b": b.tolist(), "r2": float(r2), "r2a": float(r2a), "n": int(n)}


def estimar(item, q):
    """Cambio estimado en el punto de gota si se ajustan las propiedades que no cumplen la consulta.

    Las que ya cumplen (por ejemplo, 190 °C cuando se pide un mínimo de 180) no se tocan.
    """
    m = modelo()
    q = limpio(q)
    v = item["valores"]
    cambios, delta = [], 0.0
    for j, k in enumerate(m["xs"]):
        if k in q and v.get(k) is not None and dentro(k, v[k], q[k]) is False:
            dx = float(q[k] - v[k])
            delta += m["b"][j + 1] * dx
            cambios.append({"k": k, "etiqueta": P[k][1], "de": v[k], "a": float(q[k]), "unidad": P[k][3]})
    base = v.get(m["y"])
    return {**{k: m[k] for k in ("y", "r2", "r2a", "n")},
            "objetivo": P[m["y"]][1], "unidad": P[m["y"]][3],
            "coefs": [{"k": k, "etiqueta": P[k][1], "b": m["b"][j + 1]} for j, k in enumerate(m["xs"])],
            "cambios": cambios, "delta": float(delta), "actual": base,
            "estimado": None if base is None else float(base + delta)}
