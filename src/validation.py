"""Validate source membership and resolve citations from trusted metadata."""
from src.schemas import Citation, FinalResponse


class CitationError(ValueError):
    pass


def validate_answer(answer, evidence, trace_id=None):
    lookup = {item.chunk.chunk_id: item.chunk for item in evidence}
    citations = []
    for source_id in answer.source_ids:
        if source_id not in lookup:
            raise CitationError(f'Unknown source ID: {source_id}')
        chunk = lookup[source_id]
        citations.append(Citation(**chunk.model_dump(include=set(Citation.model_fields))))
    return FinalResponse(status=answer.status, answer=answer.answer,
        citations=citations, trace_id=trace_id)
