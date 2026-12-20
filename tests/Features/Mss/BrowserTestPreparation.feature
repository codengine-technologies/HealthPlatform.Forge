Feature: Reliable preparation of checks in the web mailbox

  Scenario: Start a keyboard check while the mobile checks are running
    Given I am checking the web mailbox alongside the mobile mailbox
    When I prepare the inbox for keyboard navigation
    Then I can start from the expected inbox settings
    And the check reaches the first keyboard action

  Scenario: Distinguish an unavailable mailbox from a failed keyboard check
    Given I am preparing the web mailbox for a check
    When the mailbox remains unavailable
    Then I can tell which preparation step failed
    And the check is not reported as successful
    And the report does not disclose private information
