import json
from unittest.mock import Mock

from helpers.orders import assert_json_status, order_payload
from services.orders import OrdersService
from utilities.evidence import save_evidence
from utilities.logger import scenario_logger


def test_create_and_evidence(tmp_path):
    api = Mock()
    payload = order_payload("Tea", 2)
    response = api.fetch.return_value
    response.status = 201
    response.headers = {"content-type": "application/json; charset=utf-8"}
    response.json.return_value = {"id": 1, **payload, "token": "private"}
    with scenario_logger(tmp_path) as logger:
        service = OrdersService(api, logger)
        assert_json_status(service.create(payload), 201)
        save_evidence(tmp_path, service.history, None, False, logger)
    api.fetch.assert_called_once_with("/orders", method="POST", data=payload,
                                      timeout=10000, max_redirects=0)
    history = json.loads((tmp_path / "requests.json").read_text())
    assert history[0]["body"] == {"id": 1, **payload}
    assert "HTTP 201" in (tmp_path / "api.log").read_text()


def test_lookup():
    api = Mock()
    api.fetch.return_value.headers = {}
    service = OrdersService(api, Mock())
    service.get(42)
    api.fetch.assert_called_once_with("/orders/42", method="GET",
                                      timeout=10000, max_redirects=0)
