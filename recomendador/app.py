import io

import lector_pdf
import motor
import pandas as pd
from flask import Flask, jsonify, render_template, request, send_file
from openpyxl.styles import Alignment, Font, PatternFill

app = Flask(__name__)

COLS_TOP = ["Posición", "Código", "Familia", "Similitud distancia", "Coseno", "Texto", "Ajustes", "No cumple"]
ETIQUETAS = {p[0]: p[1] for p in motor.PROPS}
COLS_AJ = ["Código", "Propiedad", "Actual", "Pedido", "Unidad", "Estado"]


def formato(ws):
    rojo = PatternFill("solid", fgColor="C8102E")
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = rojo
        c.alignment = Alignment(vertical="center")
    ws.row_dimensions[1].height = 22
    ws.freeze_panes = "A2"
    if ws.max_row > 1:
        ws.auto_filter.ref = ws.dimensions
    for col in ws.columns:
        largo = max(len(str(c.value)) if c.value is not None else 0 for c in col)
        ws.column_dimensions[col[0].column_letter].width = min(max(largo + 3, 10), 60)
        if col[0].value in ("Similitud distancia", "Coseno", "Texto"):
            for c in col[1:]:
                c.number_format = "0.000"


@app.errorhandler(Exception)
def fallo(e):
    msg = str(e) if isinstance(e, ValueError) else "No se pudo completar la operación."
    return jsonify({"error": msg}), 400


@app.get("/")
def inicio():
    return render_template("index.html")


@app.get("/api/props")
def props():
    return jsonify([{"k": p[0], "etiqueta": p[1], "unidad": p[3], "tipo": p[4], "dir": p[5], "grupo": p[6]}
                    for p in motor.PROPS])


@app.get("/api/consultas")
def consultas():
    return jsonify(motor.consultas())


@app.get("/api/catalogo")
def catalogo():
    r = motor.resumen()
    f, _ = motor.catalogo()
    r["opciones"] = {k: sorted(f[k].dropna().unique().tolist()) for k in motor.P if k not in motor.NUM}
    return jsonify(r)


@app.post("/api/pdf")
def pdf():
    a = request.files.get("pdf")
    if not a:
        raise ValueError("Adjunta un PDF.")
    try:
        return jsonify(lector_pdf.leer_pdf(io.BytesIO(a.read())))
    except Exception as e:
        raise ValueError("No se pudo leer el archivo como PDF.") from e


@app.post("/api/recomendar")
def recomendar():
    b = request.get_json(force=True)
    r = motor.recomendar(b.get("valores", {}), b.get("obligatorias", []), b.get("pesos", {}),
                         b.get("metodo", "distancia"), b.get("orden", "similitud"), texto=b.get("texto", ""))
    if r["items"]:
        r["regresion"] = motor.estimar(r["items"][0], b.get("valores", {}))
    return jsonify(r)


@app.post("/api/estimar")
def estimar():
    b = request.get_json(force=True)
    return jsonify(motor.estimar(b["item"], b.get("valores", {})))


@app.post("/api/excel")
def excel():
    b = request.get_json(force=True)
    r = motor.recomendar(b.get("valores", {}), b.get("obligatorias", []), b.get("pesos", {}),
                         b.get("metodo", "distancia"), b.get("orden", "similitud"), texto=b.get("texto", ""))
    top = pd.DataFrame([{
        "Posición": i + 1, "Código": x["codigo"], "Familia": x["familia"],
        "Similitud distancia": x["distancia"], "Coseno": x["coseno"], "Texto": x["texto"],
        "Ajustes": sum(a["estado"] == "ajuste" for a in x["ajustes"]),
        "No cumple": ", ".join(ETIQUETAS[k] for k in x["incumple"]),
    } for i, x in enumerate(r["items"])], columns=COLS_TOP)
    aj = pd.DataFrame([{"Código": x["codigo"], "Propiedad": a["etiqueta"], "Actual": a["actual"],
                        "Pedido": a["pedido"], "Unidad": a["unidad"], "Estado": a["estado"]}
                       for x in r["items"] for a in x["ajustes"]], columns=COLS_AJ)
    buf = io.BytesIO()
    with pd.ExcelWriter(buf, engine="openpyxl") as w:
        top.to_excel(w, sheet_name="Recomendaciones", index=False)
        aj.to_excel(w, sheet_name="Ajustes", index=False)
        for ws in w.sheets.values():
            formato(ws)
    buf.seek(0)
    return send_file(buf, download_name="recomendaciones_interlub.xlsx", as_attachment=True)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000)
