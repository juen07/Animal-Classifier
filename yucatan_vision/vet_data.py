"""Datos veterinarios curados, indexados por nombre cientifico.

Cuando el catalogo de especies se genera dinamicamente (p. ej. desde
iNaturalist), no todas las especies tendran ficha veterinaria. Este modulo
guarda la informacion curada a mano *por nombre cientifico*, de modo que al
sembrar la base de datos podamos enriquecer automaticamente las especies
conocidas y dejar el resto con la ficha vacia.

REGLA ESTRICTA: si una especie detectada no tiene registro o su campo de danos
(``toxicity``) esta vacio, el sistema emite obligatoriamente el mensaje:

    "No hay registro de toxicidad hacia caninos"

Las especies inofensivas o irrelevantes (mariposas, polillas, lagartijas
pequenas...) se dejan a proposito sin ficha: es el comportamiento esperado.

AVISO: esta informacion es orientativa y con fines educativos. No sustituye la
valoracion de un medico veterinario.
"""

from __future__ import annotations

# Ficha curada por nombre cientifico.
# Campos: common_name, risk_level, toxicity (danos hacia caninos), symptoms,
# first_aid.
CURATED_BY_SCIENTIFIC: dict[str, dict[str, str]] = {
    # ---------------------------------------------------------------- #
    # Anfibios: el riesgo canino mas frecuente en Yucatan (bufotoxinas)
    # ---------------------------------------------------------------- #
    "Rhinella horribilis": {
        "common_name": "Sapo gigante",
        "risk_level": "ALTO",
        "toxicity": "Secreta bufotoxinas por las glandulas parotidas; "
        "altamente toxico si el perro lo lame, muerde o lo lleva en la boca.",
        "symptoms": "Salivacion espumosa abundante, encias rojo ladrillo, "
        "vomito, temblores, convulsiones, ataxia y arritmias cardiacas.",
        "first_aid": "Enjuagar la boca con agua corriente de adelante hacia "
        "atras 10 minutos evitando que trague, limpiar encias con un pano "
        "humedo y acudir de inmediato al veterinario.",
    },
    "Incilius valliceps": {
        "common_name": "Sapo costero",
        "risk_level": "ALTO",
        "toxicity": "Secreciones cutaneas con bufotoxinas; muy irritantes y "
        "toxicas si el perro lo muerde o lame.",
        "symptoms": "Salivacion intensa, espuma en la boca, enrojecimiento de "
        "encias, vomito, desorientacion y temblores.",
        "first_aid": "Enjuagar la boca con agua corriente 10 minutos sin que "
        "trague y trasladar al veterinario si hay temblores o vomito.",
    },
    "Smilisca baudinii": {
        "common_name": "Rana arboricola mexicana",
        "risk_level": "BAJO",
        "toxicity": "Secreciones cutaneas irritantes leves; sin toxicidad "
        "sistemica relevante para el perro.",
        "symptoms": "Salivacion pasajera y molestia bucal si la muerde.",
        "first_aid": "Enjuagar la boca con agua y vigilar; consultar si la "
        "salivacion persiste.",
    },
    # ---------------------------------------------------------------- #
    # Aracnidos
    # ---------------------------------------------------------------- #
    "Centruroides gracilis": {
        "common_name": "Alacran cafe esbelto",
        "risk_level": "MEDIO",
        "toxicity": "Veneno neurotoxico por picadura; doloroso, rara vez letal "
        "en perros adultos sanos pero grave en cachorros.",
        "symptoms": "Dolor local intenso, inflamacion, temblores, inquietud, "
        "salivacion y respiracion agitada.",
        "first_aid": "Aplicar frio local, mantener al perro en reposo y acudir "
        "al veterinario si hay temblores o dificultad respiratoria.",
    },
    "Centruroides ochraceus": {
        "common_name": "Alacran yucateco de la corteza",
        "risk_level": "MEDIO",
        "toxicity": "Veneno neurotoxico por picadura; cuadro doloroso similar "
        "al de otros Centruroides.",
        "symptoms": "Dolor y edema local, temblores, agitacion y salivacion.",
        "first_aid": "Frio local, reposo y valoracion veterinaria si aparecen "
        "signos neurologicos.",
    },
    "Tliltocatl epicureanus": {
        "common_name": "Tarantula trasero oxidado de Yucatan",
        "risk_level": "BAJO",
        "toxicity": "Pelos urticantes de defensa y mordedura leve; produce "
        "irritacion mas que toxicidad sistemica.",
        "symptoms": "Estornudos, irritacion ocular o bucal, salivacion y "
        "frotamiento de la cara.",
        "first_aid": "Lavar la zona con agua, evitar que se frote los ojos y "
        "consultar si la irritacion persiste.",
    },
    "Tliltocatl vagans": {
        "common_name": "Tarantula rodilla roja",
        "risk_level": "BAJO",
        "toxicity": "Pelos urticantes y mordedura leve; irritacion local.",
        "symptoms": "Estornudos, irritacion ocular o bucal y salivacion.",
        "first_aid": "Lavar con agua y vigilar la irritacion.",
    },
    "Gasteracantha cancriformis": {
        "common_name": "Arana tejedora espinosa",
        "risk_level": "NINGUNO",
        "toxicity": "Inofensiva para perros; no muerde y no es toxica.",
        "symptoms": "Sin sintomas esperados.",
        "first_aid": "No requiere primeros auxilios.",
    },
    "Latrodectus mactans": {
        "common_name": "Viuda negra",
        "risk_level": "ALTO",
        "toxicity": "Veneno neurotoxico (latrotoxina) por mordedura; "
        "potencialmente grave en perros.",
        "symptoms": "Dolor intenso, rigidez muscular, temblores, calambres "
        "abdominales, vomito y paralisis progresiva.",
        "first_aid": "Urgencia veterinaria inmediata; no aplicar torniquete ni "
        "succionar la herida.",
    },
    # ---------------------------------------------------------------- #
    # Reptiles
    # ---------------------------------------------------------------- #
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
    "Crocodylus moreletii": {
        "common_name": "Cocodrilo de pantano",
        "risk_level": "ALTO",
        "toxicity": "No venenoso, pero es un depredador: el riesgo es de "
        "mordedura grave o ataque mortal cerca de cuerpos de agua.",
        "symptoms": "Heridas profundas, hemorragia, fracturas y shock.",
        "first_aid": "Alejar al perro del agua, controlar la hemorragia con "
        "presion y acudir de urgencia al veterinario.",
    },
    "Boa imperator": {
        "common_name": "Mazacuata (boa)",
        "risk_level": "BAJO",
        "toxicity": "No venenosa; el riesgo es por constriccion o mordedura "
        "mecanica.",
        "symptoms": "Heridas por mordida, estres y marcas de presion.",
        "first_aid": "Separar con cuidado a los animales, limpiar y "
        "desinfectar heridas y vigilar signos de dolor.",
    },
    "Ctenosaura similis": {
        "common_name": "Iguana negra de cola espinosa",
        "risk_level": "BAJO",
        "toxicity": "No venenosa; riesgo por mordida defensiva o latigazos con "
        "la cola.",
        "symptoms": "Heridas superficiales por mordida o aranazos.",
        "first_aid": "Limpiar y desinfectar la herida; vigilar signos de "
        "infeccion.",
    },
    "Basiliscus vittatus": {
        "common_name": "Toloque rayado",
        "risk_level": "NINGUNO",
        "toxicity": "No venenoso ni toxico; huye del perro.",
        "symptoms": "Sin sintomas esperados.",
        "first_aid": "No requiere primeros auxilios.",
    },
    # ---------------------------------------------------------------- #
    # Mamiferos
    # ---------------------------------------------------------------- #
    "Procyon lotor": {
        "common_name": "Mapache",
        "risk_level": "MEDIO",
        "toxicity": "No toxico, pero es agresivo al defenderse y transmite "
        "rabia, leptospirosis y el parasito Baylisascaris procyonis.",
        "symptoms": "Heridas por mordida y aranazos; posterior fiebre, apatia "
        "o signos neurologicos si hay contagio.",
        "first_aid": "Lavar la herida con agua y jabon 15 minutos y acudir al "
        "veterinario para valorar refuerzo antirrabico.",
    },
    "Nasua narica": {
        "common_name": "Coati / tejon",
        "risk_level": "MEDIO",
        "toxicity": "No toxico; riesgo por mordeduras y aranazos defensivos y "
        "por transmision de parasitos y rabia.",
        "symptoms": "Heridas por mordida o aranazo y posible infeccion.",
        "first_aid": "Lavar la herida con agua y jabon y consultar al "
        "veterinario sobre vacunacion antirrabica.",
    },
    "Urocyon cinereoargenteus": {
        "common_name": "Zorra gris",
        "risk_level": "MEDIO",
        "toxicity": "No toxica; riesgo por mordedura defensiva y transmision "
        "de rabia y sarna.",
        "symptoms": "Heridas por mordida; posteriormente prurito intenso o "
        "signos neurologicos si hay contagio.",
        "first_aid": "Lavar la herida con agua y jabon y acudir al veterinario "
        "para valorar la vacuna antirrabica.",
    },
    "Artibeus jamaicensis": {
        "common_name": "Murcielago frutero",
        "risk_level": "ALTO",
        "toxicity": "No toxico, pero es el principal reservorio de rabia; "
        "cualquier contacto o mordedura debe considerarse riesgo de rabia.",
        "symptoms": "Herida pequena facil de pasar por alto; semanas despues, "
        "cambios de conducta, salivacion y paralisis si hay rabia.",
        "first_aid": "No manipular el murcielago, lavar la herida con agua y "
        "jabon 15 minutos y acudir de inmediato al veterinario.",
    },
    "Sciurus yucatanensis": {
        "common_name": "Ardilla yucateca",
        "risk_level": "BAJO",
        "toxicity": "No toxica; solo muerde si se ve acorralada.",
        "symptoms": "Heridas superficiales por mordida.",
        "first_aid": "Limpiar y desinfectar la herida; vigilar infeccion.",
    },
    "Odocoileus virginianus": {
        "common_name": "Venado cola blanca",
        "risk_level": "NINGUNO",
        "toxicity": "Especie herbivora no toxica; sin riesgo quimico para el "
        "canino.",
        "symptoms": "Sin sintomas de toxicidad esperados.",
        "first_aid": "No requiere primeros auxilios por toxicidad.",
    },
    # ---------------------------------------------------------------- #
    # Insectos
    # ---------------------------------------------------------------- #
    "Apis mellifera": {
        "common_name": "Abeja melifera europea",
        "risk_level": "MEDIO",
        "toxicity": "Veneno inyectado por aguijon; una picadura es leve, pero "
        "un enjambre o una reaccion alergica puede ser mortal.",
        "symptoms": "Dolor e hinchazon local (sobre todo en hocico), urticaria, "
        "vomito, dificultad respiratoria o colapso si hay anafilaxia.",
        "first_aid": "Retirar el aguijon raspando (no con pinzas), aplicar "
        "frio y acudir de urgencia si hay hinchazon facial o dificultad para "
        "respirar.",
    },
    "Brachygastra mellifica": {
        "common_name": "Avispa mexicana de miel",
        "risk_level": "MEDIO",
        "toxicity": "Veneno por aguijon; puede picar repetidamente y ataca en "
        "grupo al defender el nido.",
        "symptoms": "Dolor e inflamacion, hinchazon facial, urticaria y, en "
        "casos graves, dificultad respiratoria.",
        "first_aid": "Aplicar frio local y acudir de urgencia si hay multiples "
        "picaduras o signos de alergia.",
    },
    "Polybia plebeja": {
        "common_name": "Avispa melifera de cinturon blanco",
        "risk_level": "MEDIO",
        "toxicity": "Veneno por aguijon con ataque en grupo al defender el "
        "nido.",
        "symptoms": "Dolor, inflamacion local y posible reaccion alergica.",
        "first_aid": "Frio local y valoracion veterinaria si hay multiples "
        "picaduras.",
    },
    "Neoponera villosa": {
        "common_name": "Hormiga cazadora gigante",
        "risk_level": "BAJO",
        "toxicity": "Picadura muy dolorosa con veneno local; sin toxicidad "
        "sistemica en perros sanos.",
        "symptoms": "Dolor agudo, enrojecimiento e inflamacion en la zona.",
        "first_aid": "Lavar con agua, aplicar frio y vigilar reacciones "
        "alergicas.",
    },
    "Ascalapha odorata": {
        "common_name": "Polilla bruja",
        "risk_level": "NINGUNO",
        "toxicity": "Inofensiva; no pica ni es toxica al ingerirse.",
        "symptoms": "Sin sintomas esperados.",
        "first_aid": "No requiere primeros auxilios.",
    },
}

# Sinonimos y nombres cientificos historicos.
# iNaturalist usa taxonomia actualizada; muchas fichas clasicas siguen citando
# el nombre antiguo. Este mapeo evita que una especie peligrosa (p. ej. el sapo
# gigante) caiga en la regla estricta solo por un cambio de nomenclatura.
SCIENTIFIC_ALIASES: dict[str, str] = {
    # El sapo gigante mesoamericano se separo de Rhinella marina.
    "Rhinella marina": "Rhinella horribilis",
    "Bufo marinus": "Rhinella horribilis",
    "Bufo valliceps": "Incilius valliceps",
    # El genero Brachypelma se dividio y estas especies pasaron a Tliltocatl.
    "Brachypelma vagans": "Tliltocatl vagans",
    "Brachypelma epicureanum": "Tliltocatl epicureanus",
    # La boa de Mesoamerica se elevo a especie propia.
    "Boa constrictor": "Boa imperator",
    # Sinonimos de la nauyaca y el coralillo.
    "Bothrops atrox asper": "Bothrops asper",
    "Micrurus diastema alienus": "Micrurus diastema",
}


def _norm(scientific_name: str) -> str:
    return (scientific_name or "").strip().lower()


_CURATED_NORM = {_norm(k): v for k, v in CURATED_BY_SCIENTIFIC.items()}
_ALIASES_NORM = {_norm(k): _norm(v) for k, v in SCIENTIFIC_ALIASES.items()}


def get_curated(scientific_name: str) -> dict[str, str] | None:
    """Devuelve la ficha curada para un nombre cientifico, o ``None``.

    Resuelve sinonimos y nombres cientificos antiguos antes de buscar.
    """
    key = _norm(scientific_name)
    if key in _CURATED_NORM:
        return _CURATED_NORM[key]
    alias = _ALIASES_NORM.get(key)
    if alias:
        return _CURATED_NORM.get(alias)
    return None
