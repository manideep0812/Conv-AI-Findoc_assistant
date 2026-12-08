
from collections import Counter
from pathlib import Path

import pymupdf
import pytest

from src.ingestion import (
    IngestionError,
    load_manifest,
    extract_pdf,
    extract_txt,
    extract_documents,
)
from src.schemas import PageRecord


ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture(scope="module")
def records():
    return extract_documents(ROOT)


def normalize(text):
    return " ".join(text.split())


# Actual dataset integration tests

def test_corpus_record_counts(records):

    counts = Counter(
        record.document_id for record in records
    )

    assert len(records) == 12

    assert counts == {
        "D01": 2,
        "D02": 2,
        "D03": 4,
        "D04": 2,
        "D05": 2,
    }

    assert all(
        isinstance(record, PageRecord)
        for record in records
    )


def test_pdf_page_provenance(records):

    pdf_records = [
        record for record in records
        if record.format == "pdf"
    ]

    assert len(pdf_records) == 8

    for document_id in ["D01", "D02", "D04", "D05"]:

        pages = [
            record.page
            for record in pdf_records
            if record.document_id == document_id
        ]

        assert pages == [1, 2]

    assert all(
        record.section is None
        for record in pdf_records
    )


def test_txt_section_provenance(records):

    txt_records = [
        record for record in records
        if record.format == "txt"
    ]

    expected = [
        ("Preamble", 1, 3),
        ("Section 1 - Operating performance", 5, 7),
        ("Section 2 - Capacity ramp-up", 9, 11),
        ("Section 3 - Working capital", 13, 15),
    ]

    actual = [
        (
            record.section,
            record.line_start,
            record.line_end,
        )
        for record in txt_records
    ]

    assert actual == expected

    source = (
        ROOT / "data" / "documents"
        / "Earnings_Call_FY2025.txt"
    )

    lines = source.read_text(
        encoding="utf-8-sig"
    ).splitlines()

    for record in txt_records:

        assert record.page is None

        expected_text = "\n".join(
            lines[
                record.line_start - 1:record.line_end
            ]
        )

        assert record.text == expected_text


def test_financial_content_preserved(records):

    annual_page1 = next(
        record for record in records
        if record.document_id == "D01"
        and record.page == 1
    )

    annual_page2 = next(
        record for record in records
        if record.document_id == "D01"
        and record.page == 2
    )

    financial_page1 = next(
        record for record in records
        if record.document_id == "D02"
        and record.page == 1
    )

    financial_page2 = next(
        record for record in records
        if record.document_id == "D02"
        and record.page == 2
    )

    investor_page2 = next(
        record for record in records
        if record.document_id == "D04"
        and record.page == 2
    )

    working_capital = next(
        record for record in records
        if record.document_id == "D03"
        and record.section == "Section 3 - Working capital"
    )

    assert "INR 1,250 crore" in annual_page1.text
    assert "12%" in annual_page2.text
    assert "14%" in annual_page2.text

    assert "higher input costs" in annual_page2.text
    assert "underutilization" in annual_page2.text

    assert "INR 180 crore" in financial_page1.text
    assert "INR 60 crore" in financial_page1.text
    assert "31 March 2026" in financial_page1.text

    assert "control of the goods passes to the customer" in (
        normalize(financial_page2.text)
    )

    assert "INR 100 crore" in investor_page2.text
    assert "not a guaranteed commitment" in (
        normalize(investor_page2.text)
    )

    assert "collection delays" in working_capital.text
    assert "inventory management" in working_capital.text


# PDF extraction edge cases

def test_empty_pdf_page_skipped(tmp_path):

    path = tmp_path / "sample.pdf"

    with pymupdf.open() as document:

        document.new_page()

        page = document.new_page()

        page.insert_text(
            (72, 72),
            "Revenue was INR 100 crore."
        )

        document.save(path)

    result = extract_pdf(path, "D99")

    assert len(result) == 1
    assert result[0].page == 2
    assert "INR 100 crore" in result[0].text


def test_pdf_without_extractable_text(tmp_path):

    path = tmp_path / "blank.pdf"

    with pymupdf.open() as document:
        document.new_page()
        document.save(path)

    with pytest.raises(
        IngestionError,
        match="No extractable text"
    ):
        extract_pdf(path, "D99")


def test_corrupt_pdf(tmp_path):

    path = tmp_path / "corrupt.pdf"

    path.write_bytes(b"This is not a valid PDF.")

    with pytest.raises(
        IngestionError,
        match="PDF extraction failed"
    ):
        extract_pdf(path, "D99")


# TXT extraction edge cases

def test_empty_txt(tmp_path):

    path = tmp_path / "empty.txt"

    path.write_text(
        "   \n\n",
        encoding="utf-8"
    )

    with pytest.raises(
        IngestionError,
        match="No extractable text"
    ):
        extract_txt(path, "D99")


def test_plain_txt_without_sections(tmp_path):

    path = tmp_path / "plain.txt"

    path.write_text(
        "Revenue was INR 100 crore.\n"
        "Profit was INR 10 crore.\n",
        encoding="utf-8"
    )

    result = extract_txt(path, "D99")

    assert len(result) == 1
    assert result[0].section == "Preamble"
    assert result[0].line_start == 1
    assert result[0].line_end == 2


# Manifest and missing-document tests

def test_missing_manifest(tmp_path):

    with pytest.raises(
        IngestionError,
        match="Dataset manifest not found"
    ):
        load_manifest(tmp_path / "missing.csv")


@pytest.mark.parametrize(
    "content, expected_error",
    [
        (
            "document_id,filename\nD01,a.pdf\n",
            "missing required columns",
        ),
        (
            "document_id,filename,format\n",
            "manifest is empty",
        ),
        (
            "document_id,filename,format\n"
            "D01,a.pdf,pdf\nD01,b.pdf,pdf\n",
            "Duplicate document ID",
        ),
        (
            "document_id,filename,format\n"
            "D01,a.pdf,pdf\nD02,a.pdf,pdf\n",
            "Duplicate filename",
        ),
        (
            "document_id,filename,format\n"
            "D01,a.docx,docx\n",
            "Unsupported document format",
        ),
        (
            "document_id,filename,format\n"
            "D01,../a.pdf,pdf\n",
            "Invalid filename or format",
        ),
        (
            "document_id,filename,format\n"
            "D01\n",
            "empty document ID or filename",
        ),
    ],
)
def test_invalid_manifest(
    tmp_path,
    content,
    expected_error,
):

    path = tmp_path / "manifest.csv"

    path.write_text(
        content,
        encoding="utf-8"
    )

    with pytest.raises(
        IngestionError,
        match=expected_error
    ):
        load_manifest(path)


def test_missing_document(tmp_path):

    data_dir = tmp_path / "data"

    data_dir.mkdir()

    (data_dir / "documents").mkdir()

    manifest = data_dir / "dataset_manifest.csv"

    manifest.write_text(
        "document_id,filename,format\n"
        "D01,missing.pdf,pdf\n",
        encoding="utf-8"
    )

    with pytest.raises(
        IngestionError,
        match="Document not found"
    ):
        extract_documents(tmp_path)
