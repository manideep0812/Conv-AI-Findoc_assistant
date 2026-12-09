"""Finite goal/action loop: resolve, retrieve, generate, validate, persist."""
import logging
import os
import re
import time
from uuid import uuid4

from src.generator import generate_answer
from src.memory import MemoryStore
from src.model import OllamaClient
from src.retriever import Retriever
from src.schemas import ActiveContext, FinalResponse, TurnTrace, RankedEvidence
from src.validation import validate_answer

LOG = logging.getLogger(__name__)
TOPICS = [
    ('borrowings', r'\b(debt|borrowings?|loans?|repayments?|maturity)\b'),
    ('revenue recognition', r'\b(recogni[sz]\w*|record\w* revenue|accounting policy)\b'),
    ('capital expenditure', r'\b(capex|capital expenditure|capital spending)\b'),
    ('working capital', r'\b(working capital|collection delays|inventory management)\b'),
    ('operating margin', r'\b(margin|profitability)\b'),
    ('revenue', r'\b(revenue|sales|turnover)\b'),
    ('profit', r'\b(profit|earnings)\b'),
    ('risks', r'\b(risks?|liquidity)\b'),
]
DOC_ALIASES = {
    'D01': ('annual report',), 'D02': ('financial statements',),
    'D03': ('earnings call', 'earnings-call'),
    'D04': ('investor presentation',), 'D05': ('risk management report',),
}
FOLLOWUP = re.compile(r'\b(of that|of it|of those|this amount|that amount|following financial year|next financial year|same period|what about|how about|and how much|and when|it|they|those|that)\b', re.I)
OUT_OF_SCOPE = re.compile(r'\b(share price|stock price|market price|buy or sell|should i (buy|sell|invest)|investment recommendation|price target)\b', re.I)


def explicit_topic(question):
    return next((name for name, pattern in TOPICS if re.search(pattern, question, re.I)), None)


def resolve_query(question, state):
    old = state.active_context
    lower = question.lower()
    selected = [doc for doc, aliases in DOC_ALIASES.items()
                if re.search(r'\b' + doc.lower() + r'\b', lower)
                or any(alias in lower or alias.replace(' ', '_') in lower for alias in aliases)]
    if len(selected) > 1:
        return None, None, old, 'Please ask about one document at a time.'
    explicit = explicit_topic(question)
    periods = re.findall(r'\bFY\s*(20\d{2})\b', question, re.I)
    period = 'FY' + periods[0] if len(set(periods)) == 1 else None
    follow = bool(FOLLOWUP.search(question)) and not explicit
    # A new explicit subject supersedes prior context. Pronoun-only turns inherit it.
    if follow and not old.topic:
        return None, None, old, 'Which financial metric or topic are you referring to?'
    doc = selected[0] if selected else (old.document_id if follow else None)
    topic = explicit or (old.topic if follow else None)
    period = period or (old.period if follow else None)
    resolved = question
    if follow:
        parts = [p for p in (period, topic) if p]
        resolved = f'{question} (Refers to {" ".join(parts)}.)'
        if re.search(r'\b(following|next) financial year\b', question, re.I) and old.period and re.fullmatch(r'FY20\d{2}', old.period):
            next_period = 'FY' + str(int(old.period[2:]) + 1)
            resolved += f' Following financial year means {next_period}.'
            if old.reporting_date and re.fullmatch(r'20\d{2}-\d{2}-\d{2}', old.reporting_date):
                next_date = str(int(old.reporting_date[:4]) + 1) + old.reporting_date[4:]
                resolved += f' Due by {next_date}.'
    context = ActiveContext(entity='DemoCo', topic=topic, period=period, document_id=doc,
                            reporting_date=old.reporting_date if follow else None)
    return resolved, doc, context, None


def update_reporting_date(context, citations, evidence):
    # Derive the reporting date from cited text, not an invented year-end date.
    if context.topic == 'borrowings' and context.period and not context.reporting_date:
        year = context.period[2:]
        selected = {c.chunk_id for c in citations}
        for item in evidence:
            if item.chunk.chunk_id in selected and re.search(r'\b31 March ' + re.escape(year) + r'\b', item.chunk.text):
                context.reporting_date = f'{year}-03-31'
                break
    return context


class Orchestrator:
    def __init__(self, retriever=None, memory=None, client=None, prompt_observer=None):
        self.retriever = retriever
        self.memory = memory if memory is not None else MemoryStore()
        self.client = client if client is not None else OllamaClient()
        self.prompt_observer = prompt_observer
        self.min_score = float(os.getenv('MIN_RETRIEVAL_SCORE', '0.20'))

    def process_query(self, session_id, question):
        start = time.perf_counter()
        question = question if isinstance(question, str) else ''
        trace = TurnTrace(trace_id=uuid4().hex, session_id=session_id,
                          original_query=question, action='validate')
        active = None
        stage = 'input'
        try:
            if not question.strip() or len(question) > 1000:
                trace.action = 'reject_input'
                response = FinalResponse(status='invalid_input', answer='Enter a nonempty question of at most 1000 characters.', trace_id=trace.trace_id)
            elif OUT_OF_SCOPE.search(question):
                trace.action = 'abstain_out_of_scope'
                response = FinalResponse(status='insufficient_evidence', answer='The available financial documents do not provide live market prices or investment recommendations.', trace_id=trace.trace_id)
            else:
                stage = 'memory_read'
                state = self.memory.load_state(session_id)
                stage = 'resolve_query'
                resolved, doc, candidate_context, clarification = resolve_query(question.strip(), state)
                trace.resolved_query = resolved
                trace.document_filter = doc
                if clarification:
                    trace.action = 'clarify'
                    response = FinalResponse(status='clarification', answer=clarification, trace_id=trace.trace_id)
                else:
                    stage = 'retrieval'
                    trace.action = 'retrieve'
                    tick = time.perf_counter()
                    try:
                        if self.retriever is None:
                            self.retriever = Retriever()
                        ranked = self.retriever.retrieve(resolved, document_id=doc)
                    finally:
                        trace.latency_ms.retrieval = (time.perf_counter() - tick) * 1000
                    trace.ranked_evidence = [RankedEvidence(chunk_id=e.chunk.chunk_id, score=e.score) for e in ranked]
                    evidence = [e for e in ranked if e.score >= self.min_score]
                    if not evidence:
                        trace.action = 'abstain_weak_retrieval'
                        response = FinalResponse(status='insufficient_evidence', answer='The available documents do not contain sufficient relevant evidence.', trace_id=trace.trace_id)
                    else:
                        stage = 'generation'
                        trace.action = 'generate'
                        tick = time.perf_counter()
                        try:
                            # Use only the resolved context, not stale prior topics on a new question.
                            prompt_state = state.model_copy(update={'active_context': candidate_context})
                            model_answer = generate_answer(resolved, evidence, prompt_state, self.client, self.prompt_observer)
                        finally:
                            trace.latency_ms.generation = (time.perf_counter() - tick) * 1000
                        trace.model_status = model_answer.status
                        stage = 'citation_validation'
                        response = validate_answer(model_answer, evidence, trace.trace_id)
                        trace.action = response.status
                        if response.status == 'answered':
                            active = update_reporting_date(candidate_context, response.citations, evidence)
        except Exception as exc:
            LOG.warning('FinDoc %s failed: %s', stage, type(exc).__name__)
            trace.action = 'error'
            trace.error_stage = stage
            response = FinalResponse(status='error', answer='The request could not be completed. Check the local model, index or application logs.', trace_id=trace.trace_id)
        trace.validated_status = response.status
        trace.latency_ms.total = (time.perf_counter() - start) * 1000
        try:
            self.memory.append_turn(session_id, question, response, trace, active)
        except Exception:
            LOG.exception('FinDoc state persistence failed')
            return FinalResponse(status='error', answer='Conversation state could not be saved. Please check the local database.', trace_id=trace.trace_id)
        return response


def process_query(session_id, question):
    return Orchestrator().process_query(session_id, question)
