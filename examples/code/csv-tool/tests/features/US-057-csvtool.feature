# language: en
@US-057
Feature: CSV Tool CLI Utility
  As a data analyst
  I want a CLI utility to manipulate CSV files
  So that I can automate data processing tasks

  Background:
    Given a directory with the sample CSV files

  Scenario: Convert CSV to JSON successfully
    When I run "csvtool convert sample1.csv output.json"
    Then the command exits with code 0
    And the file "output.json" exists
    And the output contains "Converted"

  Scenario: Convert CSV to JSON - file not found
    When I run "csvtool convert nonexistent.csv output.json"
    Then the command exits with code 1
    And the output contains "Error"

  Scenario: Filter CSV by column value
    When I run "csvtool filter sample1.csv city Madrid"
    Then the command exits with code 0
    And the output contains only the rows where "city" equals "Madrid"

  Scenario: Filter CSV - column not found
    When I run "csvtool filter sample1.csv nonexistent value"
    Then the command exits with code 1
    And the output contains "Error"

  Scenario: Merge two CSV files
    When I run "csvtool merge sample1.csv sample2.csv merged.csv"
    Then the command exits with code 0
    And the file "merged.csv" exists
    And the output contains "Merged"

  Scenario: Show CSV statistics
    When I run "csvtool stats sample1.csv"
    Then the command exits with code 0
    And the output contains "Rows"
    And the output contains "Columns"

  Scenario: Show help message
    When I run "csvtool --help"
    Then the command exits with code 0
    And the output contains "convert"
    And the output contains "filter"
    And the output contains "merge"
    And the output contains "stats"

  Scenario: No command provided
    When I run "csvtool"
    Then the command exits with code 1

  Scenario: Stats on file with numeric columns
    When I run "csvtool stats sample1.csv"
    Then the command exits with code 0
    And the output contains "age"

  Scenario: Filter returns empty result
    When I run "csvtool filter sample1.csv city ZZZ_nonexistent"
    Then the command exits with code 0
    And the output contains "0 rows"
