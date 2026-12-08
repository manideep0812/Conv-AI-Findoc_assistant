"""Deterministic tests: no model download or running Ollama needed beyond installed imports."""
import json
from unittest.mock import Mock

import pytest
from src.memory import MemoryStore
from src.orchestrator import Orchestrator, resolve_query
from src.schemas import ActiveContext, SessionState, Chunk, Evidence, ModelAnswer
from src.validation import validate_answer, CitationError


@pytest.fixture
def evidence():
    return [Evidence(chunk=Chunk(document_id='D02', filename='Financial_Statements_FY2025.pdf',
        format='pdf', page=1, text='Borrowings were INR 180 crore on 31 March 2025. INR 60 crore is due by 31 March 2026.',
        chunk_id='D02-p001-c001', corpus_revision='v1', token_count=25), score=0.8)]


def test_reject_fabricated_source(evidence):
    with pytest.raises(CitationError):
        validate_answer(ModelAnswer(status='answered', answer='Unsupported', source_ids=['D99-p001-c001']), evidence)


def test_resolve_followup():
    state = SessionState(session_id='a', active_context=ActiveContext(topic='borrowings', period='FY2025', reporting_date='2025-03-31'))
    query, _, _, clarification = resolve_query('How much of that is due within the following financial year?', state)
    assert not clarification and 'borrowings' in query and '2026-03-31' in query


def test_new_topic_supersedes_old():
    state = SessionState(session_id='a', active_context=ActiveContext(topic='borrowings', period='FY2025', document_id='D02'))
    _, doc, active, _ = resolve_query('What is the planned capital expenditure in FY2026 according to the investor presentation?', state)
    assert doc == 'D04' and active.topic == 'capital expenditure' and active.period == 'FY2026'


def test_persistent_session_and_error(tmp_path, evidence):
    memory = MemoryStore(tmp_path / 'test.sqlite3')
    retriever = Mock()
    retriever.retrieve.return_value = evidence
    client = Mock()
    client.chat.return_value = json.dumps({'status':'answered','answer':'INR 180 crore as of 31 March 2025.','source_ids':['D02-p001-c001']})
    engine = Orchestrator(retriever, memory, client)
    answer = engine.process_query('A', 'How much debt was outstanding at FY2025 year-end?')
    assert answer.status == 'answered' and answer.citations[0].page == 1
    reopened = MemoryStore(memory.path)
    assert reopened.load_state('A').active_context.reporting_date == '2025-03-31'
    assert len(reopened.load_state('A').recent_messages) == 2
    assert reopened.load_state('B').recent_messages == []
    client.chat.side_effect = RuntimeError('simulated local failure')
    error = engine.process_query('A', 'How much of that is due within the following financial year?')
    assert error.status == 'error' and not error.citations
    assert reopened.get_trace(error.trace_id, 'A').error_stage == 'generation'
    assert reopened.load_state('A').active_context.topic == 'borrowings'
    reopened.reset_session('A')
    assert reopened.load_state('A').recent_messages == []
    assert reopened.get_trace(error.trace_id, 'A') is None


def test_early_fallbacks(tmp_path):
    retriever, client = Mock(), Mock()
    engine = Orchestrator(retriever, MemoryStore(tmp_path / 'test.sqlite3'), client)
    assert engine.process_query('A', ' ').status == 'invalid_input'
    assert engine.process_query('A', 'What is the share price today?').status == 'insufficient_evidence'
    assert engine.process_query('A', 'How much of that is due?').status == 'clarification'
    retriever.retrieve.assert_not_called()
    client.chat.assert_not_called()
