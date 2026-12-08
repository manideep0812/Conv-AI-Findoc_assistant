
import json
from unittest.mock import Mock

import pytest
from pydantic import ValidationError

from src.schemas import Chunk, Evidence, ModelAnswer
from src.generator import generate_answer
from src.prompts import build_messages
from src.validation import validate_answer, CitationError


@pytest.fixture
def evidence():
    return [
        Evidence(
            chunk=Chunk(
                document_id="D01",
                filename="Annual_Report_FY2025.pdf",
                format="pdf",
                page=1,
                text=(
                    "Revenue from operations in FY2025 "
                    "was INR 1,250 crore."
                ),
                chunk_id="D01-p001-c001",
                corpus_revision="v1",
                token_count=20
            ),
            score=0.95
        )
    ]


def test_prompt_contains_question_and_evidence(evidence):
    question = "What was the revenue in FY2025?"

    messages = build_messages(question, evidence)

    assert messages[0]["role"] == "system"
    assert messages[1]["role"] == "user"

    payload = json.loads(messages[1]["content"])

    assert payload["question"] == question
    assert len(payload["excerpts"]) == 1
    assert payload["excerpts"][0]["source_id"] == "D01-p001-c001"
    assert "1,250 crore" in payload["excerpts"][0]["text"]


def test_structured_answer_generation(evidence):
    client = Mock()

    client.chat.return_value = json.dumps({
        "status": "answered",
        "answer": "FY2025 revenue was INR 1,250 crore.",
        "source_ids": ["D01-p001-c001"]
    })

    answer = generate_answer(
        "What was the revenue in FY2025?",
        evidence,
        client=client
    )

    assert answer.status == "answered"
    assert "FY2025" in answer.answer
    assert "1,250" in answer.answer
    assert answer.source_ids == ["D01-p001-c001"]

    client.chat.assert_called_once()

    assert client.chat.call_args.kwargs["response_format"] == (
        ModelAnswer.model_json_schema()
    )


def test_valid_citation_resolution(evidence):
    answer = ModelAnswer(
        status="answered",
        answer="FY2025 revenue was INR 1,250 crore.",
        source_ids=["D01-p001-c001"]
    )

    result = validate_answer(answer, evidence)

    assert result.status == "answered"
    assert len(result.citations) == 1
    assert result.citations[0].document_id == "D01"
    assert result.citations[0].page == 1
    assert result.citations[0].filename == "Annual_Report_FY2025.pdf"


def test_reject_fabricated_citation(evidence):
    answer = ModelAnswer(
        status="answered",
        answer="Revenue was INR 1,250 crore.",
        source_ids=["D99-p001-c001"]
    )

    with pytest.raises(CitationError):
        validate_answer(answer, evidence)


def test_duplicate_citation_handling(evidence):
    try:
        answer = ModelAnswer(
            status="answered",
            answer="FY2025 revenue was INR 1,250 crore.",
            source_ids=[
                "D01-p001-c001",
                "D01-p001-c001"
            ]
        )

        result = validate_answer(answer, evidence)

    except (ValidationError, CitationError):
        return

    assert len(result.citations) == 1


def test_insufficient_evidence_response(evidence):
    client = Mock()

    client.chat.return_value = json.dumps({
        "status": "insufficient_evidence",
        "answer": "The supplied documents do not support this answer.",
        "source_ids": []
    })

    answer = generate_answer(
        "What is the current share price?",
        evidence,
        client=client
    )

    result = validate_answer(answer, evidence)

    assert result.status == "insufficient_evidence"
    assert len(result.citations) == 0


def test_malformed_model_response(evidence):
    client = Mock()
    client.chat.return_value = "This is not valid JSON."

    with pytest.raises(ValidationError):
        generate_answer(
            "What was the revenue?",
            evidence,
            client=client
        )


def test_invalid_response_status(evidence):
    client = Mock()

    client.chat.return_value = json.dumps({
        "status": "unknown_status",
        "answer": "Invalid response",
        "source_ids": []
    })

    with pytest.raises(ValidationError):
        generate_answer(
            "What was the revenue?",
            evidence,
            client=client
        )


def test_margin_answer_structure():
    evidence = [
        Evidence(
            chunk=Chunk(
                document_id="D01",
                filename="Annual_Report_FY2025.pdf",
                format="pdf",
                page=2,
                text=(
                    "The actual operating margin was 12% "
                    "against a target of 14%. Higher input costs "
                    "and temporary underutilization of the new "
                    "production facility affected profitability."
                ),
                chunk_id="D01-p002-c001",
                corpus_revision="v1",
                token_count=40
            ),
            score=0.92
        )
    ]

    client = Mock()

    client.chat.return_value = json.dumps({
        "status": "answered",
        "answer": (
            "The actual operating margin was 12% against "
            "a target of 14% due to higher input costs and "
            "temporary underutilization of the new facility."
        ),
        "source_ids": ["D01-p002-c001"]
    })

    answer = generate_answer(
        "Why was the operating margin target not achieved?",
        evidence,
        client=client
    )

    result = validate_answer(answer, evidence)

    assert result.status == "answered"
    assert "12%" in result.answer
    assert "14%" in result.answer
    assert "input costs" in result.answer
    assert "underutilization" in result.answer
    assert len(result.citations) == 1
    assert result.citations[0].page == 2


