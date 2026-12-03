import os
import re
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import MinMaxScaler, OneHotEncoder

RAIZ = Path(__file__).parent
DEMO = RAIZ / "data" / "productos_unificados.csv" # cambie el nombre del archivo para que sea el unificado, no el demo
CONSULTAS = RAIZ / "Tabla_Grasas.xlsx"

# Notas: Se modifico este y el requirements.txt para que se use el codigito 
# de julio, es importnate saber que la funcion de distancia la tocamos lo 
# menor posible (claudio) asi que no se muy bien si exista algun conflicto 
# o algo pero pos ya muestra algo parecido a lo de julio lo que si es que 
# como no muestra que porducto es no tengo forma de comprobar si es el mismo o no.
# en el notebook de julio lo cale con este y al igual en la app por si quieren intentarlo.

# user_specs = {
#     'grado_nlgi': 2,
#     'punto_gota_c': 260,
#     'soldadura_4bolas_kgf': 315,
# }
# matches = recommend_nearest_products(requirements=user_specs, top_n=10)
# matches[['codigo_producto', 'similitud_coseno']]

# k, etiqueta, columnas (en orden de preferencia), unidad, tipo, dirección, grupo
PROPS = [
    ("nlgi", "Grado NLGI", ["grado_nlgi", "Grado_NLGI_Valor", "Grado_NLGI_Consistencia"], "", "nlgi", None, "Consistencia"),
    ("pen", "Penetración trabajada", ["penetracion_cono_25c_dmm", "Penetración_de_Cono_a_25°C_0.1mm", "Penetracion_a_60_Estandar"], "0.1 mm", "num", None, "Consistencia"),
    ("gota", "Punto de gota", ["punto_gota_c", "Punto_de_Gota_°C", "Punto_de_Gota_Estandar"], "°C", "num", 1, "Temperatura"),
    ("tmax", "Temp. servicio máx.", ["temp_servicio_max_c", "Temperatura_de_Servicio_°C_max"], "°C", "num", 1, "Temperatura"),
    ("tmin", "Temp. servicio mín.", ["temp_servicio_min_c", "Temperatura_de_Servicio_°C_min"], "°C", "num", -1, "Temperatura"),
    ("v40", "Viscosidad a 40 °C", ["viscosidad_40c_cst", "Viscosidad_a_40°C_cSt", "Viscosidad_del_Aceite_Base_a_40°C._cSt", "Viscosidad_40_C_Estandar"], "cSt", "num", None, "Aceite base"),
    ("iso", "Grado ISO VG", ["grado_iso_vg", "Grado_ISO_VG_Valor", "Grado_ISO_VG"], "", "num", None, "Aceite base"),
    ("fam", "Familia", ["familia", "Familia"], "", "cat", None, "Composición"),
    ("v100", "Viscosidad a 100 °C", ["viscosidad_100c_cst", "Viscosidad_a_100°C_cSt", "Viscosidad_100_C_Estandar"], "cSt", "num", None, "Aceite base"),
    ("iv", "Índice de viscosidad", ["indice_viscosidad", "Indice_de_Viscosidad", "Indice_de_Viscosidad_Estandar"], "", "num", 1, "Aceite base"),
    ("sold", "Soldadura 4 bolas", ["soldadura_4bolas_kgf", "Punto_de_Soldadura_Cuatro_Bolas_kgf"], "kgf", "num", 1, "Extrema presión"),
    ("desg", "Desgaste 4 bolas", ["desgaste_4bolas_mm", "Desgaste_Cuatro_Bolas_mm"], "mm", "num", -1, "Extrema presión"),
    ("timken", "Carga Timken OK", ["carga_timken_lb", "Carga_Timken_Ok_lb"], "lb", "num", 1, "Extrema presión"),
    ("lavado", "Lavado por agua 80 °C", ["lavado_agua_80c_pct", "Resistencia_al_Lavado_por_Agua_a_80°C_%", "Lavado_por_Agua_Estandar"], "%", "num", -1, "Extrema presión"),
    ("esp", "Espesante", ["espesante", "Espesante"], "", "cat", None, "Composición"),
    ("base", "Aceite base", ["aceite_base", "Aceite_Base"], "", "cat", None, "Composición"),
    ("nsf", "Registro NSF", ["grado_alimenticio", "Registro_NSF"], "", "cat", None, "Composición"),
    ("ep", "Extrema presión", ["Extrema_Presion_Valor"], "", "cat", None, "Composición"),
    ("color", "Color", ["color", "Color_Visual_Valor", "Color"], "", "cat", None, "Composición"),
]
P = {p[0]: p for p in PROPS}
NUM = [p[0] for p in PROPS if p[4] != "cat"]
TOL = 0.10


def num(v):
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return np.nan
    if isinstance(v, (int, float, np.number)):
        return float(v)
    s = str(v).replace(",", ".").strip()
    n = [float(x) for x in re.findall(r"-?\d+(?:\.\d+)?", s)]
    if not n:
        return np.nan
    if "±" in s:
        return n[0]
    if re.search(r"\d\s*[–—-]\s*\d", s) and len(n) >= 2:
        return (n[0] + abs(n[1])) / 2
    return n[0]


def cat(k, v):
    if v is None or (isinstance(v, float) and np.isnan(v)):
        return None
    s = str(v).lower()
    if k == "esp":
        if "mos" in s or "molib" in s:
            return "Complejo de litio + MoS₂"
        for a, b in [("sulfonato", "Sulfonato de calcio complejo"), ("aluminio", "Complejo de aluminio"),
                     ("poliurea", "Poliurea"), ("bentonita", "Arcilla bentonita"), ("arcilla", "Arcilla bentonita")]:
            if a in s:
                return b
        if "litio" in s:
            return "Complejo de litio" if "complejo" in s else "Litio"
        return "Otro"
    if k == "base":
        for a, b in [("blanc", "Aceite blanco"), ("white", "Aceite blanco"), ("pao", "Sintético PAO"),
                     ("éster", "Sintético éster"), ("ester", "Sintético éster"), ("sint", "Sintético PAO")]:
            if a in s:
                return b
        return "Mineral"
    if k == "nsf":
        if "h1" in s:
            return "H1"
        return None if "indicado" in s else "No"
    if k == "ep":
        return "Sí" if s.startswith("s") else "No"
    if k == "color":
        for a, b in [("canela", "Canela"), ("tan", "Canela"), ("ámbar", "Ámbar"), ("ambar", "Ámbar"),
                     ("gris", "Gris/negro"), ("negr", "Gris/negro"), ("azul", "Azul"), ("roj", "Rojo"),
                     ("verde", "Verde"), ("café", "Café"), ("blanc", "Blanco"), ("natural", "Natural")]:
            if a in s:
                return b
        return "Otro"
    return str(v)


def ruta():
    r = os.environ.get("CATALOGO")
    cfg = RAIZ / "config.local"
    if not r and cfg.exists():
        for ln in cfg.read_text(encoding="utf-8").splitlines():
            if ln.startswith("CATALOGO="):
                r = ln.split("=", 1)[1].strip()
    return Path(r) if r else DEMO


def leer(p):
    return pd.read_excel(p) if p.suffix in (".xlsx", ".xls") else pd.read_csv(p)


def primera(d, nombres): 
    for c in nombres:
        if c in d:
            return d[c]
    return pd.Series(np.nan, index=d.index)


def valor(fila, k):
    for c in P[k][2]:
        if c in fila and not pd.isna(fila[c]):
            return fila[c]
    return None


def rasgos(d):
    f = pd.DataFrame(index=d.index)
    for k in P:
        v = [valor(r, k) for _, r in d.iterrows()]
        f[k] = [num(x) for x in v] if k in NUM else [cat(k, x) for x in v]
    return f

# posiblemente aqui se tengan que volver a hacer cambios porque se modifico para que acepte el catalogo de demo y el unificado, que no tienen las mismas columnas
@lru_cache(maxsize=1)
def catalogo():
    p = ruta()
    d = leer(p)
    f = rasgos(d)
    f["codigo"] = primera(d, ["CodigoProducto", "codigo_producto", "id_producto"]).astype("string").str.replace(r"\.0$", "", regex=True).fillna("s/c")
    f["familia"] = primera(d, ["Familia", "familia"]).fillna("")
    return f, p == DEMO


def resumen():
    p = ruta()
    d = leer(p)
    falt = d.isna().mean() * 100
    return {
        "demo": p == DEMO,
        "filas": int(d.shape[0]),
        "columnas": int(d.shape[1]),
        "tipos": {str(k): int(v) for k, v in d.dtypes.astype(str).value_counts().items()},
        "faltantes": [{"col": c, "pct": float(falt[c]), "n": int(d[c].notna().sum())} for c in d.columns],
    }


def consultas():
    d = pd.read_excel(CONSULTAS, sheet_name=0)
    f = rasgos(d)
    out = []
    for i, r in d.iterrows():
        q = {k: (None if pd.isna(f.at[i, k]) else (float(f.at[i, k]) if k in NUM else str(f.at[i, k]))) for k in P}
        out.append({"id": int(i), "nombre": str(r.get("Producto", f"Consulta {i + 1}")),
                    "fuente": str(r.get("Fuente_PDF", "")), "valores": q})
    return out


def dentro(k, a, q):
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
    out = {}
    for k, v in q.items():
        if k not in P or v is None or v == "" or (not isinstance(v, str) and pd.isna(v)):
            continue
        out[k] = num(v) if k in NUM else cat(k, v)  
        if out[k] is None or (k in NUM and np.isnan(out[k])):
            del out[k]
    return out


DOBLES = ("iso", "v40")  # el codigo de julio hace matriz[:, :3] *= 2.0 (grado_iso_vg, viscosidad_40c_cst, ...)

# aca se agrego para que deje las categorías como object con np.nan, que es lo que pide SimpleImputer en el codigo de julio
def armar(x, nk, ck):  
    x = x[nk + ck].copy()
    x[nk] = x[nk].astype(float)
    for k in ck:
        x[k] = x[k].astype(object).where(x[k].notna(), np.nan)
    return x


@lru_cache(maxsize=1)
def matriz():
    f, _ = catalogo()
    ks = [k for k in P if f[k].notna().any()] 
    nk = [k for k in ks if k in NUM]
    ck = [k for k in ks if k not in NUM]
    num_pipeline = Pipeline([
        ("scaler", MinMaxScaler(feature_range=(0.1, 1.0))),
        ("imputer", SimpleImputer(strategy="constant", fill_value=0.0)),
    ])
    cat_pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="constant", fill_value="MISSING")),
        ("encoder", OneHotEncoder(sparse_output=False, handle_unknown="ignore")),
    ])
    pre = ColumnTransformer([("num", num_pipeline, nk), ("cat", cat_pipeline, ck)])
    X = pre.fit_transform(armar(f, nk, ck))
    nombres = pre.get_feature_names_out()
    ok = [i for i, n in enumerate(nombres) if not n.endswith("_MISSING")]
    X = X[:, ok]
    nombres = [nombres[i] for i in ok]
    return pre, ok, nombres, X, nk, ck


def coseno(q, pos, w):
    pre, ok, nombres, X, nk, ck = matriz()
    act = [k for k in q if k in nk or k in ck]
    if not act:
        raise ValueError("Ninguna de las propiedades pedidas tiene datos en el catálogo.")
    cols, llave = [], []
    for j, n in enumerate(nombres):
        pref, raw = n.split("__", 1)
        for k in act:
            if (pref == "num" and raw == k) or (pref == "cat" and raw.startswith(f"{k}_")):
                cols.append(j)
                llave.append(k)
                break
    qdf = armar(pd.DataFrame([{k: q.get(k, np.nan) for k in nk + ck}]), nk, ck)
    xq = pre.transform(qdf)[:, ok][:, cols]
    xc = X[pos][:, cols].copy()
    for j, k in enumerate(llave):
        if k in DOBLES:
            xc[:, j] *= 2.0 
    xc[xc == 0.0] = -2.0
    r = np.sqrt([w.get(k, 1.0) for k in llave]) 
    xq, xc = xq * r, xc * r
    xq = np.hstack([xq, np.ones((1, 1))])
    xc = np.hstack([xc, np.ones((len(pos), 1))])
    return cosine_similarity(xq, xc)[0]


def puntajes(f, g, q, w, pos):
    kn = [k for k in q if k in NUM]
    kc = [k for k in q if k not in NUM]
    n = len(g)
    cos = coseno(q, pos, w) 
    sq = np.zeros(n)
    wt = sum(w.get(k, 1.0) for k in q) or 1.0
    if kn:
        todo = f[kn].astype(float).to_numpy()
        x = g[kn].astype(float).to_numpy()
        mu = np.nanmean(todo, axis=0)
        sd = np.nanstd(todo, axis=0)
        sd[~(sd > 0)] = 1.0
        z = np.nan_to_num((x - mu) / sd)
        zq = (np.array([q[k] for k in kn]) - mu) / sd
        r = np.sqrt([w.get(k, 1.0) for k in kn])
        a, b = zq * r, z * r
        sq += (((z - zq) * r) ** 2).sum(axis=1)
    for k in kc:
        sq += w.get(k, 1.0) * (g[k].to_numpy() != q[k]).astype(float)
    d = np.sqrt(sq / wt)
    return cos, 1 / (1 + d), d



def recomendar(q, oblig=(), pesos=None, metodo="distancia", orden="similitud", n=10):
    f, demo = catalogo()
    q = limpio(q)
    if not q:
        raise ValueError("Escribe al menos una propiedad para buscar.")
    w = {k: float(v) for k, v in (pesos or {}).items() if k in q}
    m = np.ones(len(f), bool)
    for k in oblig:
        if k in q:
            m &= np.array([dentro(k, a, q[k]) is True for a in f[k]])
    g = f[m]
    if g.empty:
        return {"demo": demo, "total": len(f), "descartadas": int(len(f)), "items": [], "usadas": list(q)}
    pos = np.flatnonzero(m)
    cos, dist, d = puntajes(f, g, q, w, pos)
    t = pd.DataFrame({"cos": cos, "dist": dist, "d": d}, index=g.index)
    t["aj"] = [len([a for a in ajustes(g.loc[i], q) if a["estado"] == "ajuste"]) for i in g.index]
    t["rk_cos"] = t["cos"].rank(ascending=False, method="first").astype(int)
    t["rk_dist"] = t["dist"].rank(ascending=False, method="first").astype(int)
    s = "cos" if metodo == "coseno" else "dist"
    t = t.sort_values(["aj", s] if orden == "ajustes" else [s, "aj"], ascending=[True, False] if orden == "ajustes" else [False, True])
    items = []
    for i in t.index[: max(5, n)]:
        r = g.loc[i]
        items.append({
            "codigo": r["codigo"], "familia": r["familia"],
            "color": None if pd.isna(r["color"]) else str(r["color"]), "coseno": float(t.at[i, "cos"]),
            "distancia": float(t.at[i, "dist"]), "d": float(t.at[i, "d"]),
            "rk_cos": int(t.at[i, "rk_cos"]), "rk_dist": int(t.at[i, "rk_dist"]),
            "ajustes": ajustes(r, q),
            "valores": {k: (None if pd.isna(r[k]) else (float(r[k]) if k in NUM else str(r[k]))) for k in P},
        })
    return {"demo": demo, "total": len(f), "descartadas": int(len(f) - len(g)), "items": items, "usadas": list(q)}


@lru_cache(maxsize=1)
def modelo(y="gota", xs=("tmax", "v40", "pen", "sold")):
    f, _ = catalogo()
    xs = tuple(k for k in xs if f[k].notna().any()) 
    if not xs or not f[y].notna().any():
        return None
    d = f[[y, *xs]].astype(float).dropna()
    if len(d) <= len(xs) + 1:
        return None
    X = np.column_stack([np.ones(len(d)), d[list(xs)].to_numpy()])
    b, *_ = np.linalg.lstsq(X, d[y].to_numpy(), rcond=None)
    e = d[y].to_numpy() - X @ b
    sst = ((d[y] - d[y].mean()) ** 2).sum()
    r2 = 1 - (e ** 2).sum() / sst
    n, p = X.shape
    r2a = 1 - (1 - r2) * (n - 1) / (n - p)
    return {"y": y, "xs": list(xs), "b": b.tolist(), "r2": float(r2), "r2a": float(r2a), "n": int(n)}


def estimar(item, q):
    m = modelo()
    if m is None:  
        return None
    q = limpio(q)
    v = item["valores"]
    cambios, delta = [], 0.0
    for j, k in enumerate(m["xs"]):
        if k in q and v.get(k) is not None and q[k] != v[k]:
            dx = float(q[k] - v[k])
            delta += m["b"][j + 1] * dx
            cambios.append({"k": k, "etiqueta": P[k][1], "de": v[k], "a": float(q[k]), "unidad": P[k][3]})
    base = v.get(m["y"])
    return {**{k: m[k] for k in ("y", "r2", "r2a", "n")},
            "objetivo": P[m["y"]][1], "unidad": P[m["y"]][3],
            "coefs": [{"k": k, "etiqueta": P[k][1], "b": m["b"][j + 1]} for j, k in enumerate(m["xs"])],
            "cambios": cambios, "delta": float(delta), "actual": base,
            "estimado": None if base is None else float(base + delta)}


def pdf(arch):
    import pdfplumber
    with pdfplumber.open(arch) as doc:
        txt = "\n".join((pg.extract_text() or "") for pg in doc.pages)
    t = txt.replace(",", ".")
    pats = {
        "nlgi": r"(?:NLGI)[^\n\d]{0,20}(\d{1,3})",
        "pen": r"(?:penetra\w*)[^\n\d]{0,60}(\d{3}(?:\s*[–-]\s*\d{3})?)",
        "gota": r"(?:punto de gota|dropping point)[^\n\d>]{0,40}(>?\s*\d{3})",
        "v40": r"(?:40\s*°?\s*C)[^\n\d]{0,30}(\d{2,4}(?:\.\d+)?)",
        "v100": r"(?:100\s*°?\s*C)[^\n\d]{0,30}(\d{1,3}(?:\.\d+)?)",
        "sold": r"(?:soldadura|weld)[^\n\d]{0,40}(\d{3})",
        "desg": r"(?:desgaste|wear scar|wear)[^\n\d]{0,40}(0\.\d+)",
        "timken": r"(?:timken)[^\n\d]{0,40}(\d{2})",
        "iv": r"(?:índice de viscosidad|indice de viscosidad|viscosity index)[^\n\d]{0,20}(\d{2,3})",
    }
    out = {}
    for k, p in pats.items():
        m = re.search(p, t, re.I)
        if m:
            out[k] = num(m.group(1))
    m = re.search(r"(-?\d{2,3})\s*°?\s*C?\s*(?:a|to|hasta|–|-)\s*\+?(\d{3})\s*°?\s*C", t, re.I)
    if m:
        out["tmin"], out["tmax"] = float(m.group(1)), float(m.group(2))
    if re.search(r"\bH1\b", t):
        out["nsf"] = "H1"
    for k in ("esp", "base", "color"):
        lab = {"esp": r"(?:espesante|thickener)", "base": r"(?:aceite base|base oil)", "color": r"(?:color|colour)"}[k]
        m = re.search(lab + r"[:\s]+([^\n]{3,40})", t, re.I)
        if m:
            out[k] = cat(k, m.group(1))
    return out
