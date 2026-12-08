"""One bounded structured generation attempt."""
from src.model import OllamaClient
from src.prompts import build_messages
from src.schemas import ModelAnswer


def generate_answer(question, evidence, context=None, client=None, observer=None):
    client = client or OllamaClient()
    messages = build_messages(question, evidence, context)
    schema = ModelAnswer.model_json_schema()
    if observer:
        observer(messages, schema)
    raw = client.chat(messages, response_format=schema, temperature=0.1)
    return ModelAnswer.model_validate_json(raw)
