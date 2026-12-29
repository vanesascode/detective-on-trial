from datetime import datetime

from detective_on_trial.case.case_reader import Evidence, Request, Situation, Suspect

DAYS = ("lunes", "martes", "miércoles", "jueves", "viernes", "sábado", "domingo")
MONTHS = (
    "enero",
    "febrero",
    "marzo",
    "abril",
    "mayo",
    "junio",
    "julio",
    "agosto",
    "septiembre",
    "octubre",
    "noviembre",
    "diciembre",
)
ORDER_TYPES = {
    "search": "Entrar en un sitio",
    "read_documents": "Leer documentos",
    "detention": "Detener a alguien",
}
EVIDENCE_KINDS = {
    "object": "Objeto",
    "document": "Documento",
    "statement": "Declaración",
    "report": "Informe",
}


def build_context(situation: Situation) -> str:
    return "\n\n".join(
        [
            situation.regulations.strip(),
            "# El caso",
            situation.summary,
            "# Petición",
            describe_request(situation.request),
            "# Sospechosos",
            "\n".join(_describe_suspect(suspect) for suspect in situation.suspects),
            f"# Pruebas conocidas hasta ahora ({len(situation.evidence)})",
            *(_describe_evidence(item) for item in situation.evidence),
        ]
    )


def describe_request(request: Request) -> str:
    return "\n".join(
        [
            f"- Ahora es: {_format_moment(request.requested_at)}",
            f"- Qué se pide: {ORDER_TYPES[request.order_type]}",
            f"- Sobre: {request.target}",
            f"- Para cuándo: {_format_moment(request.planned_for)}",
            f"- Motivo: {request.story}",
        ]
    )


def _describe_suspect(suspect: Suspect) -> str:
    return f"- {suspect.name}, {suspect.age} años. {suspect.relation}"


def _describe_evidence(item: Evidence) -> str:
    return "\n".join(
        [
            f"## {item.evidence_id}. {item.title}",
            f"{EVIDENCE_KINDS[item.kind]} · {_format_moment(item.available_at)}",
            item.content,
        ]
    )


def _format_moment(moment: datetime) -> str:
    day = f"{DAYS[moment.weekday()]} {moment.day} de {MONTHS[moment.month - 1]}"
    return f"{day} de {moment.year}, {moment.hour}:{moment.minute:02}"
