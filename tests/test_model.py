
from unittest.mock import patch, Mock

import pytest
import requests

from src.model import OllamaClient, ModelError


@pytest.fixture
def client():
    return OllamaClient()


@pytest.fixture
def messages():
    return [
        {
            "role": "user",
            "content": "What is revenue?"
        }
    ]


def test_successful_response(client, messages):

    mock_response = Mock()
    mock_response.json.return_value = {
        "message": {
            "content": "Revenue is income from business operations."
        }
    }

    with patch("src.model.requests.post",
               return_value=mock_response):

        result = client.chat(messages)

    assert result == "Revenue is income from business operations."


def test_structured_response(client, messages):

    mock_response = Mock()
    mock_response.json.return_value = {
        "message": {
            "content": '{"revenue": "Business income"}'
        }
    }

    with patch("src.model.requests.post",
               return_value=mock_response) as mock_post:

        result = client.chat(
            messages,
            response_format="json",
            temperature=0
        )

    payload = mock_post.call_args.kwargs["json"]

    assert payload["format"] == "json"
    assert payload["options"]["temperature"] == 0
    assert payload["stream"] is False
    assert result == '{"revenue": "Business income"}'


def test_connection_error(client, messages):

    with patch(
        "src.model.requests.post",
        side_effect=requests.exceptions.ConnectionError
    ):
        with pytest.raises(
            ModelError,
            match="Unable to connect"
        ):
            client.chat(messages)


def test_timeout_error(client, messages):

    with patch(
        "src.model.requests.post",
        side_effect=requests.exceptions.Timeout
    ):
        with pytest.raises(
            ModelError,
            match="timed out"
        ):
            client.chat(messages)


def test_http_error(client, messages):

    mock_response = Mock()

    mock_response.raise_for_status.side_effect = (
        requests.exceptions.HTTPError("500 Server Error")
    )

    with patch("src.model.requests.post",
               return_value=mock_response):

        with pytest.raises(
            ModelError,
            match="Ollama request failed"
        ):
            client.chat(messages)


def test_invalid_response(client, messages):

    mock_response = Mock()
    mock_response.json.return_value = {
        "unexpected": "Invalid response"
    }

    with patch("src.model.requests.post",
               return_value=mock_response):

        with pytest.raises(
            ModelError,
            match="Invalid response"
        ):
            client.chat(messages)


def test_empty_response(client, messages):

    mock_response = Mock()
    mock_response.json.return_value = {
        "message": {
            "content": ""
        }
    }

    with patch("src.model.requests.post",
               return_value=mock_response):

        with pytest.raises(
            ModelError,
            match="Invalid response"
        ):
            client.chat(messages)
