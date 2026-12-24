@US-001
Feature: Calculadora Simple (US-001)
  Como usuario de escritorio
  Quiero una calculadora con interfaz gráfica
  Para realizar operaciones matemáticas básicas (+, -, *, ÷)

  Background:
    Given la calculadora está abierta

  Scenario: Sumar dos números
    Given el display muestra "0"
    When el usuario ingresa "5"
    And el usuario presiona el botón "+"
    And el usuario ingresa "3"
    And el usuario presiona el botón "="
    Then el display debe mostrar "8"

  Scenario: Restar dos números
    Given el display muestra "0"
    When el usuario ingresa "10"
    And el usuario presiona el botón "-"
    And el usuario ingresa "3"
    And el usuario presiona el botón "="
    Then el display debe mostrar "7"

  Scenario: Multiplicar dos números
    Given el display muestra "0"
    When el usuario ingresa "4"
    And el usuario presiona el botón "*"
    And el usuario ingresa "6"
    And el usuario presiona el botón "="
    Then el display debe mostrar "24"

  Scenario: Dividir dos números
    Given el display muestra "0"
    When el usuario ingresa "15"
    And el usuario presiona el botón "/"
    And el usuario ingresa "3"
    And el usuario presiona el botón "="
    Then el display debe mostrar "5"

  Scenario: División por cero muestra error
    Given el display muestra "0"
    When el usuario ingresa "8"
    And el usuario presiona el botón "/"
    And el usuario ingresa "0"
    And el usuario presiona el botón "="
    Then el display debe mostrar "Error: Cannot divide by zero"

  Scenario: Limpiar display
    Given el display muestra "123"
    When el usuario presiona el botón "C"
    Then el display debe mostrar "0"
