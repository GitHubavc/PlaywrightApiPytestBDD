from pytest_bdd import given, parsers, scenarios, then, when

from helpers.orders import assert_json_status, order_payload
from utilities.database import find_order, order_count

scenarios("../features/orders.feature")


@given("the order database is empty")
def empty_database(orders, db_path):
    assert order_count(db_path) == 0


@given(parsers.parse('I want {quantity:d} units of "{item}"'), target_fixture="payload")
def prepare_order(item, quantity):
    return order_payload(item, quantity)


@given(parsers.parse('an existing order for {quantity:d} units of "{item}"'),
       target_fixture="existing")
def existing_order(orders, item, quantity):
    payload = order_payload(item, quantity)
    result = orders.create(payload)
    assert_json_status(result, 201)
    assert result.json() == {"id": result.json()["id"], **payload}
    return result.json()


@when("I submit the order", target_fixture="response")
def submit(orders, payload):
    return orders.create(payload)


@when("I retrieve that order", target_fixture="response")
def retrieve_existing(orders, existing):
    return orders.get(existing["id"])


@when(parsers.parse("I retrieve order {order_id:d}"), target_fixture="response")
def retrieve(orders, order_id):
    return orders.get(order_id)


@then(parsers.parse("the response status is {status:d}"))
def check_status(response, status):
    assert_json_status(response, status)


@then("the confirmed order matches my request")
def check_order(response, payload):
    body = response.json()
    assert type(body["id"]) is int and body["id"] > 0
    assert body == {"id": body["id"], **payload}


@then("the response matches the existing order")
def check_existing(response, existing):
    assert response.json() == existing


@then("the order is stored in the database")
def check_database(db_path, response):
    body = response.json()
    assert order_count(db_path) == 1
    assert find_order(db_path, body["id"]) == body


@then(parsers.parse('the error is "{message}"'))
def check_error(response, message):
    assert response.json() == {"error": message}


@then("no order is stored")
def check_empty(db_path):
    assert order_count(db_path) == 0
