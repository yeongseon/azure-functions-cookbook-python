import logging

import azure.functions as func
import pytest

from function_app import app


@pytest.fixture(scope="module")
def _registered_trigger():
    return next(f for f in app.get_functions() if f.get_function_name() == "queue_identity_trigger")


def test_registered_queue_trigger_logs_status_without_payload(caplog, _registered_trigger):
    trigger = _registered_trigger
    binding = trigger.get_bindings()[0].get_dict_repr()
    assert binding["queueName"] == "tasks"
    assert binding["connection"] == "AzureWebJobsStorage"
    with caplog.at_level(logging.INFO):
        trigger.get_user_function()(func.QueueMessage(body=b"private-message"))
    assert "Processed storage queue message from tasks" in caplog.messages
    assert "private-message" not in caplog.text


def test_registered_queue_trigger_rejects_invalid_utf8(_registered_trigger):
    with pytest.raises(UnicodeDecodeError):
        _registered_trigger.get_user_function()(func.QueueMessage(body=b"\xff"))
