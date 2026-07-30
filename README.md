# Visión Artificial — Animales de Yucatán y su Toxicidad para Caninos

Sistema de visión por computadora que, dada la **ruta de una imagen**, detecta
**varios animales a la vez** mediante cuadros delimitadores y **evalúa el
peligro/toxicidad de cada uno para un perro**, consultando una base de datos
veterinaria local.

---

## ¿Qué hace este proyecto?

- **Interfaz web local**: subes una foto en el navegador y el análisis se
  dispara automáticamente, con la imagen anotada y una ficha por animal.
- **Registra especies automáticamente** desde la API de
  [iNaturalist](https://www.inaturalist.org/): toma las especies animales más
  observadas en Yucatán (insectos, arácnidos, anfibios, reptiles y mamíferos)
  y arma con ellas el catálogo del sistema.
- **Recolecta y cura el dataset** solo: descarga fotos verificadas de cada
  especie y purga con `Pillow` los archivos corruptos, inválidos o muy pequeños.
- **Entrena un detector de objetos** (YOLO / `ultralytics`) mediante fine-tuning
  para ubicar e identificar las especies aprendidas.
- **Detecta múltiples animales en una foto**, dibujando un cuadro delimitador
  sobre cada uno (no solo clasifica la imagen completa).
- **Reporta el Top-3** de especies más probables por cada detección.
- **Cruza cada detección con la base de datos veterinaria** (SQLite) para mostrar
  nivel de riesgo, síntomas y primeros auxilios.
- **Aplica la regla estricta:** si una especie no tiene registro o su campo de
  daños está vacío, emite obligatoriamente
  **"No hay registro de toxicidad hacia caninos"**.
- **Exporta la imagen anotada** (cuadros + nivel de riesgo) y **registra toda su
  actividad** en una bitácora de auditoría (`logs/`).

---

## Cómo usarlo

### 1. Instalar

Requiere [UV](https://docs.astral.sh/uv/) (gestor de entorno) y conexión a
internet la primera vez (para el modelo base y la descarga de datos).

```bash
# Instalar UV (si no lo tienes)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Instalar dependencias del proyecto
uv sync
```

> Cualquier librería nueva se añade con `uv add <paquete>` (no uses `pip`).

### 2. Abrir la interfaz web (forma recomendada)

```bash
uv run python main.py serve
```

Abre **<http://127.0.0.1:8000>**, arrastra o selecciona una imagen y el análisis
**se ejecuta automáticamente al cargarla**. Verás la imagen con los cuadros
delimitadores y, al lado, una ficha por cada animal: nivel de riesgo con color,
Top-3 de especies y la información veterinaria (o el mensaje de la regla
estricta).

El repositorio ya incluye un **modelo entrenado** (`models/yucatan_best.pt`), así
que la interfaz funciona sin entrenar nada.

### 3. Analizar desde la terminal

```bash
uv run python main.py detect ruta/a/mi_foto.jpg
```

El reporte se imprime en consola y la imagen anotada se guarda en
`outputs/mi_foto_analizado.jpg`.

### 4. Reentrenar con tus propios parámetros (opcional)

```bash
uv run python main.py discover --top 50                 # 1. registrar especies (iNaturalist)
uv run python main.py scrape --images-per-species 60    # 2. descargar y curar imágenes
uv run python main.py dataset                            # 3. auto-etiquetar + dataset YOLO
uv run python main.py train --epochs 60                  # 4. fine-tuning del modelo
```

O todo junto: `uv run python main.py pipeline --discover --top 50`.

Si tienes GPU, el código la detecta solo y puedes subir `--epochs` e `--imgsz`
para mejorar bastante la precisión.

También puedes probar el flujo completo **sin internet** con datos sintéticos:

```bash
uv run python main.py pipeline --use-sample --per-species 18 --epochs 20
```

**Ejemplo de salida:**

```
[Deteccion #1] Iguana negra  (riesgo: BAJO)
  Ubicacion (bbox): (74.2, 411.8) - (267.8, 589.5)
  Top 3 especies mas probables:
    1. Iguana negra de cola espinosa  88.0%
    2. ...
  Toxicidad/danos: No venenosa; riesgo por mordida defensiva...
  Sintomas: Heridas superficiales por mordida o arananzos.
  Primeros auxilios: Limpiar y desinfectar la herida...

[Deteccion #2] Flamenco americano  (riesgo: DESCONOCIDO)
  Top 3 especies mas probables:
    1. Flamenco americano            75.9%
  No hay registro de toxicidad hacia caninos
```

---

## Comandos disponibles

```bash
uv run python main.py <comando> [opciones]
```

| Comando | Descripción |
| --- | --- |
| `discover` | Registra especies de una región desde la API de iNaturalist. |
| `initdb` | Crea y puebla la base de datos veterinaria. |
| `info` | Muestra el catálogo de especies activo y sus registros. |
| `scrape` | Descarga y cura imágenes reales (`--source inat`/`bing`). |
| `sample` | Genera imágenes sintéticas de ejemplo (offline). |
| `dataset` | Construye el dataset YOLO (auto-etiquetado + split). |
| `train` | Fine-tuning del modelo YOLO. |
| `detect <img>` | Analiza una imagen y exporta el resultado. |
| `serve` | Levanta la interfaz web en `http://127.0.0.1:8000`. |
| `pipeline` | Ejecuta todo el flujo de extremo a extremo. |

Opciones útiles: `--top`, `--taxa`, `--source`, `--epochs`, `--imgsz`, `--batch`,
`--conf`, `--iou`, `--topk`, `--images-per-species`. Ayuda de cada comando:

```bash
uv run python main.py detect --help
```

---

## Stack tecnológico

| Área | Herramienta |
| --- | --- |
| Lenguaje | Python 3.11 |
| Gestión de entorno | **UV** |
| Detección de objetos | `ultralytics` (YOLO) |
| Registro de especies / fotos | API de **iNaturalist** (`requests`) |
| Web scraping (alternativa) | `bing-image-downloader` |
| Curación de imágenes | `Pillow` (PIL) |
| Base de datos | `sqlite3` (librería estándar) |
| Procesamiento visual | Ultralytics / OpenCV / Pillow |

---

## Cómo funciona por dentro

### Registro dinámico de especies (iNaturalist)

En lugar de una lista fija, el catálogo se **genera automáticamente**:

```bash
uv run python main.py discover --top 50            # estado de Yucatán (place_id 67478)
uv run python main.py discover --place "Quintana Roo" --place-id 0 --top 30
uv run python main.py discover --taxa insectos,ranas --top 30
```

Consulta iNaturalist por región, toma las **Top-N especies más observadas** y
guarda el catálogo en `data/species_catalog.json`. A partir de ahí **todo el
pipeline usa ese catálogo** (si el archivo no existe, se usa un catálogo por
defecto de 10 especies). Al registrar, la base de datos se siembra: las especies
con **ficha curada** (por nombre científico) reciben su información veterinaria;
el resto queda como **placeholder** y dispara la regla estricta.

**Grupos taxonómicos (`--taxa`).** Por defecto se registran
`insectos,aracnidos,anfibios,reptiles,mamiferos`: la fauna que un perro puede
encontrarse en parques y jardines. Se excluyen las **aves** a propósito, porque
no representan riesgo de toxicidad y sólo diluirían el modelo. Alias
disponibles: `insectos`, `aracnidos`, `anfibios`, `ranas`, `reptiles`,
`mamiferos`, `aves`, `moluscos`, `animales` (todos), o IDs de iNaturalist.

Las especies domésticas (perro, gato, vaca…) y el ser humano se filtran
automáticamente del catálogo.

**Sinónimos científicos.** iNaturalist usa taxonomía actualizada, así que las
fichas veterinarias resuelven nombres antiguos: por ejemplo *Rhinella marina* →
*Rhinella horribilis* (sapo gigante) y *Brachypelma vagans* → *Tliltocatl
vagans*. Sin esto, el sapo gigante —el envenenamiento canino más común en
Yucatán— caería erróneamente en la regla estricta.

### Fuentes de imágenes (`scrape --source`)

- **`inat`** (por defecto, recomendado) — fotos **verificadas del taxón exacto**
  desde iNaturalist (grado de investigación). Etiquetado fiable.
- **`bing`** — `bing-image-downloader`. **Poco fiable** (a menudo devuelve
  imágenes irrelevantes); se conserva solo como alternativa.

En ambos casos, las imágenes corruptas/inválidas/pequeñas se **purgan** con `Pillow`.

### Auto-etiquetado

`dataset` usa un YOLO preentrenado para ubicar el objeto principal de cada
imagen; si no encuentra nada, recorta la región saliente (no-fondo) o usa la
imagen completa. Es una aproximación práctica; para producción conviene revisar
las anotaciones a mano.

### Regla estricta de toxicidad

Si un animal detectado **no tiene registro** en la base de datos, o su campo de
daños está **vacío**, el sistema emite obligatoriamente:

> **"No hay registro de toxicidad hacia caninos"**

### Bitácora de auditoría (`logs/`)

Cada comando registra su actividad con el módulo `logging` en `logs/app.log`
(niveles INFO / WARNING / ERROR). Formato:

```
2026-07-18 16:40:22 — [WARNING] Especie "coati" con campo de danos vacio — regla estricta: "No hay registro de toxicidad hacia caninos"
2026-07-18 16:40:22 — [ERROR] No existe la imagen solicitada: "outputs/no_existe.jpg"
```

---

## Arquitectura del proyecto

```
yucatan_vision/
├── config.py            # Catálogo activo (dinámico o por defecto), rutas e hiperparámetros
├── species_registry.py  # Registro de especies + descarga de fotos (API iNaturalist)
├── vet_data.py          # Fichas veterinarias curadas (por nombre científico)
├── database.py          # Capa SQLite + siembra desde catálogo + regla estricta
├── scraper.py           # Descarga (iNaturalist/Bing) + curación con Pillow
├── sample_images.py     # Generador de imágenes sintéticas (demo offline)
├── dataset.py           # Auto-etiquetado + dataset YOLO + YAML
├── train.py             # Fine-tuning del detector YOLO
├── detect.py            # Inferencia multiobjeto, Top-3, DB e imagen anotada
├── webapp.py            # Servidor FastAPI de la interfaz web
├── static/index.html    # Página de la interfaz (carga de imagen + resultados)
├── logging_config.py    # Configuración de la bitácora de auditoría
└── cli.py               # Interfaz de línea de comandos
main.py                  # Punto de entrada
models/yucatan_best.pt   # Modelo entrenado (incluido en el repo)
data/species_catalog.json# Catálogo de especies (incluido, debe coincidir con el modelo)
logs/                    # Bitácoras de auditoría generadas automáticamente
```

Artefactos generados (ignorados por git): `data/raw/`, `data/dataset/`, `runs/`,
`outputs/`.

> **Importante:** el modelo y el catálogo van **siempre juntos**. El `.pt` guarda
> índices de clase (0, 1, 2…) y los nombres viven en `species_catalog.json`; si
> reentrenas con otro catálogo, sustituye ambos.

---

## Modelo incluido

El repositorio trae un modelo ya entrenado listo para usar:

| Dato | Valor |
| --- | --- |
| Especies | 50 (insectos, arácnidos, anfibios, reptiles y mamíferos de Yucatán) |
| Con ficha veterinaria | 22 (el resto aplica la regla estricta) |
| Dataset | ~2 000 fotos reales de iNaturalist (40 por especie) |
| Entrenamiento | YOLOv8n, 45 épocas, 416 px, CPU |
| mAP50 global | 0.23 |

Rendimiento observado en las especies de mayor riesgo: cocodrilo de pantano
(99.8 % de confianza), sapo gigante (88 %), sapo costero (75 %). Mapache y coatí
se confunden entre sí, aunque ambos comparten nivel de riesgo MEDIO.

## Alcance y limitaciones

- Es un detector de **conjunto cerrado**: reconoce solo las 50 especies
  registradas. Subir `--top` amplía la cobertura, a costa de más datos y
  entrenamiento.
- La precisión es de **nivel demostración**. El mAP50 de 0.23 refleja un dataset
  pequeño, etiquetado automático débil y entrenamiento en CPU; las especies
  visualmente distintivas funcionan bien y las parecidas entre sí se confunden.
- La **toxicidad** solo se reporta para especies con ficha curada; el resto cae
  en la regla estricta hasta que un especialista la complete (ninguna API aporta
  información veterinaria de toxicidad canina).
- La información veterinaria es **orientativa y educativa**; no sustituye la
  valoración de un profesional.

---

## Especificación original del proyecto

<details>
<summary>Ver instrucciones y objetivos originales</summary>

### Instrucciones y Objetivos del Proyecto

- **Propósito Principal:** Desarrollar un sistema de visión artificial capaz de
  recibir la ruta de una imagen por parte del usuario, detectar múltiples
  animales endémicos de Yucatán de forma simultánea y evaluar su nivel de
  toxicidad o peligro para mascotas caninas.
- **Recolección Automática de Datos:** Utilizar técnicas de web scraping para
  descargar imágenes de las especies locales y construir el dataset de
  entrenamiento automáticamente, purgando los archivos corruptos o no válidos.
- **Entrenamiento del Modelo (Fine-Tuning):** Entrenar un modelo de detección
  de objetos en una sola pasada que aprenda a ubicar e identificar las especies
  específicas a partir del dataset recolectado.
- **Evaluación Multiobjeto:** Asegurar que el algoritmo no solo clasifique la
  imagen de manera global, sino que ubique espacialmente a cada animal presente
  en la foto mediante cuadros delimitadores.
- **Integración Relacional:** Conectar las predicciones generadas por la IA con
  una base de datos local que almacene información médica veterinaria (Nivel de
  riesgo, Síntomas y Primeros auxilios).
- **Manejo de Excepciones (Regla Estricta):** Implementar una validación de
  seguridad donde, si un animal detectado no cuenta con información o tiene su
  campo de daños vacío en la base de datos, el sistema emita obligatoriamente
  el mensaje: "No hay registro de toxicidad hacia caninos".
- **Generación de Resultados:** Devolver un reporte textual en consola con el
  Top 3 de especies más probables por cada detección, y exportar la imagen
  original con los cuadros delimitadores y niveles de riesgo dibujados sobre
  cada animal.

### Stack Tecnológico

- **Lenguaje:** Python.
- **IA (Detección de Objetos):** YOLO (`ultralytics`).
- **Web Scraping y Curación:** `bing-image-downloader` y `Pillow` (PIL).
- **Base de Datos:** SQLite (`sqlite3`).
- **Procesamiento Visual:** Ultralytics u OpenCV.

</details>
