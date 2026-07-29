"""Datos veterinarios curados, indexados por nombre cientifico.

Cuando el catalogo de especies se genera dinamicamente (p. ej. desde
iNaturalist), no todas las especies tendran ficha veterinaria. Este modulo
guarda la informacion curada a mano *por nombre cientifico*, de modo que al
sembrar la base de datos podamos enriquecer automaticamente las especies
conocidas y dejar el resto con la ficha vacia.

REGLA ESTRICTA: si una especie detectada no tiene registro o su campo de danos
(``toxicity``) esta vacio, el sistema emite obligatoriamente el mensaje:

    "No hay registro de toxicidad hacia caninos"

La mayoria de las especies descubiertas por la API caeran en este caso hasta
que un especialista complete su ficha; es el comportamiento esperado.
"""

from __future__ import annotations

# Ficha curada por nombre cientifico.
# Campos: risk_level, toxicity (danos hacia caninos), symptoms, first_aid.
CURATED_BY_SCIENTIFIC: dict[str, dict[str, str]] = {
    "Rhinella marina": {
        "common_name": "Sapo gigante",
        "risk_level": "ALTO",
        "toxicity": "Secrecion de bufotoxinas por las glandulas parotidas; "
        "altamente toxico si el perro lo lame o muerde.",
        "symptoms": "Salivacion excesiva, encias rojas, vomito, temblores, "
        "convulsiones y arritmias cardiacas.",
        "first_aid": "Enjuagar la boca con agua corriente de adelante hacia "
        "atras durante 10 minutos (evitar tragar) y acudir al veterinario.",
    },
    "Bothrops asper": {
        "common_name": "Nauyaca",
        "risk_level": "ALTO",
        "toxicity": "Veneno hemotoxico por mordedura; provoca necrosis y "
        "hemorragias.",
        "symptoms": "Dolor intenso, inflamacion rapida, sangrado, moretones y "
        "debilidad.",
        "first_aid": "Inmovilizar la zona, mantener al perro en reposo por "
        "debajo del nivel del corazon y trasladar urgentemente para antiveneno.",
    },
    "Micrurus diastema": {
        "common_name": "Serpiente coralillo",
        "risk_level": "ALTO",
        "toxicity": "Veneno neurotoxico por mordedura; afecta el sistema "
        "nervioso.",
        "symptoms": "Paralisis progresiva, dificultad respiratoria, salivacion "
        "y pupilas dilatadas.",
        "first_aid": "Evitar manipular la herida, mantener la calma del animal "
        "y acudir de urgencia; se requiere antiveneno especifico.",
    },
    "Centruroides gracilis": {
        "common_name": "Alacran de Yucatan",
        "risk_level": "MEDIO",
        "toxicity": "Veneno neurotoxico por picadura; usualmente doloroso, "
        "rara vez letal en perros sanos.",
        "symptoms": "Dolor local, inflamacion, temblores, inquietud y "
        "salivacion.",
        "first_aid": "Aplicar frio local, vigilar signos vitales y consultar "
        "al veterinario si hay temblores o dificultad para respirar.",
    },
    "Brachypelma vagans": {
        "common_name": "Tarantula rodilla roja",
        "risk_level": "BAJO",
        "toxicity": "Pelos urticantes y mordedura leve; irritacion mas que "
        "toxicidad sistemica.",
        "symptoms": "Estornudos, irritacion ocular o bucal, salivacion y "
        "molestia local.",
        "first_aid": "Lavar la zona con agua, evitar que el perro se frote los "
        "ojos y consultar si hay irritacion persistente.",
    },
    "Boa constrictor": {
        "common_name": "Boa (ochkan)",
        "risk_level": "BAJO",
        "toxicity": "No venenosa; el riesgo es por constriccion o mordedura "
        "mecanica.",
        "symptoms": "Heridas por mordida, estres y posibles marcas de presion.",
        "first_aid": "Separar con cuidado a los animales, limpiar y "
        "desinfectar heridas y vigilar signos de dolor.",
    },
    "Ctenosaura similis": {
        "common_name": "Iguana negra",
        "risk_level": "BAJO",
        "toxicity": "No venenosa; riesgo por mordida defensiva o latigazos con "
        "la cola.",
        "symptoms": "Heridas superficiales por mordida o arananzos.",
        "first_aid": "Limpiar y desinfectar la herida; vigilar signos de "
        "infeccion.",
    },
    "Odocoileus virginianus": {
        "common_name": "Venado cola blanca",
        "risk_level": "NINGUNO",
        "toxicity": "Especie herbivora no toxica; sin riesgo quimico para el "
        "canino.",
        "symptoms": "Sin sintomas de toxicidad esperados.",
        "first_aid": "No requiere primeros auxilios por toxicidad.",
    },
}


def _norm(scientific_name: str) -> str:
    return (scientific_name or "").strip().lower()


_CURATED_NORM = {_norm(k): v for k, v in CURATED_BY_SCIENTIFIC.items()}


def get_curated(scientific_name: str) -> dict[str, str] | None:
    """Devuelve la ficha curada para un nombre cientifico, o ``None``."""
    return _CURATED_NORM.get(_norm(scientific_name))
