
from typing import Annotated, Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    field_validator,
    model_validator,
)


NonBlank = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1)
]

ModelStatus = Literal[
    "answered",
    "insufficient_evidence",
    "clarification",
]

ResponseStatus = Literal[
    "answered",
    "insufficient_evidence",
    "clarification",
    "invalid_input",
    "error",
]


class FinDocSchema(BaseModel):
    model_config = ConfigDict(
        extra="forbid",
        allow_inf_nan=False,
    )


# Document ingestion and source metadata

class SourceLocator(FinDocSchema):
    document_id: NonBlank
    filename: NonBlank
    format: Literal["pdf", "txt"]

    page: int | None = Field(default=None, ge=1)
    section: NonBlank | None = None
    line_start: int | None = Field(default=None, ge=1)
    line_end: int | None = Field(default=None, ge=1)

    @model_validator(mode="after")
    def validate_location(self):

        if self.format == "pdf":
            if self.page is None:
                raise ValueError("PDF records require a page number.")

            if any(
                value is not None
                for value in (
                    self.section,
                    self.line_start,
                    self.line_end,
                )
            ):
                raise ValueError(
                    "PDF records cannot contain TXT locators."
                )

        if self.format == "txt":
            if self.page is not None:
                raise ValueError(
                    "TXT records cannot contain PDF page numbers."
                )

            if self.section is None and self.line_start is None:
                raise ValueError(
                    "TXT records require a section or line range."
                )

            if (self.line_start is None) != (self.line_end is None):
                raise ValueError(
                    "Both line_start and line_end are required."
                )

            if (
                self.line_start is not None
                and self.line_end < self.line_start
            ):
                raise ValueError("Invalid line range.")

        return self


class PageRecord(SourceLocator):
    text: str

    @field_validator("text")
    @classmethod
    def validate_text(cls, value):
        if not value.strip():
            raise ValueError("Document text cannot be empty.")

        return value


# Chunking and semantic retrieval

class Chunk(PageRecord):
    chunk_id: NonBlank
    corpus_revision: NonBlank
    token_count: int = Field(gt=0)


class Evidence(FinDocSchema):
    chunk: Chunk
    score: float = Field(ge=-1.0, le=1.0)


class IndexManifest(FinDocSchema):
    embedding_model: NonBlank
    dimension: int = Field(gt=0)
    chunk_size: int = Field(gt=0)
    chunk_overlap: int = Field(ge=0)
    file_hashes: dict[str, str]
    corpus_revision: NonBlank
    count: int = Field(ge=0)

    @model_validator(mode="after")
    def validate_chunk_configuration(self):
        if self.chunk_overlap >= self.chunk_size:
            raise ValueError(
                "Chunk overlap must be smaller than chunk size."
            )

        return self


# Conversation memory

class ActiveContext(FinDocSchema):
    entity: str | None = None
    topic: str | None = None
    period: str | None = None
    document_id: str | None = None
    reporting_date: str | None = None


class ConversationMessage(FinDocSchema):
    role: Literal["user", "assistant"]
    content: NonBlank
    status: ResponseStatus | None = None
    source_ids: list[NonBlank] = Field(default_factory=list)


class SessionState(FinDocSchema):
    session_id: NonBlank
    active_context: ActiveContext = Field(
        default_factory=ActiveContext
    )
    recent_messages: list[ConversationMessage] = Field(
        default_factory=list
    )


# Language model response

class ModelAnswer(FinDocSchema):
    status: ModelStatus
    answer: NonBlank
    source_ids: list[NonBlank]

    @model_validator(mode="after")
    def validate_answer(self):

        if self.status == "answered":
            if not self.source_ids:
                raise ValueError(
                    "Answered responses require source IDs."
                )

            if len(self.source_ids) != len(set(self.source_ids)):
                raise ValueError("Duplicate source IDs detected.")

        elif self.source_ids:
            raise ValueError(
                "Non-answered responses must not contain source IDs."
            )

        return self


# Validated application response

class Citation(SourceLocator):
    chunk_id: NonBlank


class FinalResponse(FinDocSchema):
    status: ResponseStatus
    answer: NonBlank
    citations: list[Citation] = Field(default_factory=list)
    trace_id: str | None = None

    @model_validator(mode="after")
    def validate_citations(self):

        if self.status == "answered" and not self.citations:
            raise ValueError(
                "Answered responses require citations."
            )

        if self.status != "answered" and self.citations:
            raise ValueError(
                "Non-answered responses must not contain citations."
            )

        citation_ids = [
            citation.chunk_id for citation in self.citations
        ]

        if len(citation_ids) != len(set(citation_ids)):
            raise ValueError("Duplicate citations detected.")

        return self


# Execution trace and latency tracking

class RankedEvidence(FinDocSchema):
    chunk_id: NonBlank
    score: float = Field(ge=-1.0, le=1.0)


class LatencyMetrics(FinDocSchema):
    retrieval: float | None = Field(default=None, ge=0)
    generation: float | None = Field(default=None, ge=0)
    total: float | None = Field(default=None, ge=0)


class TurnTrace(FinDocSchema):
    trace_id: NonBlank
    session_id: NonBlank
    original_query: str
    resolved_query: str | None = None
    action: NonBlank
    document_filter: str | None = None

    ranked_evidence: list[RankedEvidence] = Field(
        default_factory=list
    )

    model_status: ModelStatus | None = None
    validated_status: ResponseStatus | None = None

    latency_ms: LatencyMetrics = Field(
        default_factory=LatencyMetrics
    )

    error_stage: str | None = None
