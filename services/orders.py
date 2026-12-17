class OrdersService:
    def __init__(self, request_context, logger):
        self.api = request_context
        self.log = logger
        self.history = []

    def create(self, payload):
        return self._send("POST", "/orders", data=payload)

    def get(self, order_id):
        return self._send("GET", f"/orders/{order_id}")

    def _send(self, method, path, **kwargs):
        entry = {"method": method, "path": path}
        self.history.append(entry)
        self.log.info("%s %s", method, path)
        response = self.api.fetch(path, method=method, timeout=10000,
                                  max_redirects=0, **kwargs)
        entry["status"] = response.status
        self.log.info("HTTP %s", response.status)
        # Only synthetic order fields are included in the evidence.
        if "application/json" in response.headers.get("content-type", ""):
            body = response.json()
            if isinstance(body, dict):
                entry["body"] = {k: body[k] for k in ("id", "item", "quantity", "error")
                                 if k in body}
        return response
