# Decisiones del recomendador

Registro de los cambios al motor de `recomendador/` (diciembre 2026), por qué se hicieron y qué efecto tuvieron en las métricas de `reporte.py`. Si algún cambio hay que revertirlo, aquí está el valor anterior.

## Cambios

| # | Cambio | Antes | Ahora | Dónde |
|---|---|---|---|---|
| 1 | Complejo de aluminio es su propia categoría | Se agrupaba con poliurea | `complejo de aluminio` | `motor.ESPESANTES`, columna `espesante_detalle` |
| 2 | El espesante es filtro obligatorio por defecto | Solo H1 se fijaba | Espesante (si el catálogo lo tiene) y H1 | `motor.obligatorias`, `app.js` → `cargar` |
| 3 | Peso base de la viscosidad | 1 | 4 | `motor.PESOS_BASE` |
| 4 | Peso base de NLGI y penetración | 1 cada una | 0.5 cada una | `motor.PESOS_BASE` |
| 5 | Viscosidad en escala logarítmica | Lineal | log10 | `motor.LOGARITMICAS`, `motor.escala` |
| 6 | Propiedad sin dato en la distancia | Se imputaba la media (z = 0) | Cuenta como 1 desviación estándar | `motor.FALTANTE`, `motor.distancia` |
| 7 | Definición de "relevante" en Precisión@5 | Mismo espesante, NLGI ±1, v40 ±10 % | NLGI ±1, v40 ±10 % (el espesante ya es filtro); se agrega la variante con el grado ISO VG vecino | `reporte.relevante` |
| 8 | Método por defecto | Coseno | Distancia; el coseno sigue disponible | `motor.recomendar`, `app.py`, `app.js`, `index.html`, hoja Top 5 de `reporte.py` |
| 9 | Mínimo de 5 recomendaciones | Si los candados dejaban menos de 5, se mostraban menos (o ninguna) | Se completa hasta 5 con las más cercanas que no cumplen, marcadas con lo que incumplen | `motor.MINIMO`, `motor.recomendar` (`incumple`, `relleno`), tarjetas y columna "No cumple" del Excel |
| 10 | Valores imposibles | Se usaban tal cual (7 grasas de bentonita con temperatura máxima de 1000 a 1400 °C) | Fuera de `RANGOS` cuentan como faltante en el catálogo; en una consulta se rechazan con un mensaje | `motor.RANGOS`, `motor.catalogo`, `motor.limpio` |
| 11 | Estimación del punto de gota | Llevaba a lo pedido todas las propiedades distintas, aunque ya cumplieran | Solo cambia las que no cumplen | `motor.estimar` |

El peso que el usuario elige en la interfaz (×1 a ×3) multiplica al peso base.

### Por qué

1. **Complejo de aluminio.** En la tabla de compatibilidad de Mobil, el complejo de aluminio es incompatible con la poliurea inestable al corte y está en el límite con la estable. No pueden ser la misma categoría si el espesante funciona como filtro. `scripts/esquema.py` todavía los agrupa como poliurea, para no divergir del PR de limpieza. El recomendador lee `espesante_detalle`, que conserva el nombre original.
2. **Espesante obligatorio.** Mezclar espesantes incompatibles ablanda la grasa o la hace escurrir. Por eso las guías de compatibilidad lo tratan como requisito y no como una preferencia. El usuario puede quitar el candado en la interfaz.
3. **Viscosidad ×4.** Noria y Machinery Lubrication ponen la viscosidad del aceite base como el primer criterio. Con ×2, las propiedades de desempeño (soldadura, desgaste, Timken) todavía decidían el ranking.

   | Peso viscosidad | Precisión@5 coseno | Precisión@5 distancia | Concordancia |
   |---|---|---|---|
   | ×2 | 0.19 | 0.36 | — |
   | ×4 | 0.23 | 0.43 | 0.63 |
   | ×6 | 0.26 | 0.45 | 0.57 |

   Barrido hecho antes del cambio 6. Se eligió ×4 porque ×6 casi no mejora y el coseno y la distancia empiezan a dejar de coincidir.
4. **NLGI y penetración a la mitad.** El grado NLGI se define a partir de la penetración trabajada (ASTM D217; r = −0.98 en el catálogo). Con peso 1 cada una, la consistencia contaba doble.
5. **Escala logarítmica.** Los grados ISO VG forman una serie geométrica (22, 32, 46, 68, 100…, cada uno ~1.5 veces el anterior). En escala lineal, de 22 a 3200 cSt, 220 y 400 cSt quedaban casi iguales tras estandarizar. Subir el peso de la viscosidad no tenía efecto.
6. **Faltantes como 1 desviación.** El 51 % de las grasas no tiene desgaste y el 27 % no tiene lavado por agua; las demás propiedades numéricas tienen más de 90 % de datos. Al imputar la media, una grasa sin dato quedaba lejos cuando la ficha pedía un valor alejado del promedio. Por ejemplo, Cogelsa pide 0.31 mm de desgaste: la grasa de 460 cSt sin dato perdía contra una de 1000 cSt que sí lo tenía. Contar el faltante como 1 desviación es la misma regla que ya se usa en las categorías, donde una categoría distinta suma 1. El coseno no cambia: con la matriz estandarizada, un faltante sigue valiendo 0.

   | Faltante cuenta como | Precisión@5 distancia | Recuperación lugar 1 | Recuperación difícil |
   |---|---|---|---|
   | Media (antes) | 0.43 | 0.94 | 0.74 |
   | 0.5 desviaciones | 0.55 | 0.94 | 0.75 |
   | 1 desviación (ahora) | 0.62 | 0.94 | 0.76 |

8. **Distancia por defecto.** Con los cambios anteriores, la distancia daba 0.62 de Precisión@5 contra 0.23 del coseno (0.86 contra 0.46 con el grado vecino), antes del relleno, y la recuperación es igual o mejor. El coseno queda como segunda opinión en la interfaz.
9. **Mínimo de 5.** El reto pide al menos 5 recomendaciones, pero el catálogo tiene solo 3 grasas de sulfonato de calcio H1 y 1 de complejo de aluminio H1. Las grasas que cumplen los candados siempre van primero; el relleno solo aparece cuando faltan y la tarjeta dice qué candado no cumple (por ejemplo, "No cumple: NSF"), para que el vendedor no lo ofrezca sin revisar.
10. **Valores imposibles.** Siete grasas de bentonita traen 1000, 1200 y 1400 °C de temperatura máxima, probablemente 100, 120 y 140 escritos ×10. Con ellas la desviación estándar de la temperatura máxima era 171 °C en vez de 28, así que esa propiedad casi no contaba para ninguna grasa. No se corrige el valor (no sabemos el real); se trata como faltante. Los rangos son los mismos que usa el lector de PDF. Conviene corregir el dato en la limpieza.
11. **Estimación del punto de gota.** Para una grasa con 190 °C cuando se pide un mínimo de 180, la estimación la bajaba a 180 y restaba punto de gota. Ahora solo se ajustan las propiedades que la grasa no cumple, las mismas de la lista de ajustes.

## Métricas

Salida de `uv run python recomendador/reporte.py`.

| Métrica | Antes, coseno | Antes, distancia | Ahora, coseno | Ahora, distancia |
|---|---|---|---|---|
| Recuperación lugar 1 | — | — | 0.946 | 0.950 |
| Recuperación top 5 | — | — | 1.000 | 1.000 |
| Recuperación lugar 1 (difícil) | — | — | 0.723 | 0.736 |
| Recuperación top 5 (difícil) | — | — | 0.992 | 0.996 |
| Precisión@5 (mismo ISO VG) | 0.13 | 0.14 | 0.200 | 0.529 |
| Precisión@5 (ISO VG vecino) | — | — | 0.457 | 0.829 |
| Concordancia coseno-distancia | 0.71 | | 0.300 | |
| Reproducible | 1 | | 1 | |
| R² ajustado regresión (punto de gota) | 0.489 | | 0.519 | |

"Ahora" incluye los cambios 9 y 10. Con el relleno, ANDEROL se mide sobre 5 grasas, 2 de ellas sin H1 (0.62 → 0.60). Al quitar las temperaturas imposibles, la temperatura máxima vuelve a pesar en la distancia y compite con la viscosidad, que es lo único que mide la precisión (0.60 → 0.53). La regresión mejora porque esos 7 valores ya no la distorsionan. "Antes" es el motor sin pesos base, sin filtro de espesante y en escala lineal. La recuperación difícil se agregó después, por eso no tiene valor previo.

### Lectura de los números

- **La recuperación es alta en ambos métodos.** Si la grasa existe en el catálogo, se encuentra aunque falte la mitad de la ficha.
- **La precisión con el mismo ISO VG es baja por causas conocidas:**
  - El catálogo no siempre tiene la combinación pedida. Por ejemplo, solo hay 3 grasas de sulfonato de calcio H1 (ver Limitaciones).
  - ±10 % es exactamente el ancho de un grado ISO VG. Una grasa de 150 o 320 cSt para una ficha de 220 cuenta como fallo, aunque en la práctica se ofrezca como alternativa.

  Por eso se reporta también la precisión que admite el grado vecino.
- **El coseno queda muy por debajo de la distancia.** El coseno compara la dirección del vector y no la magnitud. Una grasa sin datos queda en el origen y no se penaliza, y dos grasas con el mismo patrón pero distinta escala se ven iguales. Se probó un coseno que solo usa las propiedades que ambas grasas tienen: llegó a 0.22, sin mejora real.
- **La concordancia bajó de 0.63 a 0.30.** La causa principal es el cambio 6, que solo afecta a la distancia. Los dos métodos ahora ordenan distinto las grasas con datos incompletos.

## Fuentes

- Mobil, *Grease compatibility* (tabla de compatibilidad de espesantes) y *Dropping point vs. maximum operating temperature*, en mobil.com, technical topics.
- Machinery Lubrication, artículos 798, 30674 y 30727: selección de grasa, prioridad de la viscosidad del aceite base y margen entre punto de gota y temperatura de servicio.
- Noria, orden de selección: viscosidad del aceite base, tipo de aceite base y aditivos, NLGI y espesante, desempeño.
- Anton Paar Wiki, *ISO VG*: cada grado cubre ±10 % de su valor nominal.
- STLE, TLT de febrero y mayo de 2023: compatibilidad y selección de espesantes.
- Fuchs, SKF (tabla de selección de grasas), Lubes'n'Greases.
- Normas ASTM:
  - D217: penetración y NLGI. Rangos de penetración por grado: 000 445–475, 00 400–430, 0 355–385, 1 310–340, 2 265–295, 3 220–250, 4 175–205, 5 130–160, 6 85–115.
  - D2596: soldadura cuatro bolas.
  - D2266: desgaste cuatro bolas.
  - D2509: Timken.
  - D1264: lavado por agua.

### Otros hallazgos que no cambiaron el motor

- El punto de gota predice mal la temperatura máxima de servicio. Mobil sugiere un margen de unos 55 °C. Por eso la regresión estima punto de gota y no temperatura máxima.
- El lavado por agua a 38 °C y a 79 °C no es comparable. El catálogo no siempre indica la temperatura.
- Temperatura mínima típica según el aceite base: mineral −20 a −30 °C, PAO −40 a −50 °C, éster cerca de −40 °C.
- Rangos válidos que usa el lector de PDF: soldadura 100–800 kgf, Timken 10–100 lb, v40 10–3200 cSt (`lector_pdf.RANGOS`, un poco más amplios).
- No hay tolerancias publicadas para las demás propiedades. Solo la viscosidad (±10 %, ISO VG) tiene una base de norma.

## Limitaciones

- **Pocas grasas H1 por espesante.** Hay 3 de sulfonato de calcio y 1 de complejo de aluminio. Con espesante y H1 fijados, ANDEROL FGCS-2 recibe 3 que cumplen y 2 de relleno sin H1 (cambio 9).
- **Ajuste con datos de prueba.** Los pesos se ajustaron con las mismas 14 fichas con las que se mide la precisión, así que la precisión está algo inflada. La recuperación no depende de esas fichas.
- **Lector de PDF ajustado con 5 fichas.** Se ajustó con las 5 fichas de la competencia que hay. Una ficha con otro formato puede necesitar más etiquetas en `lector_pdf.ETIQUETAS`.
