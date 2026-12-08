
import csv
import re
from pathlib import Path

import pymupdf

from src.schemas import PageRecord


class IngestionError(RuntimeError):
    pass


SECTION_PATTERN = re.compile(
    r"^\[(Section\s+\d+\s*-\s*.+)\]$",
    re.IGNORECASE,
)


def load_manifest(manifest_path: Path) -> list[dict]:

    if not manifest_path.is_file():
        raise IngestionError(
            f"Dataset manifest not found: {manifest_path}"
        )

    with manifest_path.open(
        "r", encoding="utf-8-sig", newline=""
    ) as file:

        reader = csv.DictReader(file)

        required_fields = {
            "document_id",
            "filename",
            "format",
        }

        if not required_fields.issubset(
            reader.fieldnames or []
        ):
            raise IngestionError(
                "Dataset manifest is missing required columns."
            )

        records = list(reader)

    if not records:
        raise IngestionError("Dataset manifest is empty.")

    document_ids = set()
    filenames = set()

    for record in records:

        document_id = (record.get("document_id") or "").strip()
        filename = (record.get("filename") or "").strip()
        file_format = (record.get("format") or "").strip().lower()

        if not document_id or not filename:
            raise IngestionError(
                "Manifest contains an empty document ID or filename."
            )

        if document_id in document_ids:
            raise IngestionError(
                f"Duplicate document ID: {document_id}"
            )

        if filename in filenames:
            raise IngestionError(
                f"Duplicate filename: {filename}"
            )

        if file_format not in {"pdf", "txt"}:
            raise IngestionError(
                f"Unsupported document format: {file_format}"
            )

        if (
            Path(filename).name != filename
            or Path(filename).suffix.lower() != f".{file_format}"
        ):
            raise IngestionError(
                f"Invalid filename or format: {filename}"
            )

        document_ids.add(document_id)
        filenames.add(filename)

        record["document_id"] = document_id
        record["filename"] = filename
        record["format"] = file_format

    return records


def extract_pdf(
    path: Path,
    document_id: str,
) -> list[PageRecord]:

    records = []

    try:
        with pymupdf.open(path) as document:

            for page_number, page in enumerate(
                document, start=1
            ):

                text = page.get_text(
                    "text", sort=True
                ).strip()

                if not text:
                    print(
                        f"WARNING: Empty page skipped: "
                        f"{path.name}, page {page_number}"
                    )
                    continue

                records.append(
                    PageRecord(
                        document_id=document_id,
                        filename=path.name,
                        format="pdf",
                        page=page_number,
                        text=text,
                    )
                )

    except Exception as exc:
        raise IngestionError(
            f"PDF extraction failed: {path.name}: {exc}"
        ) from exc

    if not records:
        raise IngestionError(
            f"No extractable text in PDF: {path.name}"
        )

    return records


def extract_txt(
    path: Path,
    document_id: str,
) -> list[PageRecord]:

    records = []

    try:
        lines = path.read_text(
            encoding="utf-8-sig"
        ).splitlines()

    except (OSError, UnicodeError) as exc:
        raise IngestionError(
            f"TXT extraction failed: {path.name}: {exc}"
        ) from exc

    current_section = "Preamble"
    section_start = 1
    section_lines = []

    def save_section(start, content, section):

        if not any(line.strip() for line in content):
            return

        first = 0
        last = len(content) - 1

        while not content[first].strip():
            first += 1

        while not content[last].strip():
            last -= 1

        text = "\n".join(content[first:last + 1])

        records.append(
            PageRecord(
                document_id=document_id,
                filename=path.name,
                format="txt",
                section=section,
                line_start=start + first,
                line_end=start + last,
                text=text,
            )
        )

    for line_number, line in enumerate(lines, start=1):

        match = SECTION_PATTERN.match(line.strip())

        if match:

            save_section(
                section_start,
                section_lines,
                current_section,
            )

            current_section = match.group(1)
            section_start = line_number
            section_lines = [line]

        else:
            section_lines.append(line)

    save_section(
        section_start,
        section_lines,
        current_section,
    )

    if not records:
        raise IngestionError(
            f"No extractable text in TXT: {path.name}"
        )

    return records


def extract_documents(
    root: str | Path,
) -> list[PageRecord]:

    root = Path(root)

    manifest_path = root / "data" / "dataset_manifest.csv"
    documents_path = root / "data" / "documents"

    manifest = load_manifest(manifest_path)

    all_records = []

    for entry in manifest:

        document_id = entry["document_id"]
        filename = entry["filename"]
        file_format = entry["format"]

        path = documents_path / filename

        if not path.is_file():
            raise IngestionError(
                f"Document not found: {filename}"
            )

        if file_format == "pdf":

            records = extract_pdf(
                path, document_id
            )

        else:

            records = extract_txt(
                path, document_id
            )

        all_records.extend(records)

    if not all_records:
        raise IngestionError(
            "No document records were extracted."
        )

    return all_records
