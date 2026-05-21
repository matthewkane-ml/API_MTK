# API del Banco Mundial — Pipeline de Datos Socioeconómicos

> Un flujo de datos completo construido sobre la API pública v2 del Banco Mundial: consumo paginado de API, transformación con pandas, visualización con Seaborn y persistencia en SQLite — sin autenticación requerida.

---

## Problema

Bases de datos públicas como la del Banco Mundial ofrecen una gran cantidad de indicadores históricos económicos y sociales, pero acceder a ellas de forma programática requiere entender la paginación REST, manejar conexiones de red poco fiables y transformar JSON anidado en DataFrames listos para el análisis. Este proyecto construye un pipeline completo desde la llamada cruda a la API hasta la base de datos SQL, cubriendo cada paso de forma explícita.

## Dataset

- **Fuente:** [API REST v2 del Banco Mundial](https://datahelpdesk.worldbank.org/knowledgebase/articles/898581)
- **Países:** Argentina, Brasil, Chile, Colombia, México (ISO3: ARG, BRA, CHL, COL, MEX)
- **Rango temporal:** 2010–2024
- **Indicadores:**

| ID Indicador | Descripción |
|---|---|
| `NY.GDP.PCAP.CD` | PIB per cápita (USD corrientes) |
| `SP.DYN.LE00.IN` | Esperanza de vida al nacer (años) |
| `EN.ATM.CO2E.PC` | Emisiones de CO2 per cápita (toneladas métricas) |

## Enfoque

1. **Exploración de la API:** Consulta del endpoint `/country` para inspeccionar los metadatos de paginación (`payload[0]`) y la estructura de datos (`payload[1]`). Planificación de un bucle while para manejar respuestas multipágina.
2. **Sesión HTTP resiliente:** Configuración de `requests.Session` con `urllib3.Retry` (5 reintentos, backoff exponencial, reintento en 429/5xx) para reducir errores de timeout contra la API pública.
3. **Descarga paginada:** `fetch_indicator_data()` recorre las páginas hasta `page >= total_pages`, acumulando todas las filas en una lista de diccionarios para países e indicadores.
4. **Construcción de DataFrames:** Un DataFrame por indicador con columnas `country`, `year`, `value`. Limpieza de nulos, conversión de `year` a `int` y `value` a `float`.
5. **Visualización:**
   - Gráfico de líneas: PIB per cápita por país de 2010–2024 — revela trayectorias de crecimiento divergentes
   - Diagrama de dispersión: PIB per cápita vs CO2 per cápita para el año más reciente disponible — explora la relación ingreso–emisiones
6. **Persistencia SQL:** SQLAlchemy `create_engine("sqlite:///world_bank_analysis.db")` + `df.to_sql(..., if_exists="replace")` para cada tabla de indicadores. Validado con `pd.read_sql()`.

## Resultados

- El **PIB per cápita** muestra una clara separación por nivel de ingresos: Chile y México consistentemente más altos que Colombia y Argentina (post-crisis cambiaria 2018). La trayectoria de Brasil es notablemente volátil.
- El **scatter CO2 vs PIB** muestra una correlación positiva en 2022 — los países de mayor ingreso en este grupo tienden a emitir más per cápita — aunque la relación no es perfectamente lineal con solo 5 puntos de datos.
- La **esperanza de vida** convergió en los cinco países durante la década de 2010, con una caída visible en 2021 (impacto de la mortalidad por COVID-19 en los datos).

## Stack Tecnológico

`Python` · `requests` · `pandas` · `Matplotlib` · `Seaborn` · `SQLAlchemy` · `SQLite`

## Ejecutar Localmente

```bash
git clone https://github.com/matthewkane-ml/API_MTK.git
cd API_MTK
pip install -r requirements.txt

# Abrir el notebook de solución
jupyter notebook src/solution.ipynb
```

`explore.ipynb` es el archivo de trabajo en blanco. `INSTRUCTIONS.md` contiene el brief completo paso a paso. `solution.ipynb` muestra la implementación completa.

## Próximos Pasos

- Agregar más indicadores (tasa de desempleo, alfabetización, acceso a la electricidad) para construir una comparación más rica entre países
- Cachear las respuestas de la API localmente para evitar llamadas de red redundantes durante el análisis iterativo
- Construir un dashboard con Streamlit para que los gráficos se actualicen dinámicamente cuando el usuario seleccione diferentes países o indicadores

---

**Autor:** Matthew Kane — [LinkedIn](https://www.linkedin.com/in/thomas-k-392094410/) · [Portafolio GitHub](https://github.com/matthewkane-ml)
