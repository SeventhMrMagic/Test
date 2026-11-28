"""Esquema común para las tres fuentes de productos.

Las tres tablas limpias comparten exactamente las mismas columnas, de modo
que pueden apilarse (pd.concat) o cruzarse sin renombrar nada.
"""

COLUMNAS_TEC = {
    "CodigoProducto": "codigo_producto",
    "Familia": "familia",
    "Aceite_Base": "aceite_base",
    "Espesante": "espesante",
    "Grado_ISO_VG": "grado_iso_vg",
    "Viscosidad_a_40°C_cSt": "viscosidad_40c_cst",
    "Viscosidad_a_100°C_cSt": "viscosidad_100c_cst",
    "Indice_de_Viscosidad": "indice_viscosidad",
    "Punto_de_Flama_°C": "punto_flama_c",
    "Punto_de_Congelamiento_°C": "punto_congelamiento_c",
    "Peso_Específico": "peso_especifico",
    "Grado_NLGI_Consistencia": "grado_nlgi",
    "Penetración_de_Cono_a_25°C_0.1mm": "penetracion_cono_25c_dmm",
    "Estabilidad_Mecánica_%": "estabilidad_mecanica_pct",
    "Viscosidad_del_Aceite_Base_a_40°C._cSt": "viscosidad_aceite_base_40c_cst",
    "Punto_de_Gota_°C": "punto_gota_c",
    "Resistencia_al_Lavado_por_Agua_a_80°C_%": "lavado_agua_80c_pct",
    "Factor_de_Velocidad": "factor_velocidad",
    "Desgaste_Cuatro_Bolas_mm": "desgaste_4bolas_mm",
    "Punto_de_Soldadura_Cuatro_Bolas_kgf": "soldadura_4bolas_kgf",
    "Carga_Timken_Ok_lb": "carga_timken_lb",
    "Corrosión_al_Cobre": "corrosion_cobre",
    "Registro_NSF": "registro_nsf",
    "Temperatura_de_Servicio_°C_min": "temp_servicio_min_c",
    "Temperatura_de_Servicio_°C_max": "temp_servicio_max_c",
    "Color": "color",
    "Textura": "textura",
    "Extrema_Presion_Valor": "pc_extrema_presion_kg",
}

COLUMNAS_GRASAS = {
    "idDatosGrasas": "id_origen",
    "codigoGrasa": "codigo_producto",
    "categoria": "familia",
    "Aceite Base": "aceite_base",
    "Espesante": "espesante",
    "Grado NLGI Consistencia": "grado_nlgi",
    "Viscosidad del Aceite Base a 40°C. cSt": "viscosidad_aceite_base_40c_cst",
    "Penetración de Cono a 25°C, 0.1mm": "penetracion_cono_25c_dmm",
    "Punto de Gota, °C": "punto_gota_c",
    "Estabilidad Mecánica, %": "estabilidad_mecanica_pct",
    "Punto de Soldadura Cuatro Bolas, kgf": "soldadura_4bolas_kgf",
    "Desgaste Cuatro Bolas, mm": "desgaste_4bolas_mm",
    "Indice de Carga-Desgaste": "indice_carga_desgaste",
    "Carga Timken Ok, lb": "carga_timken_lb",
    "Resistencia al Lavado por Agua a 80°C, %": "lavado_agua_80c_pct",
    "Corrion EMCOR": "corrosion_emcor",
    "Corrosión al Cobre": "corrosion_cobre",
    "Prueba FZG": "prueba_fzg",
    "Registro NSF": "registro_nsf",
    "Solidos Totales, %": "solidos_totales_pct",
    "Tamaño de Particula, µ": "tamano_particula_um",
    "Bombeabilidad": "bombeabilidad",
    "Clasificacion ISO 6743-9": "clasificacion_iso_6743_9",
    "Presion de Flujo a -30°C, mbar": "presion_flujo_m30c_mbar",
    "Separacion del Aceite, %": "separacion_aceite_pct",
    "Prevencion a la Corrosion": "prevencion_corrosion",
    "Estabilidad a la Oxidacion": "estabilidad_oxidacion",
    "Resistencia a la Humedad": "resistencia_humedad",
    "pH": "ph",
    "Factor de Torque": "factor_torque",
    "Viscosidad Dinámica a 25°C, cP": "viscosidad_dinamica_25c_cp",
    "Biodegradabilidad en 28 dias (> 60%)": "biodegradabilidad_28d",
    "Factor de Velocidad": "factor_velocidad",
    "Temperatura de Servicio °C, min": "temp_servicio_min_c",
    "Temperatura de Servicio °C, max": "temp_servicio_max_c",
    "subtitulo": "subtitulo",
    "descripcion": "descripcion",
    "beneficios": "beneficios",
    "aplicaciones": "aplicaciones",
    "color": "color",
    "textura": "textura",
}

# Tabla_Grasas usa el layout de DATOS_TEC más dos columnas propias.
# Su "Familia" es una descripción corta, por eso se guarda como subtítulo.
COLUMNAS_PDF = {
    **COLUMNAS_TEC,
    "Producto": "nombre_producto",
    "Fuente_PDF": "fuente_pdf",
    "Observaciones": "observaciones_pdf",
    "Familia": "subtitulo",
}

COLUMNAS_TEXTO = ["subtitulo", "descripcion", "beneficios", "aplicaciones"]

COLUMNAS_CATEGORICAS = [
    "familia",
    "aceite_base",
    "espesante",
    "corrosion_cobre",
    "color",
    "textura",
    "pc_color_visual_valor",
    "pc_inspeccion_visual_valor",
    "pc_deteccion_de_grumo_valor",
    "pc_textura_valor",
]

# Errores de captura detectados al revisar los valores únicos.
# None descarta valores imposibles: 42278 cSt para un aceite cuyo plan de
# calidad pide 10-20 cSt, y un punto de congelamiento de +155 °C.
CORRECCIONES_VALORES = {
    "penetracion_cono_25c_dmm": {"31 - 330": "310 - 330"},
    "viscosidad_40c_cst": {"42278": None},
    "punto_congelamiento_c": {"155": None},
}

# DATOS_TEC guarda NLGI 00 y 000 como 0; se recuperan con la penetración
# trabajada (00: 400-430, 000: 445-475). Se codifican como -1 y -2 para que
# la columna siga siendo numérica y ordenada (un CSV lee "00" como 0).
PENETRACION_NLGI_00 = 400
PENETRACION_NLGI_000 = 440
NLGI_00 = -1
NLGI_000 = -2

# Notas propias que se agregan a diccionario_limpio.csv.
NOTAS = {
    "grado_nlgi": "NLGI 00 = -1 y 000 = -2 (recuperados de la penetración).",
    "es_interlub": "True para productos de Interlub, False para la competencia (PDF).",
    "id_producto_grasas": (
        "Grasa de datos_grasas_Tec fusionada con este producto (emparejamiento de confianza alta)."
    ),
}

# Propiedades del plan de calidad en las que 0 no es físicamente posible
# y se usa como "sin especificar".
PREFIJOS_CERO_INVALIDO = (
    "pc_penetracion",
    "pc_viscosidad",
    "pc_punto_de",
    "pc_peso_especifico",
    "pc_indice_de_viscosidad",
)

# Valores que el plan de calidad usa como "sin límite superior".
CENTINELAS = [999, 9999, 99999, 999999]

HOMOLOGACION = {
    "aceite_base": {
        "semi-sintetico": "semisintético",
        "ester": "éster",
        "mineral refinado": "mineral",
        "mineral altamente refinado": "mineral",
        "altamente refinado": "mineral",
        "alta viscosidad, alto refino": "mineral",
        "aceite blanco (white oil)": "mineral usp",
    },
    "espesante": {
        "sulfonato de calcio": "complejo sulfonato de calcio",
        "sulfonato de calcio (complejo)": "complejo sulfonato de calcio",
        "complejo de aluminio - poliurea": "complejo de aluminio + poliurea",
        "silica": "sílica",
    },
    "corrosion_cobre": {"grado 1": "1"},
    "color": {
        "ambar": "ámbar",
        "ambar claro": "ámbar claro",
        "ambar ligero": "ámbar claro",
        "ambar cristalino": "ámbar cristalino",
        "ambar-verdoso": "ámbar verdoso",
        "ámbar anaranjada transparente": "ámbar",
        "amarillo ligero": "amarillo claro",
        "ligero verde": "verde claro",
        "gris metalico aluminio": "gris metálico",
        "gris metálico": "gris metálico",
        "gris obscuro": "gris oscuro",
        "gris/negro": "gris oscuro",
        "canela (tan)": "canela",
        "roja": "rojo",
        "color igual a": None,
    },
    "textura": {
        "suave adhesiva": "suave adherente",
        "viscosa adherente": "fluido viscoso adherente",
        "pegajosa": "adherente",
        "suave, grasosa": "suave",
        "fibra corta, muy flexible": "fibrosa",
        "ligera fibra": "fibrosa",
    },
}
HOMOLOGACION["pc_color_visual_valor"] = HOMOLOGACION["color"]
HOMOLOGACION["pc_textura_valor"] = HOMOLOGACION["textura"]

# DATOS_TEC usa categorías más generales que datos_grasas_Tec. La etiqueta
# fina se conserva en <columna>_detalle y la principal se lleva al
# vocabulario de DATOS_TEC. Las equivalencias salen de comparar productos
# con las mismas especificaciones en ambas tablas; falta confirmarlas con
# Interlub, sobre todo complejo de aluminio -> poliurea.
CATEGORIA_GENERAL = {
    "aceite_base": {
        "mineral ht": "mineral",
        "mineral hc": "mineral",
    },
    "espesante": {
        "complejo de aluminio": "poliurea",
        "complejo de aluminio + poliurea": "poliurea",
        "complejo de poliurea": "poliurea",
        "complejo de litio + disulfuro de molibdeno": "complejo de litio",
    },
}

# Columnas de identificación o texto que nunca se convierten a número.
COLUMNAS_NO_NUMERICAS = {
    "id_producto",
    "fuente",
    "codigo_producto",
    "nombre_producto",
    "fuente_pdf",
    "observaciones_pdf",
    "registro_nsf",
    "clasificacion_iso_6743_9",
    "corrosion_emcor",
    *(f"{columna}_detalle" for columna in CATEGORIA_GENERAL),
    *COLUMNAS_TEXTO,
    *COLUMNAS_CATEGORICAS,
}

# El prefijo "anti-" se une aparte (antidesgaste, anticorrosivo, ...).
CORRECCIONES_ORTOGRAFICAS = {
    "solidos": "sólidos",
    "comunmente": "comúnmente",
    "común-mente": "comúnmente",
    "excep-cionales": "excepcionales",
    "degaste": "desgaste",
    "microparticulas": "micropartículas",
    "acidas": "ácidas",
    "frio": "frío",
    "los engrane": "los engranes",
    "grasas universal": "grasa universal",
    "un grasa": "una grasa",
    "producto esta": "producto está",
    "esta elaborada": "está elaborada",
}

# Especificaciones usadas para emparejar datos_grasas_Tec con DATOS_TEC.
CLAVES_EMPAREJAMIENTO = [
    "grado_nlgi",
    "viscosidad_aceite_base_40c_cst",
    "temp_servicio_min_c",
    "temp_servicio_max_c",
    "soldadura_4bolas_kgf",
    "punto_gota_c",
    "penetracion_cono_25c_dmm",
    "estabilidad_mecanica_pct",
    "carga_timken_lb",
    "aceite_base",
    "espesante",
]
