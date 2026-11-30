from pathlib import Path

import numpy as np
import pandas as pd

COLS = [
    "CodigoProducto", "Familia", "Aceite_Base", "Carga_Timken_Ok_lb", "Corrosión_al_Cobre",
    "Desgaste_Cuatro_Bolas_mm", "Espesante", "Estabilidad_Mecánica_%", "Factor_de_Velocidad",
    "Grado_ISO_VG", "Grado_NLGI_Consistencia", "Indice_de_Viscosidad",
    "Penetración_de_Cono_a_25°C_0.1mm", "Peso_Específico", "Punto_de_Congelamiento_°C",
    "Punto_de_Flama_°C", "Punto_de_Gota_°C", "Punto_de_Soldadura_Cuatro_Bolas_kgf", "Registro_NSF",
    "Resistencia_al_Lavado_por_Agua_a_80°C_%", "Temperatura_de_Servicio_°C_max",
    "Temperatura_de_Servicio_°C_min", "Viscosidad_a_100°C_cSt", "Viscosidad_a_40°C_cSt",
    "Viscosidad_del_Aceite_Base_a_40°C._cSt", "Color", "Textura",
]
VARS = [
    "Color_Numerico", "Estabilidad_Mecanica", "Indice_de_Viscosidad", "Lavado_por_Agua",
    "Penetracion_1_10", "Penetracion_a_10_000", "Penetracion_a_60", "Peso_Especifico",
    "Punto_de_Flama", "Punto_de_Gota", "Punto_de_Ignicion", "TAN_MG_KOH_G", "Viscosidad_100_C",
    "Viscosidad_40_C",
]
COLS += [f"{v}_{s}" for s in ("Min", "Max", "Estandar") for v in VARS]
COLS += [
    "Color_Visual_Valor", "Deteccion_de_Grumo_Valor", "Extrema_Presion_Valor", "Grado_ISO_VG_Valor",
    "Grado_NLGI_Valor", "Inspeccion_Visual_Valor", "Textura_Valor",
]

FAM = [
    ("Grasa grado alimenticio H1 – sulfonato de calcio complejo", "Sulfonato de calcio complejo",
     "Aceite blanco", 310, 160, -20, ["Canela", "Blanco"], True, 0.55),
    ("Grasa grado alimenticio H1 – complejo de aluminio", "Complejo de aluminio",
     "Sintético PAO", 255, 150, -30, ["Blanco", "Natural"], True, 0.4),
    ("Grasa EP – complejo de litio", "Complejo de litio", "Mineral", 260, 177, -30,
     ["Azul", "Rojo", "Ámbar"], False, 0.45),
    ("Grasa EP – complejo de litio con MoS₂", "Complejo de litio + MoS₂", "Mineral", 260, 177, -30,
     ["Gris/negro"], False, 0.43),
    ("Grasa EP – sulfonato de calcio reforzada", "Sulfonato de calcio complejo", "Mineral", 310, 180,
     -20, ["Ámbar", "Verde"], False, 0.33),
    ("Grasa alta temperatura – poliurea", "Poliurea", "Sintético PAO", 270, 200, -40,
     ["Verde", "Azul"], False, 0.5),
    ("Grasa para cadenas – arcilla bentonita", "Arcilla bentonita", "Sintético éster", 300, 220, -10,
     ["Café", "Canela"], False, 0.6),
    ("Grasa multipropósito – litio", "Litio", "Mineral", 190, 120, -20, ["Ámbar", "Rojo"], False, 0.6),
]
PEN = {0: 370, 1: 325, 2: 280, 3: 235}
TEX = ["Suave, mantecosa", "Pegajosa", "Fibra corta", "Suave, grasosa"]


def fila(r, i):
    f = FAM[i % len(FAM)]
    nom, esp, base, gota, tmax, tmin, colores, h1, desg = f
    nlgi = int(r.choice([0, 1, 1, 2, 2, 2, 3]))
    v40 = float(r.choice([68, 100, 150, 220, 220, 320, 460]))
    v40 *= r.uniform(0.94, 1.06)
    iv = r.normal(150 if "Sint" in base else 98, 8)
    pen = PEN[nlgi] + r.normal(0, 6)
    pg = gota + r.normal(0, 12) + (nlgi - 1.5) * 6
    sold = float(r.choice([250, 315, 400, 500, 620])) if "EP" in nom or h1 else float(r.choice([160, 200]))
    x = {c: np.nan for c in COLS}
    x.update({
        "CodigoProducto": 910000 + i * 7,
        "Familia": nom,
        "Aceite_Base": base,
        "Espesante": esp,
        "Grado_NLGI_Consistencia": nlgi,
        "Grado_NLGI_Valor": nlgi,
        "Grado_ISO_VG": round(v40 / 10) * 10,
        "Grado_ISO_VG_Valor": round(v40 / 10) * 10,
        "Viscosidad_a_40°C_cSt": round(v40, 1),
        "Viscosidad_40_C_Estandar": round(v40, 1),
        "Viscosidad_a_100°C_cSt": round(v40 ** 0.62 * 0.71 * (1 + (iv - 100) / 400), 1),
        "Indice_de_Viscosidad": round(iv),
        "Indice_de_Viscosidad_Estandar": round(iv),
        "Penetración_de_Cono_a_25°C_0.1mm": round(pen),
        "Penetracion_a_60_Estandar": round(pen),
        "Punto_de_Gota_°C": round(pg),
        "Punto_de_Gota_Estandar": round(pg),
        "Temperatura_de_Servicio_°C_max": round(tmax + (pg - gota) * 0.5, -1),
        "Temperatura_de_Servicio_°C_min": tmin,
        "Punto_de_Soldadura_Cuatro_Bolas_kgf": sold,
        "Desgaste_Cuatro_Bolas_mm": round(desg + r.normal(0, 0.03), 2),
        "Carga_Timken_Ok_lb": float(r.choice([40, 50, 60, 65])) if sold >= 315 else np.nan,
        "Corrosión_al_Cobre": str(r.choice(["1a", "1b"])),
        "Registro_NSF": "Sí – H1" if h1 else "No",
        "Color": str(r.choice(colores)),
        "Textura": str(r.choice(TEX)),
        "Extrema_Presion_Valor": "Sí (EP)" if sold >= 315 else "No",
        "Punto_de_Flama_°C": round(r.normal(230, 15)),
        "Punto_de_Flama_Estandar": np.nan,
        "Resistencia_al_Lavado_por_Agua_a_80°C_%": round(abs(r.normal(4, 2)), 1),
        "Peso_Específico": round(r.normal(0.92, 0.02), 2),
    })
    x["Color_Visual_Valor"] = x["Color"]
    x["Textura_Valor"] = x["Textura"]
    x["Lavado_por_Agua_Estandar"] = x["Resistencia_al_Lavado_por_Agua_a_80°C_%"]
    x["Punto_de_Flama_Estandar"] = x["Punto_de_Flama_°C"]
    x["Viscosidad_100_C_Estandar"] = x["Viscosidad_a_100°C_cSt"]
    x["Viscosidad_del_Aceite_Base_a_40°C._cSt"] = x["Viscosidad_a_40°C_cSt"]
    if r.random() < 0.15:
        x["Penetración_de_Cono_a_25°C_0.1mm"] = f"{PEN[nlgi] - 15}–{PEN[nlgi] + 15}"
    if pg > 300 and r.random() < 0.5:
        x["Punto_de_Gota_°C"] = ">300"
    return x


FALTA = {
    "Carga_Timken_Ok_lb": 0.3, "Indice_de_Viscosidad": 0.25, "Viscosidad_a_100°C_cSt": 0.25,
    "Punto_de_Flama_°C": 0.35, "Resistencia_al_Lavado_por_Agua_a_80°C_%": 0.7,
    "Peso_Específico": 0.85, "Desgaste_Cuatro_Bolas_mm": 0.15, "Textura": 0.2,
    "Punto_de_Soldadura_Cuatro_Bolas_kgf": 0.08, "Punto_de_Gota_°C": 0.1,
}


def crear(n=60, semilla=7):
    r = np.random.default_rng(semilla)
    d = pd.DataFrame([fila(r, i) for i in range(n)], columns=COLS)
    for c, p in FALTA.items():
        d.loc[r.random(n) < p, c] = np.nan
    return d


if __name__ == "__main__":
    p = Path("data/catalogo_demo.csv")
    p.parent.mkdir(exist_ok=True)
    crear().to_csv(p, index=False)
