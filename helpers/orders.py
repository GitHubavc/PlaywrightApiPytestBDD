def order_payload(item, quantity):
    return {"item": item, "quantity": quantity}


def assert_json_status(response, expected):
    assert response.status == expected, f"Expected HTTP {expected}, got {response.status}"
    assert response.headers["content-type"].split(";")[0] == "application/json"
