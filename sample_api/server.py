"""Local demo only. Each scenario gets a private SQLite file and loopback port."""
import json
import re
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, HTTPServer
from threading import Thread

from utilities.database import connect


def initialize(path):
    with connect(path) as db:
        db.execute("""CREATE TABLE orders (
            id INTEGER PRIMARY KEY, item TEXT NOT NULL, quantity INTEGER NOT NULL
        )""")


class OrdersHandler(BaseHTTPRequestHandler):
    def reply(self, status, body):
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_POST(self):
        if self.path != "/orders":
            return self.reply(404, {"error": "Unknown endpoint"})
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if not 0 < length <= 8192:
                raise ValueError
            body = json.loads(self.rfile.read(length))
        except ValueError:
            return self.reply(400, {"error": "Invalid JSON"})

        if not isinstance(body, dict):
            return self.reply(400, {"error": "Expected an object"})
        item, quantity = body.get("item"), body.get("quantity")
        if not isinstance(item, str) or not item.strip():
            return self.reply(422, {"error": "Item is required"})
        if type(quantity) is not int or not 1 <= quantity <= 100:
            return self.reply(422, {"error": "Quantity must be 1 to 100"})

        with connect(self.server.db_path) as db:
            cursor = db.execute("INSERT INTO orders(item, quantity) VALUES (?, ?)",
                                (item.strip(), quantity))
            order_id = cursor.lastrowid
        self.reply(201, {"id": order_id, "item": item.strip(), "quantity": quantity})

    def do_GET(self):
        match = re.fullmatch(r"/orders/([0-9]{1,18})", self.path)
        if not match:
            return self.reply(404, {"error": "Unknown endpoint"})
        with connect(self.server.db_path) as db:
            row = db.execute("SELECT id, item, quantity FROM orders WHERE id = ?",
                             (int(match[1]),)).fetchone()
        if row is None:
            return self.reply(404, {"error": "Order not found"})
        self.reply(200, dict(row))

    def log_message(self, format, *args):
        pass  # Client-side logging captures the request and status.


@contextmanager
def running_api(path):
    initialize(path)
    with HTTPServer(("127.0.0.1", 0), OrdersHandler) as server:
        server.db_path = path
        thread = Thread(target=server.serve_forever, args=(0.05,), daemon=True)
        thread.start()
        try:
            yield f"http://127.0.0.1:{server.server_port}"
        finally:
            server.shutdown()
            thread.join()
