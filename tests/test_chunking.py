
from pathlib import Path

import pytest
from transformers import AutoTokenizer

from src.chunking import (
    ChunkConfig,
    ChunkingError,
    clean_text,
    compute_corpus_revision,
    get_source_prefix,
    split_text,
    create_chunks,
)
from src.ingestion import extract_documents
from src.schemas import PageRecord, Chunk


ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def config():
    return ChunkConfig()


@pytest.fixture(scope="module")
def tokenizer(config):
    return AutoTokenizer.from_pretrained(
        config.embedding_model,
        use_fast=True,
        local_files_only=True,
    )


@pytest.fixture(scope="module")
def records():
    return extract_documents(ROOT)


@pytest.fixture(scope="module")
def chunks(records, config, tokenizer):
    return create_chunks(
        records,
        config,
        tokenizer,
    )


# Actual financial dataset tests

def test_corpus_chunk_counts(records, chunks):

    assert len(records) == 12
    assert len(chunks) == 12

    assert all(
        isinstance(chunk, Chunk)
        for chunk in chunks
    )

    assert {
        chunk.document_id for chunk in chunks
    } == {
        "D01", "D02", "D03", "D04", "D05"
    }


def test_unique_chunk_ids(chunks):

    ids = [
        chunk.chunk_id for chunk in chunks
    ]

    assert len(ids) == len(set(ids))


def test_token_limits(chunks, config, tokenizer):

    for chunk in chunks:

        actual_tokens = len(
            tokenizer(
                chunk.text,
                add_special_tokens=False,
                truncation=False,
            )["input_ids"]
        )

        assert chunk.token_count == actual_tokens
        assert 0 < actual_tokens <= config.chunk_size


def test_source_metadata_preserved(records, chunks):

    source_fields = [
        "document_id",
        "filename",
        "format",
        "page",
        "section",
        "line_start",
        "line_end",
    ]

    for chunk in chunks:

        matches = [
            record for record in records
            if all(
                getattr(record, field)
                == getattr(chunk, field)
                for field in source_fields
            )
        ]

        assert len(matches) == 1


def test_financial_information_preserved(chunks):

    lookup = {
        chunk.chunk_id: chunk.text
        for chunk in chunks
    }

    assert "INR 1,250 crore" in (
        lookup["D01-p001-c001"]
    )

    assert "INR 180 crore" in (
        lookup["D02-p001-c001"]
    )

    assert "INR 60 crore" in (
        lookup["D02-p001-c001"]
    )

    assert "31 March 2026" in (
        lookup["D02-p001-c001"]
    )

    assert "12%" in lookup["D01-p002-c001"]
    assert "14%" in lookup["D01-p002-c001"]

    assert "INR 100 crore" in (
        lookup["D04-p002-c001"]
    )

    assert "not a guaranteed commitment" in (
        lookup["D04-p002-c001"]
    )

    assert "collection delays" in (
        lookup["D03-s003-c001"]
    )

    assert "inventory management" in (
        lookup["D03-s003-c001"]
    )


# Text preprocessing tests

def test_whitespace_normalization():

    text = (
        "Revenue was INR 1,250 crore.\n\n"
        "Operating margin was 12%."
    )

    result = clean_text(text)

    assert result == (
        "Revenue was INR 1,250 crore. "
        "Operating margin was 12%."
    )


def test_footer_cleaning():

    text = (
        "Revenue was INR 100 crore.\n"
        "Fictional data for P15 | "
        "All amounts in INR crore unless noted"
        "         Page 1 of 2"
    )

    result = clean_text(text)

    assert "Fictional data for P15" not in result
    assert "Page 1 of 2" not in result
    assert "INR 100 crore" in result
    assert "All amounts in INR crore" in result


# Corpus revision tests

def test_corpus_revision_deterministic(records):

    first = compute_corpus_revision(records)
    second = compute_corpus_revision(records)

    assert first == second
    assert len(first) == 64
    assert int(first, 16) >= 0


def test_corpus_revision_changes(records):

    modified = list(records)

    modified[0] = records[0].model_copy(
        update={
            "text": records[0].text
            + " Additional disclosure."
        }
    )

    assert (
        compute_corpus_revision(records)
        != compute_corpus_revision(modified)
    )


def test_chunks_share_corpus_revision(records, chunks):

    revision = compute_corpus_revision(records)

    assert all(
        chunk.corpus_revision == revision
        for chunk in chunks
    )


def test_deterministic_chunks(
    records,
    chunks,
    config,
    tokenizer,
):

    repeated = create_chunks(
        records,
        config,
        tokenizer,
    )

    assert [
        chunk.model_dump() for chunk in chunks
    ] == [
        chunk.model_dump() for chunk in repeated
    ]


# Long-document and overlap tests

def test_long_document_overlap(config, tokenizer):

    text = " ".join(
        ["revenue", "profit", "assets", "debt"]
        * 125
    )

    record = PageRecord(
        document_id="D99",
        filename="long_document.pdf",
        format="pdf",
        page=1,
        text=text,
    )

    result = create_chunks(
        [record],
        config,
        tokenizer,
    )

    assert len(result) == 3

    assert [
        chunk.chunk_id for chunk in result
    ] == [
        "D99-p001-c001",
        "D99-p001-c002",
        "D99-p001-c003",
    ]

    original_tokens = tokenizer(
        text,
        add_special_tokens=False,
    )["input_ids"]

    chunk_tokens = [
        tokenizer(
            chunk.text,
            add_special_tokens=False,
        )["input_ids"]
        for chunk in result
    ]

    for current, following in zip(
        chunk_tokens,
        chunk_tokens[1:],
    ):

        assert (
            current[-config.chunk_overlap:]
            == following[:config.chunk_overlap]
        )

    reconstructed = list(chunk_tokens[0])

    for tokens in chunk_tokens[1:]:
        reconstructed.extend(
            tokens[config.chunk_overlap:]
        )

    assert reconstructed == original_tokens

    assert all(
        chunk.token_count <= config.chunk_size
        for chunk in result
    )


def test_no_overlap(tokenizer):

    config = ChunkConfig(
        chunk_size=100,
        chunk_overlap=0,
    )

    text = " ".join(
        ["revenue", "profit", "assets", "debt"]
        * 75
    )

    passages = split_text(
        text,
        tokenizer,
        config,
    )

    assert len(passages) == 3

    assert " ".join(
        passage for passage, _ in passages
    ) == text


def test_short_document_single_chunk(
    config,
    tokenizer,
):

    text = "Revenue was INR 100 crore."

    passages = split_text(
        text,
        tokenizer,
        config,
    )

    assert len(passages) == 1
    assert passages[0][0] == text


# Configuration and negative tests

@pytest.mark.parametrize(
    "size, overlap",
    [
        (0, 0),
        (-100, 0),
        (200, -1),
        (200, 200),
        (200, 250),
    ],
)
def test_invalid_chunk_configuration(size, overlap):

    with pytest.raises(ValueError):
        ChunkConfig(
            chunk_size=size,
            chunk_overlap=overlap,
        )


def test_empty_document_collection(config, tokenizer):

    with pytest.raises(
        ChunkingError,
        match="No document records",
    ):
        create_chunks(
            [],
            config,
            tokenizer,
        )


def test_excessive_model_token_budget(
    records,
    tokenizer,
):

    config = ChunkConfig(
        chunk_size=300,
        chunk_overlap=30,
    )

    with pytest.raises(
        ChunkingError,
        match="input budget",
    ):
        create_chunks(
            records,
            config,
            tokenizer,
        )


def test_duplicate_source_record(
    records,
    config,
    tokenizer,
):

    with pytest.raises(
        ChunkingError,
        match="Duplicate chunk ID",
    ):
        create_chunks(
            [records[0], records[0]],
            config,
            tokenizer,
        )


def test_source_prefixes(records):

    prefixes = {
        get_source_prefix(record)
        for record in records
    }

    assert "D01-p001" in prefixes
    assert "D02-p002" in prefixes
    assert "D03-s000" in prefixes
    assert "D03-s003" in prefixes
 
 
@pytest.mark.parametrize("model", ["", " ", None])

def test_invalid_embedding_model(model):

    with pytest.raises(ValueError, match="Embedding model"):

        ChunkConfig(embedding_model=model)
 
 
@pytest.mark.parametrize("size", [100.5, "200", True])

def test_non_integer_chunk_size(size):

    with pytest.raises(ValueError, match="Chunk size"):

        ChunkConfig(chunk_size=size)
 
 
@pytest.mark.parametrize("overlap", [10.5, "30", False])

def test_non_integer_chunk_overlap(overlap):

    with pytest.raises(ValueError, match="Chunk overlap"):

        ChunkConfig(chunk_overlap=overlap)

