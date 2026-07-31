"""Interfaz web local para analizar imagenes desde el navegador.

Levanta un servidor FastAPI en localhost con una pagina sencilla: se carga una
imagen y el analisis se dispara automaticamente, mostrando la imagen anotada y
una ficha por cada animal detectado (Top-3, nivel de riesgo, toxicidad,
sintomas y primeros auxilios, o el mensaje de la regla estricta).

Arranque:
    uv run python main.py serve
    -> http://127.0.0.1:8000
"""

from __future__ import annotations

import base64
import logging
import uuid
from pathlib import Path

from dataclasses import replace

from fastapi import FastAPI, File, Form, UploadFile
from fastapi.responses import FileResponse, JSONResponse

from . import config, database, detect
from .logging_config import setup_logging

logger = logging.getLogger(__name__)

STATIC_DIR = Path(__file__).parent / "static"
UPLOADS_DIR = config.OUTPUTS_DIR / "uploads"

ALLOWED_SUFFIXES = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}

# Umbral de confianza por defecto de la interfaz. Se usa un valor mas sensible
# que el de la CLI porque varias especies pequenas (alacranes, insectos) tienen
# un recall bajo y con 0.25 pasarian desapercibidas.
DEFAULT_CONF = 0.15
CONF_MIN, CONF_MAX = 0.01, 0.90

app = FastAPI(title="Visión Yucatán", docs_url=None, redoc_url=None)


@app.on_event("startup")
def _startup() -> None:
    """Prepara carpetas, bitacora y base de datos al arrancar el servidor."""
    config.ensure_dirs()
    setup_logging()
    UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
    database.init_db(seed=True)
    if detect.has_trained_model():
        logger.info("Servidor web iniciado con modelo entrenado disponible")
    else:
        logger.warning(
            "Servidor web iniciado SIN modelo entrenado en '%s'",
            config.TRAINED_MODEL,
        )


@app.get("/")
def index() -> FileResponse:
    """Sirve la pagina principal."""
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/api/estado")
def estado() -> dict:
    """Estado del sistema: modelo entrenado y tamano del catalogo."""
    return {
        "modelo_entrenado": detect.has_trained_model(),
        "ruta_modelo": str(config.TRAINED_MODEL),
        "conf_por_defecto": DEFAULT_CONF,
        "especies": len(config.SPECIES),
        "con_ficha": sum(
            1
            for s in config.SPECIES
            if database.describe_toxicity(s.key)["has_info"]
        ),
    }


def _serializar(det: detect.Detection) -> dict:
    """Convierte una deteccion en un diccionario listo para el navegador."""
    top3 = []
    for key, score in det.topk:
        especie = config.KEY_TO_SPECIES.get(key)
        top3.append(
            {
                "nombre": especie.common_name if especie else key,
                "cientifico": especie.scientific_name if especie else "",
                "confianza": round(score * 100, 1),
            }
        )
    vet = det.vet
    return {
        "nombre": vet.get("common_name", det.top1_key),
        "riesgo": (vet.get("risk_level") or "DESCONOCIDO").upper(),
        "confianza": round(det.top1_conf * 100, 1),
        "bbox": [round(v, 1) for v in det.bbox],
        "top3": top3,
        "tiene_ficha": bool(vet.get("has_info")),
        "toxicidad": vet.get("toxicity", ""),
        "sintomas": vet.get("symptoms", ""),
        "primeros_auxilios": vet.get("first_aid", ""),
        "mensaje": vet.get("message", database.NO_RECORD_MESSAGE),
    }


@app.post("/api/analizar")
async def analizar(
    imagen: UploadFile = File(...),
    conf: float = Form(DEFAULT_CONF),
) -> JSONResponse:
    """Recibe una imagen, la analiza y devuelve el reporte + imagen anotada.

    ``conf`` es el umbral de confianza (sensibilidad): valores mas bajos
    detectan mas animales a costa de mas falsos positivos.
    """
    conf = min(max(float(conf), CONF_MIN), CONF_MAX)
    suffix = Path(imagen.filename or "").suffix.lower()
    if suffix not in ALLOWED_SUFFIXES:
        logger.warning('Archivo rechazado por formato no valido: "%s"', imagen.filename)
        return JSONResponse(
            status_code=400,
            content={"error": f"Formato no soportado ({suffix or 'desconocido'}). "
                     "Usa JPG, PNG, BMP o WEBP."},
        )

    UPLOADS_DIR.mkdir(parents=True, exist_ok=True)
    destino = UPLOADS_DIR / f"{uuid.uuid4().hex}{suffix}"
    destino.write_bytes(await imagen.read())
    logger.info('Imagen recibida desde la interfaz web: "%s" -> "%s" (conf=%.2f)',
                imagen.filename, destino, conf)

    try:
        cfg = replace(config.DEFAULT_CONFIG, conf=conf)
        detecciones = detect.analyze_image(destino, cfg=cfg)
        anotada = detect.draw_detections(destino, detecciones)
    except Exception as exc:  # noqa: BLE001 - se reporta al navegador
        logger.error("Fallo el analisis de la imagen subida: %s", exc, exc_info=True)
        return JSONResponse(
            status_code=500,
            content={"error": f"No se pudo analizar la imagen: {exc}"},
        )

    imagen_b64 = base64.b64encode(Path(anotada).read_bytes()).decode("ascii")
    mime = "image/png" if Path(anotada).suffix.lower() == ".png" else "image/jpeg"

    return JSONResponse(
        content={
            "archivo": imagen.filename,
            "conf": round(conf, 2),
            "total": len(detecciones),
            "modelo_entrenado": detect.has_trained_model(),
            "detecciones": [_serializar(d) for d in detecciones],
            "imagen_anotada": f"data:{mime};base64,{imagen_b64}",
        }
    )


def serve(host: str = "127.0.0.1", port: int = 8000, reload: bool = False) -> None:
    """Arranca el servidor local."""
    import uvicorn

    print(f"\n  Interfaz disponible en:  http://{host}:{port}\n")
    uvicorn.run(
        "yucatan_vision.webapp:app" if reload else app,
        host=host,
        port=port,
        reload=reload,
        log_level="warning",
    )
