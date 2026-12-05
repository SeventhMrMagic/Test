# Recomendador de grasas Interlub

Reto de MA2003B. Dada la ficha técnica de una grasa de la competencia, el
sistema recomienda al menos 5 grasas del catálogo de Interlub, indica qué
propiedades habría que ajustar en cada una y estima con una regresión lineal
el punto de gota después del ajuste.

| Carpeta | Contenido |
|---|---|
| [`recomendador/`](recomendador/) | Motor, lector de PDF, app Flask y métricas; instrucciones en su README |
| [`scripts/`](scripts/) | Limpieza y unificación de las fuentes, cifrado de datos con DVC + age |
| [`docs/`](docs/) | Registro de decisiones del motor con su efecto en las métricas |
| `notebooks/` | Exploración inicial |
| `data/` | Datos de Interlub, cifrados; en el repositorio solo hay punteros de DVC |

Los datos son confidenciales. Para correr la app sin ellos, `recomendador/`
trae un catálogo simulado.

## Limpieza de datos

Coloca en `data/raw/` los archivos `DATOS_TEC.csv`, `datos_grasas_Tec.csv`,
`Tabla_Grasas.xlsx` y `Diccionario_DATOS_TEC.xlsx`, y ejecuta:

```bash
uv run python scripts/limpiar_datos.py
```

Salidas en `data/processed/`:

| Archivo | Contenido |
|---|---|
| `productos_unificados.csv` | **Base unida**: las tres fuentes en una tabla (373 productos) |
| `productos_tec_limpio.csv` | Catálogo técnico de Interlub (341 grasas y aceites) |
| `grasas_tec_limpio.csv` | Grasas de Interlub con descripciones (51) |
| `grasas_pdf_limpio.csv` | Grasas de la competencia extraídas de los PDF (14) |
| `plan_calidad_limpio.csv` | Columnas del plan de calidad, no relevantes para recomendar |
| `diccionario_limpio.csv` | Origen, relevancia, sección y notas de cada columna |
| `mapa_grasas_tec.csv` | Emparejamiento propuesto entre `grasas_tec` y `productos_tec` |

### Base unida

`datos_grasas_Tec` y `DATOS_TEC` no comparten código de producto, así que
`mapa_grasas_tec.csv` propone la correspondencia comparando especificaciones.
En `productos_unificados.csv`:

- Las 33 grasas con confianza `alta` se fusionan con su producto de
  DATOS_TEC: se conservan sus valores y se agregan las descripciones
  (`id_producto_grasas` indica con qué grasa se fusionó).
- Las otras 18 grasas quedan como filas propias; algunas podrían ser el
  mismo producto que uno de DATOS_TEC y conviene revisarlas.
- `es_interlub` distingue los productos de Interlub de los de la competencia.
- `grado_nlgi` es numérico: NLGI 00 = -1 y 000 = -2.

Para leerla sin perder los códigos:

```python
productos = pd.read_csv(
    "data/processed/productos_unificados.csv",
    dtype={"codigo_producto": str, "registro_nsf": str},
)
```

Los nombres de columnas y equivalencias de categorías están en
`scripts/esquema.py`.
