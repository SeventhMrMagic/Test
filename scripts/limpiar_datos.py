"""Limpia las fuentes de productos y las deja con un esquema común.

Entradas (data/raw):
    DATOS_TEC.csv               catálogo técnico de Interlub (grasas y aceites)
    datos_grasas_Tec.csv        grasas de Interlub con descripciones
    Tabla_Grasas.xlsx           grasas de la competencia extraídas de PDF
    Diccionario_DATOS_TEC.xlsx  relevancia de cada variable

Salidas (data/processed):
    productos_tec_limpio.csv, grasas_tec_limpio.csv, grasas_pdf_limpio.csv
        Mismas columnas en los tres; se pueden apilar con pd.concat.
    plan_calidad_limpio.csv
        Columnas del plan de calidad (no relevantes para recomendar según
        el diccionario), unibles por id_producto.
    diccionario_limpio.csv
        Origen, relevancia y notas de cada columna.
    mapa_grasas_tec.csv
        Emparejamiento propuesto entre datos_grasas_Tec y DATOS_TEC.
    productos_unificados.csv
        Las tres fuentes en una tabla; las grasas con emparejamiento de
        confianza alta se fusionan con su producto de DATOS_TEC.

Uso:
    uv run python scripts/limpiar_datos.py
"""

from __future__ import annotations

import html
import re
import unicodedata
from pathlib import Path

import esquema as esq
import numpy as np
import openpyxl
import pandas as pd

MIN_DATOS = 5
NUMERO = r"-?\d+(?:\.\d+)?"
UNIDADES = re.compile(r"\s*(kg|kgf|lb|mm|°c|%|cst)$", re.IGNORECASE)
IDENTIFICADORES = ["id_producto", "fuente", "codigo_producto", "nombre_producto"]

# Filas del encabezado en Diccionario_DATOS_TEC.xlsx.
FILAS_DICCIONARIO = {
    "seccion": 9,
    "subseccion": 10,
    "nota": 11,
    "relevancia": 13,
    "variable": 14,
}

SALIDAS = {
    "tec": "productos_tec_limpio.csv",
    "grasas": "grasas_tec_limpio.csv",
    "pdf": "grasas_pdf_limpio.csv",
}


def raiz_proyecto() -> Path:
    for carpeta in [Path.cwd(), *Path(__file__).resolve().parents]:
        if (carpeta / "data" / "raw").is_dir():
            return carpeta
    raise FileNotFoundError("No se encontró data/raw.")


def snake_case(nombre: str) -> str:
    nombre = unicodedata.normalize("NFKD", nombre).encode("ascii", "ignore").decode()
    nombre = re.sub(r"[^A-Za-z0-9]+", "_", nombre)
    return nombre.strip("_").lower()


def reparar_mojibake(texto: str) -> str:
    """Recupera texto UTF-8 que se leyó como Windows-1252 (p. ej. 'Ã³' -> 'ó')."""
    if "Ã" not in texto and "Â" not in texto:
        return texto
    try:
        return texto.encode("cp1252").decode("utf-8")
    except (UnicodeEncodeError, UnicodeDecodeError):
        return texto


def normalizar_espacios(texto: str) -> str:
    texto = unicodedata.normalize("NFC", texto).replace("­", "")
    texto = re.sub(r"[\x00-\x1f\x7f-\x9f]", " ", texto)
    return re.sub(r"\s+", " ", texto).strip()


# --- Carga y renombrado -----------------------------------------------------


def comentarios_por_fila(ruta: Path, hoja: str) -> list[str | None]:
    """Une los comentarios de celda de cada fila como 'columna: comentario'."""
    ws = openpyxl.load_workbook(ruta)[hoja]
    encabezados = [celda.value for celda in ws[1]]
    filas = []
    for fila in ws.iter_rows(min_row=2):
        notas = [
            f"{encabezados[celda.column - 1]}: {normalizar_espacios(celda.comment.text)}"
            for celda in fila
            if celda.comment
        ]
        filas.append(" | ".join(notas) or None)
    return filas


def cargar(raw: Path) -> dict[str, pd.DataFrame]:
    pdf = pd.read_excel(raw / "Tabla_Grasas.xlsx", sheet_name="Tabla", dtype=str)
    pdf["Observaciones"] = comentarios_por_fila(raw / "Tabla_Grasas.xlsx", "Tabla")
    return {
        "tec": pd.read_csv(raw / "DATOS_TEC.csv", encoding="utf-8-sig", dtype=str),
        "grasas": pd.read_csv(
            raw / "datos_grasas_Tec.csv", encoding="cp1252", dtype=str
        ),
        "pdf": pdf,
    }


def mapa_columnas(frame: pd.DataFrame, fuente: str) -> dict[str, str]:
    """Nombre original -> nombre común. Las columnas del plan de calidad
    (las que no están en el mapa explícito) reciben el prefijo pc_."""
    if fuente == "grasas":
        return esq.COLUMNAS_GRASAS
    explicito = esq.COLUMNAS_PDF if fuente == "pdf" else esq.COLUMNAS_TEC
    return {
        columna: explicito.get(columna, "pc_" + snake_case(columna))
        for columna in frame.columns
        if not columna.startswith("Unnamed")
    }


def estandarizar(frame: pd.DataFrame, fuente: str) -> pd.DataFrame:
    mapa = mapa_columnas(frame, fuente)
    faltantes = set(mapa) - set(frame.columns)
    if faltantes:
        raise KeyError(
            f"{fuente}: columnas esperadas no encontradas {sorted(faltantes)}"
        )

    frame = frame[list(mapa)].rename(columns=mapa)
    frame = frame.apply(lambda col: col.str.strip()).replace("", pd.NA)

    if fuente == "tec":
        ids = "tec_" + frame["codigo_producto"]
    elif fuente == "grasas":
        ids = "grasas_" + frame["id_origen"]
    else:
        ids = "pdf_" + frame["nombre_producto"].map(snake_case)
        frame["familia"] = "grasa"
    frame.insert(0, "fuente", fuente)
    frame.insert(0, "id_producto", ids)
    return frame


# --- Limpieza de valores ----------------------------------------------------


def limpiar_texto(texto: str) -> str:
    """Quita HTML, convierte las viñetas '@' en oraciones y pasa a minúsculas."""
    texto = html.unescape(reparar_mojibake(texto))
    texto = re.sub(r"<[^>]+>", " ", texto)
    oraciones = []
    for parte in re.split(r"[\r\n]+|@", texto):
        parte = re.sub(r"\s+([.,;:])", r"\1", normalizar_espacios(parte))
        if parte:
            oraciones.append(parte if parte[-1] in ".;:!?" else parte + ".")
    texto = " ".join(oraciones).lower()
    for incorrecto, correcto in esq.CORRECCIONES_ORTOGRAFICAS.items():
        texto = re.sub(rf"\b{incorrecto}\b", correcto, texto)
    return re.sub(r"\banti-(?=\w)", "anti", texto)


def limpiar_categoria(valor: str, columna: str) -> str | None:
    valor = normalizar_espacios(reparar_mojibake(valor)).lower()
    if columna in ("color", "textura", "pc_color_visual_valor", "pc_textura_valor"):
        valor = re.sub(r"\s+estand(ar)?$", "", valor)
    if columna == "espesante":
        valor = re.sub(r"\s*\(\d+(\.\d+)?\s*%\)", "", valor)
        valor = re.sub(r"\d+(\.\d+)?\s*%\s*", "", valor)
    return esq.HOMOLOGACION.get(columna, {}).get(valor, valor)


def interpretar_medida(texto: str) -> tuple[float, float, float] | None:
    """Convierte '320', '> 200', '265 - 295' o '290 ± 15' en (valor, mínimo, máximo).

    Para rangos el valor representativo es el punto medio; para límites
    ('> x', '< x') es el propio límite y el otro extremo queda vacío.
    """
    texto = UNIDADES.sub("", texto.replace("–", "-").replace("—", "-").strip())
    try:
        numero = float(texto)
        return numero, numero, numero
    except ValueError:
        pass

    if m := re.fullmatch(rf"(>=|<=|>|<)\s*({NUMERO})", texto):
        limite = float(m[2])
        if m[1].startswith(">"):
            return limite, limite, np.nan
        return limite, np.nan, limite
    if m := re.fullmatch(rf"({NUMERO})\s*-\s*({NUMERO})", texto):
        bajo, alto = float(m[1]), float(m[2])
        return (bajo + alto) / 2, bajo, alto
    if m := re.fullmatch(rf"({NUMERO})\s*±\s*({NUMERO})", texto):
        centro, delta = float(m[1]), float(m[2])
        return centro, centro - delta, centro + delta
    return None


def convertir_numericas(
    frame: pd.DataFrame, columnas: list[str], no_interpretables: dict[str, set[str]]
) -> dict[str, pd.DataFrame]:
    """Devuelve, por columna, un DataFrame con valor/minimo/maximo."""
    resultado = {}
    for columna in columnas:
        filas = []
        for valor in frame[columna]:
            medida = None if pd.isna(valor) else interpretar_medida(valor)
            if medida is None and pd.notna(valor):
                no_interpretables.setdefault(columna, set()).add(valor)
            filas.append(medida or (np.nan, np.nan, np.nan))
        resultado[columna] = pd.DataFrame(
            filas, columns=["valor", "minimo", "maximo"], index=frame.index
        )
    return resultado


def limpiar_plan_calidad(frame: pd.DataFrame) -> pd.DataFrame:
    columnas = [c for c in frame.columns if c.startswith("pc_")]
    numericas = frame[columnas].select_dtypes("number").columns
    frame[numericas] = frame[numericas].mask(frame[numericas].isin(esq.CENTINELAS))
    sin_cero = [c for c in numericas if c.startswith(esq.PREFIJOS_CERO_INVALIDO)]
    frame[sin_cero] = frame[sin_cero].mask(frame[sin_cero] == 0)
    return frame


def limpiar(
    frame: pd.DataFrame, no_interpretables: dict[str, set[str]]
) -> tuple[pd.DataFrame, dict[str, pd.DataFrame]]:
    frame = frame.copy()

    for columna in esq.COLUMNAS_TEXTO:
        if columna in frame:
            frame[columna] = frame[columna].map(limpiar_texto, na_action="ignore")

    for columna in esq.COLUMNAS_CATEGORICAS:
        if columna in frame:
            frame[columna] = frame[columna].map(
                lambda v, c=columna: limpiar_categoria(v, c), na_action="ignore"
            )

    for columna, generales in esq.CATEGORIA_GENERAL.items():
        frame[f"{columna}_detalle"] = frame[columna]
        frame[columna] = frame[columna].replace(generales)

    for columna, correcciones in esq.CORRECCIONES_VALORES.items():
        if columna in frame:
            frame[columna] = frame[columna].map(
                lambda v, c=correcciones: c.get(v, v), na_action="ignore"
            )

    # El diccionario indica que tener registro NSF equivale a grado alimenticio.
    # Tabla_Grasas no trae número, solo "Sí – H1" / "No indicado".
    nsf = frame["registro_nsf"]
    numero_nsf = nsf.str.extract(r"^(\d+)", expand=False)
    frame["grado_alimenticio"] = numero_nsf.notna() | nsf.str.lower().str.startswith(
        "sí", na=False
    )
    frame["registro_nsf"] = numero_nsf

    excluidas = esq.COLUMNAS_NO_NUMERICAS | {"id_origen", "grado_alimenticio"}
    numericas = [c for c in frame.columns if c not in excluidas]
    medidas = convertir_numericas(frame, numericas, no_interpretables)
    for columna, medida in medidas.items():
        frame[columna] = medida["valor"]

    frame["grado_nlgi"] = corregir_nlgi(
        frame["grado_nlgi"], frame["penetracion_cono_25c_dmm"]
    )
    return limpiar_plan_calidad(frame), medidas


def corregir_nlgi(grado: pd.Series, penetracion: pd.Series) -> pd.Series:
    grado = grado.copy()
    cero = grado == 0
    grado[cero & (penetracion >= esq.PENETRACION_NLGI_00)] = esq.NLGI_00
    grado[cero & (penetracion >= esq.PENETRACION_NLGI_000)] = esq.NLGI_000
    return grado


# --- Esquema común ----------------------------------------------------------


def columnas_con_intervalo(
    medidas_por_fuente: list[dict[str, pd.DataFrame]],
) -> set[str]:
    """Especificaciones que en alguna fuente vienen como rango o límite."""
    con_intervalo = set()
    for medidas in medidas_por_fuente:
        for columna, medida in medidas.items():
            if columna.startswith("pc_"):
                continue
            puntual = medida["minimo"].eq(medida["valor"]) & medida["maximo"].eq(
                medida["valor"]
            )
            if (medida["valor"].notna() & ~puntual).any():
                con_intervalo.add(columna)
    return con_intervalo


def orden_columnas(columnas: set[str], con_intervalo: set[str]) -> list[str]:
    especificaciones = dict.fromkeys(
        c
        for c in [*esq.COLUMNAS_TEC.values(), *esq.COLUMNAS_GRASAS.values()]
        if not c.startswith("pc_")
        and c not in IDENTIFICADORES
        and c not in esq.COLUMNAS_TEXTO
        and c not in ("id_origen", "registro_nsf")
    )
    orden = list(IDENTIFICADORES)
    for columna in especificaciones:
        orden.append(columna)
        if columna in esq.CATEGORIA_GENERAL:
            orden.append(f"{columna}_detalle")
        if columna in con_intervalo:
            orden += [f"{columna}_min", f"{columna}_max"]
    orden += ["registro_nsf", "grado_alimenticio"]
    orden += sorted(c for c in columnas if c.startswith("pc_"))
    orden += [*esq.COLUMNAS_TEXTO, "fuente_pdf", "observaciones_pdf", "id_origen"]
    return [c for c in orden if c in columnas]


def emparejar_grasas(grasas: pd.DataFrame, tec: pd.DataFrame) -> pd.DataFrame:
    """Propone qué producto de DATOS_TEC corresponde a cada grasa de datos_grasas_Tec.

    No existe una llave común entre ambas tablas; se comparan las
    especificaciones que ambas reportan. El resultado debe revisarse antes
    de usarse para unir las tablas.
    """
    candidatos = tec[tec["familia"] == "grasa"]
    filas = []
    for _, grasa in grasas.iterrows():
        mejor = None
        for _, producto in candidatos.iterrows():
            coinciden = discrepan = 0
            for clave in esq.CLAVES_EMPAREJAMIENTO:
                a, b = grasa[clave], producto[clave]
                if pd.isna(a) or pd.isna(b):
                    continue
                iguales = np.isclose(a, b) if isinstance(a, float) else a == b
                coinciden += bool(iguales)
                discrepan += not iguales
            nsf = (
                pd.notna(grasa["registro_nsf"])
                and grasa["registro_nsf"] == producto["registro_nsf"]
            )
            puntaje = (nsf, coinciden - discrepan)
            if mejor is None or puntaje > mejor["puntaje"]:
                mejor = {
                    "puntaje": puntaje,
                    "empates": 1,
                    "producto": producto,
                    "coinciden": coinciden,
                    "discrepan": discrepan,
                    "nsf": nsf,
                }
            elif puntaje == mejor["puntaje"]:
                mejor["empates"] += 1

        unico = mejor["empates"] == 1
        if mejor["nsf"] or (
            unico and mejor["discrepan"] == 0 and mejor["coinciden"] >= 6
        ):
            confianza = "alta"
        elif unico and mejor["discrepan"] <= 1 and mejor["coinciden"] >= 5:
            confianza = "media"
        else:
            confianza = "baja"
        filas.append(
            {
                "id_producto_grasas": grasa["id_producto"],
                "codigo_grasa": grasa["codigo_producto"],
                "id_producto_tec": mejor["producto"]["id_producto"],
                "coincidencias": mejor["coinciden"],
                "discrepancias": mejor["discrepan"],
                "candidatos_empatados": mejor["empates"],
                "mismo_registro_nsf": mejor["nsf"],
                "confianza": confianza,
            }
        )
    return pd.DataFrame(filas)


def unir_productos(
    tablas: dict[str, pd.DataFrame], mapa: pd.DataFrame
) -> tuple[pd.DataFrame, pd.Series]:
    """Une las tres fuentes en una sola tabla de productos.

    Las grasas emparejadas con confianza alta se fusionan con su producto de
    DATOS_TEC: se conservan los valores de DATOS_TEC y los vacíos (entre
    ellos las descripciones) se completan con datos_grasas_Tec. En las
    columnas _detalle gana datos_grasas_Tec, que trae la etiqueta más fina.
    Las demás grasas quedan como filas propias. Devuelve también, por
    columna, cuántos valores no nulos diferían entre ambas fuentes.
    """
    tec = tablas["tec"].set_index("id_producto")
    grasas = tablas["grasas"].set_index("id_producto")
    pares = mapa.loc[mapa["confianza"] == "alta"].set_index("id_producto_tec")
    pares = pares["id_producto_grasas"]

    emparejadas = grasas.loc[pares.to_numpy()].set_axis(pares.index)
    columnas = tec.columns.difference(["fuente", "codigo_producto", "id_origen"])
    detalle = [c for c in columnas if c.endswith("_detalle")]
    # Columnas que DATOS_TEC no trae (p. ej. descripciones) se leen como float vacías.
    tec = tec.astype({c: emparejadas[c].dtype for c in columnas if tec[c].isna().all()})
    actuales = tec.loc[pares.index, columnas]
    nuevas = emparejadas[columnas]
    conflictos = (actuales.notna() & nuevas.notna() & actuales.ne(nuevas)).sum()

    tec.loc[pares.index, columnas] = actuales.combine_first(nuevas)
    tec.loc[pares.index, detalle] = nuevas[detalle].combine_first(actuales[detalle])
    tec["id_producto_grasas"] = pares

    unificado = pd.concat(
        [
            tec.reset_index(),
            grasas.drop(index=pares.to_numpy()).reset_index(),
            tablas["pdf"],
        ],
        ignore_index=True,
    )
    unificado.insert(2, "es_interlub", unificado["fuente"] != "pdf")
    conflictos = conflictos.drop(detalle)
    return unificado, conflictos[conflictos > 0]


# --- Diccionario ------------------------------------------------------------


def sin_acentos(texto: str) -> str:
    return (
        unicodedata.normalize("NFKD", texto)
        .encode("ascii", "ignore")
        .decode()
        .casefold()
        .strip()
    )


def leer_diccionario(ruta: Path) -> tuple[dict[str, dict], dict[str, str]]:
    """Lee sección, nota y relevancia de cada variable, y la leyenda de relevancias."""
    hoja = openpyxl.load_workbook(ruta)["Diccionario"]
    combinadas = {}
    for rango in hoja.merged_cells.ranges:
        valor = hoja.cell(rango.min_row, rango.min_col).value
        for fila in range(rango.min_row, rango.max_row + 1):
            for col in range(rango.min_col, rango.max_col + 1):
                combinadas[fila, col] = valor

    def celda(fila: int, col: int):
        return combinadas.get((fila, col), hoja.cell(fila, col).value)

    leyenda = {
        sin_acentos(hoja.cell(fila, 1).value): hoja.cell(fila, 2).value
        for fila in range(2, 8)
        if hoja.cell(fila, 1).value
    }
    variables = {}
    for col in range(3, hoja.max_column + 1):
        nombre = celda(FILAS_DICCIONARIO["variable"], col)
        if nombre:
            variables[str(nombre).strip()] = {
                campo: celda(fila, col)
                for campo, fila in FILAS_DICCIONARIO.items()
                if campo != "variable"
            }
    return variables, leyenda


def construir_diccionario(
    tablas: dict[str, pd.DataFrame],
    originales: dict[str, dict[str, str]],
    ruta_diccionario: Path,
) -> pd.DataFrame:
    variables, leyenda = leer_diccionario(ruta_diccionario)
    union = pd.concat(tablas.values(), ignore_index=True)
    inversos = {f: {v: k for k, v in mapa.items()} for f, mapa in originales.items()}

    filas = []
    for columna in union.columns:
        if columna == "grado_alimenticio":
            base = "registro_nsf"
        elif columna.startswith("pc_"):
            base = columna
        else:
            base = re.sub(r"_(min|max|detalle)$", "", columna)
        if columna in (
            *IDENTIFICADORES,
            "id_origen",
            "fuente_pdf",
            "observaciones_pdf",
        ):
            grupo = "identificador"
        elif columna.startswith("pc_"):
            grupo = "plan_de_calidad"
        elif columna in esq.COLUMNAS_TEXTO:
            grupo = "texto"
        elif columna != base:
            grupo = "derivada"
        else:
            grupo = "especificacion"

        info = variables.get(inversos["tec"].get(base), {})
        relevancia = info.get("relevancia")
        en_plan_calidad = str(info.get("seccion")).startswith("Plan de calidad")
        if en_plan_calidad:
            importante = False
        elif relevancia:
            importante = "relevancia baja" not in sin_acentos(relevancia)
        else:
            importante = None
        fila = {
            "variable": columna,
            "archivo": "plan_calidad_limpio.csv"
            if grupo == "plan_de_calidad"
            else "tablas de productos",
            "grupo": grupo,
            "seccion": info.get("seccion"),
            "subseccion": info.get("subseccion"),
            "relevancia": relevancia,
            "significado": leyenda.get(sin_acentos(relevancia)) if relevancia else None,
            "importante": importante,
            "nota": " ".join(filter(None, [info.get("nota"), esq.NOTAS.get(columna)]))
            or None,
            "tipo": str(union[columna].dtype),
        }
        for fuente, tabla in tablas.items():
            fila[f"original_{fuente}"] = inversos[fuente].get(columna)
            fila[f"datos_{fuente}"] = int(tabla[columna].notna().sum())
        filas.append(fila)
    return pd.DataFrame(filas)


# --- Ejecución --------------------------------------------------------------


def main() -> None:
    raiz = raiz_proyecto()
    raw, processed = raiz / "data" / "raw", raiz / "data" / "processed"

    crudos = cargar(raw)
    originales = {f: mapa_columnas(df, f) for f, df in crudos.items()}
    estandar = {f: estandarizar(df, f) for f, df in crudos.items()}

    combinado = pd.concat(estandar.values(), ignore_index=True)
    escasas = combinado.columns[combinado.notna().sum() < MIN_DATOS].tolist()
    estandar = {
        f: df.drop(columns=escasas, errors="ignore") for f, df in estandar.items()
    }

    no_interpretables: dict[str, set[str]] = {}
    limpias, medidas = {}, []
    for fuente, frame in estandar.items():
        limpias[fuente], medida = limpiar(frame, no_interpretables)
        medidas.append(medida)

    con_intervalo = columnas_con_intervalo(medidas)
    for frame, medida in zip(limpias.values(), medidas):
        for columna in con_intervalo & set(medida):
            frame[f"{columna}_min"] = medida[columna]["minimo"]
            frame[f"{columna}_max"] = medida[columna]["maximo"]

    combinado = pd.concat(limpias.values(), ignore_index=True)
    constantes = [
        c
        for c in combinado.columns
        if c not in ("fuente", "grado_alimenticio") and combinado[c].nunique() <= 1
    ]
    columnas = orden_columnas(set(combinado.columns) - set(constantes), con_intervalo)

    duplicados = {}
    for fuente, frame in limpias.items():
        frame = frame.reindex(columns=columnas)
        llave = [c for c in columnas if c not in ("id_producto", "id_origen")]
        duplicados[fuente] = int(frame.duplicated(subset=llave).sum())
        limpias[fuente] = frame.drop_duplicates(subset=llave).reset_index(drop=True)

    plan_calidad = [c for c in columnas if c.startswith("pc_")]
    calidad = pd.concat(limpias.values(), ignore_index=True)
    calidad = calidad.loc[
        calidad[plan_calidad].notna().any(axis=1), IDENTIFICADORES[:3] + plan_calidad
    ]

    processed.mkdir(parents=True, exist_ok=True)
    escribir = {"index": False, "encoding": "utf-8-sig"}
    for fuente, frame in limpias.items():
        frame.drop(columns=plan_calidad).to_csv(processed / SALIDAS[fuente], **escribir)
    calidad.to_csv(processed / "plan_calidad_limpio.csv", **escribir)

    mapa = emparejar_grasas(limpias["grasas"], limpias["tec"])
    mapa.to_csv(processed / "mapa_grasas_tec.csv", **escribir)

    productos = {f: df.drop(columns=plan_calidad) for f, df in limpias.items()}
    unificado, conflictos = unir_productos(productos, mapa)
    unificado.to_csv(processed / "productos_unificados.csv", **escribir)

    diccionario = construir_diccionario(
        limpias, originales, raw / "Diccionario_DATOS_TEC.xlsx"
    )
    solo_unificado = pd.DataFrame(
        {
            "variable": columna,
            "archivo": "productos_unificados.csv",
            "grupo": "identificador",
            "nota": esq.NOTAS[columna],
            "tipo": str(unificado[columna].dtype),
        }
        for columna in ("es_interlub", "id_producto_grasas")
    )
    diccionario = pd.concat([diccionario, solo_unificado], ignore_index=True)
    diccionario.to_csv(processed / "diccionario_limpio.csv", **escribir)

    print(
        f"Columnas de producto: {len(columnas) - len(plan_calidad)}, del plan de calidad: {len(plan_calidad)}"
    )
    print(f"Descartadas por tener menos de {MIN_DATOS} datos: {escasas}")
    print(f"Descartadas por tener un solo valor: {constantes}")
    print(f"Con rango o límite (_min/_max): {sorted(con_intervalo)}")
    print(
        f"Valores no numéricos convertidos a vacío: { {k: sorted(v) for k, v in no_interpretables.items()} }"
    )
    for fuente, frame in limpias.items():
        codigos = frame["codigo_producto"].dropna()
        repetidos = sorted(codigos[codigos.duplicated()].unique())
        print(
            f"{SALIDAS[fuente]}: {len(frame)} filas, {duplicados[fuente]} duplicadas eliminadas, "
            f"códigos repetidos: {repetidos}"
        )
    print(f"Emparejamiento grasas -> tec: {mapa['confianza'].value_counts().to_dict()}")
    print(
        f"productos_unificados.csv: {len(unificado)} filas, "
        f"{unificado['id_producto_grasas'].notna().sum()} grasas fusionadas con DATOS_TEC, "
        f"valores en conflicto: {conflictos.to_dict()}"
    )


if __name__ == "__main__":
    main()
