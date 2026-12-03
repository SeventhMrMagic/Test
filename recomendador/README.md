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

1. Descifra la base con el flujo del equipo (DVC + age) dentro de `data/real/`. Esa carpeta está en `.gitignore`.
2. Copia `config.local.ejemplo` a `config.local` y ajusta la ruta, o define la variable `CATALOGO=ruta/al/archivo`.
3. Reinicia la app. La etiqueta de la barra superior cambia de «Catálogo demo» a «Catálogo local».

Si no hay `CATALOGO`, se usa `data/catalogo_demo.csv`. Los errores nunca incluyen filas de datos y la vista Catálogo solo muestra conteos y porcentajes.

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

## Estado

La interfaz está completa. `motor.py` usa una conversión provisional de rangos y categorías; se sustituye por `limpieza.py` en la siguiente fase.
