@regression
Feature: Customer orders

  Background:
    Given the order database is empty

  @smoke
  Scenario: Place an order
    Given I want 2 units of "Coffee"
    When I submit the order
    Then the response status is 201
    And the confirmed order matches my request
    And the order is stored in the database

  Scenario: Retrieve an order at the maximum allowed quantity
    Given an existing order for 100 units of "Tea"
    When I retrieve that order
    Then the response status is 200
    And the response matches the existing order
    And the order is stored in the database

  @negative
  Scenario Outline: Reject invalid quantity <quantity>
    Given I want <quantity> units of "Coffee"
    When I submit the order
    Then the response status is 422
    And the error is "Quantity must be 1 to 100"
    And no order is stored

    Examples:
      | quantity |
      | -1       |
      | 0        |
      | 101      |

  @negative
  Scenario: Look up a missing order
    When I retrieve order 999
    Then the response status is 404
    And the error is "Order not found"
    And no order is stored
