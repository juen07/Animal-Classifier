"""Registro dinamico de especies a partir de la API de iNaturalist.

En lugar de una lista fija escrita a mano, este modulo consulta la API publica
de iNaturalist para obtener las especies animales realmente observadas en una
region (por defecto el estado de Yucatan, Mexico) y construye con ellas el
catalogo del proyecto (``data/species_catalog.json``).

Flujo:
    1. Resolver el ``place_id`` de la region (o usar el proporcionado).
    2. Descargar el conteo de especies (``observations/species_counts``) del
       reino Animalia (``taxon_id=1``), ordenado por numero de observaciones.
    3. Quedarse con las Top-N especies y normalizarlas a objetos ``Species``.
    4. Guardar el catalogo en disco para que el resto del pipeline lo use.

Referencia API: https://api.inaturalist.org/v1/docs/
"""

from __future__ import annotations

import json
import logging
import re
import time
import unicodedata
from datetime import datetime, timezone
from pathlib import Path

import requests

from . import config
from .config import Species

logger = logging.getLogger(__name__)

API_BASE = "https://api.inaturalist.org/v1"
# place_id del estado de Yucatan en iNaturalist (admin_level 10).
DEFAULT_PLACE_ID = 67478
DEFAULT_PLACE_NAME = "Yucatán"
# Reino Animalia: incluye TODOS los animales (aves, reptiles, mamiferos, etc.).
ANIMALIA_TAXON_ID = 1

# Grupos taxonomicos seleccionables desde la CLI (--taxa), con su id iNaturalist.
TAXA_ALIASES: dict[str, int] = {
    "animales": ANIMALIA_TAXON_ID,
    "insectos": 47158,      # Insecta
    "aracnidos": 47119,     # Arachnida (aranas, alacranes, garrapatas)
    "anfibios": 20978,      # Amphibia
    "ranas": 20979,         # Anura (ranas y sapos)
    "reptiles": 26036,      # Reptilia
    "mamiferos": 40151,     # Mammalia
    "aves": 3,              # Aves
    "moluscos": 47115,      # Mollusca
}

# Conjunto por defecto: fauna que un perro puede encontrarse en parques y
# jardines. Se excluyen las aves porque no representan riesgo de toxicidad.
DEFAULT_TAXA = "insectos,aracnidos,anfibios,reptiles,mamiferos"

# Especies domesticas o humanas que aparecen en las observaciones pero no
# tienen sentido en un catalogo de fauna a evaluar (el perro es el paciente).
EXCLUDED_SCIENTIFIC: set[str] = {
    "canis familiaris",
    "canis lupus familiaris",
    "felis catus",
    "homo sapiens",
    "bos taurus",
    "sus scrofa",
    "gallus gallus",
    "equus caballus",
    "ovis aries",
    "capra hircus",
}

USER_AGENT = "yucatan-vision/0.1 (proyecto educativo de vision artificial)"
_HEADERS = {"User-Agent": USER_AGENT}


def slugify(text: str) -> str:
    """Convierte un nombre en una clave valida para YOLO (sin espacios/acentos)."""
    text = unicodedata.normalize("NFKD", text)
    text = text.encode("ascii", "ignore").decode("ascii")
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9]+", "_", text)
    return text.strip("_") or "especie"


def resolve_taxa(spec: str) -> str:
    """Traduce una especificacion de grupos a IDs de iNaturalist.

    Acepta alias en espanol separados por coma (``"insectos,reptiles"``) o
    IDs numericos directos (``"47158,26036"``), o una mezcla de ambos.
    """
    ids: list[str] = []
    for raw in str(spec).split(","):
        token = raw.strip().lower()
        if not token:
            continue
        if token.isdigit():
            ids.append(token)
        elif token in TAXA_ALIASES:
            ids.append(str(TAXA_ALIASES[token]))
        else:
            raise ValueError(
                f"Grupo taxonomico desconocido: '{token}'. "
                f"Opciones: {', '.join(sorted(TAXA_ALIASES))} o un id numerico."
            )
    if not ids:
        raise ValueError("No se especifico ningun grupo taxonomico.")
    return ",".join(dict.fromkeys(ids))


def _get(url: str, params: dict, timeout: int = 30) -> dict:
    """GET con reintentos y backoff exponencial ante errores de red/limite."""
    last_exc: Exception | None = None
    for attempt in range(4):
        try:
            resp = requests.get(url, params=params, headers=_HEADERS, timeout=timeout)
            resp.raise_for_status()
            return resp.json()
        except requests.RequestException as exc:  # noqa: PERF203
            last_exc = exc
            wait = 2 ** attempt
            logger.warning("Fallo de API (intento %d): %s; reintentando en %ds",
                           attempt + 1, exc, wait)
            time.sleep(wait)
    raise RuntimeError(f"No se pudo consultar la API de iNaturalist: {last_exc}")


def find_place_id(name: str) -> int:
    """Resuelve el ``place_id`` de una region por nombre (autocomplete).

    Prefiere resultados a nivel estatal (admin_level=10). Si no encuentra nada,
    devuelve ``DEFAULT_PLACE_ID``.
    """
    data = _get(f"{API_BASE}/places/autocomplete", {"q": name})
    results = data.get("results", [])
    if not results:
        logger.warning("No se encontro place_id para '%s'; usando %d",
                       name, DEFAULT_PLACE_ID)
        return DEFAULT_PLACE_ID
    for r in results:
        if r.get("admin_level") == 10:
            logger.info("place_id de '%s' resuelto a %d (%s)",
                        name, r["id"], r.get("name"))
            return int(r["id"])
    logger.info("place_id de '%s' resuelto a %d (%s)",
                name, results[0]["id"], results[0].get("name"))
    return int(results[0]["id"])


def discover_species(
    place_id: int = DEFAULT_PLACE_ID,
    top: int = 50,
    locale: str = "es",
    timeout: int = 30,
    taxa: str = DEFAULT_TAXA,
) -> list[dict]:
    """Descarga las Top-N especies animales de una region desde iNaturalist.

    Args:
        taxa: Grupos taxonomicos a incluir (alias en espanol o IDs). Por
            defecto insectos, aracnidos, anfibios, reptiles y mamiferos.

    Devuelve una lista de diccionarios con los metadatos crudos de cada especie
    (taxon id, nombre cientifico, nombre comun, iconic taxon y numero de
    observaciones), ordenada por frecuencia de observacion (descendente).
    """
    taxon_ids = resolve_taxa(taxa)
    logger.info(
        "Descubriendo Top-%d especies (place_id=%d, taxa=%s) en iNaturalist",
        top, place_id, taxon_ids,
    )
    entries: list[dict] = []
    per_page = min(200, max(1, top))
    page = 1

    while len(entries) < top:
        data = _get(
            f"{API_BASE}/observations/species_counts",
            {
                "place_id": place_id,
                "taxon_id": taxon_ids,
                "rank": "species",
                "locale": locale,
                "per_page": per_page,
                "page": page,
            },
            timeout=timeout,
        )
        results = data.get("results", [])
        if not results:
            break
        for r in results:
            taxon = r.get("taxon") or {}
            sci = taxon.get("name")
            if not sci:
                continue
            if sci.strip().lower() in EXCLUDED_SCIENTIFIC:
                logger.info('Especie domestica/humana omitida del catalogo: "%s"', sci)
                continue
            common = taxon.get("preferred_common_name") or sci
            entries.append(
                {
                    "taxon_id": taxon.get("id"),
                    "scientific_name": sci,
                    "common_name": common,
                    "iconic_taxon": taxon.get("iconic_taxon_name"),
                    "observations": r.get("count", 0),
                }
            )
            if len(entries) >= top:
                break
        if len(results) < per_page:
            break
        page += 1

    logger.info("Descubiertas %d especies", len(entries))
    return entries[:top]


def _to_species(entries: list[dict]) -> list[Species]:
    """Convierte los metadatos crudos en objetos ``Species`` con claves unicas."""
    species: list[Species] = []
    used: set[str] = set()
    for e in entries:
        base = slugify(e["common_name"] if e["common_name"] else e["scientific_name"])
        key = base
        i = 2
        while key in used:
            key = f"{base}_{i}"
            i += 1
        used.add(key)
        # Para el scraper conviene el nombre cientifico (mas preciso y estable).
        query = e["scientific_name"]
        species.append(
            Species(
                key=key,
                common_name=e["common_name"],
                scientific_name=e["scientific_name"],
                query=query,
            )
        )
    return species


def save_catalog(
    species: list[Species],
    entries: list[dict],
    place_name: str,
    place_id: int,
    path: Path = config.SPECIES_CATALOG_PATH,
    taxa: str = DEFAULT_TAXA,
) -> Path:
    """Guarda el catalogo descubierto en JSON."""
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "source": "inaturalist",
        "place": place_name,
        "place_id": place_id,
        "taxa": taxa,
        "taxon_ids": resolve_taxa(taxa),
        "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "count": len(species),
        "species": [
            {
                "key": s.key,
                "common_name": s.common_name,
                "scientific_name": s.scientific_name,
                "query": s.query,
                "inat_taxon_id": e.get("taxon_id"),
                "iconic_taxon": e.get("iconic_taxon"),
                "observations": e.get("observations"),
            }
            for s, e in zip(species, entries)
        ],
    }
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    logger.info("Catalogo de %d especies guardado en '%s'", len(species), path)
    return path


def load_taxon_ids(path: Path = config.SPECIES_CATALOG_PATH) -> dict[str, int]:
    """Devuelve ``{species_key: inat_taxon_id}`` a partir del catalogo guardado."""
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (ValueError, OSError):
        return {}
    result: dict[str, int] = {}
    for e in data.get("species", []):
        tid = e.get("inat_taxon_id")
        if tid is not None:
            result[e["key"]] = int(tid)
    return result


def _upsize(url: str, size: str) -> str:
    """Convierte una URL de foto de iNaturalist a un tamano mayor."""
    for small in ("square", "thumb", "small"):
        token = f"/{small}."
        if token in url:
            return url.replace(token, f"/{size}.")
    return url


def fetch_taxon_image_urls(
    taxon_id: int,
    count: int,
    size: str = "medium",
    timeout: int = 30,
) -> list[str]:
    """Obtiene URLs de fotos (grado de investigacion) de un taxon en iNaturalist.

    Usa observaciones ordenadas por votos para priorizar fotos representativas.
    Toma una foto por observacion para maximizar la diversidad.
    """
    urls: list[str] = []
    per_page = min(200, max(count, 10))
    page = 1
    while len(urls) < count and page <= 6:
        data = _get(
            f"{API_BASE}/observations",
            {
                "taxon_id": taxon_id,
                "photos": "true",
                "quality_grade": "research",
                "per_page": per_page,
                "page": page,
                "order_by": "votes",
                "order": "desc",
            },
            timeout=timeout,
        )
        results = data.get("results", [])
        if not results:
            break
        for obs in results:
            for photo in obs.get("photos", []):
                url = photo.get("url")
                if url:
                    urls.append(_upsize(url, size))
                    break
            if len(urls) >= count:
                break
        if len(results) < per_page:
            break
        page += 1
    return urls[:count]


def download_species_images(
    taxon_id: int,
    count: int,
    target_dir: Path,
    key: str,
    size: str = "medium",
    timeout: int = 30,
) -> int:
    """Descarga hasta ``count`` fotos de un taxon a ``target_dir``.

    Devuelve el numero de imagenes efectivamente guardadas.
    """
    target_dir.mkdir(parents=True, exist_ok=True)
    urls = fetch_taxon_image_urls(taxon_id, count, size=size, timeout=timeout)
    saved = 0
    for i, url in enumerate(urls):
        try:
            resp = requests.get(url, headers=_HEADERS, timeout=timeout)
            resp.raise_for_status()
            ext = ".jpg"
            (target_dir / f"{key}_{i:04d}{ext}").write_bytes(resp.content)
            saved += 1
        except requests.RequestException as exc:
            logger.debug("No se pudo descargar %s: %s", url, exc)
    return saved


def register(
    place: str = DEFAULT_PLACE_NAME,
    place_id: int | None = DEFAULT_PLACE_ID,
    top: int = 50,
    locale: str = "es",
    taxa: str = DEFAULT_TAXA,
) -> list[Species]:
    """Descubre, guarda y activa el catalogo de especies de una region.

    Returns:
        La lista de ``Species`` activada (ya reflejada en ``config.SPECIES``).
    """
    if place_id is None:
        place_id = find_place_id(place)

    entries = discover_species(place_id=place_id, top=top, locale=locale, taxa=taxa)
    if not entries:
        raise RuntimeError(
            "iNaturalist no devolvio especies. Revisa el place_id o la conexion."
        )

    species = _to_species(entries)
    save_catalog(species, entries, place_name=place, place_id=place_id, taxa=taxa)

    # Activar el catalogo recien guardado en la configuracion en memoria.
    config.reload_catalog()
    print(f"[discover] Registradas {len(species)} especies de '{place}' "
          f"(place_id={place_id}, taxa={taxa}) desde iNaturalist.")
    return species
