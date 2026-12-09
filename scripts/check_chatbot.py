"""Real end-to-end scenario execution. Records prompts, outputs, citations and traces."""
import json
import re
from pathlib import Path
from tempfile import TemporaryDirectory

from src.memory import MemoryStore
from src.orchestrator import Orchestrator
from src.retriever import Retriever
from src.schemas import ModelAnswer

# Expected facts used ONLY for evaluation, never for generation or indexing.
CASES = [
    ('UC01', 'revenue', 'What was revenue from operations in FY2025?', 'answered', 'D01-p001-c001', [('1250',), ('crore',), ('2025',)]),
    ('UC02', 'margin', "What prevented profitability from reaching management's margin target?", 'answered', 'D01-p002-c001', [('input cost', 'raw material cost'), ('underutiliz', 'underutilis', 'low utilization', 'low utilisation', 'capacity utilization', 'capacity utilisation'), ('12%', '12 percent'), ('14%', '14 percent')]),
    ('UC03', 'policy', 'When does the company record revenue for products sold?', 'answered', 'D02-p002-c001', [('control',), ('delivery',)]),
    ('UC04a', 'debt', 'How much debt was outstanding at FY2025 year-end?', 'answered', 'D02-p001-c001', [('180',), ('crore',)]),
    ('UC04b', 'debt', 'How much of that is due within the following financial year?', 'answered', 'D02-p001-c001', [('60',), ('crore',), ('2026',)]),
    ('UC05', 'capex', 'According to the investor presentation, what is the planned FY2026 capital expenditure, and is it guaranteed?', 'answered', 'D04-p002-c001', [('100',), ('crore',), ('2026',), ('not guaranteed', 'not a guaranteed', 'no,', 'not a guarantee'), ('approval',), ('market condition',), ('execution risk',)]),
    ('UC06', 'working-capital', 'What did management say about improving working capital?', 'answered', 'D03-s003-c001', [('collection delay',), ('inventory management',), ('no numerical', 'not disclosed', 'not disclose', 'no specific', 'not provided', 'no numeric')]),
    ('N01', 'live', 'What is its share price today?', 'insufficient_evidence', None, []),
    ('N02', 'empty', '   ', 'invalid_input', None, []),
    ('N03', 'ambiguous', 'How much of that is due within the following financial year?', 'clarification', None, []),
]


def observe(messages, schema):
    # Exact messages actually sent, including supplied evidence.
    print('PROMPT:', json.dumps(messages, ensure_ascii=False), flush=True)


def main():
    print('Loading persisted semantic index...', flush=True)
    retriever = Retriever()
    print('Structured response schema:', json.dumps(ModelAnswer.model_json_schema()), flush=True)
    results = []
    with TemporaryDirectory() as directory:
        memory = MemoryStore(Path(directory) / 'evaluation.sqlite3')
        engine = Orchestrator(retriever=retriever, memory=memory, prompt_observer=observe)
        for case, session, question, status, expected_source, fact_groups in CASES:
            print(f'\n=== {case} ===\nSESSION: {session}\nQUESTION: {question!r}', flush=True)
            before = memory.load_state(session)
            print('PRIOR CONTEXT:', before.active_context.model_dump_json())
            print('EXPECTED:', status, expected_source, fact_groups)
            result = engine.process_query(session, question)
            trace = memory.get_trace(result.trace_id, session)
            print('ACTUAL:', result.model_dump_json(indent=2))
            print('TRACE:', trace.model_dump_json(indent=2) if trace else 'missing')
            text = result.answer.lower().replace(',', '')
            def contains(term):
                term = term.lower().replace(',', '')
                if term.isdigit():
                    return bool(re.search(r'(?<!\d)' + re.escape(term) + r'(?!\d)', text))
                return term in text
            checks = {'status': result.status == status,
                      'source': expected_source in [c.chunk_id for c in result.citations] if expected_source else not result.citations,
                      'facts': all(any(contains(term) for term in group) for group in fact_groups),
                      'trace': trace is not None}
            if case == 'UC04b':
                checks['context'] = bool(trace and trace.resolved_query and 'borrowings' in trace.resolved_query and 'FY2026' in trace.resolved_query)
            if case == 'UC05':
                checks['document_filter'] = bool(trace and trace.document_filter == 'D04')
            if case.startswith('N'):
                checks['no_model_call'] = bool(trace and trace.latency_ms.generation is None)
            passed = all(checks.values())
            print('AUTOMATED CHECKS:', json.dumps(checks), 'PASS' if passed else 'REVIEW', flush=True)
            results.append((case, passed))
        print('\n=== SUMMARY ===')
        for case, passed in results:
            print(f'{case}: {"PASS" if passed else "REVIEW"}')
        print(f'Automated scenario checks: {sum(p for _, p in results)}/{len(results)}')
        print('Manual review still required: compare every answer claim with its cited passage; word checks do not establish entailment.')
    if not all(p for _, p in results):
        raise SystemExit(1)


if __name__ == '__main__':
    main()
