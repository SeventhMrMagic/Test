# Test
Prueba para MA2003

## Limpieza de datos

Coloca en `data/raw/` los archivos `DATOS_TEC.csv`, `datos_grasas_Tec.csv`,
`Tabla_Grasas.xlsx` y `Diccionario_DATOS_TEC.xlsx`, y ejecuta:

```bash
uv run python scripts/limpiar_datos.py
```

Salidas en `data/processed/`:

| Archivo | Contenido |
|---|---|
| `productos_tec_limpio.csv` | Catálogo técnico de Interlub (341 grasas y aceites) |
| `grasas_tec_limpio.csv` | Grasas de Interlub con descripciones (51) |
| `grasas_pdf_limpio.csv` | Grasas de la competencia extraídas de los PDF (14) |
| `plan_calidad_limpio.csv` | Columnas del plan de calidad, no relevantes para recomendar |
| `diccionario_limpio.csv` | Origen, relevancia, sección y notas de cada columna |
| `mapa_grasas_tec.csv` | Emparejamiento propuesto entre `grasas_tec` y `productos_tec` |

Las tres tablas de productos tienen las mismas columnas y una llave única
`id_producto`, así que se pueden apilar directamente:

```python
productos = pd.concat([tec, grasas, pdf], ignore_index=True)
```

`datos_grasas_Tec` y `DATOS_TEC` no comparten código de producto.
`mapa_grasas_tec.csv` propone la correspondencia comparando especificaciones;
las filas con confianza `media` o `baja` deben revisarse antes de unirlas.

Los nombres de columnas y equivalencias de categorías están en
`scripts/esquema.py`.
