"""Local Streamlit chat interface for FinDoc Assistant."""
from uuid import uuid4

import streamlit as st

from src.orchestrator import Orchestrator
from src.retriever import Retriever

st.set_page_config(page_title='FinDoc Assistant', page_icon='📄')
st.title('FinDoc Assistant')
st.caption('P15 · Financial Document Knowledge Q&A · Synthetic DemoCo corpus')
st.info('Answers use the local fictional documents only. No live market data or investment recommendations.')


@st.cache_resource
def get_retriever():
    return Retriever()


if 'session_id' not in st.session_state:
    st.session_state.session_id = uuid4().hex
if 'turns' not in st.session_state:
    st.session_state.turns = []

try:
    engine = Orchestrator(retriever=get_retriever())
except Exception as exc:
    st.error('Could not load the local knowledge index. Run python -m scripts.check_retrieval and restart the app.')
    st.stop()

with st.sidebar:
    st.header('Knowledge base')
    st.write(f'{len(engine.retriever.store.chunks)} indexed passages · local MiniLM + Qwen2.5')
    st.caption('Session: ' + st.session_state.session_id[:12])
    if st.button('New conversation'):
        engine.memory.reset_session(st.session_state.session_id)
        st.session_state.session_id = uuid4().hex
        st.session_state.turns = []
        st.rerun()
    st.markdown('**Example questions**')
    st.markdown('- What was revenue from operations in FY2025?\n- How much debt was outstanding at FY2025 year-end?\n- How much of that is due within the following financial year?')


def show_answer(response):
    st.write(response['answer'])
    st.caption('Status: ' + response['status'])
    for citation in response['citations']:
        locator = f"page {citation['page']}" if citation['format'] == 'pdf' else citation.get('section') or 'TXT'
        if citation.get('line_start') is not None:
            locator += f" (lines {citation['line_start']}–{citation['line_end']})"
        st.markdown(f"- **{citation['filename']}** — {locator} · `{citation['chunk_id']}`")
        with st.expander('Source excerpt: ' + citation['chunk_id']):
            chunk = next((c for c in engine.retriever.store.chunks if c.chunk_id == citation['chunk_id']), None)
            if chunk:
                st.text(chunk.text)
    trace_id = response.get('trace_id')
    if trace_id:
        trace = engine.memory.get_trace(trace_id, st.session_state.session_id)
        if trace:
            with st.expander('Execution trace'):
                st.json(trace.model_dump(mode='json'))


for question, response in st.session_state.turns:
    with st.chat_message('user'):
        st.write(question)
    with st.chat_message('assistant'):
        show_answer(response)

question = st.chat_input('Ask a question about the financial documents', max_chars=1000)
if question:
    with st.chat_message('user'):
        st.write(question)
    with st.chat_message('assistant'):
        with st.spinner('Retrieving evidence and generating answer...'):
            result = engine.process_query(st.session_state.session_id, question).model_dump(mode='json')
        show_answer(result)
    st.session_state.turns.append((question, result))
