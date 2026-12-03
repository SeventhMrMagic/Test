"""Resultados para el informe: top 5 de cada ficha de la competencia y métricas de evaluación.

Uso: uv run python recomendador/reporte.py
Escribe data/processed/resultados_recomendador.xlsx (no se versiona: contiene datos de Interlub).
"""

import motor
import numpy as np
import pandas as pd
from app import formato

SALIDA = motor.RAIZ.parent / "data" / "processed" / "resultados_recomendador.xlsx"
METODOS = ("coseno", "distancia")
K = 5
# Prueba de recuperación: cada grasa se busca con una ficha incompleta y con ruido.
OCULTAS = 0.3
RUIDO = 0.05
CONTINUAS = ["pen", "gota", "tmax", "tmin", "v40", "sold", "desg", "timken", "lavado"]


def top(q, metodo):
    """Top 5 con los mismos filtros por defecto que la interfaz."""
    return motor.recomendar(q, oblig=motor.obligatorias(q), metodo=metodo, n=K)["items"][:K]


def resultados():
    """Top 5 por coseno, ajustes y punto de gota estimado para cada ficha de la competencia."""
    filas, ajustes, gota = [], [], []
    for c in motor.consultas():
        items = top(c["valores"], "distancia")
        texto = motor.similitud_texto(c["texto"], [x["fila"] for x in items])
        for lugar, (x, s) in enumerate(zip(items, texto), 1):
            filas.append({
                "Ficha": c["nombre"], "Lugar": lugar, "Código": x["codigo"], "Descripción": x["familia"],
                "Coseno": x["coseno"], "Similitud distancia": x["distancia"], "Texto (opcional)": s,
                "Ajustes": sum(a["estado"] == "ajuste" for a in x["ajustes"]),
                "No cumple": ", ".join(motor.P[k][1] for k in x["incumple"]),
            })
            ajustes += [{"Ficha": c["nombre"], "Código": x["codigo"], "Propiedad": a["etiqueta"],
                         "Actual": a["actual"], "Pedido": a["pedido"], "Unidad": a["unidad"], "Estado": a["estado"]}
                        for a in x["ajustes"]]
        e = motor.estimar(items[0], c["valores"])
        gota.append({"Ficha": c["nombre"], "Código": items[0]["codigo"], "Gota actual °C": e["actual"],
                     "Gota estimada °C": e["estimado"], "Cambio °C": e["delta"]})
    return pd.DataFrame(filas), pd.DataFrame(ajustes), pd.DataFrame(gota)


def recuperacion(metodo, ocultas=OCULTAS, ruido=RUIDO, semilla=0):
    """Fracción de grasas que el recomendador encuentra en el lugar 1 y en el top 5.

    Cada grasa del catálogo se usa como consulta, sin una parte de sus propiedades
    y con ruido en las numéricas, como una ficha real incompleta. Las grasas con
    especificaciones idénticas cuentan como acierto.
    """
    f, _ = motor.catalogo()
    rng = np.random.default_rng(semilla)
    firma = f[list(motor.P)].apply(lambda r: "|".join(map(str, r)), axis=1)
    en1 = en5 = 0
    for i in f.index:
        q = {k: f.at[i, k] for k in motor.P if not pd.isna(f.at[i, k])}
        quitar = set(rng.choice(list(q), size=int(len(q) * ocultas), replace=False))
        q = {k: float(np.clip(v * (1 + rng.uniform(-ruido, ruido)), *motor.RANGOS[k])) if k in CONTINUAS else v
             for k, v in q.items() if k not in quitar}
        aciertos = set(f.index[firma == firma[i]])
        filas = [x["fila"] for x in top(q, metodo)]
        en1 += filas[0] in aciertos
        en5 += bool(aciertos & set(filas))
    return en1 / len(f), en5 / len(f)


def relevante(x, q, factor=1 + motor.TOL):
    """Grasa con NLGI a un grado o menos y viscosidad del aceite base dentro de factor.

    factor 1.1 es el mismo grado ISO VG (±10 %); 1.6 admite el grado vecino, porque
    cada grado es ~1.5 veces el anterior. El espesante no cuenta aquí: es filtro
    obligatorio, así que siempre coincide.
    """
    v = x["valores"]
    if q.get("nlgi") is not None and v["nlgi"] is not None and abs(v["nlgi"] - q["nlgi"]) > 1:
        return False
    return q.get("v40") is None or v["v40"] is None or 1 / factor <= v["v40"] / q["v40"] <= factor


def precision(metodo, factor=1 + motor.TOL):
    """Precisión@5 promedio en las fichas de la competencia según relevante()."""
    p = [np.mean([relevante(x, c["valores"], factor) for x in top(c["valores"], metodo)]) for c in motor.consultas()]
    return float(np.mean(p))


def concordancia():
    """Grasas en común entre el top 5 por coseno y por distancia, en promedio."""
    comunes = []
    for c in motor.consultas():
        a, b = ({x["fila"] for x in top(c["valores"], m)} for m in METODOS)
        comunes.append(len(a & b) / K)
    return float(np.mean(comunes))


def reproducible():
    """Dos corridas con la misma ficha dan el mismo ranking."""
    c = motor.consultas()[0]["valores"]
    return all([x["fila"] for x in top(c, m)] == [x["fila"] for x in top(c, m)] for m in METODOS)


def evaluacion():
    rec = {m: recuperacion(m) for m in METODOS}
    dif = {m: recuperacion(m, ocultas=0.5, ruido=0.10) for m in METODOS}
    pre = {m: precision(m) for m in METODOS}
    vecino = {m: precision(m, factor=1.6) for m in METODOS}
    reg = motor.modelo()
    return pd.DataFrame([
        {"Métrica": "Recuperación lugar 1", "Coseno": rec["coseno"][0], "Distancia": rec["distancia"][0],
         "Qué mide": "Grasa buscada sin 30 % de sus datos y ±5 % de ruido, encontrada en el lugar 1"},
        {"Métrica": "Recuperación top 5", "Coseno": rec["coseno"][1], "Distancia": rec["distancia"][1],
         "Qué mide": "La misma prueba, encontrada en el top 5"},
        {"Métrica": "Recuperación lugar 1 (difícil)", "Coseno": dif["coseno"][0], "Distancia": dif["distancia"][0],
         "Qué mide": "Sin 50 % de sus datos y ±10 % de ruido"},
        {"Métrica": "Recuperación top 5 (difícil)", "Coseno": dif["coseno"][1], "Distancia": dif["distancia"][1],
         "Qué mide": "La misma prueba difícil, en el top 5"},
        {"Métrica": "Precisión@5 competencia", "Coseno": pre["coseno"], "Distancia": pre["distancia"],
         "Qué mide": "Top 5 con NLGI a un grado o menos y el mismo grado ISO VG (±10 %)"},
        {"Métrica": "Precisión@5 (ISO VG vecino)", "Coseno": vecino["coseno"], "Distancia": vecino["distancia"],
         "Qué mide": "Igual, pero admite el grado ISO VG de al lado"},
        {"Métrica": "Concordancia coseno-distancia", "Coseno": concordancia(), "Distancia": None,
         "Qué mide": "Grasas en común entre ambos top 5"},
        {"Métrica": "Reproducible", "Coseno": float(reproducible()), "Distancia": None,
         "Qué mide": "Misma ficha, mismo ranking (1 = sí)"},
        {"Métrica": "R² ajustado regresión", "Coseno": reg["r2a"], "Distancia": None,
         "Qué mide": f"Punto de gota con {reg['n']} grasas"},
    ])


def main():
    top5, ajustes, gota = resultados()
    ev = evaluacion()
    with pd.ExcelWriter(SALIDA, engine="openpyxl") as w:
        for nombre, d in [("Top 5", top5), ("Ajustes", ajustes), ("Punto de gota", gota), ("Evaluación", ev)]:
            d.to_excel(w, sheet_name=nombre, index=False)
        for ws in w.sheets.values():
            formato(ws)
    print(ev.drop(columns="Qué mide").round(3).to_string(index=False))
    print(f"\n{SALIDA}")


if __name__ == "__main__":
    main()
