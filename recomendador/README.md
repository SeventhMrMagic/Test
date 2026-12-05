# Recomendador de grasas Interlub

Recibe los requisitos de una ficha técnica (PDF o una de las 14 consultas de `Tabla_Grasas.xlsx`) y devuelve al menos 5 grasas del catálogo ordenadas por cercanía, con los ajustes que necesita cada una.

## Instalar y correr

Windows (PowerShell):

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python demo.py
python app.py
```

Si PowerShell bloquea la activación, ejecuta antes `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`.

macOS o Linux:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python demo.py
python app.py
```

Abre http://127.0.0.1:5000. La app solo escucha en tu computadora y no usa servicios externos: las fuentes están en `static/fonts`.

## Usar el catálogo real sin exponerlo

El catálogo se elige en este orden:

1. La variable de entorno `CATALOGO=ruta/al/archivo` (CSV o Excel).
2. La línea `CATALOGO=` de `config.local` (copia `config.local.ejemplo`).
3. `../data/processed/productos_unificados.csv`, la base que genera `scripts/limpiar_datos.py` después de descifrar los datos con DVC + age.
4. `data/catalogo_demo.csv`, con grasas simuladas.

Los CSV y Excel de `data/processed/`, la carpeta `data/real/` y `config.local` están en `.gitignore`. Al cambiar de catálogo hay que reiniciar la app; la etiqueta de la barra superior dice «Catálogo demo» o «Catálogo local». Los errores nunca incluyen filas de datos y la vista Catálogo solo muestra conteos y porcentajes.

## Interfaz

| Vista | Qué tiene |
|---|---|
| Recomendar | Ficha guardada o PDF, valores editables con candado (obligatoria) y peso ×1 a ×3, ranking con método distancia (por defecto) o coseno, similitud de texto TF-IDF opcional (+ Texto) y orden por similitud o por ajustes, detalle con ajustes, regresión, comparación propiedad por propiedad y mapa distancia contra coseno, exportación a Excel |
| Catálogo | Conteos, tipos de columna, cobertura por columna con filtro por rango, búsqueda y orden |
| Método | Fórmulas de ambos métodos, plano interactivo para comparar distancia y coseno, tolerancias y regresión |

Atajos: `Ctrl K` (`⌘ K` en Mac) abre la paleta de comandos para cargar fichas, cambiar de método o de vista y exportar. `Ctrl Enter` busca desde cualquier campo.

## Archivos

| Archivo | Qué hace |
|---|---|
| `app.py` | Rutas Flask: `/`, `/api/props`, `/api/consultas`, `/api/catalogo`, `/api/pdf`, `/api/recomendar`, `/api/estimar`, `/api/excel` |
| `motor.py` | Lectura del catálogo, filtros obligatorios, similitud coseno, por distancia y de texto, ajustes y regresión |
| `lector_pdf.py` | Lectura de fichas PDF: tablas con un juego de valores por grado, conversión de unidades y respaldo en el texto |
| `reporte.py` | Top 5 de cada ficha de la competencia, ajustes, punto de gota estimado y métricas de evaluación en `data/processed/resultados_recomendador.xlsx` |
| `demo.py` | Genera `data/catalogo_demo.csv` (60 grasas simuladas, mismo esquema de 76 columnas, semilla fija) |
| `templates/index.html`, `static/style.css`, `static/app.js` | Interfaz |
| `static/liquido.js` | Simulación de grasa en tiempo real (WebGL) de la pantalla de inicio; si el equipo no tiene WebGL se muestra la gota fija |

## Método

1. La ficha se limpia con las mismas reglas que el catálogo y se validan los rangos de `motor.RANGOS`.
2. El espesante y el grado H1 son filtros obligatorios por defecto. Si dejan menos de 5 grasas, la lista se completa con las más cercanas que no cumplen, marcadas.
3. Las propiedades numéricas se escalan con puntaje z (la viscosidad en log10). La similitud por defecto es `1 / (1 + d)`, con `d` una distancia euclidiana ponderada; un dato faltante cuenta como una desviación estándar. El coseno de scikit-learn queda como alternativa.
4. Pesos base: viscosidad ×4, NLGI y penetración ×0.5, el resto ×1.
5. Una propiedad cumple si va en la dirección segura (por ejemplo, más punto de gota) o si difiere 10 % o menos de lo pedido. Las que no cumplen son los ajustes.
6. `estimar` aplica la regresión `gota ~ tmax + v40 + pen + sold` (R² ajustado 0.52) solo a las variables que no cumplen.

El porqué de cada decisión y su efecto en las métricas está en [`docs/decisiones_recomendador.md`](../docs/decisiones_recomendador.md).

## Métricas

```bash
python reporte.py
```

Genera el top 5 y los ajustes de las 14 fichas de la competencia, y las métricas de recuperación, precisión@5, concordancia y reproducibilidad, en `data/processed/resultados_recomendador.xlsx`. Necesita el catálogo real.
