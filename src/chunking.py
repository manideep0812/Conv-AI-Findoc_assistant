
import hashlib
import json
import os
import re
from dataclasses import dataclass
from pathlib import Path

from dotenv import load_dotenv
from transformers import AutoTokenizer

from src.schemas import PageRecord, Chunk


load_dotenv(Path(__file__).resolve().parents[1] / ".env")


class ChunkingError(RuntimeError):
    pass


@dataclass(frozen=True)
class ChunkConfig:

    embedding_model: str = (
        "sentence-transformers/all-MiniLM-L6-v2"
    )
    chunk_size: int = 200
    chunk_overlap: int = 30

    def __post_init__(self):
        if not isinstance(self.embedding_model, str) or not self.embedding_model.strip():
            raise ValueError("Embedding model must not be empty.")

        if type(self.chunk_size) is not int:
            raise ValueError("Chunk size must be an integer.")

        if type(self.chunk_overlap) is not int:
            raise ValueError("Chunk overlap must be an integer.")


        if self.chunk_size <= 0:
            raise ValueError(
                "Chunk size must be positive."
            )

        if not 0 <= self.chunk_overlap < self.chunk_size:
            raise ValueError(
                "Invalid chunk overlap."
            )

    @classmethod
    def from_env(cls):

        return cls(
            embedding_model=os.getenv(
                "EMBEDDING_MODEL",
                "sentence-transformers/all-MiniLM-L6-v2"
            ),
            chunk_size=int(
                os.getenv("CHUNK_SIZE", "200")
            ),
            chunk_overlap=int(
                os.getenv("CHUNK_OVERLAP", "30")
            ),
        )


def clean_text(text: str) -> str:

    cleaned_lines = []

    for line in text.splitlines():

        line = line.strip()

        if not line:
            continue

        if line.startswith("Fictional data for P15 |"):

            line = line.split("|", 1)[1].strip()

            line = re.sub(
                r"\s+Page\s+\d+\s+of\s+\d+\s*$",
                "",
                line,
                flags=re.IGNORECASE,
            )

        cleaned_lines.append(line)

    return re.sub(
        r"\s+",
        " ",
        " ".join(cleaned_lines)
    ).strip()


def compute_corpus_revision(
    records: list[PageRecord],
) -> str:

    serialized = json.dumps(
        [
            record.model_dump(mode="json")
            for record in records
        ],
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":"),
    )

    return hashlib.sha256(
        serialized.encode("utf-8")
    ).hexdigest()


def get_source_prefix(record: PageRecord) -> str:

    if record.format == "pdf":

        return (
            f"{record.document_id}"
            f"-p{record.page:03d}"
        )

    if record.section == "Preamble":
        return f"{record.document_id}-s000"

    match = re.match(
        r"Section\s+(\d+)",
        record.section or "",
        flags=re.IGNORECASE,
    )

    if match:

        section_number = int(match.group(1))

        return (
            f"{record.document_id}"
            f"-s{section_number:03d}"
        )

    if record.line_start is not None:
        return (
            f"{record.document_id}"
            f"-l{record.line_start:05d}"
        )

    raise ChunkingError(
        f"Unable to identify source: {record.filename}"
    )


def split_text(text, tokenizer, config):

    encoded = tokenizer(
        text,
        add_special_tokens=False,
        return_offsets_mapping=True,
        truncation=False,
        verbose=False,
    )

    offsets = encoded["offset_mapping"]
    total_tokens = len(offsets)

    if total_tokens == 0:
        return []

    boundaries = [0]

    for index, (start_char, _) in enumerate(
        offsets[1:], start=1
    ):

        if (
            start_char > 0
            and text[start_char - 1].isspace()
        ):
            boundaries.append(index)

    boundaries.append(total_tokens)

    passages = []
    start = 0

    while start < total_tokens:

        target_end = min(
            start + config.chunk_size,
            total_tokens
        )

        possible_ends = [
            boundary
            for boundary in boundaries
            if start < boundary <= target_end
        ]

        if not possible_ends:
            raise ChunkingError(
                "A text span exceeds the chunk size "
                "without a safe whitespace boundary."
            )

        end = max(possible_ends)

        passage = text[
            offsets[start][0]:offsets[end - 1][1]
        ].strip()

        token_count = len(
            tokenizer(
                passage,
                add_special_tokens=False,
                truncation=False,
                verbose=False,
            )["input_ids"]
        )

        if not 0 < token_count <= config.chunk_size:
            raise ChunkingError(
                "Generated chunk has an invalid token count."
            )

        passages.append((passage, token_count))

        if end == total_tokens:
            break

        target_start = end - config.chunk_overlap

        candidates = [
            boundary
            for boundary in boundaries
            if start < boundary <= target_start
        ]

        start = max(candidates) if candidates else end

    return passages


def create_chunks(
    records: list[PageRecord],
    config: ChunkConfig | None = None,
    tokenizer=None,
) -> list[Chunk]:

    if not records:
        raise ChunkingError(
            "No document records supplied."
        )

    config = config or ChunkConfig.from_env()

    if tokenizer is None:

        try:
            tokenizer = AutoTokenizer.from_pretrained(
                config.embedding_model,
                use_fast=True,
            )

        except Exception as exc:
            raise ChunkingError(
                f"Tokenizer loading failed: {exc}"
            ) from exc

    if not tokenizer.is_fast:
        raise ChunkingError(
            "A fast tokenizer is required."
        )

    special_tokens = (
        tokenizer.num_special_tokens_to_add(pair=False)
    )

    if config.chunk_size + special_tokens > 256:
        raise ChunkingError(
            "Chunk size exceeds the MiniLM input budget."
        )

    corpus_revision = compute_corpus_revision(records)

    chunks = []
    used_ids = set()

    for record in records:

        text = clean_text(record.text)

        if not text:
            raise ChunkingError(
                f"Empty cleaned record: {record.filename}"
            )

        source_prefix = get_source_prefix(record)

        passages = split_text(
            text,
            tokenizer,
            config,
        )

        if not passages:
            raise ChunkingError(
                f"No tokens extracted: {record.filename}"
            )

        for index, (passage, token_count) in enumerate(
            passages, start=1
        ):

            chunk_id = (
                f"{source_prefix}-c{index:03d}"
            )

            if chunk_id in used_ids:
                raise ChunkingError(
                    f"Duplicate chunk ID: {chunk_id}"
                )

            chunk = Chunk(
                **record.model_dump(exclude={"text"}),
                text=passage,
                chunk_id=chunk_id,
                corpus_revision=corpus_revision,
                token_count=token_count,
            )

            chunks.append(chunk)
            used_ids.add(chunk_id)

    return chunks
