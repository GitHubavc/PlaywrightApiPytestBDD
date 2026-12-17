"""Exercise the real HTTP parser and SQLite without opening a TCP port."""
import io
import json
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from sample_api.server import OrdersHandler, initialize
from utilities.database import find_order, order_count


@pytest.fixture
def database(tmp_path):
    path = tmp_path / "test.db"
    initialize(path)
    return path


def send(database, method, path, body=b""):
    message = (f"{method} {path} HTTP/1.0\r\nContent-Type: application/json\r\n"
               f"Content-Length: {len(body)}\r\n\r\n").encode() + body
    client = Mock()
    client.makefile.return_value = io.BytesIO(message)
    output = io.BytesIO()
    client.sendall.side_effect = output.write
    OrdersHandler(client, ("127.0.0.1", 1), SimpleNamespace(db_path=database))
    headers, data = output.getvalue().split(b"\r\n\r\n", 1)
    assert b"Content-Type: application/json" in headers
    return int(headers.split()[1]), json.loads(data)


@pytest.mark.parametrize("quantity", [1, 2, 100])
def test_save_and_read(database, quantity):
    payload = {"item": "Chef's tea", "quantity": quantity}
    status, order = send(database, "POST", "/orders", json.dumps(payload).encode())
    assert status == 201
    assert order == {"id": 1, **payload}
    assert find_order(database, 1) == order
    assert send(database, "GET", "/orders/1") == (200, order)


@pytest.mark.parametrize("quantity", [-1, 0, 101, True, "2", None])
def test_invalid_quantity(database, quantity):
    body = json.dumps({"item": "Tea", "quantity": quantity}).encode()
    assert send(database, "POST", "/orders", body) == (
        422, {"error": "Quantity must be 1 to 100"}
    )
    assert order_count(database) == 0


@pytest.mark.parametrize("body,status", [(b"{", 400), (b"[]", 400), (b"{}", 422)])
def test_bad_input(database, body, status):
    assert send(database, "POST", "/orders", body)[0] == status
    assert order_count(database) == 0


def test_missing(database):
    assert send(database, "GET", "/orders/999") == (404, {"error": "Order not found"})
